"""stretch_report.work_nu (ghost G 20 Dec): K's work-weighted mean tangent nu of a uniaxial pull, derivative-free: - integral F d eps_T / integral F d eps_L.
Known answers: a linear sheet gives its nu; a constant force gives the end secant (K S8 13:50 derivation); a two-phase curve gives the work-weighted mean of the
two tangents; fold_poisson.auxeticity on the explicit tangents agrees. Run from the repository root: python tests/test_work_nu.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
from stretch_report import work_nu
import fold_poisson as FP
bad = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: bad.append(name)
L = np.linspace(0, 0.3, 31)
check('linear sheet: F = k eps_L, eps_T = -0.42 eps_L -> 0.42', abs(work_nu(L, -0.42*L, 50*L)[0] - 0.42) < 1e-12)
T = -0.5*np.sin(L/0.3*np.pi/2)          # any shape
check('constant force -> end secant -eps_T,end / eps_L,end', abs(work_nu(L, T, np.full_like(L, 2.0))[0] - (-T[-1]/L[-1])) < 1e-12)
# two phases: unfolding to eps 0.1 at force 1 with tangent -0.8, then locked with tangent +0.4 and force rising 1 -> 21
L2 = np.r_[np.linspace(0, 0.1, 11), np.linspace(0.11, 0.2, 10)]; nu_t = np.where(L2 <= 0.1 + 1e-12, -0.8, 0.4)
T2 = np.r_[0, np.cumsum(-0.5*(nu_t[1:] + nu_t[:-1])*np.diff(L2))]; T2[11:] = T2[10] - 0.4*(L2[11:] - 0.1)          # exact piecewise-linear lateral strain
F2 = np.where(L2 <= 0.1 + 1e-12, 1.0, 1.0 + 200*(L2 - 0.1))
Wseg = 0.5*(F2[1:] + F2[:-1])*np.diff(L2); vseg = -np.diff(T2)/np.diff(L2)
check('two-phase curve: work-weighted mean of the segment tangents', abs(work_nu(L2, T2, F2)[0] - (Wseg*vseg).sum()/Wseg.sum()) < 1e-12)
W = np.r_[0, np.cumsum(Wseg)]; a = FP.auxeticity(list(np.repeat(W, 2)[1:-1]), list(np.repeat(vseg, 2)))
check('agrees with fold_poisson.auxeticity on the explicit (stepwise) tangents', abs(a['mean'] - work_nu(L2, T2, F2)[0]) < 1e-12)
r9 = work_nu(L2, T2, F2, 0.9); k = np.cumsum(Wseg) <= 0.9*Wseg.sum() + 1e-15
check('upto_frac 0.9 keeps only the segments within 90 % of the work', abs(r9[0] - (Wseg[k]*vseg[k]).sum()/Wseg[k].sum()) < 1e-12)
check('fewer than 2 points / no work -> None', work_nu([0.1], [0.0], [1.0])[0] is None and work_nu(L, -0.3*L, np.zeros_like(L))[0] is None)
check('NaN points skipped', abs(work_nu(np.r_[L, np.nan], np.r_[-0.42*L, 0.0], np.r_[50*L, 1.0])[0] - 0.42) < 1e-12)
print('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad)); sys.exit(1 if bad else 0)
