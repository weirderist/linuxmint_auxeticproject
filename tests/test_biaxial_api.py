"""Biaxial Test, Unfolding Test rename and two-phase NPR in the page API (K S8 19 Dec): POST /api/results/<id>/stretch accepts directions 'biaxial' (alone) and moves a FINISHED
earlier strain/biaxial run (biaxial_summary.json 'finished') to history/; GET /state carries tests.biaxial (summary + last curve row) and tests.two_phase (two_phase.json); GET
/two-phase-image is 404 until two_phase.png exists; POST /poisson also refreshes the two-phase graph when a cached jersey biaxial run exists and still answers 200 when there is none;
sim_suite --directions biaxial builds the biaxial stretch_test arguments (no --grip / --step), detects 'done' from biaxial_summary.json, skips stretch_report and caches a plain-jersey
run via two_phase.py --cache. No job starts (_launch and subprocess are stubbed). Run: python tests/test_biaxial_api.py"""
import json, os, shutil, sys, tempfile
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['AUX_AUTORESUME'] = '0'
sys.path.insert(0, os.path.join(ROOT, 'webui')); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model')); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tools'))
from fastapi.testclient import TestClient
import main, sim_suite, two_phase
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)

tmp = Path(tempfile.mkdtemp(prefix='biaxapi_')); main.RESULTS = tmp; two_phase.CACHE = str(tmp / 'cache')
d = tmp / 'm1'; d.mkdir(); (d / 'meta.json').write_text(json.dumps(dict(name='m', R=0.1, structure=dict(units='mm'))))
got = []; main._launch = lambda rid, dd, cmd, resume=False: got.append(cmd); main._any_running = lambda: False; main._heavy_job = lambda: ''
c = TestClient(main.app)
t = c.get('/api/results/m1/state').json()['tests']
check('state without a biaxial run: tests.biaxial and tests.two_phase are None', t['biaxial'] is None and t['two_phase'] is None, t)
check('two-phase-image: 404 while two_phase.png is absent', c.get('/api/results/m1/two-phase-image').status_code == 404)
(d / 'relaxed_axis.csv').write_text('course,x,y,z\n0,0,0,0\n'); (d / 'job_request.json').write_text(json.dumps(dict(E=1122.5, mu=0.5, ref_scale=0.4, bend_scale=0.0267, where='thinkpad')))
r = c.post('/api/results/m1/stretch', json=dict(where='kaggle_cpu', directions='biaxial', clamp_flat=0, grip=2, probe_every=0)); cmd = got[-1] if got else []
check('stretch accepts directions "biaxial" and passes it to sim_suite --only strain', r.status_code == 200 and cmd[cmd.index('--directions') + 1] == 'biaxial' and cmd[cmd.index('--only') + 1] == 'strain' and r.json()['directions'] == ['biaxial'], (r.text, cmd))
check('"biaxial,wale" and "biaxial,course" refused (422); wale / course / both forms still accepted', all(c.post('/api/results/m1/stretch', json=dict(directions=x)).status_code == 422 for x in ('biaxial,wale', 'course,biaxial', 'biaxial,biaxial')) and all(c.post('/api/results/m1/stretch', json=dict(directions=x)).status_code == 200 for x in ('wale', 'course', 'wale,course', 'course,wale')))
b = d / 'strain' / 'biaxial'; b.mkdir(parents=True)
(b / 'biaxial_summary.json').write_text(json.dumps(dict(clips=dict(bottom=10, top=10, left=8, right=8), unfold_end=dict(s_mm=1.5, force_N=0.2, work_J=3e-4), first_break=dict(force_N=4.0, work_J=0.01), peak=dict(force_N=4.5), torn_at=None, finished='2026-12-19T21:00:00')))
(b / 'biaxial_curve.csv').write_text('step,phase,s_mm,force_N,work_J,eps_x,eps_y,eps_A,nu_x,nu_y,nu_area\nrelaxed,relaxed,0,,0,0,0,0,,,\n7,after_unfolding,2.5,1.25,0.002,0.1,0.12,0.25,NaN,0.4,\n')
t = c.get('/api/results/m1/state').json()['tests']; B = t['biaxial'] or {}; L = B.get('last') or {}
check('state carries tests.biaxial: summary fields and the last curve row (NaN / empty -> null)', B.get('unfold_end', {}).get('s_mm') == 1.5 and B['first_break']['force_N'] == 4.0 and B['peak']['force_N'] == 4.5 and B['torn_at'] is None and B['clips']['left'] == 8
      and L['s_mm'] == 2.5 and L['force_N'] == 1.25 and L['work_J'] == 0.002 and L['eps_A'] == 0.25 and L['nu_x'] is None and L['nu_y'] == 0.4 and L['nu_area'] is None and L['phase'] == 'after_unfolding', B)
os.rename(b / 'biaxial_curve.csv', b / 'x.csv'); t = c.get('/api/results/m1/state').json()['tests']
check('curve missing: the summary still shows, last row empty', t['biaxial'] and t['biaxial']['peak']['force_N'] == 4.5 and t['biaxial']['last']['force_N'] is None); os.rename(b / 'x.csv', b / 'biaxial_curve.csv')
(d / 'two_phase.json').write_text(json.dumps(dict(setting='ne10_tpi0_cpi9_wpi11', notes=['jersey unfolding cost 1 J per mm^2'], source='x'))); (d / 'two_phase.png').write_bytes(b'\x89PNG\r\n\x1a\n')
t = c.get('/api/results/m1/state').json()['tests']
check('state carries tests.two_phase (contents + image version)', t['two_phase']['setting'] == 'ne10_tpi0_cpi9_wpi11' and t['two_phase']['notes'] and t['two_phase']['version'] > 0, t['two_phase'])
r = c.get('/api/results/m1/two-phase-image'); check('two-phase-image served once two_phase.png exists', r.status_code == 200 and r.headers['content-type'] == 'image/png')
r = c.post('/api/results/m1/stretch', json=dict(directions='biaxial'))
check('a finished earlier biaxial run moved to history/, not deleted', r.status_code == 200 and not b.exists() and any((h / 'strain' / 'biaxial' / 'biaxial_summary.json').exists() for h in (d / 'history').iterdir()))
# the Unfolding Test endpoint refreshes the two-phase graph when a cache exists; no cache is not an error (two_phase.run sys.exit()s)
src = Path(ROOT) / 'webui' / 'results' / 't-rib-12-pn'
if not (src / 'relaxed_axis.csv').exists(): print('SKIP  fixture webui/results/t-rib-12-pn missing')
else:
    d2 = tmp / 'm2'; d2.mkdir()
    for f in ('relaxed_axis.csv', 'fab_axis.csv', 'meta.json'): shutil.copy(src / f, d2 / f)
    r = c.post('/api/results/m2/poisson'); check('poisson: 200 without a cached jersey run (SystemExit of two_phase caught), no two_phase.json', r.status_code == 200 and not (d2 / 'two_phase.json').exists(), r.text[:200])
    cd = Path(two_phase.CACHE) / two_phase.setting_key(json.load(open(d2 / 'meta.json'))); cd.mkdir(parents=True)
    (cd / 'biaxial_summary.json').write_text(json.dumps(dict(unfold_end=dict(work_J=1e-3, eps_A=0.05), first_break=dict(force_N=3.0, work_J=0.02))))
    shutil.copy(d2 / 'meta.json', cd / 'meta.json')          # two_phase.cache copies the jersey's meta.json (its size scales the force and work)
    (cd / 'biaxial_curve.csv').write_text('step,phase,work_J,A,nu_x,nu_y,nu_area,force_N\nrelaxed,relaxed,0,100,,,,\n0,unfolding,0,100,,,,0.1\n1,after_unfolding,1e-3,105,0.2,0.3,0.25,0.5\n2,after_unfolding,5e-3,110,0.2,0.3,0.25,1.0\n')
    r = c.post('/api/results/m2/poisson'); check('poisson with a cached jersey run: two_phase.csv and two_phase.json written', r.status_code == 200 and (d2 / 'two_phase.csv').exists() and (d2 / 'two_phase.json').exists(), r.text[:200])
# sim_suite: the biaxial arguments, 'done' from biaxial_summary.json, no stretch_report, cache of a plain jersey only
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
suite(d3, 'biaxial'); st_ = [x for x in ran if any('stretch_test.py' in y for y in x)]; sa = st_[0] if st_ else []
check('biaxial pull: --direction biaxial, --align, no --grip / --step / --clamp-flat', bool(sa) and sa[sa.index('--direction') + 1] == 'biaxial' and '--align' in sa and not {'--grip', '--step', '--clamp-flat'} & set(sa), sa)
check('biaxial pull: no stretch_report; plain jersey cached via two_phase.py --cache <strain/biaxial>', not any('stretch_report.py' in ' '.join(x) for x in ran) and any(x[1].endswith('two_phase.py') and x[2] == '--cache' and x[3].endswith('biaxial') for x in ran), ran)
(d3 / 'meta.json').write_text(json.dumps(dict(matrix=[[1, 2], [1, 1]])))
shutil.rmtree(d3 / 'strain'); suite(d3, 'biaxial')
check('a pattern with purls is NOT cached as the jersey reference', any('stretch_test.py' in ' '.join(x) for x in ran) and not any('two_phase.py' in ' '.join(x) for x in ran), ran)
shutil.rmtree(d3 / 'strain'); suite(d3, 'wale')
check('wale pull unchanged: --step 0.02, --grip, stretch_report, no cache', any('--step' in x and '--grip' in x for x in ran) and any('stretch_report.py' in ' '.join(x) for x in ran) and not any('two_phase.py' in ' '.join(x) for x in ran))
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
