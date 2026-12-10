"""Split yarn set (2026-12-09, T1; relax_solver.baseline_curvature with Params.ref_inplane): the in-plane part of the loop curvature (binormal along the flat
build's normal z) takes ref_inplane, the out-of-plane part (binormal in x-y: the yarn passing over / under the crossing yarn) takes ref_scale. ref_inplane None
must give exactly the single set used before. Run: python tests/test_yarn_set_split.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv, relax_state as rs

# one yarn with both kinds of curvature: an in-plane loop outline (x-y) plus an out-of-plane crimp (z)
n = 60; t = np.linspace(0.0, 2*np.pi, n)
X = np.c_[t + 0.6*np.sin(t), 0.8*(1 - np.cos(t)), 0.3*np.sin(2*t)]
def kb0(ref_scale, ref_inplane):
    s = type('S', (), {})(); s.yarns = [rs.Yarn(0, X.copy(), np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.ones(n, bool), None)]
    s.params = rs.Params(ref_scale=ref_scale, ref_inplane=ref_inplane); s.R = 0.1
    return sv.baseline_curvature(s, sv.pack(s)[2])
kb_full = kb0(1.0, None)
assert np.abs(kb_full[:, 2]).max() > 0.05 and np.abs(kb_full[:, :2]).max() > 0.05, 'the test yarn must bend both in and out of plane'

a = kb0(0.4, None); assert np.allclose(a, 0.4*kb_full, atol=1e-14), 'ref_inplane None = the single set (unchanged behaviour)'
b = kb0(0.4, 0.4); assert np.allclose(b, a, atol=1e-14), 'equal parts = the single set'
c = kb0(0.4, 0.95)
assert np.allclose(c[:, 2], 0.95*kb_full[:, 2], atol=1e-14), 'in-plane part (z component of the binormal) takes ref_inplane'
assert np.allclose(c[:, :2], 0.4*kb_full[:, :2], atol=1e-14), 'out-of-plane part (x-y components) takes ref_scale'
d = kb0(0.0, 1.0); assert np.allclose(d[:, :2], 0.0) and np.allclose(d[:, 2], kb_full[:, 2]), 'extremes'
print('ALL OK (split set: z part x ref_inplane, x-y part x ref_scale; None = single set)')
