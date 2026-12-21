"""stretch_test.source_gate (GHOST H 21 Dec, AUDIT A45): a pull refuses a source relaxation whose state.json says 'failed' (post-run checks)
or whose cut-side unravel (fold_summary 'unravel' strict mean) exceeds UNRAVEL_GATE, unless --accept-failed-source; folders without these
files pass. End to end: the refusal happens before any solve and names the reason. Run: python tests/test_source_gate.py"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model'); sys.path.insert(0, YM)
import stretch_test as st
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:1200]), flush=True)
    if not ok: fails.append(name)
def mk(d, state=None, unravel=None):
    if state is not None: json.dump(dict(state=state, summary=dict(checks=dict(ok=state != 'failed', failures=['median interior wale spacing changed by 225.2 %'] if state == 'failed' else []))), open(os.path.join(d, 'state.json'), 'w'))
    if unravel is not None: json.dump(dict(state='settled', unravel=dict(strict=dict(mean=unravel, max=unravel*3))), open(os.path.join(d, 'fold_summary.json'), 'w'))
with tempfile.TemporaryDirectory() as d:
    check('no files: passes', st.source_gate(d) == (True, []))
with tempfile.TemporaryDirectory() as d:
    mk(d, 'settled', 0.11); check('settled, unravel 0.11: passes', st.source_gate(d)[0])
with tempfile.TemporaryDirectory() as d:
    mk(d, 'failed', 0.11); ok, why = st.source_gate(d); check('state.json failed: refused, reason quoted', not ok and 'state.json says failed' in why[0] and '225.2' in why[0], why)
with tempfile.TemporaryDirectory() as d:
    mk(d, 'settled', 3.56); ok, why = st.source_gate(d); check('settled but unravel 3.56: refused', not ok and 'unravel' in why[0], why)
with tempfile.TemporaryDirectory() as d:          # end to end: refused before any solve (no meta.json needed: the gate comes first)
    mk(d, 'failed', 3.56); out = os.path.join(d, 'pull')
    r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--direction', 'course'], capture_output=True, text=True, timeout=300)
    check('stretch_test refuses the failed source', r.returncode != 0 and 'source state refused' in (r.stdout + r.stderr), (r.returncode, (r.stdout + r.stderr)[-600:]))
    check('nothing pulled', not os.path.exists(os.path.join(out, 'stretch_curve.csv')))
print('ALL OK' if not fails else 'FAILURES: %s' % fails)
sys.exit(1 if fails else 0)
