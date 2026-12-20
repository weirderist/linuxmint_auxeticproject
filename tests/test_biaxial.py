#!/usr/bin/env python3
"""stretch_test.clip_groups and biax_measure (S8 19 Dec, --direction biaxial): pure geometry, no solver. Run from the repository root: python tests/test_biaxial.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
from stretch_test import clip_groups, biax_measure, probe_constants, tension_split

yy, xx = np.mgrid[0:25, 0:25].astype(float); Bxy = np.c_[xx.ravel(), yy.ravel()]
cl = clip_groups(Bxy, 0, 24, 0, 24, 1.0, 1.0, cover=1.0, depth=0.5); n = {s: [c for c in cl if c[1] == s] for s in ('bottom', 'top', 'left', 'right')}
assert {s: len(v) for s, v in n.items()} == dict(bottom=24, top=24, left=23, right=23), {s: len(v) for s, v in n.items()}          # 24 bins along each side, the left / right ones lose the two corner rows (corner -> bottom / top)
idx = np.concatenate([c[0] for c in cl]); edge = np.flatnonzero((Bxy == 0).any(1) | (Bxy == 24).any(1))
assert len(idx) == len(set(idx)) and set(idx) == set(edge), 'every edge point in exactly one clip'
mid = lambda s: min(n[s], key=lambda c: abs(Bxy[c[0], 0 if s in ('bottom', 'top') else 1].mean() - 12))[2]          # the clip at the side centre
for s, d in (('bottom', (0, -1)), ('top', (0, 1)), ('left', (-1, 0)), ('right', (1, 0))): assert np.allclose(mid(s), d, atol=1e-6), (s, mid(s))
c0 = n['bottom'][0][2]; assert np.allclose(c0, (-np.sqrt(.5), -np.sqrt(.5))) and abs(abs(n['bottom'][-1][2][0]) - abs(n['bottom'][-1][2][1])) < 0.05          # corners at 45 deg
assert all(abs(np.hypot(*c[2]) - 1) < 1e-12 for c in cl)

P = np.c_[Bxy*[1.2, 0.9], np.zeros(len(Bxy))]; m0 = biax_measure(np.c_[Bxy, np.zeros(len(Bxy))], Bxy, (0, 24), (0, 24)); m = biax_measure(P, Bxy, (0, 24), (0, 24))
assert abs(m['Lx']/m0['Lx'] - 1.2) < 1e-9 and abs(m['Ly']/m0['Ly'] - 0.9) < 1e-9 and abs(m['A']/m0['A'] - 1.08) < 1e-9, (m0, m)
yq, xq = np.mgrid[0:97, 0:97]/4.0; Bq = np.c_[xq.ravel(), yq.ravel()]; ch = clip_groups(Bq, 0, 24, 0, 24, 1.0, 1.0, depth=0.5)          # default cover 0.5: only the middle half of each stitch is gripped
for i_, s_, _ in ch:
    t_ = Bq[i_, 0 if s_ in ('bottom', 'top') else 1]; b_ = np.floor(t_.mean()); assert np.all(np.abs(t_ - (b_ + 0.5)) <= 0.25 + 1e-9), (s_, t_)
bot = np.sort(np.concatenate([Bq[c[0], 0] for c in ch if c[1] == 'bottom'])); assert np.diff(bot).max() >= 0.5 - 1e-9, 'free gaps between clips'
cd = clip_groups(Bq, 0, 24, 0, 24, 1.0, 1.0); dm = np.concatenate([Bq[c[0], 1] for c in cd if c[1] == 'bottom']); assert dm.max() <= 2.0 + 1e-9 and dm.max() >= 1.75, dm.max()          # default: 2 pitches deep (material)
# force NPR (probe_constants): synthetic probes from a known Q (Q[a][b] = d sigma_b / d eps_a) -> D -> constants back
def D_of(Q, Lx, Ly): L = (Lx, Ly); return [[Q[a][b]*2*L[1 - b]/L[a] for b in (0, 1)] for a in (0, 1)]
for nu in (0.42, -0.4):          # isotropic sheet E = 3: Q11 = E/(1-nu^2), Q12 = nu E/(1-nu^2); every NPR = nu, B = E/(1-nu)
    q = 3/(1 - nu**2); c = probe_constants(D_of([[q, nu*q], [nu*q, q]], 20.0, 12.0), 20.0, 12.0)
    assert all(abs(c[k] - nu) < 1e-12 for k in ('pnu_xy', 'pnu_yx', 'pnu_area')) and abs(c['B_biax'] - 3/(1 - nu)) < 1e-12 and abs(c['E_x'] - 3) < 1e-12, (nu, c)
c = probe_constants(D_of([[10.0, 2.0], [2.0, 5.0]], 8.0, 15.0), 8.0, 15.0); assert abs(c['pnu_xy'] - 0.4) < 1e-12 and abs(c['pnu_yx'] - 0.2) < 1e-12, c          # orthotropic: nu_xy = Q21/Q22, nu_yx = Q12/Q11
# GHOST G 2026-12-20: free corner square. Courses = rows of a fine grid (4 points per pitch); without it, consecutive points of one course are held by clips
# of two different sides at the corners (they cannot relax: the S8 set-up broke those segments at the first 2 % step); with corner = depth none are
def bridges(cl_, B_, ny, nx):
    sd_ = np.full(len(B_), -1)
    for i_, s_, _ in cl_: sd_[i_] = ('bottom', 'top', 'left', 'right').index(s_)
    S_ = sd_.reshape(ny, nx); a_, b_ = S_[:, :-1], S_[:, 1:]; one = (a_ >= 0) & (b_ >= 0) & (a_ != b_)
    two = (S_[:, :-2] >= 0) & (S_[:, 1:-1] < 0) & (S_[:, 2:] >= 0) & (S_[:, :-2] != S_[:, 2:])
    return int(one.sum()), int(two.sum())
assert sum(bridges(clip_groups(Bq, 0, 24, 0, 24, 1.0, 1.0), Bq, 97, 97)) > 0, 'the S8 set-up has corner bridges (the case the corner square removes)'
cc = clip_groups(Bq, 0, 24, 0, 24, 1.0, 1.0, corner=2.0); assert bridges(cc, Bq, 97, 97) == (0, 0), bridges(cc, Bq, 97, 97)
for i_, s_, _ in cc:
    t_ = Bq[i_, 0 if s_ in ('bottom', 'top') else 1]; assert t_.min() >= 2.0 - 1e-9 and t_.max() <= 22.0 + 1e-9, (s_, t_.min(), t_.max())          # no clip in a corner square
assert len(cc) == 4*20, len(cc)          # 24 bins per side, 2 + 2 corner bins left free
# equal-tension drive (tension_split, S8 20 Dec): after the predicted step the two edge tensions are equal; the larger move = ds; moves never negative
def after(tx, ty, D, Lx, Ly, hx, hy): return tx + (D[0][0]*hx + D[1][0]*hy)/Ly, ty + (D[0][1]*hx + D[1][1]*hy)/Lx
for tx, ty, D in ((0.10, 0.10, [[5.0, 1.0], [1.0, 5.0]]), (0.11, 0.10, [[5.0, 1.0], [1.0, 5.0]]), (0.10, 0.11, [[2.0, -0.5], [-0.5, 8.0]])):
    hx, hy, rule = tension_split(tx, ty, D, 20.0, 15.0, 0.1); a, b = after(tx, ty, D, 20.0, 15.0, hx, hy)
    assert rule == 'tension' and abs(max(hx, hy) - 0.1) < 1e-12 and min(hx, hy) >= 0 and abs(a - b) < 1e-12, (tx, ty, hx, hy, a, b)
hx, hy, _ = tension_split(0.05, 0.05, [[400.0, 20.0], [20.0, 0.2]], 20.0, 20.0, 0.1)          # x LOCKED (stiff), y still unfolding (soft): y takes the step, x waits
assert hy == 0.1 and hx < 0.01*hy, (hx, hy)
hx, hy, _ = tension_split(0.05, 0.05, [[0.2, 0.0], [0.0, 400.0]], 20.0, 20.0, 0.1); assert hx == 0.1 and hy < 0.01*hx, (hx, hy)          # and the other way round
hx, hy, _ = tension_split(0.9, 0.1, [[5.0, 1.0], [1.0, 5.0]], 20.0, 20.0, 0.1); assert (hx, hy) == (0.0, 0.1), (hx, hy)          # cannot balance in one step: best feasible (x held)
assert tension_split(0.1, 0.2, [[0.0, 0.0], [0.0, 0.0]], 20.0, 20.0, 0.1) == (0.1, 0.1, 'equal')          # no stiffness (probe failed / mechanism): equal moves
print('PASS test_biaxial')
