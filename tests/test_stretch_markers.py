"""Tape-mark measurement of the stretch test (stretch_report.material_coords / grip_sets / tape_sets / tape_measure / tape_strains; 2026-12-11).
(1) material coordinates: a flat specimen ROLLED isometrically (each course keeps its length) maps back to its built positions;
(2) clamps: on the rolled specimen the material clamps are the end rows; the old rule (extreme CURRENT coordinates) picked other points;
(3) tape rectangle on a NON-uniform stretch with cut-side curl: the end zones stretch 3 x more than the middle and the outer strips of the width curl in;
    the tape rectangle reports the middle's strains (eps_long 5 %, eps_trans +2 %), the older full-width extent does not;
(4) the same with the pull across (course direction).  Numpy only.  Run: python tests/test_stretch_markers.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import numpy as np
import stretch_report as sr
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

# (1) + (2): 20 courses (along x, 0..10) at y = 0.5 k; the specimen is rolled about the x axis with radius 3 (isometric: every course keeps its length)
xs = np.linspace(0, 10, 401); C = 0.5
built = np.vstack([np.c_[np.full(len(xs), k), xs, np.full(len(xs), C*k), 0*xs] for k in range(20)])
Rr = 3.0; y = built[:, 2]; rolled = np.c_[built[:, 0], built[:, 1], Rr*np.sin(y/Rr), Rr*(1 - np.cos(y/Rr))]
sel = np.concatenate([401*k + np.r_[0:400:3, 400] for k in range(20)])          # the relaxed file is coarser than the built one (each course keeps its two ends)
now = rolled[sel]; Pb = sr.material_coords(now, built); err = np.abs(Pb - built[sel, 1:4]).max()
check('material coords of a rolled specimen = its built positions', err < 0.01, err)          # coarse chords on the roll are ~1e-3 shorter than the arc
near, far = sr.grip_sets(Pb, 1, 1.0, C)
check('material clamps = the first / last built rows (courses 0-2 and 17-19 within one row pitch of the ends)', set(np.unique(now[near, 0]).astype(int)) <= {0, 1, 2} and set(np.unique(now[far, 0]).astype(int)) <= {17, 18, 19} and 0 in now[near, 0] and 19 in now[far, 0])
s = now[:, 2]; old_far = s >= s.max() - C          # the old rule on CURRENT positions: the roll's extreme y lies in the middle courses
check('the old rule on current positions picks other rows (the reason for the fix)', set(np.unique(now[old_far, 0]).astype(int)) != set(np.unique(now[far, 0]).astype(int)), np.unique(now[old_far, 0]))

# (3) non-uniform stretch along y (wale, ax 1) of a flat specimen 10 x 40 with cut-side curl
rng = np.random.default_rng(0); n = 20000
x0 = rng.uniform(0, 10, n); y0 = rng.uniform(0, 40, n); P0 = np.c_[x0, y0, 0*x0]
near, far = sr.grip_sets(P0, 1, 1.0, 1.0); M = sr.tape_sets(P0, 1, near, far)
em, ee = 0.05, 0.15; slo, shi = M['gauge']; g = shi - slo
y1, y2 = slo + 0.15*g, slo + 0.85*g          # the end zones (outside the tape bands at 0.25 +- 0.05 and 0.75 +- 0.05 of the gauge) stretch 3 x more
def u(y): return np.where(y < y1, ee*y, np.where(y < y2, ee*y1 + em*(y - y1), ee*y1 + em*(y2 - y1) + ee*(y - y2)))
P = P0.copy(); P[:, 1] = y0 + u(y0); P[:, 0] = 5 + (x0 - 5)*1.02          # middle: +2 % across (auxetic)
edge = (x0 < 1.0) | (x0 > 9.0); P[edge, 0] = 5 + (P[edge, 0] - 5)*0.9; P[edge, 2] = 1.5          # cut sides curl in and up (outside the C / D bands at 1/4 and 3/4 of the width)
st = sr.tape_strains(sr.tape_measure(P, 1, M), sr.tape_measure(P0, 1, M))
check('tape rectangle: eps_long = the middle strain 0.05 (not the end zones)', abs(st['eps_long'] - em) < 1e-3, st['eps_long'])
check('tape rectangle: eps_trans = +0.02 (the cut-side curl is outside the tape)', abs(st['eps_trans'] - 0.02) < 1e-3, st['eps_trans'])
check('nu = -eps_trans / eps_long = -0.4', abs(-st['eps_trans']/st['eps_long'] + 0.4) < 0.02, -st['eps_trans']/st['eps_long'])
check('the older full-width extent is changed by the curl (why it is not the measure)', abs(st['eps_trans_extent'] - 0.02) > 0.02, st['eps_trans_extent'])
check('height range of the tape region seen (the curl lifts the sides)', st['z_range'] > 1.0, st['z_range'])

# (4) pull across (course direction, ax 0): affine, exact
P = P0.copy(); P[:, 0] = x0*1.08; P[:, 1] = 20 + (y0 - 20)*(1 + 0.3*0.08)
near, far = sr.grip_sets(P0, 0, 1.0, 1.0); M = sr.tape_sets(P0, 0, near, far); st = sr.tape_strains(sr.tape_measure(P, 0, M), sr.tape_measure(P0, 0, M))
check('course-direction pull: eps_long 0.08, eps_trans +0.024 (nu -0.3)', abs(st['eps_long'] - 0.08) < 1e-9 and abs(st['eps_trans'] - 0.024) < 1e-9, (st['eps_long'], st['eps_trans']))
print('ALL OK' if ok else 'FAILURES')
