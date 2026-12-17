"""Synthetic check of singal_fit (Singal et al. 2024, Nat. Commun., Supp. Table 12 p. 43 and Methods) in scripts/yarn_model/stretch_report.py."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
from stretch_report import singal_fit
bad = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: bad.append(name)
L = np.linspace(0, 0.2, 11); T = 0.003 + 0.45*L; F = np.linspace(0, 40, 11)
r = singal_fit(L, T, F, None)
check('exact slope recovered with an offset (nu = -0.45)', r is not None and abs(r[0] + 0.45) < 1e-12 and r[1] == 11 and abs(r[2][1] - 0.2) < 1e-12)
T2 = T.copy(); T2[F > 30] = 5.0
r = singal_fit(L, T2, F, 30.0)
check('points above F_cap excluded (8 points, slope intact)', r is not None and r[1] == 8 and abs(r[0] + 0.45) < 1e-12 and abs(r[2][1] - L[7]) < 1e-12)
check('fewer than 2 points -> None', singal_fit(L, T, F, 1.0) is None and singal_fit([0.1], [0.0], [1.0], 30.0) is None)
check('NaN points skipped', (lambda q: q is not None and q[1] == 10)(singal_fit(np.r_[L[:10], np.nan], T, F, None)))
print('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad)); sys.exit(1 if bad else 0)
