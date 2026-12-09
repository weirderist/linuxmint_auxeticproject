"""Corotating rest curvature (2026-12-09, relax_solver.corotate_kb0): kb0 is stored as global vectors, so a pre-curved yarn turned as a rigid body paid bending
energy and cut edges could not roll. With the corotated kb0 a rigid turn costs nothing. Run: python tests/test_yarn_corotate.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv

# a pre-curved yarn: an arc of radius 2, stress-free in its own shape (kb0 = its curvature, as ref_scale 1)
n = 30; t = np.linspace(0.0, 2.5, n); P0 = np.c_[2*np.sin(t), np.zeros(n), 2*(1 - np.cos(t))]
seg = np.c_[np.arange(n - 1), np.arange(1, n)]; tri = np.c_[np.arange(n - 2), np.arange(1, n - 1), np.arange(2, n)]
l0 = np.linalg.norm(np.diff(P0, axis=0), axis=1); lbar = 0.5*(l0[:-1] + l0[1:])
def kb(X):
    e1 = X[tri[:, 1]] - X[tri[:, 0]]; e2 = X[tri[:, 2]] - X[tri[:, 1]]
    return 2.0*np.cross(e1, e2)/(np.linalg.norm(e1, axis=1)*np.linalg.norm(e2, axis=1) + np.sum(e1*e2, 1))[:, None]
def bend_energy(X, kb0):
    return float(sv._energy(X.ravel(), l0, seg, tri, lbar, kb0, np.zeros((0, 2), int), np.zeros(0), 0.0, 1.0, 0.0, 2.0, np.zeros(n, int), np.zeros((1, 3)), np.ones(1), 0.0))
kb0 = kb(P0); ix = np.arange(1, n - 1); nb = sv.corotation_neighbours(P0, ix, k=n)
assert bend_energy(P0, kb0) < 1e-12                                                    # at rest

th = np.pi/2; Q = np.array([[np.cos(th), 0, np.sin(th)], [0, 1, 0], [-np.sin(th), 0, np.cos(th)]]) @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
X = P0 @ Q.T + [5.0, -3.0, 1.0]                                                       # the same yarn turned over and moved: no deformation at all
E_fixed = bend_energy(X, kb0); E_corot = bend_energy(X, sv.corotate_kb0(X, P0, kb0, nb))
assert E_fixed > 0.1, E_fixed                                                          # the old global-frame kb0 charges for the turn
assert E_corot < 1e-10, E_corot                                                        # the corotated kb0 does not
assert np.allclose(sv.corotate_kb0(P0, P0, kb0, nb), kb0, atol=1e-12)                  # no motion: kb0 unchanged

Xb = P0.copy(); Xb[:, 2] *= 1.2                                                        # a real deformation still costs energy with the corotated kb0
assert bend_energy(Xb, sv.corotate_kb0(Xb, P0, kb0, nb)) > 1e-4
print('ALL OK (turned yarn: %.3g with the fixed frame, %.1e corotated)' % (E_fixed, E_corot))
