"""scripts/tools/measure_curvature.py (2026-12-09): the Taubin circle fit returns the signed curvature of an arc, ~0 for a flat band, and the rigid turn is removed.
Run: python tests/test_measure_curvature.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
from measure_curvature import kasa, taubin, curvatures_from, loop_grid_from, iqr

assert kasa is taubin
t = np.linspace(-1.0, 1.0, 40); u = 3.4*np.sin(t); z = 3.4*(1 - np.cos(t))
assert abs(taubin(u, z) - 1/3.4) < 1e-9 and abs(taubin(u, -z) + 1/3.4) < 1e-9          # centre above (+z) = +, below = -; < 1 % (here exact)
for R in (0.8, 25.0):
    for sg in (1, -1):
        th = np.linspace(-0.4, 0.5, 30)/max(1, R/5); k = taubin(R*np.sin(th), sg*R*(1 - np.cos(th))); assert abs(k - sg/R)*R < 1e-3, (R, sg, k)
    k = taubin(R*np.sin(th) + 0.001*np.sin(7*th), R*(1 - np.cos(th))); assert abs(k*R - 1) < 0.05                   # a little noise stays close
span = 4.0; Rb = 1000*span; th = np.linspace(-0.5, 0.5, 25)*span/Rb; ub, zb = Rb*np.sin(th), Rb*(1 - np.cos(th))       # nearly straight arc
assert abs(taubin(ub, zb)*Rb - 1) < 0.01 and abs(taubin(ub, -zb)*Rb + 1) < 0.01
assert abs(taubin(np.linspace(0, 12, 40), np.full(40, 0.3))) < 1e-6                     # a straight line of loop centres reads ~0
assert abs(taubin(np.linspace(0, 12, 40), 0.2*np.linspace(0, 12, 40))) < 1e-6          # a tilted straight line too
assert np.isnan(taubin(u[:3], z[:3]))                                                     # too few points
assert abs(iqr([1, 2, 3, 4, 5]) - 2.0) < 1e-12


def piece(nr, nc, W, kx=0.0, ky=0.0):
    """Built flat axis (two vertices per loop) and a relaxed copy bent into a cylinder of curvature kx (along x) and ky (along y)."""
    rows = []
    for c in range(nr):
        for j in range(nc):
            for f in (0.0, 0.9): rows.append([c, (j + f)*W, c*W*0.8, 0.0])
    B = np.array(rows); A = B.copy(); x0, y0 = B[:, 1].mean(), B[:, 2].mean()
    A[:, 3] = 0.5*kx*(B[:, 1] - x0)**2 + 0.5*ky*(B[:, 2] - y0)**2
    return B, A


def rot(axis, deg):
    a = np.asarray(axis, float); a /= np.linalg.norm(a); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); r = np.radians(deg)
    return np.eye(3) + np.sin(r)*K + (1 - np.cos(r))*K @ K


W = 1.0; B, A = piece(14, 14, W)
(r0, _) = curvatures_from(B, A, W); assert all(abs(v) < 1e-6 for v in r0[:4]) and r0[4] < 1e-4        # a flat build reads ~0
B, A = piece(14, 14, W, kx=0.02, ky=-0.01); (r1, d1) = curvatures_from(B, A, W)
assert abs(r1[0] - 0.02) < 0.002 and abs(r1[2] + 0.01) < 0.001, r1                                     # the bend is recovered (parabola ~ circle at this size)
Rm = rot([1, 1, 0.3], 60); A2 = A.copy(); A2[:, 1:4] = A[:, 1:4] @ Rm.T + [5.0, -3.0, 2.0]          # same piece turned rigidly by 60 deg
(r2, d2) = curvatures_from(B, A2, W)
assert max(abs(r2[i] - r1[i]) for i in range(4)) < 1e-6, (r1, r2)                                      # rigid turn removed exactly
assert abs(r2[4] - r1[4] - 60) < 5 and min(d2['n_edge_x']) >= 3 and min(d2['n_edge_y']) >= 10
print('ALL OK')
