"""Corotation fallback blend (relax_solver.COROT_BLEND, ghost 2026-12-16). Seconds, no solver.
A 3-D 64-point neighbourhood is turned inside out step by step (thickness scale t from 1 to -1, plus a small in-plane shear so the path is generic);
the rest curvature returned by _corot_inside is followed along the path.
(1) default (None): the curvature JUMPS where det(Hn + cof Hn) crosses 1e-9 (the measured cause of the per-round energy wobble);
(2) blend (1e-9, 1e-2): the largest change between neighbouring path points is small (continuous hand-over);
(3) blend leaves healthy rows (det >= d1) bit-identical to the default.
Run from the repository root: python tests/test_corot_blend.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import numpy as np, jax, jax.numpy as jnp
import relax_solver as sv
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
rng = np.random.default_rng(1); P0 = rng.standard_normal((64, 3))          # an isotropic 3-D neighbourhood: inverting it drives det(Hn + cof Hn) through 0 (a thin one stays healthy when flipped)
nb = np.arange(64)[None, :]; A = P0[nb] - P0[nb].mean(1, keepdims=True); kbf = np.array([[0.3, -0.2, 0.1]]); lag = np.array([[0.0, 0.25, -0.05]])
ts = np.linspace(1.0, -1.0, 4001)
def path(blend):
    sv.COROT_BLEND = blend; out = []; dets = []; kin = jax.jit(lambda *a: sv._corot_inside(*a))          # jitted, traced after COROT_BLEND is set: eager, _polar's while_loop re-compiled on each of the 8002 calls (> 20 min, memory growing)
    for t in ts:
        X = P0 @ np.array([[1.0, 0.0, 0.0], [0.15*(1 - t), 1.0, 0.0], [0.0, 0.0, t]])
        out.append(np.asarray(kin(jnp.asarray(X), jnp.asarray(A), jnp.asarray(nb), jnp.asarray(kbf), jnp.asarray(lag)))[0])
        H = A[0].T @ X; Hn = H/np.linalg.norm(H); Ht = Hn + np.stack([np.cross(Hn[1], Hn[2]), np.cross(Hn[2], Hn[0]), np.cross(Hn[0], Hn[1])]); dets.append(np.linalg.det(Ht))
    sv.COROT_BLEND = None; return np.array(out), np.array(dets)
K0, d = path(None); K1, _ = path((1e-9, 1e-2))
j0 = np.abs(np.diff(K0, axis=0)).max(); j1 = np.abs(np.diff(K1, axis=0)).max()
check('(1) default: a jump where det crosses 1e-9 (path det %.3g .. %.3g)' % (d.min(), d.max()), j0 > 0.05, 'largest step change %.3g' % j0)
check('(2) blend (1e-9, 1e-2): continuous along the same path', j1 < 0.2*j0 and j1 < 0.02, 'largest step change %.3g (default %.3g)' % (j1, j0))
h = d >= 1e-2
check('(3) healthy rows (det >= 1e-2) identical with and without the blend', np.array_equal(K0[h], K1[h]), '%d healthy path points' % h.sum())
print('ALL OK' if ok else 'FAILURES')
