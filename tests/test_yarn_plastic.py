"""Permanent set and strain limit (2026-12-05). Run: python tests/test_yarn_plastic.py"""
import os, sys
from types import SimpleNamespace as NS
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv

X = np.array([[0.0, 0, 0], [1.1, 0, 0], [2.1, 0, 0]])          # segment strains +10 %, 0 against l0 = 1
y = NS(X=X, l0=np.ones(2), s=None); sim = NS(yarns=[y], R=0.1, params=NS(ref_scale=1.0, curl=0.0))
sim.kb0 = np.zeros((1, 3))
assert abs(sv.plastic(sim, 0.02) - 0.08) < 1e-9
e = np.linalg.norm(np.diff(y.X, axis=0), axis=1)/y.l0 - 1
assert np.allclose(e, [0.02, 0.0]), e                          # elastic strain is cut to the yield strain, no more
y.X = np.array([[0.0, 0, 0], [1.0, 0, 0], [1.0, 1.0, 0]]); y.l0 = np.ones(2); sim.kb0 = np.zeros((1, 3))
sv.plastic(sim, 0.02); kb = sv._kb_np(sim, sv.pack(sim)[2])[0]
assert abs(sim.R*np.linalg.norm(kb - sim.kb0) - 0.02) < 1e-9    # a sharp bend keeps only the yield bending strain
y.X = np.array([[0.0, 0, 0], [1.0, 0, 0], [1.0, 1.0, 0]]); y.l0 = np.ones(2); sim.kb0 = np.zeros((1, 3))
sv.plastic(sim, 0.02, bend=False); assert np.allclose(sim.kb0, 0.0)          # axial-only yield: the bend is not set

def stretch_energy():
    y.X = np.array([[0.0, 0, 0], [1.1, 0, 0], [2.1, 0, 0]]); off, seg, tri, l0, lbar = sv.pack(sim)
    return float(sv._energy(y.X.ravel(), l0, seg, tri, lbar, np.zeros((1, 3)), np.zeros((1, 2), int), np.zeros(1), 1.0, 0.0, 0.0, 0.0, np.zeros(3, int), np.zeros((1, 3)), np.ones(1), 0.0))
free = stretch_energy(); sv.set_limit(0.05); limited = stretch_energy(); sv.set_limit(0.0)
assert abs(limited - free - 0.5*100*0.05**2) < 1e-9, (free, limited)
assert abs(stretch_energy() - free) < 1e-12                    # off again: the energy is the old one
# FIRE starting below the wall and pulled across it must not blow up
args = lambda: (np.ones(2), sv.pack(sim)[1], sv.pack(sim)[2], np.ones(1), np.zeros((1, 3)), np.zeros((1, 2), int), np.zeros(1), 100.0, 1.0, 0.0, 0.0, np.zeros(3, int), np.zeros((1, 3)), np.ones(1), 0.0)
sv.set_limit(0.05); x0 = np.array([[0.0, 0, 0], [1.2, 0, 0], [2.0, 0, 0]]).ravel()
xf, Ef = sv.fire_min(x0, args(), maxit=4000)[:2]; sv.set_limit(0.0)
assert np.isfinite(xf).all() and Ef < 1e-6, (xf, Ef)

import yarn_defaults as YD
y.X = np.array([[0.0, 0, 0], [1.1, 0, 0], [2.1, 0, 0]]); y.l0 = np.ones(2)
r = YD.strain_report([y], 0.0, 3.0, mm=False)
assert r['expected'] is None and r['over_breaking'] and not r['ok'] and 'relative-unit' in YD.strain_text(r), r
r = YD.strain_report([y], 10.0, 26.9); assert r['over_breaking'] and 'ABOVE the breaking' in YD.strain_text(r), r
# cap: however large the strain, plastic plus creep add at most the cap to the stress-free state, over repeated calls
for a_ in ('set_kb', 'set_l'):
    if hasattr(sim, a_): delattr(sim, a_)
y.X = np.array([[0.0, 0, 0], [1.5, 0, 0], [1.5, 1.5, 0]]); y.l0 = np.ones(2); sim.kb0 = np.zeros((1, 3))
for _ in range(5): sv.permanent(sim, 0.01, 0.5, 0.07)
assert abs(y.l0.sum() - 2.0) < 1e-12 and abs(sim.R*np.linalg.norm(sim.kb0)/1.0 - 0.07) < 0.006, (y.l0, sim.kb0)          # yarn conserved; bending set held at the cap
y.X = np.array([[0.0, 0, 0], [1.2, 0, 0], [2.0, 0, 0]]); y.l0 = np.ones(2); del sim.set_kb, sim.set_l; sim.kb0 = np.zeros((1, 3))
sv.permanent(sim, 0.01, 0.5, 0.07)
assert y.l0[0] > 1.0 > y.l0[1] and abs(y.l0.sum() - 2.0) < 1e-12, y.l0          # length moves from the slack side to the stretched side

# pass-through detector: a segment moving through a crossing one is seen, a move that stays on its side is not
seg = np.array([[0, 1], [2, 3]]); yid = np.array([0, 0, 1, 1])
P = lambda z: np.array([[-1.0, 0, 0], [1.0, 0, 0], [0, -1.0, z], [0, 1.0, z]])
assert sv.crossings(P(0.1), P(-0.1), seg, yid, 0.1) == 1 and sv.crossings(P(0.15), P(0.05), seg, yid, 0.1) == 0
assert sv.crossings(P(3.0), P(-3.0), seg, yid, 0.1) == 1                                   # a large move cannot hide it
S0 = np.array([[-1.0, 0, 0], [0, 0, 0], [1.0, 0, 0], [-0.05, -1.0, 0.1], [-0.05, 1.0, 0.1]]); S1 = S0.copy(); S1[3:] += [0.1, 0, -0.2]
assert sv.crossings(S0, S1, np.array([[0, 1], [1, 2], [3, 4]]), np.array([0, 0, 0, 1, 1]), 0.1) >= 1          # passes through while sliding from one segment to the next
import yarn_defaults as Y2
assert Y2.run_checks(0.01, -0.01, 0.05, 0.10, 0, True) == [] and len(Y2.run_checks(0.2, -0.3, 0.5, 0.10, 2, False)) == 5

# the solver itself counts: an unbounded move that drags a yarn through another must be recorded
import relax_state as rs
def drag(step):
    n, R = 41, 0.1; s = np.linspace(-2.0, 2.0, n); EA = 100.0*np.pi*R**2
    A = np.c_[s, np.zeros(n), np.zeros(n)]; B = np.c_[np.zeros(n), s, np.full(n, 0.3)]
    yarns = [rs.Yarn(k, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None) for k, X in enumerate((A, B))]
    d = rs.Sim('.', R, yarns, rs.Params(mu=0.5, EA=EA, EI=100.0*np.pi*R**4/4, GJ=0.0, k_contact=30*EA/R)); d.crossings = 0
    d.shell = dict(cell=np.r_[np.zeros(n, int), np.ones(n, int)], tgt=np.array([[0.0, 0, 0], [0.0, 0, -0.6]]), cnt=np.array([n, n], float), ks=0.001*EA/R)
    sv.relax(d, 100.0, 30*EA/R, maxiter=200, rounds=60, step=step); return d.crossings
assert drag(None) > 0 and drag(sv.CONTACT_STEP) == 0

# loop-shape limit: free inside the tolerance, a penalty beyond it, absent from the split terms (kc = 0), off again
Q = np.array([[0.5, 0.5, 0], [1.5, 0.5, 0], [0.5, 1.5, 0]]); lay = sv.loop_spacing(Q, 1.0, 1.0); assert len(lay[2]) == 2
en = lambda X, kc: float(sv._energy(X.ravel(), np.ones(2), np.array([[0, 1], [0, 2]]), np.array([[1, 0, 2]]), np.ones(1), np.zeros((1, 3)), np.zeros((1, 2), int), np.zeros(1), 0.0, 0.0, kc, 0.0, np.zeros(3, int), np.zeros((1, 3)), np.ones(1), 0.0))
sv.set_spacing(lay, 0.10, 100.0); near = Q.copy(); near[1, 0] = 1.55; far = Q.copy(); far[1, 0] = 1.8
assert en(near, 1.0) == 0.0 and abs(en(far, 1.0) - 0.5*100*0.2**2) < 1e-9 and en(far, 0.0) == 0.0
sv.set_spacing(None); assert en(far, 1.0) == 0.0
# friction: resists sliding along a contact (mu x normal force x distance), not a common move and not moving apart
Z = np.array([[0.0, 0, 0], [0.0, 0, 0.15]]); fs = NS(R=0.1, params=NS(mu=0.5)); pr = np.array([[0, 1]]); fr = sv.friction_args(fs, Z.ravel(), pr, np.ones(1), 10.0)
ef = lambda X: float(sv._energy(X.ravel(), np.ones(1), np.array([[0, 1]]), np.zeros((0, 3), int), np.ones(0), np.zeros((0, 3)), pr, np.zeros(1), 0.0, 0.0, 0.0, 0.0, np.zeros(2, int), np.zeros((1, 3)), np.ones(1), 0.0, None, 0.0, 0.0, fr))
slide = Z.copy(); slide[1, 0] = 0.02; apart = Z.copy(); apart[1, 2] = 0.2
assert abs((ef(slide) - ef(Z)) - 0.5*10*0.05*(np.hypot(0.02, 0.001) - 0.001)) < 1e-9 and abs(ef(Z + 0.3) - ef(Z)) < 1e-9 and abs(ef(apart) - ef(Z)) < 1e-9
# stick anchors persist across solves (no creep below the friction limit): a small slide keeps the anchor, a large one drags it to eps behind
a0 = fr[0][0].copy(); s1 = Z.copy(); s1[1, 0] = 0.0005; f1 = sv.friction_args(fs, s1.ravel(), pr, np.ones(1), 10.0); assert np.allclose(f1[0][0], a0, atol=1e-5)
s2 = Z.copy(); s2[1, 0] = 0.05; f2 = sv.friction_args(fs, s2.ravel(), pr, np.ones(1), 10.0); rel = s2[0] - s2[1]; assert abs(np.linalg.norm(rel - f2[0][0]) - 0.001) < 1e-12
print('ALL OK')
