"""Simulate path = production protocol (S6 2026-12-17): short_fold.PROD, sim_suite.TO_BREAK and the SimBody / StretchBody defaults. No simulation. Run: python tests/test_simulate_args.py"""
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(T, '..', p) for p in ('scripts/shell_derived_target', 'scripts/yarn_model', 'webui', 'scripts')]
import short_fold, sim_suite
def has(L, k, v): return k in L and L[L.index(k) + 1] == v
for k, v in [('--edges', 'bound'), ('--ref-scale', '0'), ('--gain', '0'), ('--corot-blend', '1e-9,1e-2')]: assert has(short_fold.PROD, k, v), k
assert '--fold-to' not in short_fold.PROD
assert has(short_fold.CPU, '--solver', 'lbfgs') and has(short_fold.CPU, '--final-solver', 'pn')          # S10b: guide stages never with pn
for k, v in [('--pull-ties', 'selvedge'), ('--rounds', '100'), ('--solver', 'pn'), ('--contact-law', 'neckar')]: assert has(sim_suite.TO_BREAK, k, v), k
assert '--settle' not in sim_suite.TO_BREAK
assert '--align' in sim_suite.TO_BREAK          # S6 18 Dec: the relaxed piece tumbles; pulls turn it onto its built frame first
import main as M
b = M.SimBody(); assert b.ref_scale == 0 and b.fold_to == 1.0 and b.where == 'kaggle_cpu'
assert M.StretchBody().where == 'kaggle_cpu' and M.StretchBody().grip == 2.0
assert '--stop-at-break' not in sim_suite.TO_BREAK          # S6 18 Dec (K): pulls run on past the first break to the peak force
print('ALL OK')
