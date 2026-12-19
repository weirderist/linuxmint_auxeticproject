"""Poisson's Ratio button and the saved test results in /state (K S8 19 Dec): POST /api/results/<id>/poisson needs relaxed_axis.csv + fab_axis.csv + meta.json (422 otherwise),
runs scripts/tools/fold_poisson.py (pure geometry, no solver) and writes fold_poisson.json; GET /state carries tests.poisson and tests.uniaxial (strain/<dir>/report_summary.json);
the Uniaxial Test default is clamp_flat 0. Copies three files of webui/results/t-rib-12-pn into a temp results folder. No job starts. Run: python tests/test_poisson_api.py"""
import json, os, shutil, sys, tempfile
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['AUX_AUTORESUME'] = '0'
sys.path.insert(0, os.path.join(ROOT, 'webui')); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
from fastapi.testclient import TestClient
import main
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)

tmp = Path(tempfile.mkdtemp(prefix='poissonapi_')); main.RESULTS = tmp
d = tmp / 'm1'; d.mkdir(); (d / 'meta.json').write_text(json.dumps(dict(name='m', R=0.1, structure=dict(units='mm'))))
c = TestClient(main.app)
check('no folded fabric yet: 422', c.post('/api/results/m1/poisson').status_code == 422)
check('state without tests: poisson None, no uniaxial entry, no biaxial / two-phase (S8 19 Dec)', c.get('/api/results/m1/state').json()['tests'] == {'poisson': None, 'uniaxial': {}, 'biaxial': None, 'two_phase': None})
check('Uniaxial Test default: clamps held as folded (clamp_flat 0)', main.StretchBody().clamp_flat == 0)
src = Path(ROOT) / 'webui' / 'results' / 't-rib-12-pn'
if not (src / 'relaxed_axis.csv').exists(): print('SKIP  fixture webui/results/t-rib-12-pn missing')
else:
    for f in ('relaxed_axis.csv', 'fab_axis.csv', 'meta.json'): shutil.copy(src / f, d / f)
    r = c.post('/api/results/m1/poisson'); j = r.json() if r.status_code == 200 else {}
    check('poisson: 200 with surface.nu_x / nu_y / nu_area, folded and full lengths', r.status_code == 200 and all(k in j['surface'] for k in ('nu_x', 'nu_y', 'nu_area')) and j['x']['full_mm'] > 0 and j['area']['folded_mm2'] > 0, r.text[:300])
    check('1 x 1 rib: unfolding never gives a positive ratio (nu_x <= 0 or undefined)', j['surface']['nu_x'] is None or j['surface']['nu_x'] <= 0, j['surface'])
    check('fold_poisson.json written', (d / 'fold_poisson.json').exists())
    t = c.get('/api/results/m1/state').json()['tests']
    check('state carries tests.poisson', t['poisson'] and t['poisson']['surface']['nu_x'] == j['surface']['nu_x'] and t['uniaxial'] == {})
    w = d / 'strain' / 'wale'; w.mkdir(parents=True)
    (w / 'stretch_summary.json').write_text(json.dumps(dict(finished='2026-12-18T16:31:29')))
    (w / 'report_summary.json').write_text(json.dumps(dict(nu_singal_fit=0.2, centre_line=dict(nu=0.4), strength=dict(width_nominal_mm=10.0, first_break_force_N=30.0, peak_force_N=40.0), first_break=dict(eps_grip=2.5))))
    (d / 'strain' / 'course').mkdir(); (d / 'strain' / 'course' / 'report_summary.json').write_text('not json')          # unreadable: skipped, /state still answers
    r = c.get('/api/results/m1/state'); u = r.json()['tests']['uniaxial']
    check('state carries tests.uniaxial for the wale pull (N/cm computed from the width), skips the unreadable course one',
          r.status_code == 200 and list(u) == ['wale'] and u['wale']['first_break_N_per_cm'] == 30.0 and u['wale']['peak_N_per_cm'] == 40.0 and u['wale']['nu_centre'] == 0.4 and u['wale']['grip_strain_at_break'] == 2.5 and u['wale']['finished'], u)
    main._alive = lambda rid: True
    check('refused (409) while this result is being simulated', c.post('/api/results/m1/poisson').status_code == 409)
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
