#!/usr/bin/env python3
"""Grouped validation by seed family (task 53a): a planted family-offset target (each family has its own random level, no feature causes it) must be accepted by random-fold validation
(leakage) and rejected by grouped folds and by leave-one-seed-family-out. Synthetic rows, numpy only. Run from the repository root: python tests/test_shell_group_cv.py"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import shell_features as sf, shell_rules as rl
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info), flush=True); ok or bad.append(name)

rng = np.random.default_rng(3); rows = []
for f in range(10):
    centre = rng.standard_normal(len(sf.FEATURES)); level = rng.standard_normal()          # the family's features and its level are independent draws
    for k in range(20):
        ft = dict(zip(sf.FEATURES, centre + 0.05 * rng.standard_normal(len(sf.FEATURES))))
        rows.append(dict(run='R%d_%d' % (f, k), source='edit:fam%02d:x' % f, features=ft, targets=dict(thickness_rel=float(level + 0.05 * rng.standard_normal()))))
old = rl.analyse_target(rl.ungrouped(rows), 'thickness_rel', boots=5)
new = rl.analyse_target(rows, 'thickness_rel', boots=5)
check('random folds accept the planted family offset (the leak)', old['lasso']['cv_r2'] > 0.5, 'R2 %.2f' % old['lasso']['cv_r2'])
check('grouped folds reject it', new['lasso']['cv_r2'] < 0.2 and new['tree']['cv_r2'] < 0.2, 'lasso R2 %.2f, tree R2 %.2f' % (new['lasso']['cv_r2'], new['tree']['cv_r2']))
check('leave-one-seed-family-out rejects it', new['lasso']['lofo']['r2'] < 0.2 and new['lasso']['lofo']['n_families'] == 10, 'R2 %.2f' % new['lasso']['lofo']['r2'])
check('ungrouped rows have no seed families, so no leave-one-family-out figure', 'lofo' not in old['lasso'])
lin = [dict(r, targets=dict(thickness_rel=float(r['features']['knit_fraction'] + 0.02 * rng.standard_normal()))) for r in rows]
check('a rule that is real survives leave-one-seed-family-out', rl.analyse_target(lin, 'thickness_rel', boots=5)['lasso']['lofo']['r2'] > 0.9)
print('ALL OK' if not bad else 'FAILURES: %s' % bad); sys.exit(bool(bad))
