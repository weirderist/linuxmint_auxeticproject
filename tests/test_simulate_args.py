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
# S10b 22 Dec (K): optional yarn strength and breaking strain: nothing is passed when the boxes are empty; own values reach the fold AND the pulls, set E, keep EI, and survive job_request.json
import yarn_defaults as YD
assert b.pull_args() == [] and '--strain-limit' not in b.fold_args() and b.E == YD.STANDARD['E']
o = M.SimBody(tenacity=20.0, break_strain_pct=8.0); f = o.fold_args()
assert abs(o.E - YD.axial_modulus(20.0, 0.08)) < 1e-9 and abs(o.E*o.bend_scale - YD.BEND_E_MPA) < 1e-9 and has(f, '--E', repr(o.E)) and has(f, '--strain-limit', '0.08') and has(f, '--stage-strain-max', '0.08')
assert o.pull_args() == ['--yarn-tenacity', '20.0', '--break-strain', '0.08'] and M.SimBody(**o.model_dump()).model_dump() == o.model_dump()
assert M.SimBody(break_strain_pct=8.0).pull_args() == ['--break-strain', '0.08'] and M.SimBody(tenacity=20.0, bend_scale=0.02).bend_scale == 0.02
for bad in (dict(tenacity=0), dict(tenacity=-1), dict(break_strain_pct=0), dict(break_strain_pct=80)):
    try: M.SimBody(**bad); raise SystemExit('accepted %s' % bad)
    except ValueError: pass
h = open(os.path.join(T, '..', 'webui', 'index.html'), encoding='utf-8').read(); assert 'id="optBox"' in h and 'id="fTenac"' in h and 'id="fBreak"' in h and 'fE"' not in h
import subprocess
r = subprocess.run([sys.executable, os.path.join(T, '..', 'scripts', 'yarn_model', 'sim_suite.py'), '--help'], capture_output=True, text=True); assert '--yarn-tenacity' in r.stdout and '--break-strain' in r.stdout, r.stderr[-300:]
print('ALL OK')
import json as _j, os as _o, tempfile as _t          # S15 26 Dec: folded fabrics are clamped as they lie, the four plain ones as in the final table
for _m, _w in (([[1, 1], [1, 1]], []), ([[1, 2], [1, 2]], []), ([[1, 1, 2, 2], [1, 2, 2, 1]], ['--level-stages', '0'])):
    with _t.TemporaryDirectory() as _d: _j.dump(dict(matrix=_m), open(_o.path.join(_d, 'meta.json'), 'w')); assert sim_suite.jaws(_d) == _w, _m
