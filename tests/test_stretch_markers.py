"""stretch_report.marker_sets / marks_at (review 2026-12-11): tape-mark strain = strain between MATERIAL marker sets chosen at step 0. A synthetic strip is
stretched NON-uniformly (the end quarters stretch 3x more than the middle half, as grip end effects): the material markers must report the middle's strain;
the old spatial bands (stretch_test.marks) reported the grip strain. Numpy only. Run: python tests/test_stretch_markers.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import numpy as np
from stretch_report import marker_sets, marks_at
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
rng = np.random.default_rng(0); n = 4000
y0 = rng.uniform(0, 40, n); x0 = rng.uniform(0, 10, n); P0 = np.c_[x0, y0, 0*x0]          # wale = y (ax 1), width = x
lo, hi = 0.0, 40.0; em = 0.05; ee = 0.15          # middle 5 %, end 8 mm zones 15 %
def u(y):          # displacement along y: piecewise linear strain, near grip fixed
    y = np.asarray(y); return np.where(y < 8, ee*y, np.where(y < 32, ee*8 + em*(y - 8), ee*8 + em*24 + ee*(y - 32)))          # marker bands (8-12, 28-32) lie in the middle zone
P = P0.copy(); P[:, 1] += u(y0); P[:, 0] = 5 + (x0 - 5)*(1 + 0.02)          # width grows 2 % (auxetic) everywhere
M = marker_sets(P0, 1, lo, hi); a0, b0, w0 = marks_at(P0, 1, 0, M); a, b, w = marks_at(P, 1, 0, M)
el = (b - a)/(b0 - a0) - 1; et = w/w0 - 1; eg = u(40.0)/40.0
check('material markers give the MIDDLE strain (%.3f), not the grip strain (%.3f)' % (em, eg), abs(el - em) < 0.003, el)
check('width strain from the same material points (+2 %)', abs(et - 0.02) < 0.002, et)
import importlib.util
spec = importlib.util.spec_from_file_location('st_marks', os.path.join(ROOT, 'scripts', 'yarn_model', 'stretch_test.py'))
src = open(os.path.join(ROOT, 'scripts', 'yarn_model', 'stretch_test.py'), encoding='utf8').read()
ns = {'np': np}; exec(src[src.index('def marks(P, ax, tr, lo, hi):'):src.index('def seg_strains')], ns)
ao, bo, _ = ns['marks'](P, 1, 0, lo, hi + u(40.0)); ao0, bo0, _ = ns['marks'](P0, 1, 0, lo, hi)
check('the old spatial bands report about the grip strain (the bug this replaces)', abs(((bo - ao)/(bo0 - ao0) - 1) - eg) < 0.01, ((bo - ao)/(bo0 - ao0) - 1, eg))
print('ALL OK' if ok else 'FAILURES')
