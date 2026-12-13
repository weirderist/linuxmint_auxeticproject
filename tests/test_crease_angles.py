"""crease_angles.py (2026-12-12): a sheet folded along one crease line (x = 4 W) at a known angle, opened in a later state: the boundary crease's dihedral
equals the fold angle, same-type neighbours stay at 0. Run: python tests/test_crease_angles.py"""
import json, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'yarn_model'))
import crease_angles as ca
W, C = 1.0, 1.0; nw, nc = 8, 4
M = [[1]*4 + [2]*4 for _ in range(nc)]          # knit / purl boundary between wale 3 and 4
xs, ys = np.meshgrid(np.linspace(0.05, nw*W - 0.05, 80), np.linspace(-0.45, (nc - 1)*C + 0.45, 40)); xs, ys = xs.ravel(), ys.ravel()
def folded(a):          # V-fold about the line x = 4: each half tilted by a/2 (dihedral between the two halves = a)
    h = xs - 4*W; t = np.radians(a/2); return np.c_[4*W + h*np.cos(t), ys, np.abs(h)*np.sin(t)]
with tempfile.TemporaryDirectory() as d:
    ids = np.arange(len(xs))
    np.savetxt(os.path.join(d, 'material_coords.csv'), np.c_[ids, xs, ys, 0*xs], delimiter=',', header='id,x,y,z', comments='')
    for g, a in (('0.000', 60.0), ('0.500', 20.0)): np.savetxt(os.path.join(d, 'axis_grip%s.csv' % g), np.c_[ids, folded(a)], delimiter=',', header='id,x,y,z', comments='')
    json.dump(dict(W=W, C=C, matrix=M), open(os.path.join(d, 'meta.json'), 'w')); json.dump(dict(axis=0), open(os.path.join(d, 'stretch_summary.json'), 'w'))
    T = {(r['creases'], r['where']): r for r in ca.crease_table(d, d, '0.500')}
    b = T[('across the pull', 'knit/purl boundary')]
    assert abs(b['start'] - 60) < 1 and abs(b['end'] - 20) < 1, b          # pull along x: the crease x = 4 runs across the pull
    s = T[('across the pull', 'same stitch type')]; assert s['start'] < 1 and s['end'] < 1, s
    assert all(r['start'] < 1 for k, r in T.items() if k[0] == 'along the pull'), T
    json.dump(dict(W=W, C=C, matrix=M[:2], tiles=2, courses=nc, stitches_per_course=nw), open(os.path.join(d, 'meta.json'), 'w'))          # tiled build: 2-course unit x 2 = the same piece
    T2 = {(r['creases'], r['where']): r for r in ca.crease_table(d, d, '0.500')}
    assert T2 == T, (T2, T)          # 2026-12-13: a tiled build was read as one repeat (fewer cells)
print('ALL OK')
