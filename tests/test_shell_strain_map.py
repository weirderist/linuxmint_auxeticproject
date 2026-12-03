#!/usr/bin/env python3
"""shell_strain_map: stitch mapping (row = y, column = x), distance to the other loop type, TM categories, on synthetic sheets. numpy only. Run from the repository root."""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'shell_learning'))
import shell_strain_map as sm
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info), flush=True); ok or bad.append(name)

# a flat 4 x 6 stitch sheet, sub 2, with ONE stitch (row 1, column 4) widened along x by moving its inner vertex column
W, C, sub, R, N = 2.0, 1.5, 2, 4, 6
jj, ii = np.meshgrid(np.arange(R * sub + 1), np.arange(N * sub + 1), indexing='ij'); X = np.stack([ii * W / sub, jj * C / sub, 0 * ii], -1).astype(float)
f = sm.stitch_fields(X, W, C, sub); check('flat sheet: zero strain, one value per stitch', f['area'].shape == (R, N) and np.abs(f['area']).max() < 1e-12)
S = X.copy(); S[..., 0] *= 1.1; f = sm.stitch_fields(S, W, C, sub); check('10 % stretch along x: ex 0.1, ey 0', np.allclose(f['ex'], 0.1) and np.allclose(f['ey'], 0) and np.allclose(f['area'], 0.1))
S = X.copy(); S[1 * sub + 1, 4 * sub + 1, 2] += 0.3; f = sm.stitch_fields(S, W, C, sub); j, i = np.unravel_index(np.abs(f['area']).argmax(), f['area'].shape)
check('a local distortion is reported in the right stitch', (j, i) == (1, 4), str((j, i)))
T = np.array([[1, 1, 1, 1, 2]] * 4)
check('distance to the other type', list(sm.other_distance(T)[0]) == [3, 3, 2, 1, 1], str(sm.other_distance(T)[0]))
m = sm.categories(T)
check('every column is a TM wale; rows (4 of 5 = 0.8) are TM courses with the 2 as diluting loop', m['tm_wale'].all() and m['tm_course'].all() and m['tm_course_diluting_loop'].sum() == 4 and m['tm_course_diluting_loop'][:, 4].all())
check('the Pattern run summary and null run on a sheet', set(sm.analyse([[1, 1, 2], [1, 2, 2]], 4, np.stack([np.meshgrid(np.arange(25), np.arange(17))[0], np.meshgrid(np.arange(25), np.arange(17))[1], 0 * np.meshgrid(np.arange(25), np.arange(17))[0]], -1) * np.array([1.0, 0.75, 1.0]), W, C, sub)['run']) == set(sm.RUN_TARGETS))
print('ALL OK' if not bad else 'FAILURES: %s' % bad); sys.exit(bool(bad))
