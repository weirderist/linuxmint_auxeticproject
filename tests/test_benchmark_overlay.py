"""benchmark_overlay.py (2026-12-12): the model's nu from graphs_vs_force.csv, points with imbalance_ratio > 0.5 flagged as not equilibrated, the figure written.
Run: python tests/test_benchmark_overlay.py"""
import os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model'); sys.path.insert(0, YM)
import benchmark_overlay as bo
with tempfile.TemporaryDirectory() as d:
    open(os.path.join(d, 'graphs_vs_force.csv'), 'w').write('kind,eps_long,eps_trans,imbalance_ratio\nstep,0.0,0.0,\nstep,0.1,0.02,0.1\nstep,0.2,0.03,0.9\nfirst yarn break,0.25,0.03,\n')
    el, nu, et, eq = bo.model_series(d)
    assert np.allclose(el, [0, 0.1, 0.2, 0.25]) and np.allclose(nu[1:], [-0.2, -0.15, -0.12]) and eq.tolist() == [True, True, False, True], (nu, eq)
    out = os.path.join(d, 'fig.png'); bm = os.path.join(HERE, '..', 'data', 'benchmarks', 'hu2011_fig2d_course.csv')
    r = subprocess.run([sys.executable, os.path.join(YM, 'benchmark_overlay.py'), '--out', out, '--run', 'test=' + d, '--benchmark', bm], capture_output=True, text=True)
    assert r.returncode == 0 and os.path.getsize(out) > 1000, r.stderr[-800:]
print('ALL OK')
