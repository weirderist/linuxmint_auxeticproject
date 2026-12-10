"""stretch_report (2026-12-08): the cell fit recovers a known in-plane stretch, and the report runs end to end (maps, curve, cells csv). Run: python tests/test_stretch_report.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'yarn_model'))
import stretch_report as sr

rng = np.random.default_rng(0); P0 = np.c_[rng.uniform(0, 20, 6000), rng.uniform(0, 30, 6000), rng.uniform(-1, 1, 6000)]
P = P0*[1.1, 1.3, 1.0] + [0.5, -2.0, 0.3]                                       # wale (y) +30 %, course (x) +10 %, shifted
cs = sr.cells(P0, P, 1, 0, 2.0, 28.0, 2.0, 2.0)
assert len(cs) > 50 and max(abs(c['el'] - 0.3) for c in cs) < 1e-9 and max(abs(c['et'] - 0.1) for c in cs) < 1e-9, len(cs)
with tempfile.TemporaryDirectory() as d:
    for eg, Q in ((0.0, P0), (0.3, P)): np.savetxt(os.path.join(d, 'axis_grip%.3f.csv' % eg), np.c_[np.zeros(len(Q)), Q], delimiter=',', header='course,x,y,z', comments='')
    json.dump(dict(axis=1, direction='wale', grip_lo=2.0, grip_hi=28.0, pitch_long=1.0, pitch_trans=1.0, rows=[dict(eps_grip=0.0, eps_long=0.0, eps_trans=0.0, force_N=0.0, breaks=0), dict(eps_grip=0.3, eps_long=0.3, eps_trans=0.1, force_N=2.0, breaks=0), dict(eps_grip=0.31, eps_long=float('nan'), eps_trans=float('nan'), force_N=0.05, breaks=12)], torn_at_grip_strain=0.31), open(os.path.join(d, 'stretch_summary.json'), 'w'))
    subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'yarn_model', 'stretch_report.py'), d], check=True, capture_output=True)
    assert all(os.path.exists(os.path.join(d, f)) for f in ('nu_curve.png', 'graphs_vs_force.png', 'map_grip0.300.png', 'stretch_cells.csv')), os.listdir(d)
print('ALL OK')
