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
# sampling (review 2026-12-11): the built file is ~7 x finer than the relaxed one; a wavy course sampled coarsely is shorter, and without resampling the
# strict rule lost the built contacts near the FINISH end. Same geometry, built fine / relaxed coarse, written as run folders: nothing may come out unravelled.
import json, tempfile
xs = np.linspace(0, 40, 4001); wav = lambda x, y0: np.c_[x, y0 + 0.6*np.sin(2*np.pi*x/2.0), 0*x]          # coarse sampling loses ~1 % of arc, as on the strip
with tempfile.TemporaryDirectory() as d:
    def wr(name, step):
        A = wav(xs, 0.0); B = np.c_[xs, np.full_like(xs, 0.79), 0*xs]
        if step > 1: A, B = mu.resample([A, B], [len(xs[::step])]*2)          # the solver's relaxed polyline: coarse, even in arc (as relaxed_axis.csv)
        rows = [np.c_[np.full(len(A), 0), A], np.c_[np.full(len(B), 1), B]]          # wavy course touches a straight one at its crests only (sparse, like crossings)
        np.savetxt(os.path.join(d, name), np.vstack(rows), delimiter=',', header='course,x,y,z', comments='')
    wr('fab_axis.csv', 1); wr('relaxed_axis.csv', 20); json.dump(dict(R=0.1, W=2.0, structure=dict(ncol=20)), open(os.path.join(d, 'meta.json'), 'w'))
    s = mu.stats(d)          # without resampling: 22 mm false free tail at the finish end (checked 2026-12-11)
    check('fine built vs coarse relaxed of the SAME yarn: no unravelling at either end (strict and loose)', max(abs(s['strict']['max']), abs(s['loose']['max'])) < 0.05 and abs(s['strict']['finish_median']) < 0.05, (s['strict'], s['loose']))
    tb = mu.table([d]).split(chr(10)); check('--table: header, separator and one row with the fold name', len(tb) == 3 and tb[2].startswith('| %s | 2 x 20 |' % os.path.basename(d)), tb)
print('ALL OK' if ok else 'FAILURES')
