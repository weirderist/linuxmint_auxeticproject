"""stretch_test.py measurement (2026-12-07): markers and mid-gauge width recover a known affine stretch. Run: python tests/test_stretch_test.py
The full driver (grips + relaxation) is exercised by the grip case of tests/test_yarn_fire.py and by the smoke run on webui/results/20261201-142708 (3 min, not in the suite)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import stretch_test as stt

rng = np.random.default_rng(0)
P0 = np.c_[rng.uniform(0, 5, 20000), rng.uniform(0, 10, 20000), rng.uniform(-0.2, 0.2, 20000)]          # x across, y along (wale test: ax 1, tr 0)
for e, nu in ((0.05, -0.4), (0.10, 0.3)):
    P = P0.copy(); P[:, 1] *= 1 + e; P[:, 0] = 2.5 + (P[:, 0] - 2.5)*(1 - nu*e)
    a0, b0, w0 = stt.marks(P0, 1, 0, 0.0, 10.0); a, b, w = stt.marks(P, 1, 0, 0.0, 10.0*(1 + e))
    el = (b - a)/(b0 - a0) - 1; et = w/w0 - 1
    assert abs(el - e) < 2e-3 and abs(-et/el - nu) < 2e-2, (e, nu, el, et)
print('ALL OK')
