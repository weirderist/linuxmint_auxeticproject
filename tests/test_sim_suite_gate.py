"""sim_suite.munden_only (S10 22 Dec): the page's Uniaxial / Biaxial Test accepts a source that failed ONLY the Munden spacing band with the knit intact (rib, garter,
seed), and leaves every other failed source to stretch_test's refusal. Run: python tests/test_sim_suite_gate.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import sim_suite as ss
M = 'median interior course spacing changed by 12.0 %, beyond the 10 % that relaxation changes a real knit (Munden band, Spencer p. 281)'
def got(state, fails, unravel):
    with tempfile.TemporaryDirectory() as d:
        json.dump(dict(state=state, summary=dict(checks=dict(failures=fails))), open(os.path.join(d, 'state.json'), 'w'))
        if unravel is not None: json.dump(dict(unravel=dict(strict=dict(mean=unravel))), open(os.path.join(d, 'fold_summary.json'), 'w'))
        return ss.munden_only(d)
assert got('failed', [M], 0.07) is True
assert not got('failed', [M], 3.56)          # tangled (mu 0.2 jersey)
assert not got('failed', [M, 'INTERLOOPING CHANGED: yarn passed through yarn 2 times'], 0.07)
assert not got('failed', ['the last solve stopped at its step or iteration limit'], 0.07) and not got('failed', [], 0.07) and not got('failed', [M], None)
assert not got('settled', [], 0.16)          # passed: nothing to accept
print('ALL OK')
