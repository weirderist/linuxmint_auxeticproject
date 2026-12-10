"""scripts/tools/measure_unravel.py (K 2026-12-10): unravelled yarn at the cut sides. Synthetic three-course case: built, all three touch along their
whole length; relaxed, B's end lifts off A and C has come away and lies only against B's lifted tail. Loose rule (touch any course): C still looks held
at its end; strict rule (persistent built interlooping): B's lifted end and all of C are free. Numpy + scipy only. Run: python tests/test_measure_unravel.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tools'))
import numpy as np
import measure_unravel as mu
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
R = 0.1; x = np.linspace(0, 10, 101)
A = np.c_[x, 0*x, 0*x]; Bb = np.c_[x, np.full_like(x, 0.19), 0*x]; Cb = np.c_[x, np.full_like(x, 0.38), 0*x]
B = Bb.copy(); B[x > 8, 1] = 1.0; C = Cb.copy(); C[:, 1] = 5.0; C[x >= 9, 1] = 1.19
tl, _ = mu.tails([A, B, C], R); ts, _ = mu.tails([A, B, C], R, [A, Bb, Cb]); tb, L = mu.tails([A, Bb, Cb], R)
check('built: no free tails', np.abs(tb).max() < 1e-9, tb)
check('loose: C held at its end by B\'s lifted tail (what the strict rule must exclude)', tl[2, 1] < 1e-9, tl[2])
check('strict: B\'s lifted end is free (2 mm along x + the 0.81 mm lift = 2.72 mm)', abs(ts[1, 1] - 2.716) < 0.05, ts[1])
check('strict: all of C is free', ts[2, 0] >= L[2] - 1e-9 and ts[2, 1] >= L[2] - 1e-9, ts[2])
print('ALL OK' if ok else 'FAILURES')
