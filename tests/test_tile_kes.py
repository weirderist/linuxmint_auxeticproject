"""Virtual KES-FB2 pure bending of the endless tile (tile_sim.kes_bending, 2026-12-10): B from the moment-curvature slope between 0.05 and 0.15 /mm on both
sides. Small all-knit tile at set 1.0 (no prestress), mm units from Ne 12 / CPI 22 / WPI 16. Checks (mode x only: mode y is not valid in the tile, see tile_sim.run_tile): B > 0, no state loses its contacts, the + and - sides agree
(no prestress; within 50 %), the moment is the energy slope (central difference of E), and the unit conversion. ~1-2 min on a laptop.
Run: python tests/test_tile_kes.py"""
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import tile_sim as ts

R = 25.4/(28.0*math.sqrt(12.0))/2; W = 25.4/16; C = 25.4/22
assert abs(ts.GF_CM_PER_N_MM - 10.197) < 1e-3, ts.GF_CM_PER_N_MM          # 1 N = 101.97 gf, 1 mm = 0.1 cm: 1 N mm = 10.197 gf cm
log = lambda m: None
out, t = ts.run_tile([[1, 1], [1, 1]], W, C, R, ref_scale=1.0, maxiter=400, perturb=0.0, do=('kes',), log=log, max_verts=4000)
for r in out['kes']:
    print('mode %s: B+ %.4g B- %.4g -> B %.4g N mm = %.4g gf cm^2/cm' % (r['mode'], r['B_plus'], r['B_minus'], r['B'], r['B_gf_cm2_per_cm']))
    assert not r['contacts_lost'], r
    assert all(v['E'] > 0 for v in r['points'].values()), r          # a bent tile always stores energy
    assert r['B'] > 0 and np.isfinite(r['B']), r
    assert abs(r['B_plus'] - r['B_minus']) < 0.5*abs(r['B']), r          # no prestress: both sides of the loop alike within 50 % (loops are not up-down symmetric)
# the moment is dE/dkappa / area: check against a central difference of the relaxed energy at kappa = 0.10 /mm, mode x
t2 = t.copy(); t2.q[:] = 0; t2.mode = None; t2.vg = None; t2.set_mode('x'); L = t2.Lx; A = t2.Lx*t2.Ly
t2.X = t2.X - np.r_[t2.X[:, 0].mean(), 0.0, t2.X[:, 2].mean()]; base = t2.X.copy(); E = {}
for k in (0.09, 0.10, 0.11):
    t2.X = base.copy(); t2.q[:] = 0; t2.q[2] = k*L; E[k] = t2.solve((), maxiter=400)
    if k == 0.10: m = t2.stress()['m']
fd = (E[0.11] - E[0.09])/0.02/A
print('moment at 0.10 /mm: gradient %.5g, energy difference %.5g' % (m, fd))
assert abs(m - fd) < 0.15*abs(fd) + 1e-12, (m, fd)
# KES CYCLE with bending friction (2026-12-10): loop width ~0 without friction, grows with M_c, branch slope B ~ the elastic one
res = {}
for Mc in (0.0, 6e-3):          # model units (N mm on this mm tile, rod bending); the elastic moment per vertex at 0.1 /mm is ~ EI kappa = 3.9e-3
    r = ts.kes_cycle(t, 'x', Mc, kmax=0.15, dk=0.025, maxiter=300, log=log); res[Mc] = r
    print('kes cycle M_c %.0e: 2HB %.4g, B %.4g (N mm), contacts lost %s' % (Mc, r['two_HB'], r['B'], r['contacts_lost']))
    assert not r['contacts_lost'], r
w0, w2 = (res[m]['two_HB'] for m in (0.0, 6e-3))          # 2026-12-10 run: 0.0010 / 0.0057 (M_c 2e-3) / 0.0146: about linear in M_c; the frictionless width is path dependence of the solve
assert abs(w0) < 0.15*w2 and w2 > 0, (w0, w2)
assert abs(res[6e-3]['B'] - res[0.0]['B']) < 0.35*abs(res[0.0]['B']), (res[0.0]['B'], res[6e-3]['B'])          # Coulomb friction shifts the branches, it does not tilt them much
rm = ts.kes_cycle(t, 'x', 0.0, kmax=0.15, dk=0.025, maxiter=300, log=log, mu=0.5)          # crossing friction alone (as in the fold): its own hysteresis
print('kes cycle mu 0.5, M_c 0: 2HB %.4g, B %.4g, contacts lost %s' % (rm['two_HB'], rm['B'], rm['contacts_lost']))
assert not rm['contacts_lost'] and rm['two_HB'] > w0, (rm['two_HB'], w0)
print('ALL OK')
