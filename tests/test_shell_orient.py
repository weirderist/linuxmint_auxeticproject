"""test_shell_orient.py - the opt-in boundary-oriented rest curvature of shell_sim (orient=, 2026-12-13; REPORT_NOTES 6.27). Run from the repository root:
venv/Scripts/python tests/test_shell_orient.py
Checks: (1) rest_tensor without th is the old diagonal tensor, th = 0 gives the same, th = pi/2 swaps kx and ky (a saddle turned by 90 degrees);
(2) orient_angles: across a vertical knit/purl boundary the normal points along x (angle 0 or pi), across a horizontal one along y (+-pi/2), and far
from any boundary the angle is 0; (3) fold(orient=...) with bending='hinge' is refused; (4) a tiny fold with orient=None equals the default call."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'shell_model'))
import numpy as np
import shell_sim as ss

W, C = 1.4, 1.2
M = [[1]*4 + [2]*4 for _ in range(8)]          # vertical boundary at x = 4 W
X0, tri, hin, sg, _ = ss.build(M, W, C, 1, (1, 1))
old = np.einsum('t,ab->tab', np.asarray(sg, float), np.diag([-0.5, 0.7]))
assert np.allclose(ss.rest_tensor(tri, sg, -0.5, 0.7), old) and np.allclose(ss.rest_tensor(tri, sg, -0.5, 0.7, 1.0, np.zeros(len(tri))), old)
sw = ss.rest_tensor(tri, sg, -0.5, 0.7, 1.0, np.full(len(tri), np.pi/2))
assert np.allclose(sw[:, 0, 0], 0.7*sg) and np.allclose(sw[:, 1, 1], -0.5*sg) and np.allclose(sw[:, 0, 1], 0.0)

c = X0[tri].mean(1)
th = ss.orient_angles(M, W, C, (1, 1), X0, tri, sigma=1.0, thresh=0.15)
nearv = np.abs(c[:, 0] - 4*W) < 0.6*W; far = (c[:, 0] < 1.0*W) | (c[:, 0] > 7.0*W)
assert np.allclose(np.cos(th[nearv])**2, 1.0, atol=1e-6), np.degrees(th[nearv])[:5]          # normal along x
assert np.allclose(th[far], 0.0), np.degrees(th[far])[:5]
Mh = [[1]*8 for _ in range(4)] + [[2]*8 for _ in range(4)]          # horizontal boundary at y = 4 C
Xh, trh, _, sgh, _ = ss.build(Mh, W, C, 1, (1, 1)); ch = Xh[trh].mean(1)
thh = ss.orient_angles(Mh, W, C, (1, 1), Xh, trh, sigma=1.0, thresh=0.15); nh = np.abs(ch[:, 1] - 4*C) < 0.6*C
assert np.allclose(np.sin(thh[nh])**2, 1.0, atol=1e-6), np.degrees(thh[nh])[:5]          # normal along y

try: ss.fold([[1, 2], [2, 1]], W, C, steps=1, maxiter=2, bending='hinge', orient=dict(sigma=1.0)); raise SystemExit('FAIL: hinge + orient accepted')
except ValueError: pass

kw = dict(kappa=0.3, steps=2, maxiter=10, bending='plate', verbose=False, seed=0)
a = ss.fold([[1, 2], [2, 1]], W, C, **kw)[1]; b = ss.fold([[1, 2], [2, 1]], W, C, orient=None, **kw)[1]
assert np.array_equal(np.asarray(a), np.asarray(b))
Xa = np.asarray(ss.fold([[1, 2], [2, 1]], W, C, **dict(kw, steps=3, maxiter=200))[1])          # init (session 2, stuck-fold test): a fold restarted from its own end state stays there
Xi = np.asarray(ss.fold([[1, 2], [2, 1]], W, C, init=Xa, **dict(kw, steps=1, maxiter=200))[1]); assert np.abs(Xi - Xa).max() < 0.05*np.ptp(Xa[..., 2]) + 1e-6, np.abs(Xi - Xa).max()
try: ss.fold([[1, 2], [2, 1]], W, C, init=np.zeros((3, 3)), **kw); raise SystemExit('FAIL: wrong init shape accepted')
except ValueError: pass
print('ALL OK')
