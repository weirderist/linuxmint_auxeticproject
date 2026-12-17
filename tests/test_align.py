"""stretch_test.align_rotation (S6 2026-12-17, --align): recovers a proper rotation of a tumbled point set onto its built frame. Run: python tests/test_align.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
from stretch_test import align_rotation

rng = np.random.default_rng(0); B = rng.normal(size=(200, 3)) * [10, 7, 0.5]
q, _ = np.linalg.qr(rng.normal(size=(3, 3))); q *= np.sign(np.linalg.det(q))          # a proper rotation
P = (B - B.mean(0)) @ q.T + [3, -2, 5]
Q = align_rotation(P, B)
assert abs(np.linalg.det(Q) - 1) < 1e-9 and np.allclose((P - P.mean(0)) @ Q.T, B - B.mean(0), atol=1e-9)
print('ALL OK')
