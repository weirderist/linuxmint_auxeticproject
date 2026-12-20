#!/usr/bin/env python3
"""scripts/tools/fold_poisson.py (Poisson's Ratio test, S8 19 Dec): synthetic sheets with known answers (corrugation, egg-box, rolled sheet, loop wiggle,
long repeat on a roll) and the matrix repeat rule. Pure geometry, no solver. Run from the repository root: python tests/test_fold_poisson.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tools'))
import fold_poisson as FP

FP._self_check()
assert (FP.period([[1, 2], [1, 2]], 1), FP.period([[1, 2], [1, 2]], 0)) == (2, 1)          # 1 x 1 rib: repeat 2 stitches across, 1 course along
assert (FP.period([[1, 1], [2, 2]], 1), FP.period([[1, 1], [2, 2]], 0)) == (1, 2)          # garter
assert (FP.period([[1]], 1), FP.period([[1]], 0)) == (1, 1)                                # jersey
m_, w_ = FP.work_average([0, 1, 3, None, 4], [-1.0, -1.0, 1.0, 5.0, 1.0]); assert w_ == 3 and abs(m_ - (-1*1 + 0*2)/3) < 1e-12, (m_, w_)          # work-weighted mean: cheap negative part, costly positive part
a_ = FP.auxeticity([0, 1, 1, 3], [-0.5, -0.5, 0.5, 0.5]); assert abs(a_['mean'] - (-0.5 + 1.0)/3) < 1e-12 and abs(a_['share'] - 1/3) < 1e-12 and abs(a_['strength'] + 0.5/3) < 1e-12, a_          # step at W = 1
a_ = FP.auxeticity([0, 2], [-1.0, 1.0]); assert abs(a_['mean']) < 1e-12 and abs(a_['share'] - 0.5) < 1e-12 and abs(a_['strength'] + 0.25) < 1e-12, a_          # zero crossing split
print('PASS test_fold_poisson')
