"""stretch_report.centre_line_widths (S6 18 Dec, K's pull-method check): width between the 2nd stitch lines in from each side, middle third along the pull.
Synthetic course pull: 6 straight courses (y = k), squeezed by 10 % across in a second step; the outer courses and the clamp thirds are ignored. Run: python tests/test_centre_line.py"""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import stretch_report as sr

x = np.linspace(0, 9.0, 31)
def write(d, name, ys, bump=0.0):
    rows = [np.c_[np.full(len(x), k), x, np.full(len(x), y) + bump*((x < 3) | (x > 6)), np.zeros(len(x))] for k, y in enumerate(ys)]
    np.savetxt(os.path.join(d, name), np.vstack(rows), delimiter=',', header='course,x,y,z', comments='', fmt='%.6f')
with tempfile.TemporaryDirectory() as d:
    ys = np.arange(6.0); write(d, 'fab_axis.csv', ys); write(d, 'axis_grip0.000.csv', ys)
    write(d, 'axis_grip0.100.csv', 2.5 + (ys - 2.5)*0.9, bump=5.0)          # 10 % narrower in the middle; the clamp thirds moved wildly (must not count)
    w, err = sr.centre_line_widths(d, [os.path.join(d, f) for f in ('axis_grip0.000.csv', 'axis_grip0.100.csv')], 0, 1, 1.0)
    assert err is None and abs(w[0.0] - 3.0) < 1e-9 and abs(w[0.1] - 2.7) < 1e-9, (w, err)          # courses 1 and 4: 3.0 -> 2.7
print('ALL OK')
