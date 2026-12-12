#!/usr/bin/env python3
"""Split the transverse strain of a stretch test into (a) the yarn network's own contraction across the pull and (b) the opening / closing of the folds
(2026-12-12, CLAUDE.md task 77: why the course pull is not auxetic). Measured, nothing fitted.

Across the tape region (MID of stretch_report.tape_sets: middle half of the gauge, full material width, clear of the clamps), the points are binned by their
MATERIAL position across the pull (nbins equal bins of the 2nd-98th percentile width). The bin centroids form a line across the fabric:
  contour width S = summed 3-D distance between neighbouring centroids (the fabric's own width, folds included),
  plan width    W = transverse plan-view distance first -> last centroid (what a camera from above measures, the quantity in nu),
  fold ratio    f = W / S (1 = flat across; < 1 = folded across).
Then 1 + eps_W = (1 + eps_S)(1 + eps_f) exactly: eps_S is the network part, eps_f the fold part. A fabric is auxetic across only if the fold opening (eps_f > 0)
beats the network contraction (eps_S < 0). The same is done along the pull (bins along the gauge, middle half of the width).
LIMIT: a fold narrower than a few bins is cut short by the centroid line (its contour is under-counted and shows up as network strain); bins must be
much finer than the fold period and coarser than a loop. Measured on a synthetic V sheet opening from 57 to 29 degrees: 10 bins per fold gives +3.9 % false
network strain, 24 bins per fold < 2 % (tests/test_width_split.py).
DEFAULT BINS: one per stitch row (material length / the summary's pitch_trans or pitch_long), the finest binning that is still coarser than a loop; a fixed
24 bins was finer than a loop on an 8-stitch piece (loop wiggle counted as contour: +33 % false network strain on the 8 x 8 wale pull).
Usage: python width_split.py <stretch folder> [--nbins N]  (N > 0 overrides the per-row bins for both lines)"""
import argparse, glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stretch_report as SR

def line_lengths(P, Pb, idx, coord, pitch, nbins=0):
    """(contour, plan) length of the centroid line of points idx binned by material coordinate `coord` (0 or 1); plan = along that same axis.
    nbins 0: one bin per stitch row (material span / pitch)."""
    m = Pb[idx, coord]; lo, hi = np.percentile(m, [2, 98]); nbins = nbins or max(2, int(round((hi - lo)/pitch))); b = np.clip(((m - lo)/(hi - lo)*nbins).astype(int), 0, nbins - 1)
    c = np.array([P[idx[b == k]].mean(0) for k in range(nbins) if (b == k).any()])
    return float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum()), float(abs(c[-1, coord] - c[0, coord]))

def split(f, nbins=0):
    rec = json.load(open(os.path.join(f, 'stretch_summary.json'))); ax = rec['axis']; tr = 1 - ax
    A0 = np.loadtxt(os.path.join(f, 'axis_grip0.000.csv'), delimiter=',', skiprows=1); mc = os.path.join(f, 'material_coords.csv')
    Pb = np.loadtxt(mc, delimiter=',', skiprows=1)[:, 1:4] if os.path.exists(mc) else SR.material_coords(A0, np.loadtxt(os.path.join(f, 'fab_axis.csv'), delimiter=',', skiprows=1))
    near, far = SR.grip_sets(Pb, ax, rec.get('grip_rows', 1.0), rec['pitch_long']); M = SR.tape_sets(Pb, ax, near, far)
    free = np.flatnonzero(~(near | far) & np.isfinite(Pb).all(1)); s = Pb[free, ax]; slo, shi = M['gauge']; g = shi - slo
    t = Pb[free, tr]; tlo, thi = np.percentile(t, [2, 98]); w = thi - tlo
    across = M['MID']; along = free[(t > tlo + 0.25*w) & (t < tlo + 0.75*w) & (s > slo + 0.25*g) & (s < slo + 0.75*g)]
    rows = []
    for p in sorted(glob.glob(os.path.join(f, 'axis_grip*.csv')), key=lambda p: float(SR.STEP_RE.search(p).group(1))):
        P = np.loadtxt(p, delimiter=',', skiprows=1)[:, 1:4]
        if len(P) != len(A0) or not np.isfinite(P[np.r_[across, along]]).all(): continue
        St, Wt = line_lengths(P, Pb, across, tr, rec['pitch_trans'], nbins); Sl, Wl = line_lengths(P, Pb, along, ax, rec['pitch_long'], nbins)
        rows.append(dict(grip=float(SR.STEP_RE.search(p).group(1)), S_trans=St, W_trans=Wt, S_long=Sl, W_long=Wl))
    r0 = rows[0]
    for r in rows:
        r['eps_W'] = r['W_trans']/r0['W_trans'] - 1; r['eps_S'] = r['S_trans']/r0['S_trans'] - 1; r['fold_trans'] = r['W_trans']/r['S_trans']
        r['eps_fold'] = r['fold_trans']/r0['fold_trans'] - 1; r['eps_L'] = r['W_long']/r0['W_long'] - 1; r['fold_long'] = r['W_long']/r['S_long']
        r['nu'] = -r['eps_W']/r['eps_L'] if abs(r['eps_L']) > 1e-3 else float('nan')
    assert all(abs((1 + r['eps_W']) - (1 + r['eps_S'])*(1 + r['eps_fold'])) < 1e-9 for r in rows)          # the split is exact by construction
    return rec, rows

def main():
    a = argparse.ArgumentParser(description=__doc__.split(chr(10))[0]); a.add_argument('folder'); a.add_argument('--nbins', type=int, default=0)
    g = a.parse_args(); rec, rows = split(g.folder, g.nbins)
    keys = ('grip', 'eps_L', 'eps_W', 'nu', 'eps_S', 'eps_fold', 'fold_trans', 'fold_long')
    out = os.path.join(g.folder, 'width_split.csv')
    with open(out, 'w') as fh:
        fh.write(','.join(keys) + '\n')
        for r in rows: fh.write(','.join('%.5g' % r[k] for k in keys) + '\n')
    print('%s pull (%s): fold ratio across at step 0 = %.3f, along = %.3f (1 = flat)' % (rec.get('direction'), g.folder, rows[0]['fold_trans'], rows[0]['fold_long']))
    print(' grip   eps_long  eps_width   nu    network  folds   fold ratio across')
    for r in rows[::max(1, len(rows)//12)] + [rows[-1]]:
        print('%5.2f   %+7.3f   %+7.3f  %+6.2f   %+6.3f  %+6.3f   %.3f' % (r['grip'], r['eps_L'], r['eps_W'], r['nu'], r['eps_S'], r['eps_fold'], r['fold_trans']))
    print('wrote', out)

if __name__ == '__main__': main()
