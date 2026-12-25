"""The simulator page as a judge meets it (S11 23 Dec 2026): one entry per final fabric with all its pulls (run ledger), a reason for every missing pull, wrong input refused with a reason. No job starts (stubs).
Run: python tests/test_page_final.py"""
import json, os, re, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; os.environ['AUX_AUTORESUME'] = '0'; sys.path.insert(0, str(ROOT / 'webui'))
from fastapi.testclient import TestClient
import main
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, '' if ok else info)); ok or bad.append(name)

tmp = Path(tempfile.mkdtemp(prefix='final_')); main.RESULTS = tmp; c = TestClient(main.app); W = lambda p, o: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(o)))
G = [[1, 1], [2, 2]]; X = lambda rid: c.get('/api/results/%s/state' % rid).json(); T = lambda rid: X(rid)['tests']; rows = lambda: {r['id']: r for r in c.get('/api/results').json()}
def fabric(rid, M):
    d = tmp / rid; W(d / 'meta.json', dict(name='shell target of shellrun', matrix=M, tiles=6, R=0.18, info=[], structure=dict(units='mm', ne=10.0, cpi=22.0, wpi=16.0))); W(d / 'state.json', dict(state='settled'))
    (d / 'relaxed_axis.csv').write_text('course,x,y,z\n'); (d / 'relaxed_tube.obj').write_text(''); return d

# ---- S11 23 Dec: a project fabric shows the final pulls of the run ledger, also those made from its flat-ended relaxation, and says why one is missing
main.LEDGER = tmp / 'v.csv'; main.LEDGER.write_text('pattern,use,note\nt-*,KEEP,\npb-*,KEEP,\nt-kn-12-m4,SUPERSEDED,\npb-kn-12-wale-m5-r40,REFERENCE,\npb-kn-12-course-m5,REFERENCE,\npb-u1-wale-m5,REFERENCE,\npb-u1-course-m5,RUNNING,\n')
for x in ('t-kn-12-m4', 't-kn-12-m5', 't-u1-m5', 't-u2-m5', '20261223-000000'): fabric(x, G)
f = fabric('t-kn-12-bc-m5', G); W(f / 'deliverables' / 'x', 1); (f / 'deliverables' / 'break_force.csv').write_text('folder,direction,strength_status\npb-kn-12-course-bc-m5,course,mixed: a lower bound\n')
def pull(rid, dr, N, bars=None, **k):
    p = fabric(rid, G); W(p / 'stretch_summary.json', dict(direction=dr, **k)); W(p / 'fold_summary.json', dict(bars=bars)); (p / 'nu_curve.png').write_bytes(b'png')
    if N: W(p / 'report_summary.json', dict(strength=dict(first_break_force_N=N))); (p / 'graphs_vs_force.csv').write_text('kind,force_tared_N\nstep,0\nfirst yarn break,%g\n' % N)
pull('pb-kn-12-wale-m3', 'wale', 1); pull('pb-kn-12-wale-m5', 'wale', 2); pull('pb-kn-12-wale-m5-r300', 'wale', 3); pull('pb-kn-12-wale-m5-r40', 'wale', 4); pull('pb-kn-12-course-bc-m5', 'course', 5, bars=dict(side='course')); pull('pb-kn-12-course-m5', 'course', 6)
pull('pb-u1-wale-m5', 'wale', None, refused='jaws overlap'); fabric('pb-u1-course-m5', G); r, s = rows(), c.get('/api/results/t-kn-12-m5/state').json(); U = s['tests']['uniaxial']
check('list: the newest KEEP relaxation is the final fabric; older ones, flat-ended ones and pulls are not; a model of the page is neither', [r[k]['final'] for k in ('t-kn-12-m5', 't-u1-m5', 't-kn-12-m4', 't-kn-12-bc-m5', 'pb-kn-12-wale-m5', '20261223-000000')] == [True, True, False, False, False, None] and r['t-kn-12-m5']['tests'] == ['wale', 'course'], {k: (v['final'], v['tests']) for k, v in r.items()})
check('both pulls on the one fabric: the 300-round run wins, never an older, a REFERENCE or a 40-round run; the flat-ended one brings its note and its break label', U['wale']['first_break_N'] == 3 and U['course']['first_break_N'] == 5 and U['course']['strength_status'] == 'mixed: a lower bound' and 'ends held flat' in U['course']['source_note'] and U['wale']['source_note'] is None, U)
check('graphs and images come from the same pulls', [(v['sub'], v['rows'][-1]['force_tared_N']) for v in s['stretch_sub']] == [('strain/wale', 3), ('strain/course', 5)] and c.get('/api/results/t-kn-12-m5/stretch-image', params=dict(p='nu_curve.png', s='strain/course')).status_code == 200, s['stretch_sub'])
q = X('t-u1-m5')['missing']; check('a missing pull says why: refused, still computed, never made', q == dict(wale='the clamps would overlap on this curled piece, so it could not be pulled.', course='still being computed; no result yet.') and X('t-u2-m5')['missing']['wale'] == 'no wale pull was made for this fabric.' and X('20261223-000000')['missing']['wale'] is None, q)
fabric('t-u1-bw-m5', G); check('... and is being repeated once a flat-ended relaxation exists', 'being repeated' in X('t-u1-m5')['missing']['wale'], X('t-u1-m5')['missing'])
L0 = main.LEDGER.read_text(); main.LEDGER.write_text(L0 + 't-u1-bw-m5,DEAD,\n'); check('... but not when that relaxation was unusable (surprise 5, wales)', 'could not be pulled' in X('t-u1-m5')['missing']['wale'], X('t-u1-m5')['missing']); main.LEDGER.write_text(L0)
w = tmp / 't-kn-12-m5' / 'strain' / 'wale'; W(w / 'stretch_summary.json', dict(direction='wale')); a = T('t-kn-12-m5')['uniaxial']['wale']['first_break_N']; W(w / 'report_summary.json', dict(strength=dict(first_break_force_N=9))); check('a pull made on this page replaces the final one only when its report is there', a == 3 and T('t-kn-12-m5')['uniaxial']['wale']['first_break_N'] == 9)
main.LEDGER = tmp / 'none.csv'; check('no ledger file: the folders alone, as before', all(v['final'] is None for v in rows().values()) and list(T('t-kn-12-m5')['uniaxial']) == ['wale'])

# ---- wrong input: refused with a reason before anything starts
def no_start(*a, **k): raise AssertionError('a build was started')
real, main.subprocess.Popen = main.subprocess.Popen, no_start; good = dict(name='x', matrix='1 2/2 1', ne=10, cpi=22, wpi=16); why = lambda **k: (lambda r: (r.status_code, r.json()['detail']))(c.post('/api/build', json=dict(good, **k)))
W_ = {k: why(**v) for k, v in dict(rows=dict(matrix='1 2/1'), sign=dict(matrix='1 3/1 1'), empty=dict(matrix=''), ne0=dict(ne=0), cpi0=dict(cpi=0), wpi=dict(wpi=500), none=dict(cpi=None), many=dict(tiles=13), twist=dict(tpi=0.5), twist2=dict(tpi=60), nan=dict(ne='NaN')).items()}; main.subprocess.Popen = real
check('bad matrix, unequal rows, zero or absurd count / TPI / CPI / WPI, an empty box, too many stitches', all(a == 422 for a, _ in W_.values()) and 'same length' in W_['rows'][1] and W_['cpi0'][1] == 'CPI: input should be greater than 4' and '676 stitches' in W_['many'][1] and 'twist multiplier' in W_['twist'][1] and 'twist multiplier' in W_['twist2'][1], W_)

ih = (ROOT / 'webui' / 'index.html').read_text(encoding='utf8')
check('the page: force axis from 0, maps after the first break are named so, the form names the wrong box, the Simulate form is closed on a finished fabric', all(x in ih for x in ('zero, x0: 0 }', '(AFTER the first yarn break)', 'i.reportValidity()', "setTab(rec.sim && rec.sim.has_relaxed ? 'resBox' : 'simBox')")) and all(re.search(r'id="%s"[^>]* required ' % x, ih) for x in ('nNe', 'nCpi', 'nWpi')))
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
