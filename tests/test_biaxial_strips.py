"""scripts/tools/biaxial_strips.py on made-up strip pulls of a sheet with KNOWN constants: the ratios come back, also when the held direction creeps a little, the piece starts pre-stressed
and the two pulls stop at different extensions; an auxetic sheet gives negative ratios. Run: python tests/test_biaxial_strips.py"""
import csv, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
import biaxial_strips as bs
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:900]), flush=True)
    if not ok: fails.append(name)
def pull(folder, axis, Q, end, brk=True):
    os.makedirs(folder); k = 'xy'.index(axis); rows = [dict(step='relaxed', pull_axis=axis, breaks=0)]; e = np.arange(0, end + 1e-9, 0.02)
    for i, v in enumerate(e):
        eps = np.zeros(2); eps[k] = v; eps[1 - k] = -0.1*v; s = Q @ eps + (0.01, 0.02)
        rows.append(dict(step=i, pull_axis=axis, eps_x=1.03*(1 + eps[0]) - 1, eps_y=1.01*(1 + eps[1]) - 1, tension_x_N_mm=s[0], tension_y_N_mm=s[1], normal_left_N=10*s[0], normal_right_N=10*s[0] + 0.3*v*(k == 0), normal_bottom_N=9*s[1], normal_top_N=9*s[1], breaks=0, converged='True', stalled='False'))
    if brk: rows.append(dict(rows[-1], step=len(e), breaks=2, tension_x_N_mm=0, tension_y_N_mm=0))
    with open(os.path.join(folder, 'biaxial_curve.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(rows[-1])); w.writeheader(); w.writerows(rows)
with tempfile.TemporaryDirectory() as d:
    for name, nx, ny in (('ordinary', 0.3, 0.6), ('auxetic', -0.2, -0.4)):
        Ex, Ey = 1.0, 2.0; f = 1/(1 - nx*ny); Q = np.array([[Ex*f, ny*Ex*f], [nx*Ey*f, Ey*f]])          # nu_x = Q21 / Q22, nu_y = Q12 / Q11
        a, b = os.path.join(d, name + 'x'), os.path.join(d, name + 'y'); pull(a, 'x', Q, 0.10); pull(b, 'y', Q, 0.16); cx, cy, T = bs.table(a, b)
        check('%s sheet: nu_x and nu_y come back at every extension' % name, len(T) == 10 and all(abs(r['nu_x'] - nx) < 1e-6 and abs(r['nu_y'] - ny) < 1e-6 for r in T), T[-1:])
        check('%s sheet: E and nu_area as in stretch_test.probe_constants; the break step is left out' % name, abs(T[-1]['E_x'] - Ex) < 1e-6 and abs(T[-1]['nu_area'] - (1 - (Ex + Ey)/Q.sum())) < 1e-6 and cx['broke'] and abs(cx['end'] - 0.10) < 1e-9, T[-1:])
    m = 10*Q[0] @ (1, -0.1) + 0.15; check('the imbalance of opposite sides is measured against the change of the pulled force', abs(cx['imbalance'] - 0.3/m) < 1e-9 and cy['imbalance'] < 1e-12, (cx['imbalance'], 0.3/m, cy['imbalance']))
    check('side ratios: R_x = Q21 / Q11 and R_y = Q12 / Q22 of the pull alone when the held direction stays put; R_mean = sqrt(nu_x nu_y) with the sign', abs(bs.constants(dict(cx, eps=np.c_[cx['eps'][:, 0], 0*cx['eps'][:, 0]], sig=cx['eps'][:, :1]*Q[:, 0]), dict(cy, eps=np.c_[0*cy['eps'][:, 1], cy['eps'][:, 1]], sig=cy['eps'][:, 1:]*Q[:, 1]), 0.05)['R_mean'] + (nx*ny)**0.5) < 1e-9)          # the auxetic sheet
    bad = dict(cy, bad=np.arange(len(cy['bad'])) == 3); check('an extension next to an unsettled or unbalanced step does not count', bs.usable(cy, 0.09) and not bs.usable(bad, 0.05) and not bs.usable(bad, 0.07) and bs.usable(bad, 0.09) and not bs.usable(cy, 0.01), (cy['bad'], cy['eps'][:, 1]))
    check('unequal held sides give an error of R, half the difference over the pulled force', abs(bs.curve(b)['side'][-1]) < 1e-9 and cx['side'].max() < 1e-9 and 'uns' in cx)
    try: bs.table(b, a); ok = False
    except AssertionError: ok = True
    check('pulls given in the wrong order are refused', ok)
print('ALL OK' if not fails else 'FAILURES: %s' % fails); sys.exit(1 if fails else 0)
