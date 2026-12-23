"""Biaxial Test in the page API (S11 23 Dec 2026: STRIP PULLS, scripts/tools/biaxial_strips.py; before: equal pull with force probes, which failed its check): POST /api/results/<id>/stretch accepts directions
'biaxial' (alone) and moves a finished earlier test (also one of the old method) to history/; GET /state carries tests.biaxial = the side ratios R_x / R_y / R_mean, medians over the usable extensions; a project fabric
shows its judged run bx-<fabric>-m<N>-strip<rounds>-x-h; sim_suite runs four pulls (x and y, two step sizes) into strain/biaxial/<name>, continues a half-done one, skips a finished one, then judges them.
No job starts (_launch and subprocess are stubbed). Run: python tests/test_biaxial_api.py"""
import json, os, shutil, sys, tempfile
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['AUX_AUTORESUME'] = '0'
sys.path.insert(0, os.path.join(ROOT, 'webui')); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
from fastapi.testclient import TestClient
import main, sim_suite
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)

tmp = Path(tempfile.mkdtemp(prefix='biaxapi_')); main.RESULTS = tmp
d = tmp / 'm1'; d.mkdir(); (d / 'meta.json').write_text(json.dumps(dict(name='m', R=0.1, structure=dict(units='mm'))))
got = []; main._launch = lambda rid, dd, cmd, resume=False: got.append(cmd); main._any_running = lambda: False; main._heavy_job = lambda: ''
c = TestClient(main.app)
t = c.get('/api/results/m1/state').json()['tests']
check('state without a biaxial run: tests.biaxial is None, no poisson / two_phase keys', t['biaxial'] is None and set(t) == {'uniaxial', 'biaxial'}, t)
(d / 'relaxed_axis.csv').write_text('course,x,y,z\n0,0,0,0\n'); (d / 'job_request.json').write_text(json.dumps(dict(E=1122.5, mu=0.5, ref_scale=0.4, bend_scale=0.0267, where='thinkpad')))
r = c.post('/api/results/m1/stretch', json=dict(where='kaggle_cpu', directions='biaxial', clamp_flat=0, grip=2, probe_every=0)); cmd = got[-1] if got else []
check('stretch accepts directions "biaxial" and passes it to sim_suite --only strain', r.status_code == 200 and cmd[cmd.index('--directions') + 1] == 'biaxial' and cmd[cmd.index('--only') + 1] == 'strain' and r.json()['directions'] == ['biaxial'], (r.text, cmd))
check('"biaxial,wale" and "biaxial,course" refused (422); wale / course / both forms still accepted', all(c.post('/api/results/m1/stretch', json=dict(directions=x)).status_code == 422 for x in ('biaxial,wale', 'course,biaxial', 'biaxial,biaxial')) and all(c.post('/api/results/m1/stretch', json=dict(directions=x)).status_code == 200 for x in ('wale', 'course', 'wale,course', 'course,wale')))
b = d / 'strain' / 'biaxial'; b.mkdir(parents=True)
view = lambda i='m1': c.get('/api/results/%s/state' % i).json()['tests']['biaxial']
(b / 'biaxial_summary.json').write_text(json.dumps(dict(finished='2026-12-19T21:00:00'))); check('a result of the old probe method is not shown', view() is None)
def judged(b, oks):
    b.mkdir(parents=True, exist_ok=True); (b / 'biaxial_strips.json').write_text(json.dumps(dict(finished='2026-12-23T12:00:00', end_x=0.04, end_y=0.05, broke_x=True, broke_y=False)))
    (b / 'biaxial_strips.csv').write_text('e,nu_x,R_x,R_y,R_mean,error,ok\n0.01,1,9,9,9,0.01,1\n' + ''.join('%s,1,%s,%s,%s,%s,%d\n' % (e, x, x + 0.1, x + 0.05, er, ok) for (e, x, er), ok in zip(((0.02, 0.5, ''), (0.03, -0.2, 0.02), (0.04, -0.1, 0.04)), oks)))
judged(b, (0, 1, 1)); B = view()
check('side ratios: medians, smallest and largest over the usable extensions from 0.02 on; blank error -> null', B['passed'] and (B['usable'], B['extensions']) == (2, 3) and abs(B['R_x']['median'] + 0.15) < 1e-9 and (B['R_x']['low'], B['R_x']['high']) == (-0.2, -0.1) and abs(B['error'] - 0.03) < 1e-9
      and [r['e'] for r in B['rows']] == [0.02, 0.03, 0.04] and B['rows'][0]['error'] is None and B['broke'], B)
tr = lambda i='m1': ' '.join('%s: %s' % tuple(x) for x in c.get('/api/results/%s/state' % i).json()['trust']); check('trust line: usable share, error, not validated', 'check: Biaxial Test: 2 of 3 extensions can be used; the ratio is known to about +-0.03. No published' in tr(), tr())
judged(b, (0, 0, 1)); B = view(); check('fewer than half usable: not passed, and the trust line says do not use', not B['passed'] and 'bad: Biaxial Test: do not use its ratios: only 1 of 3' in tr(), B)
judged(b, (0, 0, 0)); B = view(); check('nothing usable: still shown, without medians', B['usable'] == 0 and 'R_x' not in B and B['error'] is None, B)
r = c.post('/api/results/m1/stretch', json=dict(directions='biaxial'))
check('a finished earlier biaxial run moved to history/, not deleted', r.status_code == 200 and not b.exists() and any((h / 'strain' / 'biaxial' / 'biaxial_strips.json').exists() for h in (d / 'history').iterdir()))
(b / 'x-h').mkdir(parents=True); (b / 'x-h' / 'stretch_state.pkl').write_text('x'); c.post('/api/results/m1/stretch', json=dict(directions='biaxial')); check('a half-done test stays in place and is continued', (b / 'x-h' / 'stretch_state.pkl').exists())
for n in ('t-kn-12-m4', 'bx-kn-12-m5-strip300-x-h', 'bx-kn-12-m3-strip300-x-h'): (tmp / n).mkdir(); (tmp / n / 'meta.json').write_text(json.dumps(dict(name=n, R=0.1, structure=dict(units='mm'))))
(tmp / 't-kn-12-m4' / 'relaxed_axis.csv').write_text('course,x,y,z\n0,0,0,0\n'); judged(tmp / 'bx-kn-12-m5-strip300-x-h', (0, 1, 1)); judged(tmp / 'bx-kn-12-m3-strip300-x-h', (0, 0, 1))
main.LEDGER = tmp / 'v.csv'; main.LEDGER.write_text('pattern,use,note\nt-kn-12-m4,KEEP,x\nbx-kn-12-*,KEEP,x\n'); main._LEDGER.clear(); check('a project fabric shows its judged run, not one of an older relaxation', (view('t-kn-12-m4') or {}).get('usable') == 2, view('t-kn-12-m4'))
# sim_suite: four strip pulls, then the judgement; no stretch_report
d3 = tmp / 'm3'; d3.mkdir(); (d3 / 'relaxed_axis.csv').write_text('x'); (d3 / 'meta.json').write_text(json.dumps(dict(matrix=[[1, 1], [1, 1]], ne=10, cpi=9, wpi=11)))
one = d3 / 'strain' / 'biaxial' / 'x-h'; one.mkdir(parents=True); (one / 'biaxial_summary.json').write_text(json.dumps(dict(finished=None)))
new_ = sim_suite.pull_state(str(one)); (one / 'biaxial_summary.json').write_text(json.dumps(dict(finished='x'))); check('sim_suite.pull_state: biaxial_summary.json without "finished" = new; with it = done', new_ == 'new' and sim_suite.pull_state(str(one)) == 'done')
(d3 / 'strain' / 'biaxial' / 'y-h').mkdir(); (d3 / 'strain' / 'biaxial' / 'y-h' / 'stretch_state.pkl').write_text('x')
ran = []; sim_suite.run = lambda cmd, log: ran.append(cmd) or 0
def suite(folder, dirs):
    ran.clear(); sys.argv = ['sim_suite.py', '--folder', str(folder), '--only', 'strain', '--resume', '--directions', dirs, '--pull-where', 'local', '--grip', '2']
    try: sim_suite.main()
    except SystemExit: pass
suite(d3, 'biaxial'); st_ = [x for x in ran if any('stretch_test.py' in y for y in x)]; val = lambda sa, f: sa[sa.index(f) + 1] if f in sa else None
check('the finished pull is skipped, the half-done one continued, the others started', [os.path.basename(val(x, '--out')) for x in st_] == ['y-h', 'x', 'y'] and ['--resume' in x for x in st_] == [True, False, False], [x[4:8] for x in st_])
check('strip pulls: axis and steps, 300 rounds, no probes, flat start, to the first break; not the uniaxial arguments', [(val(x, '--biax-axis'), val(x, '--step'), val(x, '--fine-step')) for x in st_] == [('y', '0.005', '0.0025'), ('x', '0.01', '0.005'), ('y', '0.01', '0.005')]
      and all(val(x, '--direction') == 'biaxial' and val(x, '--rounds') == '300' and val(x, '--biax-probe') == '0' and val(x, '--biax-start') == 'built' and val(x, '--max-strain') == '0.6' and '--stop-at-break' in x and not {'--grip', '--clamp-flat'} & set(x) for x in st_), st_[0])
last = [os.path.basename(str(y)) for y in ran[-1]]; check('then the four pulls are judged, the half steps as the result; no stretch_report', 'biaxial_strips.py' in last and last[last.index('biaxial_strips.py') + 1:] == ['x-h', 'y-h', '--half', 'x', 'y', '--out', 'biaxial'] and not any('stretch_report.py' in ' '.join(x) for x in ran), last)
shutil.rmtree(d3 / 'strain'); suite(d3, 'wale'); sa = [x for x in ran if any('stretch_test.py' in y for y in x)][0]
check('wale pull unchanged: --step 0.02, --grip, --max-strain 40, stretch_report', any('--step' in x and '--grip' in x for x in ran) and sa[sa.index('--max-strain') + 1] == '40' and any('stretch_report.py' in ' '.join(x) for x in ran))
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
