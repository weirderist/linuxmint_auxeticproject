"""Smoothed remembered curvature (2026-12-07, relax_solver.baseline_curvature with Params.ref_smooth): a dip shorter than the yarn is removed, the loop arc stays, 0 = unchanged.
Run: python tests/test_yarn_ref_smooth.py"""
import os, sys
from types import SimpleNamespace as NS
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv

R = 1.0; t = np.linspace(0, np.pi, 121); rad = 10.0                     # a loop arc of radius 10 R, points 0.26 R apart
X = np.c_[rad*np.cos(t), rad*np.sin(t), np.zeros_like(t)]
X[55:66, 1] -= 0.6*np.sin(np.linspace(0, np.pi, 11))                   # a dip about 2.6 R long at the crown (the build artefact)
def kb0(sm):
    sim = NS(yarns=[NS(X=X.copy(), l0=np.linalg.norm(np.diff(X, axis=0), axis=1), s=None)], R=R, params=NS(ref_scale=1.0, curl=0.0, ref_smooth=sm))
    return sv.baseline_curvature(sim, sv.pack(sim)[2]), sv.pack(sim)[4]
raw, lb = kb0(0.0); sm, _ = kb0(1.5)
k_raw = np.linalg.norm(raw, axis=1)/lb; k_sm = np.linalg.norm(sm, axis=1)/lb
crown, arc = slice(50, 70), slice(15, 35)
assert k_raw[crown].max() > 3/rad and k_sm[crown].max() < 1.6/rad, (k_raw[crown].max(), k_sm[crown].max())               # the dip's sharp curvature is gone
assert abs(np.median(k_sm[arc]) - 1/rad) < 0.05/rad, np.median(k_sm[arc])                                                 # the loop arc keeps its curvature
print('ALL OK')
