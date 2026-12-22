"""Projected-Newton solver (scripts/yarn_model/pn_solver.py, ghost 2026-12-16). No shell run, no fabric: two short yarns, seconds on a laptop.
(1) H~ equals the exact JAX Hessian of relax_solver._energy where no projection applies (stretched axial springs, bending at its rest curvature,
    no contact): the assembly has the right indices and signs.
(2) With contact (core + Neckar outer phase) and lagged friction active, H~ is symmetric positive semi-definite.
(3) pn reaches the same minimum as L-BFGS-B run to a tight tolerance (energy within 1e-9 relative), with max |grad| < gtol.
(4) Held coordinates (fixed mask) do not move under pn.
(5) relax_solver.relax with SOLVER = 'pn' on a Sim converges and records its passes.
Run from the repository root: python tests/test_pn_solver.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import numpy as np, jax, jax.numpy as jnp
from scipy.optimize import minimize as sp_min
import relax_solver as sv, pn_solver as pn
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

R = 0.18; EA, EI, kc = 117.0, 0.026, 400.0
def yarns(gap):
    t = np.linspace(-1.5, 1.5, 13)
    A = np.c_[t, 0.05*np.sin(3*t), 0.02*t**2]; B = np.c_[0.03*np.cos(2*t), t, gap + 0.0*t]
    return np.vstack([A, B])
seg = np.array([(i, i + 1) for i in range(12)] + [(13 + i, 14 + i) for i in range(12)])          # yarn A = vertices 0-12, yarn B = 13-25
tri = np.array([(o + i - 1, o + i, o + i + 1) for o in (0, 13) for i in range(1, 12)])
def kb_of(X):
    e1 = X[tri[:, 1]] - X[tri[:, 0]]; e2 = X[tri[:, 2]] - X[tri[:, 1]]; n1 = np.linalg.norm(e1, axis=1); n2 = np.linalg.norm(e2, axis=1)
    return 2.0*np.cross(e1, e2)/(n1*n2 + np.sum(e1*e2, 1) + 1e-12)[:, None]
def make_args(X, l0, kb0, pairs, pm, fr=None):
    N = len(X)
    lbar = np.array([0.5*(l0[np.flatnonzero((seg[:, 0] == a) & (seg[:, 1] == b))[0]] + l0[np.flatnonzero((seg[:, 0] == b) & (seg[:, 1] == c))[0]]) for a, b, c in tri])
    return (l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, 2*R, np.zeros(N, int), np.zeros((1, 3)), np.ones(1), 0.0, None, 0.0, 0.0, fr, None, None)
def H_exact(X, args): return np.asarray(jax.hessian(lambda x: sv._energy(x, *args))(jnp.asarray(X.ravel())))

# (1) exactness where nothing is projected
X = yarns(5.0); l = np.linalg.norm(X[seg[:, 1]] - X[seg[:, 0]], axis=1); args = make_args(X, 0.97*l, kb_of(X), np.zeros((1, 2), int), np.zeros(1))
He = H_exact(X, args); Ht = pn.assemble(X.ravel(), args).toarray()
err = np.abs(Ht - He).max()/np.abs(He).max()
check('(1) H~ equals the exact Hessian with stretched springs, bending at rest, no contact', err < 1e-9, 'max rel diff %.2e' % err)

# (2) PSD with contact (core + outer) and friction
sv.set_outer(1.28*R, 50.0, 0.373)
X = yarns(1.6*R); from scipy.spatial import cKDTree
pr = cKDTree(X).query_pairs(3*R, output_type='ndarray'); pr = pr[(pr[:, 0] < 13) != (pr[:, 1] < 13)]; pm = np.ones(len(pr))
v = X[pr[:, 0]] - X[pr[:, 1]]; d = np.linalg.norm(v, axis=1); nrm = v/d[:, None]
fr = (v + 0.003*np.c_[nrm[:, 1], -nrm[:, 0], 0*d], nrm, 0.5*kc*np.maximum(0, 2*R - d) + 0.1, 0.01*R)
l0 = 0.99*np.linalg.norm(X[seg[:, 1]] - X[seg[:, 0]], axis=1); args = make_args(X, l0, 0*kb_of(X), pr, pm, fr)
Ht = pn.assemble(X.ravel(), args).toarray(); w = np.linalg.eigvalsh(0.5*(Ht + Ht.T))
check('(2) H~ symmetric PSD with contact, outer phase and friction (%d pairs)' % len(pr), np.abs(Ht - Ht.T).max() < 1e-9*np.abs(Ht).max() and w.min() > -1e-9*w.max(), 'min eig %.2e, max %.2e' % (w.min(), w.max()))

# (3) same minimum as tight L-BFGS-B
x0 = X.ravel() + 0.01*R*np.random.default_rng(0).standard_normal(X.size); ja = jax.tree_util.tree_map(jnp.asarray, args)
f = lambda x: tuple(np.asarray(t, float) for t in sv._vg(jnp.asarray(x), *ja))
L = sp_min(f, x0, jac=True, method='L-BFGS-B', options=dict(maxiter=200000, maxcor=50, ftol=1e-16, gtol=1e-11))
P = pn.minimize(x0, args, maxiter=200)
rel = abs(P.fun - L.fun)/abs(L.fun)
check('(3) pn reaches the L-BFGS-B minimum (E within 1e-9 rel.) and converges', rel < 1e-9 and P.conv, 'pn E %.12g (%d its, max|g| %.1e), L-BFGS-B E %.12g (%d its), rel %.1e' % (P.fun, P.nit, P.gmax, L.fun, L.nit, rel))

# (4) held coordinates stay put
fixed = np.zeros(x0.size, bool); fixed[:9] = True; fixed[3*25:3*26] = True
P2 = pn.minimize(x0, args, maxiter=200, fixed=fixed)
check('(4) fixed coordinates do not move', np.array_equal(P2.x[fixed], x0[fixed]) and P2.conv, 'conv %s, %d its' % (P2.conv, P2.nit))
sv.set_outer(None, None)

# (6) friction blocks exact for both smoothing laws (no contact force: the pairs are listed but farther than the core; friction is PSD by construction)
X = yarns(2.6*R); pr6 = cKDTree(X).query_pairs(3*R, output_type='ndarray'); pr6 = pr6[(pr6[:, 0] < 13) != (pr6[:, 1] < 13)]
v = X[pr6[:, 0]] - X[pr6[:, 1]]; nrm6 = v/np.linalg.norm(v, axis=1)[:, None]; rng = np.random.default_rng(3)
tang = np.cross(nrm6, rng.standard_normal(nrm6.shape)); tang /= np.linalg.norm(tang, axis=1)[:, None]; eps6 = 0.01*R
lag = eps6*np.r_[0.3, 0.8, 1.5, 4.0, 0.05, 2.0, 0.6, 9.0][np.arange(len(pr6)) % 8]
fr6 = (v - lag[:, None]*tang, nrm6, 0.2 + rng.random(len(pr6)), eps6)
l = np.linalg.norm(X[seg[:, 1]] - X[seg[:, 0]], axis=1)
for law in ('sqrt', 'ipc'):
    sv.FRICTION_LAW = law; args6 = make_args(X, 0.97*l, kb_of(X), pr6, np.ones(len(pr6)), fr6)
    He = H_exact(X, args6); Ht = pn.assemble(X.ravel(), args6).toarray(); err = np.abs(Ht - He).max()/np.abs(He).max()
    check('(6) %s friction: H~ equals the exact Hessian (%d pairs, lags 0.05-9 eps)' % (law, len(pr6)), err < 1e-8, 'max rel diff %.2e' % err)
# (7) IPC law: tangential friction force at lag eps (and beyond) equals mu Fn exactly; the sqrt law gives mu Fn / sqrt 2 at eps
for law, want in (('ipc', 1.0), ('sqrt', 1/np.sqrt(2))):
    sv.FRICTION_LAW = law; v1 = np.array([[0.0, 0.0, 2.6*R]]); n1 = np.array([[0.0, 0.0, 1.0]])
    def e1(dx): return sv._energy(jnp.stack([0.0, 0.0, 0.0, dx, 0.0, 2.6*R]), np.ones(1), np.array([[0, 1]]), np.zeros((0, 3), int), np.zeros(0), np.zeros((0, 3)), np.array([[1, 0]]), np.ones(1), 0.0, 0.0, 0.0, 2*R, np.zeros(2, int), np.zeros((1, 3)), np.ones(1), 0.0, None, 0.0, 0.0, (v1, n1, np.array([1.0]), eps6), None, None)
    fN = float(jax.grad(e1)(eps6))
    check('(7) %s law: friction force at lag eps = %.4f mu Fn' % (law, want), abs(abs(fN) - want) < 1e-6, 'got %.6f' % abs(fN))
sv.FRICTION_LAW = 'sqrt'

# (8) the frozen rest curvature in H~ follows a change of COROT_BLEND (it was compiled once per process, with the blend of the first call)
P8 = np.random.default_rng(1).standard_normal((64, 3)); nb8 = np.arange(64)[None, :]; A8 = P8[nb8] - P8[nb8].mean(1, keepdims=True); lag8 = jnp.array([[0.0, 0.25, -0.05]])
a8 = (jnp.asarray(P8), jnp.asarray(A8), jnp.asarray(nb8), jnp.array([[0.3, -0.2, 0.1]])); healthy = np.asarray(pn._corot_kb0()(*a8, lag8))
sv.COROT_BLEND = (1e3, 2e3); lagged = np.asarray(pn._corot_kb0()(*a8, lag8)); sv.COROT_BLEND = None          # band above any det: every row is handed to the lagged curvature
check('(8) H~ rest curvature is re-traced when COROT_BLEND changes', np.allclose(lagged, np.asarray(lag8)) and not np.allclose(healthy, lagged), 'blend off %s, band above det %s' % (healthy.round(3), lagged.round(3)))

# (5) relax() wiring on a Sim
import relax_state as rs
class Y:
    def __init__(s, X, l0, course): s.X = X.copy(); s.l0 = l0.copy(); s.course = course; s.s = np.ones(len(X))
class Prm: mu = 0.0; ref_scale = 0.0; curl = 0.0; tpi = 0.0; twist_live = 0.0
class S: pass
sim = S(); sim.R = R; sim.params = Prm(); Xs = yarns(1.9*R)
sim.yarns = [Y(Xs[:13], 0.98*np.linalg.norm(np.diff(Xs[:13], axis=0), axis=1), 0), Y(Xs[13:], 0.98*np.linalg.norm(np.diff(Xs[13:], axis=0), axis=1), 1)]
sv.SOLVER = 'pn'
try:
    sv.relax(sim, EA/(np.pi*R*R), kc, maxiter=100, rounds=50, step=sv.CONTACT_STEP)
    check('(5) relax with SOLVER pn converges on a Sim and logs its passes', sim.last_converged and len(sim.last_its) >= 1, 'passes %s' % sim.last_its[:8])
finally: sv.SOLVER = 'lbfgs'
print('ALL OK' if ok else 'FAILURES')
