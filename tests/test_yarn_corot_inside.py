#!/usr/bin/env python3
"""test_yarn_corot_inside.py - the corotated rest curvature INSIDE the energy (relax_solver.COROT_INSIDE, 2026-12-12, K: "fix the mismatch and run fire").
Before, kb0 was turned between solves and frozen during a solve, so FIRE (which converges inside a solve) and L-BFGS (stopped at its cap) did not minimise the same
function (FIRE parity diagnosis 2026-12-10). NEEDS JAX. Run from the repository root:  python tests/test_yarn_corot_inside.py
Checks: (1) the polar factor (_polar) equals the Kabsch rotation (frame_rotations) on random and thin (near-planar) neighbourhoods; (2) at the same positions the energy with
the in-energy corotation equals the energy with kb0 = corotate_kb0(X) (only the gradient changes); (3) a rigid turn of a pre-curved sheet costs no bending energy; (4) the
gradient matches central differences; (5) FIRE and L-BFGS reach the same energy on a small corotating sheet (the parity that failed before); (6) COROT_INSIDE = False gives
the old lagged energy (resume of older runs)."""
import os, sys, copy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import numpy as np, jax, jax.numpy as jnp
jax.config.update('jax_enable_x64', True)
import relax_solver as sv

fails = []
def check(msg, ok, extra=''):
    print(('PASS  ' if ok else 'FAIL  ') + msg + (('   ' + str(extra)) if extra != '' else '')); ok or fails.append(msg)

rng = np.random.default_rng(3)
def rot(rng):
    q = rng.standard_normal(4); q /= np.linalg.norm(q); a, b, c, d = q
    return np.array([[a*a + b*b - c*c - d*d, 2*(b*c - a*d), 2*(b*d + a*c)], [2*(b*c + a*d), a*a - b*b + c*c - d*d, 2*(c*d - a*b)], [2*(b*d - a*c), 2*(c*d + a*b), a*a - b*b - c*c + d*d]])

# (1) polar factor = Kabsch rotation
P0 = rng.standard_normal((40, 3))*np.array([1.0, 1.0, 0.05])          # a thin, near-planar cloud (as a fabric neighbourhood: thickness << span)
nb = np.array([rng.choice(40, 16, replace=False) for _ in range(25)])
Qs = np.array([rot(rng) for _ in range(25)]); Xs = []
worst = 0.0
for Q in Qs[:1]:
    pass
X = P0 @ rot(rng).T + 0.03*rng.standard_normal(P0.shape)               # turned + a small deformation
Qk = sv.frame_rotations(X, P0, nb)
A = P0[nb] - P0[nb].mean(1, keepdims=True)
Rp = np.asarray(sv._polar(jnp.einsum('nki,nkj->nij', jnp.asarray(A), jnp.asarray(X)[nb])))
err = np.abs(np.swapaxes(Rp, 1, 2) - Qk).max()
check('(1) polar factor = Kabsch rotation on thin neighbourhoods', err < 1e-9, 'max diff %.1e' % err)
P1 = rng.standard_normal((40, 3)); X1 = P1 @ rot(rng).T + 0.2*rng.standard_normal(P1.shape)
A1 = P1[nb] - P1[nb].mean(1, keepdims=True)
err1 = np.abs(np.swapaxes(np.asarray(sv._polar(jnp.einsum('nki,nkj->nij', jnp.asarray(A1), jnp.asarray(X1)[nb]))), 1, 2) - sv.frame_rotations(X1, P1, nb)).max()
check('(1) polar factor = Kabsch rotation on 3-D neighbourhoods with larger deformation', err1 < 1e-9, 'max diff %.1e' % err1)

# (1b) the in-energy rotation is the PROPER Kabsch rotation also where det H < 0 (review 2026-12-12: polar(H) alone is a reflection there); compared through kb0
Pm1 = rng.standard_normal((40, 3))*np.array([1.0, 1.0, 0.05]); Xr1 = Pm1 @ rot(rng).T; Xr1[:, :] = Xr1 @ np.diag([1.0, 1.0, -1.0]) + 0.01*rng.standard_normal(Xr1.shape)   # thin cloud turned AND mirrored
kbr = rng.standard_normal((25, 3)); Ar = Pm1[nb] - Pm1[nb].mean(1, keepdims=True)
dets = np.linalg.det(np.einsum('nki,nkj->nij', Ar, Xr1[nb]))
kin = np.asarray(sv._corot_inside(jnp.asarray(Xr1), jnp.asarray(Ar), jnp.asarray(nb), jnp.asarray(kbr), jnp.full((25, 3), np.nan)))
kk = sv.corotate_kb0(Xr1, Pm1, kbr, nb)
check('(1b) inverted thin neighbourhoods (det H < 0 in %d of 25): in-energy kb0 = Kabsch-turned kb0, no fallback' % int((dets < 0).sum()), (dets < 0).all() and np.isfinite(kin).all() and np.abs(kin - kk).max() < 1e-9, '%.1e' % np.nanmax(np.abs(kin - kk)))
kin2 = np.asarray(sv._corot_inside(jnp.asarray(X1), jnp.asarray(A1), jnp.asarray(nb), jnp.asarray(kbr), jnp.full((25, 3), np.nan)))
check('(1b) 3-D neighbourhoods, det H > 0: in-energy kb0 = Kabsch-turned kb0', np.abs(kin2 - sv.corotate_kb0(X1, P1, kbr, nb)).max() < 1e-9)

# a small pre-curved sheet: 5 parallel arcs (yarns along x, curved in z), so every vertex has a 2-D neighbourhood like a fabric
class Y: pass
class Pm: ref_scale = 1.0; curl = 0.0
class Sim: pass
def make_sheet(seed=0, comp=0.92, noise=0.02):
    r = np.random.default_rng(seed); sim = Sim(); sim.R = 0.05; sim.params = Pm(); sim.yarns = []
    n = 16; t = np.linspace(0.0, 1.6, n)
    for j in range(5):
        y = Y(); y.X = np.c_[2*np.sin(t), np.full(n, 0.3*j), 2*(1 - np.cos(t))]; y.l0 = np.linalg.norm(np.diff(y.X, axis=0), axis=1)*comp; y.s = np.r_[0, np.cumsum(y.l0)]
        sim.yarns.append(y)
    P0 = np.vstack([y.X for y in sim.yarns]).copy()
    off, seg, tri, l0, lbar = sv.pack(sim); kbf = sv._kb_np(sim, tri)[0].copy()          # stress-free shape = the built arcs
    ix = sv.interior_index(sim); nbs = sv.corotation_neighbours(P0, ix, k=16)
    for y in sim.yarns: y.X = y.X + noise*r.standard_normal(y.X.shape)
    sim.kb0 = kbf.copy()
    return sim, P0, kbf, nbs

def energy_args(sim, E=1.0, kc=0.0):
    off, seg, tri, l0, lbar = sv.pack(sim); pairs, pm, _ = sv.near_pairs(sim, off); EA, EI = sv.bend_stiffness(sim, E)
    return (l0, seg, tri, lbar, sv.baseline_curvature(sim, tri), pairs, pm, EA, EI, kc, 2*sim.R, *sv.shell_args(sim))

sim, P0, kbf, nbs = make_sheet()
X = np.vstack([y.X for y in sim.yarns])
sv.COROT_INSIDE = True; sv.set_corot(sim, X, P0, kbf, nbs)
args = energy_args(sim); cr = sv.corot_args(sim)
E_in = float(sv._energy(X.ravel(), *args, cr=cr)); E_lag = float(sv._energy(X.ravel(), *args))          # sim.kb0 = corotate_kb0(X) after set_corot
check('(2) same energy value at the same positions (in-energy vs kb0 turned to X)', abs(E_in - E_lag) <= 1e-10*max(1.0, abs(E_lag)), '%.12g vs %.12g' % (E_in, E_lag))

# (3) rigid turn of the stress-free sheet: no bending energy with the in-energy corotation
simr, P0r, kbfr, nbr = make_sheet(noise=0.0, comp=1.0); Q = rot(np.random.default_rng(9)); Xr = np.vstack([y.X for y in simr.yarns]) @ Q.T + [1.0, -2.0, 0.5]
for y, o in zip(simr.yarns, np.r_[0, np.cumsum([len(y.X) for y in simr.yarns])]): y.X = Xr[o:o + len(y.X)]
sv.set_corot(simr, Xr, P0r, kbfr, nbr); argsr = energy_args(simr)
Eb = float(sv._energy(Xr.ravel(), *argsr, cr=sv.corot_args(simr)))
check('(3) a rigid turn of the pre-curved sheet costs no energy', abs(Eb) < 1e-10, '%.2e' % Eb)

# (4) gradient = central differences (the frame turn is part of the gradient now)
f = lambda z: float(sv._energy(jnp.asarray(z), *args, cr=cr)); g = np.asarray(jax.grad(lambda z: sv._energy(z, *args, cr=cr))(jnp.asarray(X.ravel())))
idx = np.random.default_rng(1).choice(X.size, 15, replace=False); h = 1e-6
fd = np.array([(f(X.ravel() + h*np.eye(X.size)[i]) - f(X.ravel() - h*np.eye(X.size)[i]))/(2*h) for i in idx])
rel = np.abs(fd - g[idx]).max()/max(np.abs(g[idx]).max(), 1e-30)
check('(4) gradient matches central differences', rel < 1e-5, 'rel err %.1e' % rel)
g_lag = np.asarray(jax.grad(lambda z: sv._energy(z, *args))(jnp.asarray(X.ravel())))
check('(4) the frame turn changes the gradient (it was missing in the lagged scheme)', np.abs(g - g_lag).max() > 1e-8, 'max diff %.2e' % np.abs(g - g_lag).max())

# (5) parity: FIRE and L-BFGS on the same corotating sheet reach the same energy (compressed rest lengths: a non-trivial minimum)
def clamped_sheet(seed=4):
    """The sheet with both ends of every arc clamped and pulled 4 % apart along x: the minimum has stretch AND bending energy (a free sheet relaxes to ~0)."""
    s, P0s, kbfs, nbx = make_sheet(seed=seed); fixed = np.zeros(sum(len(y.X) for y in s.yarns)*3, bool); o = 0
    for y in s.yarns:
        c = y.X[:, 0].mean(); y.X[0, 0] = c + 1.04*(y.X[0, 0] - c); y.X[-1, 0] = c + 1.04*(y.X[-1, 0] - c)
        fixed[3*o:3*o + 3] = True; fixed[3*(o + len(y.X) - 1):3*(o + len(y.X))] = True; o += len(y.X)
    return s, P0s, kbfs, nbx, fixed
def solve(solver):
    s, P0s, kbfs, nbx, fixed = clamped_sheet(); sv.SOLVER = solver; sv.COROT_INSIDE = True
    for _ in range(8):          # rounds as the drivers do: re-reference, solve
        sv.set_corot(s, np.vstack([y.X for y in s.yarns]), P0s, kbfs, nbx)
        sv.relax(s, 1.0, 0.0, maxiter=5000, rounds=1, fixed=fixed)
        if s.last_converged: break
    sv.set_corot(s, np.vstack([y.X for y in s.yarns]), P0s, kbfs, nbx)
    a = energy_args(s); return float(sv._energy(np.vstack([y.X for y in s.yarns]).ravel(), *a, cr=sv.corot_args(s))), s.last_converged
s0, P00, kbf0, nb0, _ = clamped_sheet(); sv.set_corot(s0, np.vstack([y.X for y in s0.yarns]), P00, kbf0, nb0)
E_start = float(sv._energy(np.vstack([y.X for y in s0.yarns]).ravel(), *energy_args(s0), cr=sv.corot_args(s0)))
El, cl = solve('lbfgs'); Ef, cf = solve('fire'); sv.SOLVER = 'lbfgs'
print('start %.8g | L-BFGS %.10g (converged %s) | FIRE %.10g (converged %s)' % (E_start, El, cl, Ef, cf))
check('(5) both solvers lower the energy', El < E_start and Ef < E_start)
check('(5) the clamped minimum is not trivial (clearly above zero)', min(El, Ef) > 1e-7, '%.3g' % min(El, Ef))
check('(5) FIRE and L-BFGS agree relative to the MINIMUM itself (< 1e-4)', abs(El - Ef)/min(El, Ef) < 1e-4, '%.2e' % (abs(El - Ef)/min(El, Ef)))
d = abs(El - Ef)/max(E_start, 1e-30)
check('(5) FIRE and L-BFGS reach the same energy (difference < 1e-5 of the start energy)', d < 1e-5, 'diff/start %.2e' % d)

# (7) review 2026-12-12: a sheet whose every neighbourhood is inverted (mirrored, det H < 0): the in-energy kb0 is the proper Kabsch one (energy = the lagged energy,
# which uses Kabsch), value and gradient finite (polar(H) alone gave a reflection, NaN at det 0)
simm, P0m, kbfm, nbm = make_sheet(noise=0.01); Xm = np.vstack([y.X for y in simm.yarns])*np.array([1.0, 1.0, -1.0])
for y, o in zip(simm.yarns, np.r_[0, np.cumsum([len(y.X) for y in simm.yarns])]): y.X = Xm[o:o + len(y.X)]
kbfm = np.random.default_rng(5).standard_normal(kbfm.shape)          # second review 12-12: a RANDOM reference curvature (the arc binormal is nearly perpendicular to the
                                                                        # neighbourhood normal, so a reflection would hardly show in it)
sv.set_corot(simm, Xm, P0m, kbfm, nbm); am = energy_args(simm); crm = sv.corot_args(simm)
Hm = np.einsum('nki,nkj->nij', crm[0], Xm[crm[1]]); share = float((np.linalg.det(Hm) <= 0).mean())
Ein = float(sv._energy(Xm.ravel(), *am, cr=crm)); Elag = float(sv._energy(Xm.ravel(), *am)); gm = np.asarray(jax.grad(lambda z: sv._energy(z, *am, cr=crm))(jnp.asarray(Xm.ravel())))
check('(7) mirrored sheet: every neighbourhood has det H <= 0', share == 1.0, share)
kin7 = np.asarray(sv._corot_inside(jnp.asarray(Xm), jnp.asarray(crm[0]), jnp.asarray(crm[1]), jnp.asarray(crm[2]), jnp.full(kbfm.shape, np.nan)))
kpl7 = np.einsum('nji,nj->ni', np.asarray(sv._polar(jnp.einsum('nki,nkj->nij', jnp.asarray(crm[0]), jnp.asarray(Xm)[crm[1]]))), kbfm)          # the old plain polar(H)
check('(7) in-energy kb0 = Kabsch-turned kb0 (no fallback), while the plain polar(H) differs (a reflection)', np.abs(kin7 - simm.kb0).max() < 1e-9 and np.abs(kpl7 - simm.kb0).max() > 1e-2,
      (float(np.abs(kin7 - simm.kb0).max()), float(np.abs(kpl7 - simm.kb0).max())))
check('(7) det H < 0: energy = the Kabsch (lagged) energy at the same positions, finite value and gradient', abs(Ein - Elag) <= 1e-12*max(1.0, abs(Elag)) and np.isfinite(Ein) and np.isfinite(gm).all(), (Ein, Elag))

# (6) off: the old lagged energy
sv.COROT_INSIDE = False
check('(6) COROT_INSIDE = False: no in-energy corotation (old lagged scheme)', sv.corot_args(sim) is None)
sv.COROT_INSIDE = True

print('ALL OK' if not fails else 'FAILED: %d' % len(fails)); sys.exit(1 if fails else 0)
