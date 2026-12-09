"""Yarn length migration between loops (2026-12-09, review tool). The yarn is nearly inextensible here (strain ~0.01 %), so its arc length from the start of a
course is a material coordinate: if a crossing (a contact with another course) sits at arc position s in the built piece and s' after relaxation, s' - s of
yarn has slid through that crossing, and the change in the arc length between two neighbouring crossings is yarn that moved into or out of that stretch of loop
(Poincloux et al. 2018: the yarn slides from stitch to stitch, total length conserved, topology locked).
Crossings: runs of axis points closer than 2.3 R to another course; each run counts at its closest point. Built and relaxed crossings are matched in order
along each course, so only courses with the same number of crossings in both are used (a changed count is reported).
    python scripts/tools/measure_migration.py <run folder> ...      (folders with fab_axis.csv, relaxed_axis.csv, meta.json)"""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree


def courses(A, n=None):
    """{course: points in yarn order}; with n = {course: count}, each course resampled to that many points evenly along its arc (the built file is sampled far
    finer than the relaxed one, and a coarse polyline is ~1 % shorter on the loops, so both are compared at the relaxed resolution)."""
    out = {}
    for k in np.unique(A[:, 0]):
        P = A[A[:, 0] == k, 1:4]
        if n is not None and k in n and len(P) > 1:
            s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n[k])
            P = np.c_[[np.interp(t, s, P[:, c]) for c in range(3)]].T
        out[k] = P
    return out


def crossings(C, R):
    """{(course, neighbour course): arc positions of the crossings with that neighbour, in order} and {course: length}. A crossing = a run of points closer than
    2.3 R to the neighbour, counted at its closest point."""
    ks = sorted(C); pos, L = {}, {}
    for a, k in enumerate(ks):
        P = C[k]; s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L[k] = s[-1]
        for nb in (ks[a - 1] if a > 0 else None, ks[a + 1] if a + 1 < len(ks) else None):
            if nb is None: continue
            d = cKDTree(C[nb]).query(P)[0]; near = d < 2.3*R; i = 0; out = []
            while i < len(P):
                if near[i]:
                    j = i
                    while j + 1 < len(P) and near[j + 1]: j += 1
                    out.append(s[i + int(np.argmin(d[i:j + 1]))]); i = j + 1
                else: i += 1
            pos[(k, nb)] = np.array(out)
    return pos, L


def migration(d):
    R = json.load(open(os.path.join(d, 'meta.json')))['R']
    Ca = courses(np.loadtxt(os.path.join(d, 'relaxed_axis.csv'), delimiter=',', skiprows=1))
    Cb = courses(np.loadtxt(os.path.join(d, 'fab_axis.csv'), delimiter=',', skiprows=1), {k: len(P) for k, P in Ca.items()})
    pb, Lb = crossings(Cb, R); pa, La = crossings(Ca, R)
    slid, gap, used, changed = [], [], 0, 0
    for key in pb:
        if key not in pa: continue
        if len(pb[key]) != len(pa[key]) or len(pb[key]) < 2: changed += 1; continue
        used += 1; slid.append(pa[key] - pb[key]); gap.append(np.diff(pa[key])/np.diff(pb[key]) - 1.0)
    total = [La[k]/Lb[k] - 1.0 for k in Lb if k in La]
    if not used: return dict(courses=len(pb), used=0, changed=changed)
    slid, gap = np.concatenate(slid), np.concatenate(gap)
    return dict(courses=len(pb), used=used, changed=changed, slid_med=float(np.median(np.abs(slid))), slid_p95=float(np.percentile(np.abs(slid), 95)), slid_max=float(np.abs(slid).max()),
                gap_med=float(np.median(np.abs(gap))), gap_p95=float(np.percentile(np.abs(gap), 95)), gap_lo=float(gap.min()), gap_hi=float(gap.max()), length=float(np.median(total)), R=R)


if __name__ == '__main__':
    for d in sys.argv[1:]:
        m = migration(d); name = os.path.basename(os.path.normpath(d))
        if not m['used']: print('%-20s no course-neighbour pair kept its number of crossings (%d of %d changed)' % (name, m['changed'], m['courses'])); continue
        print('%-20s yarn slid through a crossing: median %.3f mm, 95th %.3f, max %.3f (R %.3f mm) | yarn between crossings changed: median %.1f %%, 95th %.1f %%, range %+.0f..%+.0f %% |'
              ' course length %+.2f %% | %d course-neighbour pairs matched, %d with a changed crossing count'
              % (name, m['slid_med'], m['slid_p95'], m['slid_max'], m['R'], 100*m['gap_med'], 100*m['gap_p95'], 100*m['gap_lo'], 100*m['gap_hi'], 100*m['length'], m['used'], m['changed']))
