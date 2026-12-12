"""sim_suite (2026-12-08): the infinite view of a periodic tile (repeat, loop length per loop, fabric strain = the tile's size change), fabric_strain's self-check, and the page's move of a
previous run into history/ (nothing deleted). Run: python tests/test_sim_suite.py"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model'); sys.path.insert(0, YM)
import sim_suite as ss

assert subprocess.run([sys.executable, os.path.join(YM, 'fabric_strain.py')], capture_output=True, text=True).stdout.strip().endswith('ALL OK')
W, C, R, nt = 1.6, 1.2, 0.13, 3
with tempfile.TemporaryDirectory() as d:
    json.dump(dict(matrix=[[1, 1], [1, 1]], W=W, C=C, R=R, tiles=nt, name='t'), open(os.path.join(d, 'meta.json'), 'w'))
    out = os.path.join(d, 'infinite'); os.makedirs(out)
    x = np.linspace(0.3, 0.3 + 2 * W, 41)[:-1]                                     # one tile course: 2 loops of W, starting mid-loop as a tile cut does
    B = np.vstack([np.c_[x, np.full(40, k * C + 0.5), 0.1 * np.sin(8 * x)] for k in range(2)]); q = np.array([0.0, -0.10, 0.0])
    X = B * [1.0, 0.9, 1.0]                                                          # relaxed: 10 % shorter along the wales, lengths along the course kept
    np.savez(os.path.join(out, 'tile_state.npz'), X=X, X_built=B, off=np.array([0, 40, 80]), Lx=2 * W, Ly=2 * C, q=q)
    ss.infinite_view(d, out)
    A = np.loadtxt(os.path.join(out, 'relaxed_axis.csv'), delimiter=',', skiprows=1); z = dict(np.load(os.path.join(out, 'colour_values.npz')))          # a copy: an open npz would block the temp-folder cleanup on Windows
    assert len(A) == 2 * nt * (40 * nt + 1) and len(np.unique(A[:, 0])) == 2 * nt and len(z['loop']) == len(A) and os.path.exists(os.path.join(out, 'relaxed_tube.bin'))          # one closed yarn per row
    for c in np.unique(A[:, 0]):
        sg = np.linalg.norm(np.diff(A[A[:, 0] == c, 1:], axis=0), axis=1); assert sg.max() < 1.5 * np.median(sg), (c, sg.max(), np.median(sg))          # no gap at the copy seams
    assert abs(A[:, 1].min()) < 0.1 * W                                                                                   # turned to start at a loop boundary, at the baseline origin
    assert np.allclose(z['loop'], 1.0, atol=0.02), (z['loop'].min(), z['loop'].max())
    assert np.allclose(np.nanmedian(z['fabric']), -0.10, atol=0.01), np.nanmedian(z['fabric'])

    sys.path.insert(0, os.path.join(HERE, '..', 'webui')); os.environ.setdefault('AUX_AUTORESUME', '0'); import main
    p = Path(d); (p / 'relaxed_axis.csv').write_text('x'); (p / 'strain').mkdir(); (p / 'strain' / 'a.txt').write_text('y'); (p / 'suite.json').write_text('{}')
    h = main._archive_previous(p)
    assert h and (h / 'relaxed_axis.csv').read_text() == 'x' and (h / 'strain' / 'a.txt').exists() and (h / 'infinite' / 'tile_state.npz').exists()
    assert not (p / 'relaxed_axis.csv').exists() and (p / 'meta.json').exists() and main._archive_previous(p) is None
# 2026-12-12: a pull is done only when stretch_test wrote 'finished'; a started one (checkpoint) is resumed; stretch_curve.csv alone means nothing
with tempfile.TemporaryDirectory() as d:
    assert ss.pull_state(d) == 'new'
    open(os.path.join(d, 'stretch_curve.csv'), 'w').write('x'); json.dump(dict(direction='course'), open(os.path.join(d, 'stretch_summary.json'), 'w'))
    assert ss.pull_state(d) == 'new'
    open(os.path.join(d, 'stretch_state.pkl'), 'wb').write(b'x'); assert ss.pull_state(d) == 'resume'
    json.dump(dict(direction='course', finished='2026-12-12T23:00:00'), open(os.path.join(d, 'stretch_summary.json'), 'w')); assert ss.pull_state(d) == 'done'
print('ALL OK')
