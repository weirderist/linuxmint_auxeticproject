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
# S10b 22 Dec: a pull refused for overlapping jaws is folded again with flat ends by itself and pulled from there; the refused record is kept; without --rescue, or refused again, it ends as an error
def rescue(with_cmd, flat_ok=True, second='finished', start=None):
    pulls, folds = [], []
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'relaxed_axis.csv'), 'w').close(); json.dump({}, open(os.path.join(d, 'meta.json'), 'w')); W = os.path.join(d, 'strain', 'wale')
        if start: os.makedirs(W); json.dump(start, open(os.path.join(W, 'stretch_summary.json'), 'w')); open(os.path.join(W, 'stretch_state.pkl'), 'w').close()
        def kp(src, out, sargs, gpu, cont):
            pulls.append((os.path.relpath(src, d), cont)); os.makedirs(out, exist_ok=True); r = second if src != d else 'refused'
            json.dump({r: 'jaws overlap' if r == 'refused' else 'now'}, open(os.path.join(out, 'stretch_summary.json'), 'w')); return 0 if r == 'finished' else 1
        def call(cmd, cwd=None):
            folds.append(cmd); f = cmd[cmd.index('--out') + 1]; os.makedirs(f)
            if flat_ok: open(os.path.join(f, 'relaxed_axis.csv'), 'w').close()
            return 0
        keep = ss.subprocess, ss.kaggle_pull, ss.run, sys.argv; ss.subprocess = types.SimpleNamespace(call=call); ss.kaggle_pull = kp; ss.run = lambda *x: 0
        sys.argv = ['x', '--folder', d, '--only', 'strain', '--resume', '--directions', 'wale'] + (['--rescue', json.dumps(['fold', '--out', '{out}', '--fold-args', '--bar-ends {dir}'])] if with_cmd else [])
        try: ss.main()
        except SystemExit as e: code = e.code
        finally: ss.subprocess, ss.kaggle_pull, ss.run, sys.argv = keep
        return code, pulls, folds, sorted(os.listdir(os.path.join(d, 'strain')))
F = os.path.join('strain', 'wale-flat')
c, p, f, L = rescue(True); assert c == 0 and p == [('.', False), (F, False)] and len(f) == 1 and f[0][-1] == '--bar-ends wale' and L == ['wale', 'wale-flat', 'wale-refused'], (c, p, f, L)
c, p, f, L = rescue(False); assert c == 1 and p == [('.', False)] and not f and L == ['wale'], (c, p, f, L)
c, p, f, L = rescue(True, second='refused'); assert c == 1 and len(p) == 2 and len(f) == 1, (c, p, f, L)          # refused again: no endless loop
c, p, f, L = rescue(True, flat_ok=False); assert c == 1 and len(p) == 1 and len(f) == 1, (c, p, f, L)
c, p, f, L = rescue(True, start=dict(refused='jaws overlap')); assert c == 0 and p == [(F, False)] and 'wale-refused' in L, (c, p, f, L)          # refused in an earlier session: straight to the flat-end fold
print('ALL OK')
