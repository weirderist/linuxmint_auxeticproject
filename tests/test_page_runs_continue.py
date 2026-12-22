"""short_fold: a fold cut off by the Kaggle time limit continues from its checkpoint, a real failure and a finished fold do not run again; sim_suite.refusal: a fabric that stretch_test would refuse is named before a push.
Stand-ins only, no simulation, nothing is pushed. Run: python tests/test_page_runs_continue.py"""
import json, os, sys, tempfile
T = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(T, '..', 'scripts', p) for p in ('shell_derived_target', 'yarn_model')]
import short_fold as SF, sim_suite as SS
W = lambda p, o: json.dump(o, open(p, 'w'))
def fold(states, ckpt=True):
    with tempfile.TemporaryDirectory() as d:
        W(os.path.join(d, 'metrics.json'), {}); calls = []; ckpt and open(os.path.join(d, 'fold_checkpoint.npz'), 'w').close()
        def call(cmd, **k):
            if '--fold' not in cmd: return 0          # the local --build-only step
            calls.append(cmd[-1]); s = states[len(calls) - 1]; W(os.path.join(d, 'kaggle.json'), dict(state=s)); return 0 if s == 'fetched' else 1
        keep = SF.subprocess.call, sys.argv; SF.subprocess.call = call; sys.argv = ['short_fold.py', '--settings', 'x', '--shell-out', d, '--out', d, '--ne', '10', '--kaggle-cpu', '--reuse-shell']
        try: SF.main()
        except SystemExit as e: return calls, e.code
        finally: SF.subprocess.call, sys.argv = keep
c, rc = fold(['job timeout (exit timeout)', 'job timeout (exit timeout)', 'fetched']); assert len(c) == 3 and rc == 0 and '--resume' not in c[0] and all(x.split().count('--resume') == 1 for x in c[1:]), (c, rc)
assert len(fold(['job failed (exit 2)'])[0]) == 1 and len(fold(['fetched'])[0]) == 1 and len(fold(['job timeout (exit timeout)'], ckpt=False)[0]) == 1
with tempfile.TemporaryDirectory() as d:
    assert SS.refusal(d) == ''          # nothing recorded: stretch_test accepts it too
    s = lambda st, f, u: (W(os.path.join(d, 'state.json'), dict(state=st, summary=dict(checks=dict(failures=f)))), W(os.path.join(d, 'fold_summary.json'), dict(state='settled', unravel=dict(strict=dict(mean=u)))))
    s('settled', [], 0.1); assert SS.refusal(d) == ''
    s('failed', ['spacing changed (Munden band)'], 0.1); assert SS.refusal(d) == ''          # accepted on record, as before
    s('failed', ['INTERLOOPING CHANGED: 3 crossings'], 0.1); assert 'INTERLOOPING' in SS.refusal(d)
    s('settled', [], 3.6); assert '3.6 loops' in SS.refusal(d)
print('ALL OK')
