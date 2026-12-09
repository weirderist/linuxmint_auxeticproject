"""Yarn weight over a table (2026-12-09, relax_solver.set_gravity): the weight of each vertex is w x (yarn length at the vertex), pulling toward -z, and the
table at z0 keeps the axis at least R above it. Off (None) = the energy used before. Run: python tests/test_yarn_gravity.py"""
import os, sys
import numpy as np
import jax
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv

n = 5; X = np.c_[np.arange(n, dtype=float), np.zeros(n), np.full(n, 2.0)]          # a straight yarn 2 above z = 0, segments of length 1
seg = np.c_[np.arange(n - 1), np.arange(1, n)]; tri = np.zeros((0, 3), int); l0 = np.ones(n - 1); R, kc, w = 0.5, 10.0, 0.3
def E(x): return float(sv._energy(x.ravel(), l0, seg, tri, np.zeros(0), np.zeros((0, 3)), np.zeros((0, 2), int), np.zeros(0), 1.0, 0.0, kc, 2*R, np.zeros(n, int), np.zeros((1, 3)), np.ones(1), 0.0))
def G(x): return np.asarray(jax.grad(lambda y: sv._energy(y, l0, seg, tri, np.zeros(0), np.zeros((0, 3)), np.zeros((0, 2), int), np.zeros(0), 1.0, 0.0, kc, 2*R, np.zeros(n, int), np.zeros((1, 3)), np.ones(1), 0.0))(x.ravel())).reshape(-1, 3)
E_off = E(X); assert abs(E_off) < 1e-12                                                    # unstretched, no weight
sv.set_gravity(w, 0.0)
wv = np.r_[0.5, 1, 1, 1, 0.5]                                                               # yarn length per vertex
assert abs(E(X) - w*np.sum(wv*2.0)) < 1e-9                                                  # potential energy of the weight
assert np.allclose(G(X)[:, 2], w*wv) and np.allclose(G(X)[:, :2], 0)                       # the force is the weight, straight down
Xd = X.copy(); Xd[:, 2] = 0.3                                                               # pushed into the table (axis below R = 0.5)
assert np.allclose(G(Xd)[:, 2], w*wv - kc*(0.5 - 0.3))                                      # the table pushes back
assert abs(float(sv._energy(X.ravel(), l0, seg, tri, np.zeros(0), np.zeros((0, 3)), np.zeros((0, 2), int), np.zeros(0), 1.0, 0.0, 0.0, 2*R, np.zeros(n, int), np.zeros((1, 3)), np.ones(1), 0.0))) < 1e-12   # kc = 0 (the stretch split): no weight
sv.set_gravity(w, 4.0, -1); Xu = X.copy(); Xu[:, 2] = 3.8                                  # weight toward +z, table above at 4: axis kept below 3.5
assert np.allclose(G(Xu)[:, 2], -w*wv + kc*(3.8 - 3.5))
sv.set_gravity(0); assert abs(E(X) - E_off) < 1e-12                                         # off again
print('ALL OK')
