"""Smallest axis bend radius (2026-12-07): energy term, rest-curvature cap, tube rings never wider than the bend. Run: python tests/test_yarn_bend_min.py"""
import os, sys
from types import SimpleNamespace as NS
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv
from build_knit import sweep_tube

R = 1.0
V = np.array([[0.0, 0, 0], [1.0, 0, 0], [1.0, 1.0, 0]])          # 90 deg at the middle vertex: |kb| = 2 tan 45 = 2, curvature 2/lbar = 2/R (bend radius R/2)
y = NS(X=V.copy(), l0=np.ones(2), s=None); sim = NS(yarns=[y], R=R, params=NS(ref_scale=1.0, curl=0.0))
off, seg, tri, l0, lbar = sv.pack(sim)
def energy(X, kb0):
    return float(sv._energy(X.ravel(), l0, seg, tri, lbar, kb0, np.zeros((1, 2), int), np.zeros(1), 0.0, 1.0, 0.0, 0.0, np.zeros(3, int), np.zeros((1, 3)), np.ones(1), 0.0))
kb_rest = sv._kb_np(sim, tri)[0]
free = energy(V, kb_rest)                                          # rest shape: no bending energy without the limit
sv.set_bend_min(R); limited = energy(V, kb_rest)
assert free < 1e-12 and abs(limited - 0.5*sv.BEND_STIFF*1.0*(2.0 - 1.0)**2) < 1e-9, (free, limited)
k = sv.baseline_curvature(sim, tri)                                # the copied rest curvature is capped at 1/R
assert abs(np.linalg.norm(k)/lbar[0] - 1.0/R) < 1e-9, k
sv.set_bend_min(None); assert abs(energy(V, kb_rest) - free) < 1e-12          # off again: the old energy

Vt, _, _ = sweep_tube(V, 2.0*R, 8)                                 # drawn radius 2 R on a bend of radius about R/(pi/2)
ring = np.linalg.norm(Vt[8:16] - V[1], axis=1)
assert ring.max() <= 1.0/(np.pi/2) + 1e-9 and np.allclose(np.linalg.norm(Vt[:8] - V[0], axis=1), 2.0), ring
print('ALL OK')
