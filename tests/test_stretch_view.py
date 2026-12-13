#!/usr/bin/env python3
"""Stretch test to break on the Simulator page (2026-12-12, task 77 step 6): GET /api/results/<id>/state carries 'stretch' (rows of graphs_vs_force.csv, graph and map
image names, report notes) and GET /api/results/<id>/stretch-image serves only the report's own top-level PNGs. A temporary result folder only (main.RESULTS is
pointed at a temporary directory; AUX_AUTORESUME=0 and the TestClient is not entered, so no job starts). Run from the repository root: python tests/test_stretch_view.py"""
import json, os, sys, tempfile
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['AUX_AUTORESUME'] = '0'
sys.path.insert(0, os.path.join(ROOT, 'webui'))
from fastapi.testclient import TestClient
import main
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)

tmp = Path(tempfile.mkdtemp(prefix='stretchview_')); main.RESULTS = tmp
d = tmp / 'stretch-test1'; d.mkdir(); (d / 'meta.json').write_text(json.dumps(dict(name='t', R=0.1, structure=dict(units='mm'))))
c = TestClient(main.app)
check('no stretch report: stretch is None', c.get('/api/results/stretch-test1/state').json().get('stretch') is None)
(d / 'graphs_vs_force.csv').write_text('kind,eps_grip,force_N,force_imbalance_N,eps_long,eps_trans,eps_trans_3d,eps_trans_extent,z_range,max_yarn_strain,converged,stalled,force_tared_N,nu\n'
                                      'step,0.0,0.01,0,0.0,0.0,0,0,1,0.0002,False,False,0.0,\nstep,0.5,0.2,0,0.45,-0.02,0,0,1,0.0003,True,False,0.19,0.044\n')
png = b'\x89PNG\r\n\x1a\n' + b'0'*16
for n in ('graphs_vs_force.png', 'nu_curve.png', 'map_grip0.500.png', 'other.png'): (d / n).write_bytes(png)
(d / 'report_summary.json').write_text(json.dumps(dict(notes=['a note'], first_break=None, unfold=dict(tape_length_change=0.45))))
(d / 'stretch_summary.json').write_text(json.dumps(dict(direction='course')))
s = c.get('/api/results/stretch-test1/state').json().get('stretch')
check('stretch view: two rows, numbers parsed, empty nu is None', s and len(s['rows']) == 2 and s['rows'][1]['nu'] == 0.044 and s['rows'][0]['nu'] is None and s['rows'][1]['converged'] is True, s and s['rows'])
check('stretch view: every calculated column for the page table (force, imbalance, 3-D / extent strain, z range, stalled)', s and s['rows'][1]['force_N'] == 0.2 and s['rows'][1]['force_imbalance_N'] == 0 and s['rows'][1]['eps_trans_3d'] == 0 and s['rows'][1]['z_range'] == 1 and s['rows'][1]['stalled'] is False and s['rows'][1]['imbalance_ratio'] is None, s and s['rows'][1])
check('stretch view: graphs, maps, notes, direction', s and s['graphs'] == ['graphs_vs_force.png', 'nu_curve.png'] and s['maps'] == ['map_grip0.500.png'] and s['notes'] == ['a note'] and s['direction'] == 'course')
with open(d / 'graphs_vs_force.csv', 'a') as fh: fh.write('step,0.6,x,0,inf,-0.03,0,0,1,0.0003,False,False,0.25,nan' + chr(10))          # malformed / non-finite cells
r = c.get('/api/results/stretch-test1/state'); s2 = r.json().get('stretch') if r.status_code == 200 else None
check('malformed and non-finite cells: /state still 200, values None', s2 is not None and s2['rows'][2]['eps_long'] is None and s2['rows'][2]['nu'] is None and s2['rows'][2]['force_tared_N'] == 0.25, r.status_code)
g = lambda p: c.get('/api/results/stretch-test1/stretch-image', params={'p': p}).status_code
check('version (report time) for cache-busting image URLs, and an image URL with &v= is served', isinstance(s.get('version'), int) and c.get('/api/results/stretch-test1/stretch-image', params={'p': 'nu_curve.png', 'v': s.get('version')}).status_code == 200, s.get('version'))
check('images served: graphs and maps', g('graphs_vs_force.png') == 200 and g('nu_curve.png') == 200 and g('map_grip0.500.png') == 200)
check('other files refused (404): any other png, a path, a non-png', g('other.png') == 404 and g('../meta.json') == 404 and g('map_grip0.500.png/../x') == 404 and g('graphs_vs_force.csv') == 404)
w = d / 'strain' / 'wale'; w.mkdir(parents=True)          # 2026-12-12: the wale / course pulls of a Simulate run (sim_suite.py)
(w / 'graphs_vs_force.csv').write_text((d / 'graphs_vs_force.csv').read_text()); (w / 'nu_curve.png').write_bytes(png); (w / 'stretch_summary.json').write_text(json.dumps(dict(direction='wale')))
sub = c.get('/api/results/stretch-test1/state').json().get('stretch_sub')
check('Simulate pulls listed in stretch_sub with their sub-folder', sub and len(sub) == 1 and sub[0]['sub'] == 'strain/wale' and sub[0]['direction'] == 'wale' and sub[0]['graphs'] == ['nu_curve.png'], sub)
gs = lambda p, s: c.get('/api/results/stretch-test1/stretch-image', params={'p': p, 's': s}).status_code
check('sub-folder images served; other sub-folders refused', gs('nu_curve.png', 'strain/wale') == 200 and gs('nu_curve.png', 'strain/course') == 404 and gs('nu_curve.png', '..') == 404 and gs('nu_curve.png', 'strain') == 404)
k = tmp / 'stretch-push1'; k.mkdir(); (k / 'meta.json').write_text(json.dumps(dict(name='shell target of shellrun', R=0.1, structure=dict(units='mm'))))
(k / 'kaggle.json').write_text(json.dumps(dict(jobs=[dict(name='c1', script='stretch', args=[])])))
nm = {r['id']: r['name'] for r in c.get('/api/results').json()}
check('list names: stretch result and Kaggle stretch input copy', nm['stretch-test1'].startswith('Stretch test to break (course pull)') and nm['stretch-push1'].startswith('Stretch test sent to Kaggle'), nm)
check('unknown result: 404', c.get('/api/results/nothere/stretch-image', params={'p': 'nu_curve.png'}).status_code == 404)
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
