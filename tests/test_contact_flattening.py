"""build_knit.contact_flattening (vectorised 2026-12-13): same normals and half-depths as the original per-point loop, on random wavy yarn curves.
Run: python tests/test_contact_flattening.py"""
import os, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import build_knit as bk

def reference(curves, Cs, R, core):          # the loop as it was before 2026-12-13
    pts = np.vstack(curves); cid = np.concatenate([np.full(len(c), k) for k, c in enumerate(curves)])
    arc = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] for c in curves]); tree = cKDTree(pts); out = []
    for k, C in enumerate(Cs):
        ac = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        nv = np.zeros((len(C), 3)); hd = np.full(len(C), float(R))
        for i, js in enumerate(tree.query_ball_point(C, 2*R)):
            js = [j for j in js if cid[j] != k or abs(arc[j] - ac[i]) > 3*R]
            if not js: continue
            dv = pts[js] - C[i]; dd = np.linalg.norm(dv, axis=1); m = int(np.argmin(dd))
            if dd[m] > 1e-12: nv[i] = dv[m]/dd[m]; hd[i] = max(core, 0.5*dd[m])
        out.append((nv, hd))
    return out

rng = np.random.default_rng(3); R = 0.2
t = np.linspace(0, 6, 400)
curves = [np.c_[t, 0.35*k + 0.15*np.sin(3*t + k), 0.1*np.cos(5*t + 2*k)] for k in range(6)]
curves.append(np.c_[0.3*np.cos(8*t) + 3, 0.5*t, 0.3*np.sin(8*t)])          # a tight coil: many same-yarn neighbours within 2R (the fallback path)
curves = [c + rng.normal(0, 0.005, c.shape) for c in curves]
Cs = [c[::3] for c in curves]
for (n1, h1), (n2, h2) in zip(bk.contact_flattening(curves, Cs, R, 0.69*R), reference(curves, Cs, R, 0.69*R)):
    assert np.allclose(n1, n2, atol=1e-12) and np.allclose(h1, h2, atol=1e-12), (np.abs(n1 - n2).max(), np.abs(h1 - h2).max())
print('ALL OK')
