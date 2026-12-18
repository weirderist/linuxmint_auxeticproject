"""relax_solver.tie_strain_max / rss_mb (ghost 2026-12-17): the largest edge-tie strain max(0, d/L - 1) logged per pull step (the break check sees yarn
segments only) and the process memory logged per outer round. Run: python tests/test_tie_strain_log.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv, relax_state as rs

ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print('%s %s %s' % ('PASS' if cond else 'FAIL', name, info))

def course(k, n=11): x = np.linspace(0, 1.0, n); return np.c_[x, np.full(n, float(k)), np.zeros(n)]
sim = rs.Sim('.', 0.05, [rs.Yarn(k, course(k), np.full(10, 0.1), np.zeros(10), np.zeros(11, bool), None) for k in range(2)], rs.Params(ref_scale=0.0, curl=0.0))
sv.set_ties(None); check('no ties -> 0', sv.tie_strain_max(sim) == 0.0)
sv.set_ties((np.array([10]), np.array([21]), np.array([2.0])))          # ends 1.0 apart, rest 2.0: slack
check('slack tie -> 0', sv.tie_strain_max(sim) == 0.0)
sv.set_ties((np.array([10, 0]), np.array([21, 11]), np.array([0.8, 1.0])))          # 1.0 / 0.8 - 1 = 25 %, 1.0 / 1.0 - 1 = 0
check('stretched tie -> d/L - 1 of the worst', abs(sv.tie_strain_max(sim) - 0.25) < 1e-12, sv.tie_strain_max(sim))
sim.yarns[1].X[:, 1] += 1.0          # move course 1 away: d = 2.0 for both ties
check('follows the positions', abs(sv.tie_strain_max(sim) - 1.5) < 1e-12, sv.tie_strain_max(sim))
sv.set_ties(None)
m = sv.rss_mb(); check('rss_mb is None or a positive number of MB', m is None or (0 < m < 1e6), m)
print('ALL OK' if ok else 'FAILURES')
