"""What a judge reads on the simulator page (S10 22 Dec 2026): derived fabric names, the state of a fabric that misses only the plain-jersey spacing band, the yarn values a result was made with, results shown for a fetched
pull / biaxial folder itself, the note about a pull accepted from a fabric that had missed a check, the break-site label, the legends, and Cancel (a cancelled PULL never changes the fabric's own state; a job started
before a restart of the service also loses its Kaggle sessions). No job starts and nothing is killed (stubs). Run: python tests/test_judge_page.py"""
import json, os, sys, tempfile, time, types
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['AUX_AUTORESUME'] = '0'
sys.path.insert(0, os.path.join(ROOT, 'webui')); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
from fastapi.testclient import TestClient
import numpy as np
import main, runview
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, '' if ok else info)); ok or bad.append(name)

tmp = Path(tempfile.mkdtemp(prefix='judge_')); main.RESULTS = tmp; c = TestClient(main.app); W = lambda p, o: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(o)))
band = 'median interior %s spacing (x) changed by %s %%, beyond the 10 %% that relaxation changes a real knit (Munden band, Spencer p. 281): the loops are distorted'
def fabric(rid, M, failures=(), unravel=0.1, name='shell target of shellrun', mu=None, **meta):
    d = tmp / rid; W(d / 'meta.json', dict(name=name, matrix=M, tiles=6, R=0.18, info=['Name: ' + name, 'Id: target-shellrun', 'Created: x'], structure=dict(units='mm', ne=10.0, cpi=22.0, wpi=16.0), **meta))
    W(d / 'state.json', dict(state='failed' if failures else 'settled', summary=dict(checks=dict(ok=not failures, failures=list(failures)))))
    W(d / 'fold_summary.json', dict(state='settled', unravel=dict(strict=dict(mean=unravel)), settings=dict(E=main.YD.STANDARD['E'], mu=main.YD.STANDARD['mu'] if mu is None else mu, ref_scale=0.0)))
    (d / 'relaxed_axis.csv').write_text('course,x,y,z\n'); (d / 'relaxed_tube.obj').write_text(''); return d
rows = lambda: {r['id']: r for r in c.get('/api/results').json()}

# ---- names, state, yarn values, saved tests
J, G, R = [[1, 1], [1, 1]], [[1, 1], [2, 2]], [[1, 2], [1, 2]]
j = fabric('t-jersey', J, [band % ('wale', 12.0)]); g = fabric('t-garter', G, [band % ('course', 23.0)]); fabric('t-rib', R, [band % ('course', 12.0)], unravel=3.6); fabric('t-inter', R, [band % ('course', 12.0), 'INTERLOOPING CHANGED: 3 crossings'])
fabric('t-old', [[1, 2, 2], [1, 1, 2]], mu=0.2); fabric('mine', J, name='my jersey'); fabric('t-ren', J, renamed=True, name='shell target of mine')
r = rows()
check('a shell fold is named after its fabric; a user name and a renamed model stay', r['t-garter']['name'] == 'Garter, 12 x 12 stitches, Ne 10, CPI 22, WPI 16' and r['t-jersey']['name'].startswith('Plain jersey') and r['t-rib']['name'].startswith('1 x 1 rib') and r['t-old']['name'].startswith('Knit / purl pattern, 18 x 12')
      and r['mine']['name'] == 'my jersey' and r['t-ren']['name'] == 'shell target of mine', {k: v['name'] for k, v in r.items()})
check('the info panel starts with the same name and the folder', r['t-garter']['info'] == ['Name: ' + r['t-garter']['name'], 'Id: t-garter', 'Created: x'], r['t-garter']['info'])
check('only the plain-jersey spacing band missed and the knit intact: settled, with a note that gives the number', r['t-garter']['sim']['state'] == 'settled' and not r['t-garter']['sim']['failures'] and 'changed by 23.0 %.' in r['t-garter']['sim']['note'], r['t-garter']['sim'])
check('plain jersey itself, an unravelled piece and a changed interlooping stay failed, with their reasons', all(r[k]['sim']['state'] == 'failed' and r[k]['sim']['failures'] and not r[k]['sim']['note'] for k in ('t-jersey', 't-rib', 't-inter')), {k: r[k]['sim'] for k in ('t-jersey', 't-rib', 't-inter')})
s = c.get('/api/results/t-garter/state').json(); check('/state says the same as the list', s['state'] == 'settled' and s['note'] == r['t-garter']['sim']['note'] and s['failures'] == [] and c.get('/api/results/t-inter/state').json()['failures'][1].startswith('INTERLOOPING'), s)
check('yarn values: production = current, another friction = not current', r['t-garter']['physics']['current'] is True and r['t-old']['physics']['current'] is False and r['t-old']['physics']['mu'] == 0.2, r['t-old']['physics'])
W(g / 'strain' / 'wale' / 'report_summary.json', {}); check('the list (cached per folder) follows a new pull and a renamed model', r['t-garter']['tests'] == [] and rows()['t-garter']['tests'] == ['wale'] and c.post('/api/results/t-garter/rename', json=dict(name='G1')).status_code == 200 and rows()['t-garter']['name'] == 'G1')

# ---- saved tests: notes, labels, a fetched pull / biaxial folder itself
T = lambda rid: c.get('/api/results/%s/state' % rid).json()['tests']; w = g / 'strain' / 'wale'
W(w / 'report_summary.json', dict(two_phase=dict(nu_phase2_work=0.3))); u = T('t-garter')['uniaxial']['wale']; check('no source_gate.json, no deliverables: no note, no label; a missing window count stays null', u['source_note'] is None and u['strength_status'] is None and u['two_phase']['phase2_points_under_cap'] is None, u)
W(w / 'source_gate.json', dict(ok=True, reasons=[], accepted=False)); check('source passed: no note', T('t-garter')['uniaxial']['wale']['source_note'] is None)
W(w / 'source_gate.json', dict(ok=False, accepted=True, reasons=['state.json says failed: ' + '; '.join((band % x)[:120] for x in (('wale', 26.8), ('course', 14.9)))])); n = T('t-garter')['uniaxial']['wale']['source_note']
check('accepted source: one plain line with the numbers', n == 'Note: this fabric missed the spacing check for plain jersey (median interior wale spacing (x) changed by 26.8 %; median interior course spacing (x) changed by 14.9 %); the pull was accepted on record.', n)
W(w / 'source_gate.json', dict(ok=False, accepted=True, reasons=['cut-side unravel (strict mean) 3.56 loop lengths > 1.0'])); n = T('t-garter')['uniaxial']['wale']['source_note']; check('another failed check is not called the spacing check', n.startswith('Note: this fabric failed a check of its relaxation (cut-side unravel') and 'accepted on record' in n, n)
(w / 'SOURCE_PULL.txt').write_text('pb-x'); (g / 'deliverables').mkdir(); (g / 'deliverables' / 'break_force.csv').write_text('folder,direction,strength_status\npb-y,wale,valid\npb-x,wale,jaw break: not a fabric strength\n')
check('the break-site label of deliverables.py reaches the page', T('t-garter')['uniaxial']['wale']['strength_status'] == 'jaw break: not a fabric strength')
p = fabric('pb-g', G); W(p / 'stretch_summary.json', dict(direction='wale', finished='x', break_strain=0.0625)); W(p / 'report_summary.json', dict(strength=dict(first_break_force_N=5.0, width_nominal_mm=10.0)))
u = T('pb-g')['uniaxial']; check('a fetched pull folder shows its own result (it said "not run yet")', list(u) == ['wale'] and u['wale']['first_break_N_per_cm'] == 5.0 and u['wale']['break_strain'] == 0.0625, u)
b = fabric('bx-g', G); W(b / 'kaggle.json', dict(jobs=[dict(name='s', script='stretch')])); W(b / 'biaxial_summary.json', dict(first_break=dict(step=1), finished='x')); W(b / 'biaxial_strips.json', dict(finished='x')); (b / 'biaxial_strips.csv').write_text('e,R_x,R_y,R_mean,error,ok\n0.02,-0.2,-0.2,-0.2,0.01,1\n'); W(b / 'source_gate.json', dict(ok=False, accepted=True, reasons=['state.json says failed']))
B = T('bx-g')['biaxial'] or {}; check('a fetched biaxial folder shows its own result and is named as a biaxial test', B.get('R_x', {}).get('median') == -0.2 and B['source_note'].startswith('Note:') and rows()['bx-g']['name'] == 'Biaxial test: bx-g', B)

# ---- legends
_, lg = runview.colour_values('fabric', np.zeros(5), False, 98.0); check('an all-zero field (the baseline) has a +-1 % legend centred on "as built", not +-1e-12', lg['vmax'] == 0.01 and lg['ticks'][1] == 0 and lg['centre_label'] == 'as built', lg)
ih = open(os.path.join(ROOT, 'webui', 'index.html'), encoding='utf8').read(); check('the page colours: yarn length change per loop (migration), fabric strain, yarn axial strain', "{ stitch: 'stitch', loop: 'migration', strain: 'fabric', axial: 'strain' }" in ih and all('id="%s"' % x in ih for x in ('bColLoop', 'bColStrain', 'bColAxial')))

# ---- cancel
killed, kag = [], []; main._kill_group = lambda pid, hard=False, start_ticks=None: killed.append(pid); sys.modules['yarn_kaggle'] = types.SimpleNamespace(cancel=lambda f, log=None: kag.append(Path(f).name))
class P:          # a live job of this service
    pid = 11
    def __init__(s): s.live = True
    def poll(s): return None if s.live else 0
    def wait(s, timeout=None): s.live = False
i = tmp / 't-inter'; before = (i / 'state.json').read_text(), (i / 'meta.json').read_text()
W(i / 'kaggle.json', dict(state='error')); W(i / 'strain' / 'course' / 'kaggle.json', dict(state='running'))
seen = []; real = main.subprocess.Popen; main.subprocess.Popen = lambda cmd, **kw: (seen.append(cmd), P())[1]; main._any_running = lambda: False; main._heavy_job = lambda: ''
r = c.post('/api/results/t-inter/stretch', json=dict(directions='course')); main.subprocess.Popen = real
check('job.json says that the job is a pull; /state gives it to the page', r.status_code == 200 and json.loads((i / 'job.json').read_text())['pull'] == 'course' and c.get('/api/results/t-inter/state').json()['pull'] == 'course', r.text)
r = c.post('/api/results/t-inter/cancel'); check('cancelled pull: job and its Kaggle session stopped, the fold\'s own kernel left alone', r.status_code == 200 and killed == [11] and kag == ['course'], (r.text, killed, kag))
check('cancelled pull: state.json (failed checks) and meta.json unchanged, the cancel is recorded in job.json', before == ((i / 'state.json').read_text(), (i / 'meta.json').read_text()) and json.loads((i / 'job.json').read_text())['cancelled'])
import stretch_test as st; check('stretch_test.source_gate still refuses that fabric', st.source_gate(str(i))[0] is False)
killed.clear(); kag.clear(); orphan = {'on': True}; main.JOBS.clear(); main._orphan = lambda d: dict(pid=22, start_ticks='1') if orphan['on'] and Path(d).name == 't-fold' else None
f = fabric('t-fold', R, simulations=[dict(status='running')]); W(f / 'state.json', dict(state='relaxing')); W(f / 'job.json', dict(pid=22, start_ticks='1', pull='')); W(f / 'kaggle.json', dict(state='running')); W(f / 'strain' / 'biaxial' / 'y-h' / 'kaggle.json', dict(state='queued')); W(f / 'strain' / 'wale' / 'kaggle.json', dict(state='fetched'))
r = c.post('/api/results/t-fold/cancel'); s = json.loads((f / 'state.json').read_text())
check('job from before a restart of the service: killed by its recorded pid, the Kaggle sessions of the fold and the pulls deleted (a fetched one left)', r.status_code == 200 and killed == [22] and kag == ['t-fold', 'y-h'], (r.text, killed, kag))
check('a cancelled FOLD is marked cancelled (state.json, last simulation), so it is not resumed by itself after a reboot', s['state'] == 'cancelled' and json.loads((f / 'meta.json').read_text())['simulations'][-1]['status'] == 'cancelled', s)
orphan['on'] = False; check('nothing running: 409', c.post('/api/results/t-fold/cancel').status_code == 409)

# ---- New -> Build: a folder still open in another request must not leave the page on "building"; a diverged shell run (NaN metrics) still opens
class Q:
    returncode = 0
    def wait(s): pass
    def poll(s): return 0
t_ = tmp / '.build-b1'; W(t_ / 'meta.json', {}); main.BUILD.update(proc=Q(), id='b1', name='b', tmp=t_, done=None, error=''); a = c.get('/api/build/status').json()['running']
tries = []; ren, slp = main.os.rename, main.time.sleep; main.time.sleep = lambda s: None; main.os.rename = lambda x, y: tries.append(1) or (_ for _ in ()).throw(PermissionError(5, 'in use')) if len(tries) < 2 else ren(x, y)
main._build_watch(Q(), t_, 'b1'); main.os.rename = ren; main.time.sleep = slp; r = c.get('/api/build/status').json()
check('build: "running" until the folder is in the list, the move is tried again when a file is open', a is True and len(tries) == 2 and r['running'] is False and r['done'] is True and (tmp / 'b1' / 'meta.json').exists(), (a, tries, r))
main.shellsim.DIR = tmp / 'shell'; sd = main.shellsim.DIR / '20261222-000000'; W(sd / 'request.json', dict(name='s', settings={})); (sd / 'metrics.json').write_text('{"fold_kx": NaN, "solver_seconds": 1.0}')
r = c.get('/api/shellsim/20261222-000000'); check('a shell run with NaN metrics: 200, null', r.status_code == 200 and r.json()['metrics']['fold_kx'] is None, r.text[:200])
u_ = fabric('t-unsettled', G); W(u_ / 'strain' / 'wale' / 'stretch_summary.json', dict(direction='wale', rows=[dict(eps_grip=0.0, converged=True)] + [dict(eps_grip=.1*k, converged=k > 3, force_imbalance_N=0.0) for k in range(1, 6)])); W(u_ / 'strain' / 'wale' / 'report_summary.json', {})
tr = [x for x in c.get('/api/results/t-unsettled/state').json()['trust'] if x[1].startswith('Wale pull')]; check('a pull with most steps unsettled is NOT RELIABLE and decides no sign', tr and tr[0][0] == 'bad' and 'does not decide' in tr[0][1], tr)
kgl = []
for n in ('t-garter', 't-inter'): W(tmp / n / 'job_request.json', dict(where='kaggle_cpu')); W(tmp / n / 'kaggle.json', dict(state='job failed (exit 2)')); kgl.append(c.get('/api/results/%s/state' % n).json()['kaggle']['state'])
check('a Kaggle fold that misses only the spacing yardstick is not called failed; a damaged one still is', kgl == ['fetched', 'job failed (exit 2)'], kgl)
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
