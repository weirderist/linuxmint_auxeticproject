"""stretch test measurement (2026-12-07; tape rectangle since 2026-12-11): the tape rectangle recovers a known affine stretch and its Poisson's ratio exactly,
including an auxetic case. Run: python tests/test_stretch_test.py
The full driver (clamps + relaxation) is exercised by tests/test_stretch_rupture.py, tests/test_stretch_resume.py and the grip case of tests/test_yarn_fire.py."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import stretch_test as stt          # imports cleanly (the driver's helpers)
import stretch_report as sr

rng = np.random.default_rng(0)
P0 = np.c_[rng.uniform(0, 5, 20000), rng.uniform(0, 10, 20000), rng.uniform(-0.2, 0.2, 20000)]          # x across, y along (wale test: ax 1)
near, far = sr.grip_sets(P0, 1, 0.5, 1.0); M = sr.tape_sets(P0, 1, near, far); m0 = sr.tape_measure(P0, 1, M)
for e, nu in ((0.05, -0.4), (0.10, 0.3), (0.60, -0.5)):
    P = P0.copy(); P[:, 1] *= 1 + e; P[:, 0] = 2.5 + (P[:, 0] - 2.5)*(1 - nu*e)
    s = sr.tape_strains(sr.tape_measure(P, 1, M), m0)
    assert abs(s['eps_long'] - e) < 1e-9 and abs(-s['eps_trans']/s['eps_long'] - nu) < 1e-9, (e, nu, s)
assert callable(stt.cut_over) and callable(stt.load_relaxed)
print('ALL OK')
