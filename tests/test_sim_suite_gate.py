"""sim_suite.munden_only (S10 22 Dec): the page's Uniaxial / Biaxial Test accepts a source that failed ONLY the Munden spacing band with the knit intact (rib, garter,
seed), and leaves every other failed source to stretch_test's refusal. Run: python tests/test_sim_suite_gate.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import sim_suite as ss
M = 'median interior course spacing changed by 12.0 %, beyond the 10 % that relaxation changes a real knit (Munden band, Spencer p. 281)'
def got(state, fails, unravel, solver='settled'):
    with tempfile.TemporaryDirectory() as d:
        json.dump(dict(state=state, summary=dict(checks=dict(failures=fails))), open(os.path.join(d, 'state.json'), 'w'))
        if unravel is not None: json.dump(dict(state=solver, unravel=dict(strict=dict(mean=unravel))), open(os.path.join(d, 'fold_summary.json'), 'w'))
        return ss.munden_only(d)
assert got('failed', [M], 0.07) is True
assert not got('failed', [M], 3.56)          # tangled (mu 0.2 jersey)
assert not got('failed', [M, 'INTERLOOPING CHANGED: yarn passed through yarn 2 times'], 0.07)
assert not got('failed', ['the last solve stopped at its step or iteration limit'], 0.07) and not got('failed', [], 0.07) and not got('failed', [M], None)
assert not got('failed', [M], 0.06, solver='failed')          # stopped at the round cap, the check list names only Munden (t-seed-12-m3)
assert not got('settled', [], 0.16)          # passed: nothing to accept
# kaggle_pull: a time-capped session with a checkpoint continues with --resume; a real failure returns at once
import types
def pull(states):
    calls = []
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'out'); os.makedirs(out)
        def call(cmd, cwd=None):
            s = states[len(calls)]; calls.append(cmd[-1]); json.dump(dict(state=s), open(os.path.join(out, 'kaggle.json'), 'w'))
            if s.startswith('job timeout'): open(os.path.join(out, 'stretch_state.pkl'), 'w').close()
            if s == 'fetched': json.dump(dict(finished='now'), open(os.path.join(out, 'stretch_summary.json'), 'w'))
            return 0 if s == 'fetched' else 1
        keep = ss.subprocess; ss.subprocess = types.SimpleNamespace(call=call)
        try: return ss.kaggle_pull(d, out, ['--direction', 'wale'], False, False), calls
        finally: ss.subprocess = keep
rc, c = pull(['job timeout (exit timeout)', 'fetched']); assert rc == 0 and len(c) == 2 and '--resume' in c[1] and '--resume' not in c[0], (rc, c)
rc, c = pull(['job failed (exit 1)']); assert rc == 1 and len(c) == 1, (rc, c)
print('ALL OK')
