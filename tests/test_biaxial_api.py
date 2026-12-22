"""Biaxial Test in the page API (K S8 19 Dec; S9 20 Dec: three NPRs x / y / area, the Unfolding Test and the two-phase NPR are shelved): POST /api/results/<id>/stretch accepts directions 'biaxial' (alone)
and moves a FINISHED earlier strain/biaxial run (biaxial_summary.json 'finished') to history/; GET /state carries tests.biaxial (summary fields, the per-step probe series from biaxial_curve.csv, the last step
BEFORE the first break) and no tests.poisson / tests.two_phase; sim_suite --directions biaxial builds the production biaxial stretch_test arguments (sim_suite.BIAX: no --grip, no --max-strain 40), detects 'done'
from biaxial_summary.json, skips stretch_report and runs no two_phase.py. No job starts (_launch and subprocess are stubbed). Run: python tests/test_biaxial_api.py"""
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
(b / 'biaxial_summary.json').write_text(json.dumps(dict(clips=dict(bottom=10, top=10, left=8, right=8), first_break=dict(step=3, force_N=4.0, work_J=0.01), torn_at=None, finished='2026-12-19T21:00:00')))
(b / 'biaxial_curve.csv').write_text('step,phase,eps_x,eps_y,eps_A,force_N,pnu_xy,pnu_yx,pnu_area\nrelaxed,relaxed,0,0,0,,,,\n0,after_unfolding,0.01,0.012,0.022,0.5,0.1,NaN,-0.3\n1,after_unfolding,0.03,0.035,0.066,1.5,0.2,0.25,\n2,after_unfolding,0.05,0.06,0.113,2.5,0.3,0.35,0.4\n3,after_unfolding,0.07,0.08,0.16,4.0,0.4,0.45,0.5\n4,after_unfolding,0.09,0.1,0.2,3.0,,,\n')
t = c.get('/api/results/m1/state').json()['tests']; B = t['biaxial'] or {}; bb = B.get('before_break') or {}
check('tests.biaxial: finished, first_break (+ strains of its row), torn_at, clips', B.get('finished') and B['first_break']['step'] == 3 and B['first_break']['force_N'] == 4.0 and B['first_break']['eps_A'] == 0.16 and B['first_break']['pnu_xy'] == 0.4 and B['torn_at'] is None and B['clips']['left'] == 8, B)
check('tests.biaxial series: one entry per row, blank / NaN -> null, step as in the csv', B['step'] == ['relaxed', '0', '1', '2', '3', '4'] and B['eps_A'] == [0, 0.022, 0.066, 0.113, 0.16, 0.2] and B['pnu_xy'] == [None, 0.1, 0.2, 0.3, 0.4, None] and B['pnu_yx'][2] == 0.25 and B['pnu_yx'][1] is None and B['pnu_area'][2] is None and B['force_N'][0] is None and B['force_N'][4] == 4.0, B)
check('before_break = the last step before the first break (step 2, not the break row, not the relaxed row)', bb.get('step') == '2' and bb['index'] == 3 and bb['eps_A'] == 0.113 and bb['pnu_xy'] == 0.3 and bb['pnu_yx'] == 0.35 and bb['pnu_area'] == 0.4, bb)
(b / 'biaxial_summary.json').write_text(json.dumps(dict(first_break=None, finished=None))); B = c.get('/api/results/m1/state').json()['tests']['biaxial']
check('no first break: before_break = the last step of the curve; no first_break', B['first_break'] is None and B['before_break']['step'] == '4' and B['before_break']['pnu_xy'] is None, B['before_break'])
(b / 'biaxial_summary.json').write_text(json.dumps(dict(first_break=dict(step=0), finished='x'))); B = c.get('/api/results/m1/state').json()['tests']['biaxial']
check('break in the first step: before_break None', B['before_break'] is None and B['first_break']['step'] == 0, B)
os.rename(b / 'biaxial_curve.csv', b / 'x.csv'); t = c.get('/api/results/m1/state').json()['tests']
check('curve missing: the summary still shows, empty series', t['biaxial'] and t['biaxial']['finished'] == 'x' and t['biaxial']['step'] == [] and t['biaxial']['before_break'] is None); os.rename(b / 'x.csv', b / 'biaxial_curve.csv')
r = c.post('/api/results/m1/stretch', json=dict(directions='biaxial'))
check('a finished earlier biaxial run moved to history/, not deleted', r.status_code == 200 and not b.exists() and any((h / 'strain' / 'biaxial' / 'biaxial_summary.json').exists() for h in (d / 'history').iterdir()))
# sim_suite: the production biaxial arguments, 'done' from biaxial_summary.json, no stretch_report, no two-phase cache
d3 = tmp / 'm3'; d3.mkdir(); (d3 / 'relaxed_axis.csv').write_text('x'); (d3 / 'meta.json').write_text(json.dumps(dict(matrix=[[1, 1], [1, 1]], ne=10, cpi=9, wpi=11)))
(d3 / 'strain' / 'biaxial').mkdir(parents=True); (d3 / 'strain' / 'biaxial' / 'biaxial_summary.json').write_text(json.dumps(dict(finished=None)))
bsj = d3 / 'strain' / 'biaxial' / 'biaxial_summary.json'; new_ = sim_suite.pull_state(str(bsj.parent)); bsj.write_text(json.dumps(dict(finished='x')))
check('sim_suite.pull_state: biaxial_summary.json without "finished" = new; with it = done', new_ == 'new' and sim_suite.pull_state(str(bsj.parent)) == 'done')
bsj.unlink()
ran = []; sim_suite.run = lambda cmd, log: ran.append(cmd) or 0
def suite(folder, dirs):
    ran.clear(); sys.argv = ['sim_suite.py', '--folder', str(folder), '--only', 'strain', '--resume', '--directions', dirs, '--pull-where', 'local', '--grip', '2']
    try: sim_suite.main()
    except SystemExit: pass
suite(d3, 'biaxial'); st_ = [x for x in ran if any('stretch_test.py' in y for y in x)]; sa = st_[0] if st_ else []; val = lambda f: sa[sa.index(f) + 1] if f in sa else None
check('biaxial pull: --direction biaxial, production args (sim_suite.BIAX), not the uniaxial --max-strain 40, no --grip / --clamp-flat', bool(sa) and val('--direction') == 'biaxial' and '--align' in sa and val('--max-strain') == '0.6' and val('--biax-control') == 'displacement' and val('--clip-corner') == '2'
      and '--biax-probe-reset' in sa and val('--biax-start') == 'built' and val('--biax-probe') == '0.005' and val('--step') == '0.01' and val('--fine-step') == '0.005' and '--stop-at-break' in sa and not {'--grip', '--clamp-flat'} & set(sa), sa)
check('biaxial pull: no stretch_report, no two_phase.py (also for a plain jersey)', not any('stretch_report.py' in ' '.join(x) for x in ran) and not any('two_phase.py' in ' '.join(x) for x in ran), ran)
shutil.rmtree(d3 / 'strain'); suite(d3, 'wale'); sa = [x for x in ran if any('stretch_test.py' in y for y in x)][0]
check('wale pull unchanged: --step 0.02, --grip, --max-strain 40, stretch_report', any('--step' in x and '--grip' in x for x in ran) and sa[sa.index('--max-strain') + 1] == '40' and any('stretch_report.py' in ' '.join(x) for x in ran))
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
