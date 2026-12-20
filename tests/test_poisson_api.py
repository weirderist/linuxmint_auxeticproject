"""Saved test results in /state and the Uniaxial Test defaults (K S8 19 Dec; S9 20 Dec: the Unfolding Test button and POST /api/results/<id>/poisson are removed, tests carries only uniaxial and biaxial):
GET /state carries tests.uniaxial (strain/<dir>/report_summary.json) and tests.biaxial, no tests.poisson / tests.two_phase; the poisson endpoint is gone; the Uniaxial Test default is clamp_flat 0.
No job starts. Run: python tests/test_poisson_api.py"""
import json, os, sys, tempfile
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
check('the Unfolding Test endpoint is gone (404 / 405)', c.post('/api/results/m1/poisson').status_code in (404, 405) and c.get('/api/results/m1/two-phase-image').status_code == 404)
check('state without tests: no uniaxial entry, no biaxial; no poisson / two_phase keys', c.get('/api/results/m1/state').json()['tests'] == {'uniaxial': {}, 'biaxial': None})
check('Uniaxial Test default: clamps held as folded (clamp_flat 0)', main.StretchBody().clamp_flat == 0)
w = d / 'strain' / 'wale'; w.mkdir(parents=True)
(w / 'stretch_summary.json').write_text(json.dumps(dict(finished='2026-12-18T16:31:29')))
(w / 'report_summary.json').write_text(json.dumps(dict(nu_singal_fit=0.2, centre_line=dict(nu=0.4), strength=dict(width_nominal_mm=10.0, first_break_force_N=30.0, peak_force_N=40.0), first_break=dict(eps_grip=2.5))))
(d / 'strain' / 'course').mkdir(); (d / 'strain' / 'course' / 'report_summary.json').write_text('not json')          # unreadable: skipped, /state still answers
r = c.get('/api/results/m1/state'); u = r.json()['tests']['uniaxial']
check('state carries tests.uniaxial for the wale pull (N/cm computed from the width), skips the unreadable course one',
      r.status_code == 200 and list(u) == ['wale'] and u['wale']['first_break_N_per_cm'] == 30.0 and u['wale']['peak_N_per_cm'] == 40.0 and u['wale']['nu_centre'] == 0.4 and u['wale']['grip_strain_at_break'] == 2.5 and u['wale']['finished'], u)
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
