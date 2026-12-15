"""scripts/tools/measure_relaxation.py (2026-12-15): A/L^2 of a known flat grid of courses, unchanged by a rigid turn and by an in-plane loop wiggle.
Run: python tests/test_measure_relaxation.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
from measure_relaxation import area_ratio

nc, ns, w, c, L, per = 12, 10, 1.3, 0.9, 4.0, 40
u = np.linspace(0, ns*w, ns*per + 1)
X = np.concatenate([np.c_[u, k*c + np.zeros_like(u), 0*u] for k in range(nc)]); crs = np.repeat(np.arange(nc), len(u))
for Y in (X, X @ np.linalg.qr(np.random.default_rng(0).normal(size=(3, 3)))[0].T + [5, -2, 7]):          # flat, then turned and moved rigidly
    w_, c_, r = area_ratio(Y, crs, nc, ns, L)
    assert abs(w_ - w) < 1e-9 and abs(c_ - c) < 1e-9 and abs(r - w*c/L**2) < 1e-12, (w_, c_, r)
# a loop-like wiggle across the course (period = one stitch) moves the 1/4, 3/4 points by at most the sampling step: w within 1 %
Xw = X.copy(); Xw[:, 1] += 0.3*np.sin(2*np.pi*Xw[:, 0]/w)
assert abs(area_ratio(Xw, crs, nc, ns, L)[0]/w - 1) < 0.01
# surface measure: the same flat grid, then courses run back and forth, then the sheet rolled into a half tube (an isometry): w, c unchanged
from measure_relaxation import area_ratio_surface
Xb = np.concatenate([np.c_[u if k % 2 == 0 else u[::-1], k*c + 0*u, 0*u] for k in range(nc)])
rr = ns*w/np.pi; Xr = np.c_[rr*np.sin(Xb[:, 0]/rr), Xb[:, 1], rr*(1 - np.cos(Xb[:, 0]/rr))]
for per in (1, 2):
    for Y in (X, Xb, Xr):
        w_, c_, r = area_ratio_surface(Y, crs, nc, ns, L, per)
        assert abs(w_/w - 1) < 0.03 and abs(c_/c - 1) < 1e-3, (per, w_, c_)          # rolled (0.31 rad per stitch): chord and inward loop centre each ~1 % short; c: window-edge points of reversed courses
# per 2 removes a knit / purl zigzag through the thickness (1 x 1 rib: alternate wales on opposite faces), per 1 does not
Xz = X.copy(); Xz[:, 2] += 0.4*np.sign(np.sin(np.pi*(Xz[:, 0]/w)))
assert abs(area_ratio_surface(Xz, crs, nc, ns, L, 2)[0]/w - 1) < 0.01 and area_ratio_surface(Xz, crs, nc, ns, L, 1)[0] > 1.03*w
assert area_ratio(Xr, crs, nc, ns, L)[0] < 0.92*w          # the plan measure is fooled by the roll (half tube: chord / arc 0.90)
print('measure_relaxation OK')
