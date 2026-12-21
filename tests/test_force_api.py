"""Induce force to break and the global Run on (K 2026-12-13): POST /api/results/<id>/stretch needs a folded piece, starts sim_suite --only strain with the
chosen lane, directions and flat-jaw stages, moves a FINISHED earlier pull to history/; SimBody accepts thinkpad / kaggle_cpu / kaggle_gpu (old 'kaggle' = GPU)
and the fold command carries the matching short_fold flag; Simulate runs the fold only (--only finite); sim_suite.kaggle_pull copies the inputs and runs
yarn_kaggle run --stretch (--cpu on the CPU lane). No job starts (_launch and subprocess are stubbed). Run: python tests/test_force_api.py"""
import json, os, sys, tempfile
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['AUX_AUTORESUME'] = '0'
sys.path.insert(0, os.path.join(ROOT, 'webui')); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
from fastapi.testclient import TestClient
import main, sim_suite
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)

tmp = Path(tempfile.mkdtemp(prefix='forceapi_')); main.RESULTS = tmp
fa = main.SimBody(bar_ends='course', bar_rows=2.0).fold_args(); fo = main.SimBody().fold_args()          # session 2: K's rigid bars reach shell_fold; off adds nothing
assert fa[fa.index('--bar-ends') + 1] == 'course' and fa[fa.index('--bar-rows') + 1] == '2.0' and '--bar-ends' not in fo, (fa, fo)
d = tmp / 'm1'; d.mkdir(); (d / 'meta.json').write_text(json.dumps(dict(name='m', R=0.1, structure=dict(units='mm'))))
got = []; main._launch = lambda rid, dd, cmd, resume=False: got.append(cmd); main._any_running = lambda: False; main._heavy_job = lambda: ''
c = TestClient(main.app)
r = c.post('/api/results/m1/stretch', json=dict(where='kaggle_cpu'))
check('no fold yet: 422', r.status_code == 422, r.text)
(d / 'relaxed_axis.csv').write_text('course,x,y,z\n0,0,0,0\n'); (d / 'job_request.json').write_text(json.dumps(dict(E=1122.5, mu=0.5, ref_scale=0.4, bend_scale=0.0267, where='thinkpad')))
w = d / 'strain' / 'wale'; w.mkdir(parents=True); (w / 'stretch_summary.json').write_text(json.dumps(dict(finished='x')))
r = c.post('/api/results/m1/stretch', json=dict(where='kaggle_cpu', directions='wale', clamp_flat=10, grip=1.4, probe_every=2))
cmd = got[-1] if got else []
check('the jaw depth reaches sim_suite (--grip)', '--grip' in cmd and cmd[cmd.index('--grip') + 1] == '1.4', cmd)
check('the tangent probe reaches sim_suite (--probe-every)', '--probe-every' in cmd and cmd[cmd.index('--probe-every') + 1] == '2', cmd)
check('stretch starts sim_suite --only strain on the chosen lane, directions, flat jaws', r.status_code == 200 and '--only' in cmd and cmd[cmd.index('--only') + 1] == 'strain' and cmd[cmd.index('--pull-where') + 1] == 'kaggle_cpu' and cmd[cmd.index('--directions') + 1] == 'wale' and cmd[cmd.index('--clamp-flat') + 1] == '10' and cmd[cmd.index('--E') + 1] == '1122.5', (r.text, cmd))
check('a finished earlier pull moved to history/, not deleted', not w.exists() and any((h / 'strain' / 'wale' / 'stretch_summary.json').exists() for h in (d / 'history').iterdir()))
r = c.post('/api/results/m1/stretch', json=dict(where='thinkpad')); cmd = got[-1]
check('This PC = local pulls, both directions by default', r.status_code == 200 and cmd[cmd.index('--pull-where') + 1] == 'local' and cmd[cmd.index('--directions') + 1] == 'wale,course')
check('bad lane refused', c.post('/api/results/m1/stretch', json=dict(where='mars')).status_code == 422)
B = main.SimBody
check("old 'kaggle' = Kaggle GPU; the fold command carries the lane's flag", B(where='kaggle').where == 'kaggle_gpu' and '--kaggle' in main._fold_cmd(d, B(where='kaggle_gpu'), d, 10) and '--kaggle-cpu' in main._fold_cmd(d, B(where='kaggle_cpu'), d, 10) and not any(x.startswith('--kaggle') for x in main._fold_cmd(d, B(where='thinkpad'), d, 10)) and '--kaggle-cpu' in main._fold_cmd(d, B(), d, 10))          # ghost H 21 Dec: the default lane is kaggle_cpu since S6; the local lane carries no flag
check('Simulate = the fold only', main._suite_cmd(d, ['x'], B())[-2:] == ['--only', 'finite'])
check('curvature smoothing reaches the fold only when set', '--ref-smooth' not in B().fold_args() and B(ref_smooth=1.5).fold_args()[-2:] == ['--ref-smooth', '1.5'])
calls = []; sim_suite.subprocess.call = lambda a, **k: calls.append(a) or 0; sim_suite.pull_state = lambda out: 'done'
out = tmp / 'm1' / 'strain' / 'course'; (d / 'fab_axis.csv').write_text('x'); (d / 'fold_checkpoint.npz').write_bytes(b'0')
rc = sim_suite.kaggle_pull(str(d), str(out), ['--direction', 'course'], False, False); a = calls[-1] if calls else []
check('kaggle_pull: inputs copied, yarn_kaggle run --stretch --cpu with the pull arguments', rc == 0 and (out / 'fab_axis.csv').exists() and (out / 'relaxed_axis.csv').exists() and 'run' in a and '--stretch' in a and '--cpu' in a and a[-1] == '--direction course', a)
rc = sim_suite.kaggle_pull(str(d), str(out), ['--direction', 'course'], True, True); a = calls[-1]
check('kaggle_pull on the GPU lane: no --cpu, FIRE, --resume', '--cpu' not in a and a[-1] == '--direction course --solver fire --resume', a)
# review 2026-12-13: a SECOND press of 'Induce force to break' must run again (suite.json said strain 'done' and the suite skipped it)
d2 = tmp / 'm2'; d2.mkdir(); (d2 / 'relaxed_axis.csv').write_text('x'); (d2 / 'suite.json').write_text(json.dumps(dict(parts=dict(finite=dict(state='done'), strain=dict(state='done')))))
ran = []; sim_suite.run = lambda cmd, log: ran.append(cmd) or 0; sim_suite.pull_state = lambda out: 'new'
sys.argv = ['sim_suite.py', '--folder', str(d2), '--only', 'strain', '--resume', '--directions', 'course', '--pull-where', 'local']          # ghost H 21 Dec: sim_suite's default lane is kaggle_cpu since S6; this check is about the local re-run
try: sim_suite.main()
except SystemExit: pass
check('second press runs the pull again', any('stretch_test.py' in ' '.join(c) and '--direction' in c and c[c.index('--direction') + 1] == 'course' for c in ran), ran)
check('the finite part is not touched by --only strain', json.load(open(d2 / 'suite.json'))['parts']['finite']['state'] == 'done')
# a fold made outside the page: the yarn values come from fold_summary.json
d3 = tmp / 'm3'; d3.mkdir(); (d3 / 'meta.json').write_text(json.dumps(dict(name='m3', R=0.1, structure=dict(units='mm')))); (d3 / 'relaxed_axis.csv').write_text('x')
(d3 / 'fold_summary.json').write_text(json.dumps(dict(settings=dict(E=999.0, mu=0.3, ref_scale=0.2))))
r = c.post('/api/results/m3/stretch', json=dict(where='thinkpad')); cmd = got[-1]
check('no job_request.json: E / mu / ref-scale from fold_summary.json', r.status_code == 200 and cmd[cmd.index('--E') + 1] == '999.0' and cmd[cmd.index('--mu') + 1] == '0.3' and cmd[cmd.index('--ref-scale') + 1] == '0.2', cmd)
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
