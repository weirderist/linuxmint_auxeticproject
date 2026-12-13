"""boundary_drive.py (claude2 sandbox, 2026-12-13): the crease drive |cos 2a| of the axis-aligned shell saddle at knit/purl boundaries.
Vertical stripes (rib-like) and horizontal stripes (garter-like) are fully driven (1); stripes at 45 deg in mm are not driven (0); a 1-wale-per-course
diagonal on a non-square stitch (C/W 0.72) gets |cos 2a| = |cos 2(atan(W/C))| ~ 0.31. Run: python tests/test_boundary_drive.py"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'tools'))
import boundary_drive as bd

n = 24
rib = [[1 if (i // 4) % 2 == 0 else 2 for i in range(n)] for j in range(n)]
garter = [[1 if (j // 4) % 2 == 0 else 2 for i in range(n)] for j in range(n)]
diag = [[1 if ((i - j) // 6) % 2 == 0 else 2 for i in range(n)] for j in range(n)]          # band shifted 1 wale per course
r = bd.drive(rib, 1.0, 1.0); assert abs(r['mean_abs_cos2a'] - 1.0) < 1e-6, r
r = bd.drive(garter, 1.0, 1.0); assert abs(r['mean_abs_cos2a'] - 1.0) < 1e-6, r
r = bd.drive(diag, 1.0, 1.0)                                                                   # 45 deg in mm: pure twist, no crease drive
assert abs(r['median_normal_angle_deg'] - 45.0) < 1e-6 and r['mean_abs_cos2a'] < 0.12, r       # measured 0.090: the cells at the piece's border ('nearest' padding) bias the gradient
W, C = 1.5875, 1.1545; expect = abs(np.cos(2*np.arctan2(W, C)))                               # normal of a 1-wale-per-course boundary: angle atan(W/C) from x
r = bd.drive(diag, W, C); assert abs(r['mean_abs_cos2a'] - expect) < 0.1, (r, expect)
d0 = r['mean_abs_cos2a']
# orthotropic / unequal curl: r vanishes at tan^2 a* = -M0x / M0y, and the defaults reproduce |cos 2a| exactly
a = np.linspace(0, np.pi/2, 91); assert np.allclose(bd.rel_drive(a), np.abs(np.cos(2*a)))
for kw in (dict(kx=-1.0, ky=0.5), dict(D22=2.0), dict(kx=-1.0, ky=1.0, D11=1.0, D22=0.5, D12=0.3)):
    z = np.radians(bd.zero_angle_deg(**kw)); assert bd.rel_drive(z, **kw) < 1e-12 and abs(z - np.pi/4) > np.radians(3), (kw, np.degrees(z))
assert bd.zero_angle_deg(kx=-1.0, ky=-0.5) is None                                              # same-sign curl: no zero-drive angle
# margin: dropping boundary cells within 2 cells of the piece's border removes the padding bias of the 45-deg diagonal; margin 0 = old behaviour
r = bd.drive(diag, 1.0, 1.0, margin=2); assert r['mean_abs_cos2a'] < 0.03 and abs(r['median_normal_angle_deg'] - 45.0) < 1e-6, r   # measured 0.00099 (margin 0: 0.090)
assert bd.drive(diag, 1.0, 1.0, margin=0) == bd.drive(diag, 1.0, 1.0) and bd.drive(diag, W, C, margin=0) == bd.drive(diag, W, C)
r = {'mean_abs_cos2a': d0}
print('test_boundary_drive: ALL OK (rib 1, garter 1, 45-deg diagonal ~0, 1-wale-per-course diagonal at C/W 0.72: %.3f, expected %.3f)' % (r['mean_abs_cos2a'], expect))
