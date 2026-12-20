#!/usr/bin/env python3
"""scripts/tools/two_phase.py (K's two-phase method, S8 19 Dec) on a synthetic jersey biaxial run with a known answer: force 1 N while unfolding (traverse 0-4 mm,
5 % of the work stored as stretching), then stiff (80 % stored as stretching): the boundary must come out at 4.0 mm; locked stretches, fabric unfolding strains,
the unfolding work (same force per mm of edge, the fabric's own traverse), continuity at the join and the force / work scaling are checked against hand values.
Run from the repository root: python tests/test_two_phase.py"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tools'))
import two_phase as TP

s = np.arange(0, 11, 1.0); F = np.where(s <= 4, 1.0, 1.0 + 10*(s - 4)); W = np.r_[0, np.cumsum(0.5*(F[1:] + F[:-1])*np.diff(s))]          # N mm
W4 = W[4]; S = np.where(s <= 4, 0.05*W, 0.05*W4 + 0.8*(W - W4))
Lx = 10*(1 + 0.02*s); Ly = 8*(1 + 0.01*s); rows = [dict(step='relaxed', Lx=10, Ly=8, A=80)]
rows += [dict(step=str(k), phase='unfolding' if s[k] < 4 else 'after_unfolding', s_mm=s[k], work_J=W[k]/1000, force_N=F[k], Lx=Lx[k], Ly=Ly[k], A=Lx[k]*Ly[k], e_stretch=S[k], breaks=0,
              nu_x=-0.5*min(s[k]/4, 1), nu_y=-0.5*min(s[k]/4, 1), nu_area=-0.5*min(s[k]/4, 1), eps_A=0.01*s[k]) for k in range(len(s))]
jsum = dict(reference_built=dict(Lx=10.0, Ly=8.0, A=80.0), first_break=dict(force_N=61.0, work_J=W[10]/1000))
jmeta = dict(stitches_per_course=24, courses=24, W=1.0, C=1.0); fmeta = dict(stitches_per_course=12, courses=12, W=1.0, C=1.0)
fold = dict(x=dict(folded_mm=10.0, baseline_mm=12.0), y=dict(folded_mm=12.0, baseline_mm=12.0), area=dict(folded_mm2=120.0, baseline_mm2=144.0))
out, info = TP.combine(fold, fmeta, rows, jsum, jmeta)
B = info['boundary']; assert abs(B['s'] - 4.0) < 1e-9 and B['method'] == 'energy', B          # boundary at the kink, from mid-step shares
lam = info['locked_stretch']; assert abs(lam['x'] - 1.08) < 1e-9 and abs(lam['y'] - 1.04) < 1e-9, lam
e = info['unfolding_end_strain']; assert abs(e['x'] - (1.08*1.2 - 1)) < 1e-9 and abs(e['y'] - 0.04) < 1e-9, e          # x: folded 10 vs as-knit 12; y: not folded
f_edge = W4/(2*(24*4 + 24*4))          # equal side moves (displacement run): N per mm of edge
assert abs(info['fabric_unfolding_work_J'] - f_edge*(12*(1.08*12 - 10) + 12*(1.04*12 - 12))/1000) < 1e-12, info          # PER AXIS (K 16:00): x over its own 2.96 mm, y over its own 0.48 mm
assert info['fabric_unfolding_work_J'] < f_edge*2*(12 + 12)*(1.08*12 - 10)/2/1000          # less than the old rule (whole perimeter x the longer traverse)
U = [r for r in out if r['phase'] == 'unfolding']; A_ = [r for r in out if r['phase'] == 'after_unfolding']
assert U[0]['work_J'] == 0 and U[0]['nu_x'] == 0 and abs(U[-1]['work_J'] - info['fabric_unfolding_work_J']) < 1e-12, U
nx_end = info['nu_unfolding_end']['nu_x']; assert abs(U[-1]['nu_x'] - nx_end) < 1e-12 and abs(nx_end - (-0.04/0.296)) < 1e-9, (U[-1], nx_end)
assert abs(U[len(U)//2]['nu_x']/nx_end) < 1.0 + 1e-9          # the unfolding curve rises from 0 to the end value (jersey shape)
r5 = A_[0]; assert abs(r5['eps_x'] - ((1 + e['x'])*Lx[5]/Lx[4] - 1)) < 1e-12 and abs(r5['force_N'] - F[5]*0.5) < 1e-12, r5          # chained strain; force x perimeter ratio 0.5
assert abs(info['break']['force_N'] - 30.5) < 1e-12 and abs(info['break']['work_J'] - (info['fabric_unfolding_work_J'] + (W[10] - W4)*0.25/1000)) < 1e-12, info['break']
# a switch INSIDE a step (4.3 mm): the mixing estimator puts it back where it is
sb = 4.3; Wc = lambda x: np.where(x <= sb, x, sb + (x - sb) + 5*(x - sb)**2); Sc = lambda x: np.where(x <= sb, 0.05*Wc(x), 0.05*sb + 0.8*(Wc(x) - sb))
rows2 = [dict(step='relaxed', Lx=10, Ly=8, A=80)] + [dict(step=str(k), s_mm=s[k], work_J=float(Wc(s[k]))/1000, force_N=1.0, Lx=Lx[k], Ly=Ly[k], A=Lx[k]*Ly[k], e_stretch=float(Sc(s[k])), breaks=0) for k in range(len(s))]
B2, _ = TP.boundary(rows2); assert abs(B2['s'] - sb) < 1e-9, B2
# force probes present (S8 20 Dec): after the join the secant NPR leaves the fabric's unfolding end value and moves towards the jersey's tangent 0.4 (continuous chain)
rows3 = [dict(r, pnu_xy=0.4, pnu_yx=0.4, pnu_area=0.4) if r['step'] != 'relaxed' else r for r in rows]
out3, info3 = TP.combine(fold, fmeta, rows3, jsum, jmeta); A3 = [r for r in out3 if r['phase'] == 'after_unfolding']
assert info3['after_unfolding_nu'].startswith('force') and A3[0]['nu_x_tangent'] == 0.4, info3
nus = [r['nu_x'] for r in A3]; assert nx_end < nus[0] < nus[-1] < 0.4 and all(b > a for a, b in zip(nus, nus[1:])), (nx_end, nus)          # rises monotonically from the join towards 0.4
oa = info3['overall_auxeticity']['nu_x']; Wu, Wb_ = info3['fabric_unfolding_work_J'], info3['break']['work_J']          # overall auxeticity: nu_end over the unfolding work, then the tangent 0.4
assert abs(oa['mean'] - (nx_end*Wu + 0.4*(Wb_ - Wu))/Wb_) < 1e-9 and abs(oa['share'] - Wu/Wb_) < 1e-9, (oa, nx_end, Wu, Wb_)
# axis lock (K S8 20 Dec 16:00): a displacement run whose x axis locks at 2 mm and y at 6 mm -> the knees are found apart and flagged; equal knees -> no warning
def side_rows(kx, ky, control=None):
    r_ = []
    for k in range(len(s)):
        tx_, ty_ = 0.01 + (0.5*(s[k] - kx) if s[k] > kx else 0), 0.01 + (0.5*(s[k] - ky) if s[k] > ky else 0)
        r_.append(dict(step=str(k), s_mm=s[k], work_J=W[k]/1000, Lx=10.0, Ly=8.0, force_left_N=tx_*8, force_right_N=tx_*8, force_bottom_N=ty_*10, force_top_N=ty_*10, **({'control': control} if control else {})))
    return r_
al = TP.axis_lock(side_rows(2.0, 6.0), W4); assert abs(al['x']['s_mm'] - 2.0) < 1e-9 and abs(al['y']['s_mm'] - 6.0) < 1e-9 and al['lag_work_share'] > 0.1 and al['control'] == 'displacement', al
al = TP.axis_lock(side_rows(4.0, 4.0, 'tension'), W4); assert al['lag_work_share'] < 1e-9 and al['control'] == 'tension', al
# equal-tension rows carry the per-axis side moves: the edge tension uses them (x moved 4 mm, y 1 mm by the boundary)
rows4 = [r if r['step'] == 'relaxed' else dict(r, s_x_mm=r['s_mm'], s_y_mm=0.25*r['s_mm'], control='tension') for r in rows]
_, info4 = TP.combine(fold, fmeta, rows4, jsum, jmeta); assert abs(info4['unfolding_force_per_mm_edge_N'] - W4/(2*(24*4 + 24*1))) < 1e-9, info4['unfolding_force_per_mm_edge_N']
print('PASS test_two_phase')
