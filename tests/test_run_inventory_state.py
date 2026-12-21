"""run_inventory.info (GHOST H 21 Dec, AUDIT A43): the ledger shows state.json's post-run check state, not fold_summary's solver status, and
names the solver status when they differ. Run: python tests/test_run_inventory_state.py"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'tools'))
import run_inventory as ri
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)), flush=True)
    if not ok: fails.append(name)
def mk(d, state_json, fold):
    for n, v in (('state.json', state_json), ('fold_summary.json', fold)):
        if v is not None: json.dump(v, open(os.path.join(d, n), 'w'))
    open(os.path.join(d, 'relax.log'), 'w').write('outer round 1\nouter round 2\n'); open(os.path.join(d, 'relaxed_axis.csv'), 'w').write('course,x,y,z\n')
for name, sj, fs, want, bad in (('check failed, solver settled', {'state': 'failed'}, {'state': 'settled'}, 'failed (solver: settled)', None),
                                ('both settled', {'state': 'settled'}, {'state': 'settled'}, 'settled', 'solver:'),
                                ('no state.json', None, {'state': 'settled'}, 'settled', 'solver:')):
    with tempfile.TemporaryDirectory() as d:
        mk(d, sj, fs); r = ri.info(d)['result']
        check(name, r.startswith(want) and (bad is None or bad not in r), r)
print('ALL OK' if not fails else 'FAILURES: %s' % fails)
sys.exit(1 if fails else 0)
