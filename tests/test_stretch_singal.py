"""Synthetic check of singal_fit (Singal et al. 2024, Nat. Commun., Supp. Table 12 p. 43 and Methods) in scripts/yarn_model/stretch_report.py."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
from stretch_report import looped_share, singal_fit, uniaxial_two_phase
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
# S9 21 Dec (K 07:40): uniaxial two-phase split on a synthetic series: the boundary is the FORCE KNEE (work rate rises steeply): force 1 N to 4.0 mm, then +4 N per mm
n = 20; s = 0.5*np.arange(n); Ft = 1.0 + 4.0*np.maximum(s - 4.0, 0.0); S = np.zeros(n); egg = s/10.0
etw = -0.3*egg; eb = egg[8]; tb = etw[8]; etw[9:] = (1 + tb)*(1 - 0.1*((1 + egg[9:])/(1 + eb) - 1)) - 1          # nu 0.3 before 4.0 mm, then exactly 0.1 on the strains re-zeroed there
u = uniaxial_two_phase(s, Ft, S, egg, etw, None); Wt = float(np.sum(0.5*(Ft[1:] + Ft[:-1])*np.diff(s)))
check('two-phase boundary = the force knee at 4.0 mm (end of step 8), method force_knee', u['k'] in (8, 9) and abs(u['s_mm'] - 4.0) < 1e-6 and u['method'] == 'force_knee')
check('phase 1 work = 4.0 N mm and phase works add to the total', abs(u['work_to_boundary_Nmm'] - 4.0) < 1e-6 and abs(u['work_to_boundary_Nmm'] + u['work_phase2_Nmm'] - Wt) < 1e-6)
check('phase 1 work-nu 0.3, phase 2 work-nu 0.1 (strains re-zeroed at the boundary)', abs(u['nu_phase1_work'] - 0.3) < 1e-6 and abs(u['nu_phase2_work'] - 0.1) < 1e-6)
# S10 22 Dec: looped_share on 3 courses of 10 stitches (loop heads reach over the next course): 1 as knitted, 0 when every course is a straight parallel yarn, 0.5 with 3 of 4 stitches drawn straight (a loop left counts 4 crossings, 2 are enough: the loss is understated)
q = np.linspace(0, 10, 401); crs = np.repeat([0, 1, 2], len(q)); knit = lambda amp: np.vstack([np.c_[q + 0.15*np.sin(4*np.pi*q), k + amp*np.cos(2*np.pi*q + 0.4*k), 0*q] for k in range(3)]); al = np.ones(len(crs), bool)
sh = [looped_share(knit(a), crs, al, 10) for a in (1.5, 0.0, 1.5*(q < 2.5))]; check('looped share 1 as knitted, 0 as straight yarns, ~0.5 with 3 of 4 lost (%s)' % sh, sh[0] == 1.0 and sh[1] == 0.0 and abs(sh[2] - 0.5) < 0.11)
# S10 22 Dec: the paper's data end when the force first reaches its maximum (p. 17), and the tester gauge is the distance between the inner jaw edges of the clamped rows, not between the two nearest clamped points of a curled piece
from stretch_report import until_cap, tester_gauge
check('fit window ends at the first step past the cap', until_cap(np.array([0, 5, 12, 9, 10, 20.0]), 11.6, 0, 6) == 2 and until_cap(np.array([0, 5.0]), 11.6, 0, 2) == 2 and until_cap(np.array([0, 50.0]), None, 0, 2) == 2)
check('tester gauge: flat piece = its inner edges, curled piece not collapsed, older record unchanged', abs(tester_gauge(dict(gauge_jaws_mm=12.0, gauge_inner_mm=10.0, grip_rows=2.0, pitch_long=1.0))[0] - 10.0) < 1e-12
      and abs(tester_gauge(dict(gauge_jaws_mm=8.79, gauge_inner_mm=0.23, grip_rows=2.0, pitch_long=1.1545))[0] - 6.481) < 1e-9 and tester_gauge(dict(gauge_jaws_mm=9.0, gauge_inner_mm=8.0))[0] == 8.0)
# S10b 22 Dec: centre-line width of a wale pull = the 2nd wale in from EACH side: the points on the far edge are not a column of their own, so a flaring outermost wale does not count
import tempfile
from stretch_report import centre_line_widths
with tempfile.TemporaryDirectory() as d:
    X, Y = (v.ravel() for v in np.meshgrid(np.linspace(0, 6, 61), np.linspace(0, 6, 61))); Z0 = 0*X; sv_ = lambda n, *c: np.savetxt(os.path.join(d, n), np.c_[tuple(c)], delimiter=',', header='h', comments='')
    sv_('material_coords.csv', Z0, X, Y, Z0); sv_('axis_grip0.000.csv', Z0, X, Y, Z0); sv_('axis_grip0.100.csv', Z0, np.where(X > 5, X + 3, X), Y, Z0)
    w_, e_ = centre_line_widths(d, [os.path.join(d, 'axis_grip0.000.csv'), os.path.join(d, 'axis_grip0.100.csv')], 1, 0, 1.0)
check('centre-line width ignores the outermost wale on the far side (%s %s)' % (w_, e_), w_ is not None and abs(w_[0.1] - w_[0.0]) < 1e-9 and 2.5 < w_[0.0] < 3.5)
print('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad)); sys.exit(1 if bad else 0)
