#!/usr/bin/env python3
"""scripts/yarn_model/width_split.py on synthetic sheets (2026-12-12): (1) a sheet folded in a zigzag ACROSS the pull that is pulled and opens its folds without
stretching its yarn: network part ~0, fold part > 0, nu < 0; (2) a flat sheet that narrows in plane: fold part 0, network part = the narrowing.
Run from the repository root: python tests/test_width_split.py"""
import json, os, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import width_split as W
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)

def sheet(states, n_s=41, n_t=81):
    """Folder with material coords on an n_s x n_t grid (s along the pull = x, t across = y) and one axis_grip file per (grip, f(s, t) -> xyz)."""
    d = tempfile.mkdtemp(prefix='widthsplit_'); s, t = np.meshgrid(np.linspace(0, 40, n_s), np.linspace(0, 40, n_t), indexing='ij'); s, t = s.ravel(), t.ravel()
    Pb = np.c_[s, t, 0*s]; ids = np.arange(len(s))
    np.savetxt(os.path.join(d, 'material_coords.csv'), np.c_[ids, Pb], delimiter=',', header='id,x,y,z', comments='')
    for g, f in states: np.savetxt(os.path.join(d, 'axis_grip%.3f.csv' % g), np.c_[ids, f(s, t)], delimiter=',', header='id,x,y,z', comments='')
    json.dump(dict(axis=0, pitch_long=1.0, pitch_trans=40/24, grip_rows=1.0, direction='course'), open(os.path.join(d, 'stretch_summary.json'), 'w')); return d

def zigzag(theta, stretch, period=40.0):          # one V across the sheet (24 bins per fold), as the tent fold across the Pattern 1 strip
    """Sheet folded across into V's: each facet (material length period/2) is tilted theta from the plane, so the contour is kept; x scaled by `stretch`."""
    def f(s, t):
        k, r = np.divmod(t, period); h = period/2; u = np.where(r < h, r, period - r)          # height coordinate along the facet from the valley
        return np.c_[stretch*s, (k*period + r)*np.cos(theta), u*np.sin(theta)]
    return f

d = sheet([(0.0, zigzag(1.0, 1.0)), (0.5, zigzag(0.5, 1.5))]); rec, rows = W.split(d); r = rows[-1]
check('folded sheet opening: network part ~0', abs(r['eps_S']) < 0.02, r['eps_S'])
check('folded sheet opening: fold part > 0 and close to the plan width change', r['eps_fold'] > 0.3 and abs(r['eps_fold'] - r['eps_W']) < 0.03, (r['eps_fold'], r['eps_W']))
check('folded sheet opening: auxetic (nu < 0)', r['nu'] < 0, r['nu'])
check('fold ratio across at step 0 ~ cos(1.0)', abs(rows[0]['fold_trans'] - np.cos(1.0)) < 0.05, rows[0]['fold_trans'])
d = sheet([(0.0, lambda s, t: np.c_[s, t, 0*s]), (0.5, lambda s, t: np.c_[1.5*s, 0.8*t, 0*s])]); rec, rows = W.split(d); r = rows[-1]
check('flat sheet narrowing: fold part 0, network = plan width = -20 %, nu = 0.4', abs(r['eps_fold']) < 1e-9 and abs(r['eps_S'] + 0.2) < 1e-6 and abs(r['nu'] - 0.4) < 1e-6, r)
# fold mode: courses along x (one row per course, wale pitch W = 1), course pitch C = 1 along y; the relaxed piece folded in V's across y (fold ratio cos 1.0)
d = tempfile.mkdtemp(prefix='widthfold_'); xs = np.linspace(0, 40, 161); ys = np.arange(41.0); f = zigzag(1.0, 1.0)
B = np.vstack([np.c_[np.full(len(xs), k), xs, np.full(len(xs), y), 0*xs] for k, y in enumerate(ys)])
R = np.vstack([np.c_[np.full(len(xs), k), f(xs, np.full(len(xs), y))] for k, y in enumerate(ys)])
for n, A in (('fab_axis.csv', B), ('relaxed_axis.csv', R)): np.savetxt(os.path.join(d, n), A, delimiter=',', header='course,x,y,z', comments='')
json.dump(dict(W=1.0, C=1.0), open(os.path.join(d, 'meta.json'), 'w')); fc, fw = W.fold_state(d)
check('fold mode: flat along the courses, folded along the wales (cos 1.0)', abs(fc - 1) < 1e-6 and abs(fw - np.cos(1.0)) < 0.05, (fc, fw))
t0, n0, n33 = W.miura_course(*W.LIU_C12W12[::-1])          # Liu's own C12-W12 ratios: along courses = cos g / cos t0, along wales = sin t0
check('miura_course reproduces Liu C12-W12: theta_0 0.62, -1.96, -1.10 at 0.33', abs(t0 - 0.62) < 1e-9 and abs(n0 + 1.962) < 2e-3 and abs(n33 + 1.095) < 5e-3, (t0, n0, n33))
print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
