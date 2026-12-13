"""shell_run.curvatures (claude2 sandbox 2026-12-13): without 'kappa_xy_scale' the curvatures are bit-identical to the old expression; with [sx, sy] kx and
ky are scaled separately. No solver. Run: python tests/test_shell_kappa_xy.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'campaigns'))
import shell_run as sr

C = 25.4 / 22
for ks in (1.0, 0.7, 1.3):
    s = dict(kappa_scale=ks); old = (ks * (-sr.SHELL_KAPPA_C / C), ks * (sr.SHELL_KAPPA_C / C))
    assert sr.curvatures(s, C) == old, (sr.curvatures(s, C), old)                                   # exact (==), not approximate
    assert sr.curvatures(dict(s, kappa_xy_scale=None), C) == old
    kx, ky = sr.curvatures(dict(s, kappa_xy_scale=[1.0, 0.5]), C); assert kx == old[0] and abs(ky - 0.5*old[1]) < 1e-15
    kx, ky = sr.curvatures(dict(s, kappa_xy_scale=[2.0, 1.0]), C); assert abs(kx - 2*old[0]) < 1e-15 and ky == old[1]
print('test_shell_kappa_xy: ALL OK (default bit-identical; kx, ky scaled separately)')
