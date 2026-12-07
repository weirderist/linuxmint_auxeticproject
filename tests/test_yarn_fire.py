#!/usr/bin/env python3
"""test_yarn_fire.py - the FIRE minimiser of scripts/yarn_model/relax_solver.py (SOLVER = 'fire', 2026-11-27) against SciPy L-BFGS-B on the SAME yarn energy. NEEDS JAX (numpy, scipy, jax):
    python tests/test_yarn_fire.py      (run from the repository root; the workstation venv has JAX)
Checks: (1) two crossing yarns, compressed rest lengths, perturbed start: both minimisers converge (FIRE to max |grad| < FIRE_GTOL_REL x EA); (2) FIRE and L-BFGS reach the same energy
(relative difference < 1e-6); (3) the energy is not above the start and every part (stretch, bend, contact) agrees; (4) the minimum is a minimum: the lowest Hessian eigenvalue of the yarn
energy (dense, small case) is not negative beyond the rigid modes."""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import numpy as np, jax, copy
import relax_solver as sv

fails = []
def check(msg, ok, extra=''):
    print(('PASS  ' if ok else 'FAIL  ') + msg + (('   ' + str(extra)) if extra != '' else '')); ok or fails.append(msg)

class Y: pass
class P: ref_scale = 0.0; curl = 0.0
class Sim: pass

def make_sim(seed=0):
    rng = np.random.default_rng(seed); sim = Sim(); sim.R = 0.1; sim.params = P(); sim.yarns = []
    A = Y(); n = 12; A.X = np.c_[np.arange(n)*1.0, np.zeros(n), np.zeros(n)]; A.l0 = np.full(n - 1, 0.8)          # compressed rest lengths: the yarn must buckle
    B = Y(); B.X = np.c_[np.full(n, 5.5), np.arange(n)*1.0, np.full(n, 0.3)]; B.l0 = np.full(n - 1, 0.8)
    for y in (A, B): y.X = y.X + 0.02*rng.standard_normal(y.X.shape); y.s = np.r_[0, np.cumsum(y.l0)]
    sim.yarns = [A, B]; return sim

def run(sim, solver, E=1.0, kc=2.0):
    sv.SOLVER = solver; t = time.time(); sv.relax(sim, E, kc, maxiter=(300 if solver == 'lbfgs' else sv.FIRE_MAXIT), rounds=1); dt = time.time() - t
    return sim, dt

def parts_and_grad(sim, E=1.0, kc=2.0):
    parts = sv.energy_parts(sim, kc, E); off, seg, tri, l0, lbar = sv.pack(sim); pairs, pm, _ = sv.near_pairs(sim, off); kb0 = sv.baseline_curvature(sim, tri)
    EA, EI = sv.bend_stiffness(sim, E); x = np.vstack([y.X for y in sim.yarns]).ravel(); args = (l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, 2*sim.R, *sv.shell_args(sim))
    g = np.asarray(sv._vg(x, *args)[1]); return parts, np.abs(g).max(), EA, x, args

base = make_sim(0)
start = parts_and_grad(base)[0]['total']
s_l, t_l = run(copy.deepcopy(base), 'lbfgs'); s_f, t_f = run(copy.deepcopy(base), 'fire')
pl, gl, EA, xl, argsl = parts_and_grad(s_l); pf, gf, _, xf, argsf = parts_and_grad(s_f)
print('start energy %.6g | L-BFGS %.8g in %.2f s, max|grad| %.2e | FIRE %.8g in %.2f s, max|grad| %.2e (gtol %.2e)' % (start, pl['total'], t_l, gl, pf['total'], t_f, gf, sv.FIRE_GTOL_REL*EA))
check('(3) energy does not rise from the start (L-BFGS and FIRE)', pl['total'] <= start + 1e-12 and pf['total'] <= start + 1e-12)
check('(1) FIRE converged: max |grad| below its tolerance', gf < sv.FIRE_GTOL_REL*EA*1.001, '%.2e' % gf)
rel = abs(pf['total'] - pl['total'])/max(start, 1e-30)          # relative to the start energy: both minima here are close to zero, so a relative test of the minimum itself would be meaningless
check('(2) FIRE and L-BFGS reach the same energy (difference < 1e-6 of the start energy)', rel < 1e-6, 'diff/start %.2e' % rel)
for k in ('stretch', 'bend', 'contact'):
    d = abs(pf[k] - pl[k]); check('(2) %s part agrees (1e-6 of the start energy)' % k, d <= 1e-6*start, 'diff %.2e' % d)

# (4) stability at the FIRE minimum (dense Hessian of this small case)
import jax.numpy as jnp
H = np.asarray(jax.hessian(lambda z: sv._vg(z, *argsf)[0])(jnp.asarray(xf)))
w = np.linalg.eigvalsh(0.5*(H + H.T)); scale = np.abs(w).max()
neg = w[w < -1e-8*scale]
check('(4) no negative curvature beyond the rigid modes at the FIRE minimum', len(neg) == 0, 'lowest %s (scale %.2e)' % (np.round(w[:6]/scale, 9).tolist(), scale))

# (5) contact: yarn B starts overlapping yarn A (axis distance 0.15 < 2R = 0.2); both minimisers must separate them to about 2R and agree; FIRE with frequent contact-list rebuilds too
def overlap_sim():
    sim = make_sim(1); n = len(sim.yarns[1].X); rng = np.random.default_rng(7)          # B crosses A at a vertex of both (contact is vertex-vertex; real meshes have vertex spacing below 2R)
    sim.yarns[1].X = np.c_[np.full(n, 5.0), np.arange(n) - 5.0, np.full(n, 0.15)] + 0.005*rng.standard_normal((n, 3)); sim.yarns[1].l0 = np.full(n - 1, 1.0)
    sim.yarns[0].X = np.c_[np.arange(n)*1.0, np.zeros(n), np.zeros(n)] + 0.005*rng.standard_normal((n, 3)); sim.yarns[0].l0 = np.full(n - 1, 1.0); return sim
o0 = overlap_sim(); d0 = sv.min_axis_distance(o0)
o_l, _ = run(copy.deepcopy(o0), 'lbfgs'); o_f, _ = run(copy.deepcopy(o0), 'fire'); keep = sv.FIRE_REBUILD; sv.FIRE_REBUILD = 200; o_r, _ = run(copy.deepcopy(o0), 'fire'); sv.FIRE_REBUILD = keep
dl, df, dr = (sv.min_axis_distance(x) for x in (o_l, o_f, o_r)); el, ef, er = (parts_and_grad(x)[0]['total'] for x in (o_l, o_f, o_r)); st0 = parts_and_grad(o0)[0]['total']
print('overlap start: axis distance %.4f, energy %.6g | L-BFGS d %.4f E %.6g | FIRE d %.4f E %.6g | FIRE rebuild 200: d %.4f E %.6g' % (d0, st0, dl, el, df, ef, dr, er))
check('(5) contact separates the yarns (FIRE, both rebuild settings): axis distance within 2 %% of 2R', df > 0.98*2*0.1 and dr > 0.98*2*0.1, (df, dr))
check('(5) FIRE agrees with L-BFGS on the contact case (energy, 1e-6 of the start energy)', abs(ef - el) < 1e-6*st0 and abs(er - el) < 1e-6*st0, (el, ef, er))
# (6) friction on (mu 0.49): FIRE anchors friction at the round start like L-BFGS, so the two agree also with frequent contact-list rebuilds
P.mu = 0.49; f_l, _ = run(copy.deepcopy(o0), 'lbfgs'); sv.FIRE_REBUILD = 200; f_r, _ = run(copy.deepcopy(o0), 'fire'); sv.FIRE_REBUILD = keep; P.mu = 0.0
e6l, e6r = (parts_and_grad(z)[0]['total'] for z in (f_l, f_r)); d6l, d6r = (sv.min_axis_distance(z) for z in (f_l, f_r))
check('(6) with friction FIRE (rebuild 200) and L-BFGS agree: energy within 1e-5 of the start energy (measured 4e-6 on 2026-12-07; static friction makes the equilibrium a set, so two correct solvers stop at different points of it), both separated', abs(e6l - e6r) < 1e-5*st0 and min(d6l, d6r) > 0.98*0.2, (e6l, e6r, d6l, d6r))
# (7) grips (relax fixed=): one yarn, end vertices held, pulled 10 %: a unique minimum (evenly spaced, straight), so both solvers must agree on POSITIONS and leave the grips untouched
def grip_sim():
    sim = Sim(); sim.R = 0.1; sim.params = P(); a = Y(); n = 9; rng = np.random.default_rng(3)
    a.X = np.c_[np.linspace(0, 8.8, n), np.zeros(n), np.zeros(n)]; a.X[1:-1] += 0.05*rng.standard_normal((n - 2, 3)); a.l0 = np.ones(n - 1); a.s = np.r_[0, np.cumsum(a.l0)]
    sim.yarns = [a]; return sim
g0 = grip_sim(); fx = np.zeros(27, bool); fx[:3] = fx[-3:] = True; out = {}
for solver in ('lbfgs', 'fire'):
    sv.SOLVER = solver; z = copy.deepcopy(g0); sv.relax(z, 1.0, 2.0, maxiter=(2000 if solver == 'lbfgs' else sv.FIRE_MAXIT), rounds=1, fixed=fx); out[solver] = z.yarns[0].X
even = np.c_[np.linspace(0, 8.8, 9), np.zeros(9), np.zeros(9)]
dpos = max(np.abs(out[k] - even).max() for k in out); dgrip = max(np.abs(out[k][[0, -1]] - g0.yarns[0].X[[0, -1]]).max() for k in out)
check('(7) grips: both solvers end evenly spaced and straight (1e-4) with the grips unmoved (exactly)', dpos < 1e-4 and dgrip == 0.0, (dpos, dgrip))
sv.SOLVER = 'lbfgs'
print('ALL OK' if not fails else 'FAILED: %s' % fails); sys.exit(1 if fails else 0)
