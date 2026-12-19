#!/usr/bin/env python3
"""stretch_test.clip_groups and biax_measure (S8 19 Dec, --direction biaxial): pure geometry, no solver. Run from the repository root: python tests/test_biaxial.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
from stretch_test import clip_groups, biax_measure

yy, xx = np.mgrid[0:25, 0:25].astype(float); Bxy = np.c_[xx.ravel(), yy.ravel()]
cl = clip_groups(Bxy, 0, 24, 0, 24, 1.0, 1.0, cover=1.0); n = {s: [c for c in cl if c[1] == s] for s in ('bottom', 'top', 'left', 'right')}
assert {s: len(v) for s, v in n.items()} == dict(bottom=24, top=24, left=23, right=23), {s: len(v) for s, v in n.items()}          # 24 bins along each side, the left / right ones lose the two corner rows (corner -> bottom / top)
idx = np.concatenate([c[0] for c in cl]); edge = np.flatnonzero((Bxy == 0).any(1) | (Bxy == 24).any(1))
assert len(idx) == len(set(idx)) and set(idx) == set(edge), 'every edge point in exactly one clip'
mid = lambda s: min(n[s], key=lambda c: abs(Bxy[c[0], 0 if s in ('bottom', 'top') else 1].mean() - 12))[2]          # the clip at the side centre
for s, d in (('bottom', (0, -1)), ('top', (0, 1)), ('left', (-1, 0)), ('right', (1, 0))): assert np.allclose(mid(s), d, atol=1e-6), (s, mid(s))
c0 = n['bottom'][0][2]; assert np.allclose(c0, (-np.sqrt(.5), -np.sqrt(.5))) and abs(abs(n['bottom'][-1][2][0]) - abs(n['bottom'][-1][2][1])) < 0.05          # corners at 45 deg
assert all(abs(np.hypot(*c[2]) - 1) < 1e-12 for c in cl)

P = np.c_[Bxy*[1.2, 0.9], np.zeros(len(Bxy))]; m0 = biax_measure(np.c_[Bxy, np.zeros(len(Bxy))], Bxy, (0, 24), (0, 24)); m = biax_measure(P, Bxy, (0, 24), (0, 24))
assert abs(m['Lx']/m0['Lx'] - 1.2) < 1e-9 and abs(m['Ly']/m0['Ly'] - 0.9) < 1e-9 and abs(m['A']/m0['A'] - 1.08) < 1e-9, (m0, m)
yq, xq = np.mgrid[0:97, 0:97]/4.0; Bq = np.c_[xq.ravel(), yq.ravel()]; ch = clip_groups(Bq, 0, 24, 0, 24, 1.0, 1.0)          # default cover 0.5: only the middle half of each stitch is gripped
for i_, s_, _ in ch:
    t_ = Bq[i_, 0 if s_ in ('bottom', 'top') else 1]; b_ = np.floor(t_.mean()); assert np.all(np.abs(t_ - (b_ + 0.5)) <= 0.25 + 1e-9), (s_, t_)
bot = np.sort(np.concatenate([Bq[c[0], 0] for c in ch if c[1] == 'bottom'])); assert np.diff(bot).max() >= 0.5 - 1e-9, 'free gaps between clips'
# jaw capture: a bottom edge rolled into a tube (core = the clip points at y 0, a wrap of free points around it down to y -0.6 and up to y 0.6, all heights) is taken whole; points deeper than one pitch are not
from stretch_test import jaw_capture
core = np.c_[np.linspace(0, 1, 5), np.zeros(5), np.zeros(5)]; ang = np.linspace(0, 2*np.pi, 12, endpoint=False); wrap = np.c_[np.repeat(0.5, 12), 0.6*np.sin(ang), 0.6*np.cos(ang)]
deep = np.array([[0.5, 2.5, 0.0], [3.0, -0.5, 0.0]]); P_ = np.r_[core, wrap, deep]; free = np.r_[np.zeros(5, bool), np.ones(14, bool)]
jc = jaw_capture(P_, [(np.arange(5), 'bottom', np.array([0.0, -1.0]))], free, 1.0)[0]; assert set(jc) == set(range(5, 17)), jc
print('PASS test_biaxial')
