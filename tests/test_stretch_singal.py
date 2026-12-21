"""Synthetic check of singal_fit (Singal et al. 2024, Nat. Commun., Supp. Table 12 p. 43 and Methods) in scripts/yarn_model/stretch_report.py."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
from stretch_report import singal_fit, uniaxial_two_phase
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
# S9 21 Dec: uniaxial two-phase split on a synthetic series: constant force 1 N, share of the step's work stored as stretching 0.1 up to step 8 and 0.9 from step 9 on
n = 20; s = 0.5*np.arange(n); Ft = np.ones(n); sh = np.where(np.arange(n) >= 9, 0.9, 0.1); S = np.r_[0.0, np.cumsum(sh[1:]*np.diff(s))]; egg = s/10.0
etw = -0.3*egg; eb = egg[8]; tb = etw[8]; etw[9:] = (1 + tb)*(1 - 0.1*((1 + egg[9:])/(1 + eb) - 1)) - 1          # nu 0.3 before step 8, then exactly 0.1 on the strains re-zeroed at the boundary
u = uniaxial_two_phase(s, Ft, S, egg, etw, None)
check('two-phase boundary at the start of the first stretching-dominated step (4.0 mm = the end of step 8)', u['k'] == 8 and abs(u['s_mm'] - 4.0) < 1e-9)
check('phase 1 work share = 4.0 / 9.5 and phase works add to the total', abs(u['work_share_phase1'] - 4.0/9.5) < 1e-9 and abs(u['work_to_boundary_Nmm'] + u['work_phase2_Nmm'] - 9.5) < 1e-9)
check('phase 1 work-nu 0.3, phase 2 work-nu 0.1 (strains re-zeroed at the boundary)', abs(u['nu_phase1_work'] - 0.3) < 1e-9 and abs(u['nu_phase2_work'] - 0.1) < 1e-9 and abs(u['nu_phase2_fit'][0] - 0.1) < 1e-9)
u = uniaxial_two_phase(s, Ft, np.r_[0.0, np.cumsum(0.1*np.diff(s))], egg, -0.3*egg, None)
check('stretching share never above one half -> no boundary, overall work-nu kept', u['k'] is None and abs(u['nu_overall_work'] - 0.3) < 1e-9)
print('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad)); sys.exit(1 if bad else 0)
