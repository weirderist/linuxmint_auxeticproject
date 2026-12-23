"""Drawn yarn (build_knit.smooth_coarse, K 23 Dec 2026): a yarn with one axis point per radius is drawn with small corners through the solver's own points; a finely sampled yarn is untouched;
the loop colours still find their yarn. Run: venv/Scripts/python tests/test_smooth_tube.py"""
import os, sys, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT / 'scripts' / 'yarn_model'), str(ROOT / 'webui')]
import build_knit as bk, runview as rv
R = 0.2; loop = lambda n: np.c_[0.5*np.cos(np.linspace(0, 5, n)), 0.5*np.sin(np.linspace(0, 5, n)), 0.1*np.linspace(0, 5, n)]          # corners of about 24 degrees, the largest seen in the relaxed garter
turn = lambda P: (lambda e: np.degrees(np.arccos(np.clip((e[1:]*e[:-1]).sum(1), -1, 1))))(np.diff(P, axis=0)/np.linalg.norm(np.diff(P, axis=0), axis=1)[:, None])
c, f = loop(13), loop(400); D = bk.decimate_curve(bk.smooth_coarse(c, R), R)
assert turn(c).max() > 20 and turn(D).max() < 13, (turn(c).max(), turn(D).max())
assert all(np.linalg.norm(bk.smooth_coarse(c, R) - p, axis=1).min() < 1e-12 for p in c), 'the drawn yarn must pass through every solver point'
assert abs(np.linalg.norm(D[:, :2], axis=1) - 0.5).max() < 0.05*R and np.array_equal(bk.smooth_coarse(f, R), f)
with tempfile.TemporaryDirectory() as d:          # two yarns, coloured by yarn: every vertex of the mesh must find a point of its own yarn
    Y = [c, c + [0, 0, 1.0]]; nv, nf = bk.write_obj(os.path.join(d, 't.obj'), Y, R, 8, 'x'); idx = rv.mesh_layout(Y, os.path.join(d, 't.bin'), nv, R); half = nv//2
    assert len(idx) == nv and (idx[:half] < len(c)).all() and (idx[half:] >= len(c)).all()
print('ALL OK')
