"""build_knit.write_obj(..., flatten_core) (2026-12-13, K: the soft layer must be visible): two straight yarns crossing with axes 1.4 R apart (soft layers overlap)
are drawn flattened to 0.7 R half-depth along the contact normal and keep R across it; axes 1.0 R apart stop at the core (0.68 R); apart by 3 R they stay
round; without flatten_core everything is round (the old drawing). Run: python tests/test_tube_flatten.py"""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import build_knit as bk
R = 1.0; t = np.linspace(-5, 5, 51); a = np.c_[t, 0*t, 0*t]
def ring(gap, core):
    b = np.c_[0*t, t, 0*t + gap]; d = tempfile.mkdtemp()
    nv, nf = bk.write_obj(os.path.join(d, 't.obj'), [a, b], R, 8, 't', flatten_core=core, decimate=False)
    V = np.fromfile(os.path.join(d, 't.bin'), dtype='<f4', offset=16, count=nv*3).reshape(-1, 3)
    A = V[:51*8].reshape(51, 8, 3); return np.ptp(A[25][:, 2]), np.ptp(A[25][:, 1]), np.ptp(A[0][:, 2])
z, y, zend = ring(1.4, None); assert abs(z - 2) < 1e-5 and abs(y - 2) < 1e-5, (z, y)          # old drawing: round
z, y, zend = ring(1.4, 0.68); assert abs(z - 1.4) < 1e-4 and abs(y - 2) < 1e-5 and abs(zend - 2) < 1e-5, (z, y, zend)          # pressed: 0.7 R each side, full width, round away from the contact
z, y, _ = ring(1.0, 0.68); assert abs(z - 1.36) < 1e-4, z          # deeper than the core: stops at the core 0.68 R
z, y, _ = ring(3.0, 0.68); assert abs(z - 2) < 1e-5, z          # no contact: round
print('ALL OK')
