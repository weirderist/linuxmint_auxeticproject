#!/usr/bin/env python3
"""measure_unravel.py - unravelled yarn at the cut SIDES of a piece (K 2026-12-10 evening: the cut Pattern 1 sample's sides unravel by about one loop
length; K's visual estimate). Read-only (never calls relax_state.load).
Definition: at each course END (the left and right sides), the free tail = arc length along the yarn axis from the yarn end to the outermost vertex
that still touches another course (axis distance <= TOUCH x 2R, R = meta R). Unravelled = free tail (relaxed) - free tail (built), in LOOP LENGTHS
(loop length = that course's built yarn length / number of wales). TOUCH = 1.1 (a numerical choice: contact plus a margin).
Two definitions are printed: held = touches any other course (loose), and held = a contact at material points that touched in the built fabric (strict; a neighbour's free tail does not hold).
Usage: python scripts/tools/measure_unravel.py <run folder> [...]   |   --table <fold> [...]: one markdown table   (needs fab_axis.csv, relaxed_axis.csv, meta.json)"""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
TOUCH = 1.1
MATCH = 1.0          # strict rule: a relaxed contact matches a built one when both arc positions agree within MATCH x 2R (numerical choice)

def courses(f):
    A = np.loadtxt(f, delimiter=',', skiprows=1); return [A[A[:, 0] == c, 1:] for c in np.unique(A[:, 0])]

def resample(cs, counts):
    """each course resampled to the given number of points, evenly along its arc. The built file is sampled ~7 x finer than the relaxed one and a coarse
    polyline is ~1 % shorter on the loops; without this the arc positions of the two states drift apart along the course and the strict rule stops matching
    built contacts near the FINISH end (review 2026-12-11: strip finish end median 0.72 -> 0.12 loops). Same rule as measure_migration.courses()."""
    out = []
    for P, n in zip(cs, counts):
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n)
        out.append(np.c_[[np.interp(t, s, P[:, c]) for c in range(3)]].T)
    return out

def contacts(cs, R):
    """touching vertex pairs between different courses: (k, s_k, k2, s_k2) with s = arc position along the course (mm), and the per-vertex touch flag."""
    pts = np.vstack(cs); own = np.concatenate([np.full(len(c), k) for k, c in enumerate(cs)]); tree = cKDTree(pts)
    S = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] for c in cs]); P = []
    for a, b in tree.query_pairs(TOUCH*2*R):
        if own[a] != own[b]: P.append((own[a], S[a], own[b], S[b], a, b))
    return P, own, S

def tails(cs, R, built=None):
    """free tail length at the start and at the end of each course (mm).
    built=None: a vertex is held where it touches ANY vertex of another course (loose).
    built=<built courses> (strict, K 2026-12-10): held only at a PERSISTENT interlooping: it touches another course at a pair of material points that
    already touched in the built fabric (arc positions within MATCH x 2R; the yarn strain is ~0.05 %, so arc length = material coordinate). A course end
    lying against a neighbour's free tail is a new contact and does not count."""
    P, own, S = contacts(cs, R); held = np.zeros(len(own), bool)
    if built is None:
        for k, sa, k2, sb, a, b in P: held[a] = held[b] = True
    else:
        Pb, _, _ = contacts(built, R); tol = MATCH*2*R; ref = {}
        for k, sa, k2, sb, a, b in Pb: ref.setdefault((k, k2), []).append((sa, sb)); ref.setdefault((k2, k), []).append((sb, sa))
        for k, sa, k2, sb, a, b in P:
            if any(abs(sa - u) < tol and abs(sb - v) < tol for u, v in ref.get((k, k2), ())): held[a] = held[b] = True
    off = np.r_[0, np.cumsum([len(c) for c in cs])]; out = []
    for k, c in enumerate(cs):
        idx = np.flatnonzero(held[off[k]:off[k + 1]]); s_ = S[off[k]:off[k + 1]]
        out.append((s_[idx[0]], s_[-1] - s_[idx[-1]]) if len(idx) else (s_[-1], s_[-1]))
    return np.array(out), [float(S[off[k + 1] - 1]) for k in range(len(cs))]

def stats(d):
    """{'loose': {...}, 'strict': {...}, 'loop_mm': median loop length, 'courses', 'wales'}: unravelled length at the cut sides in LOOP LENGTHS (median, mean,
    p90, max, built_tail_median) for both rules, plus the per-course array 'u' (courses x [start end, finish end]). Read-only."""
    m = json.load(open(os.path.join(d, 'meta.json'))); R = m['R']; st = m.get('structure') or {}; ncol = st.get('ncol') or m.get('ncol')
    bf = courses(os.path.join(d, 'fab_axis.csv')); r = courses(os.path.join(d, 'relaxed_axis.csv'))
    if not ncol: ncol = int(round((bf[0][:, 0].max() - bf[0][:, 0].min())/(st.get('W') or m['W'])))
    b = resample(bf, [len(c) for c in r])          # both states at the relaxed resolution (see resample)
    loop = np.array([np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in bf])/ncol          # loop length from the fine built yarn (material length)
    tb, _ = tails(b, R)          # built tail: loose rule (every built contact is an interlooping)
    res = dict(loop_mm=float(np.median(loop)), courses=len(b), wales=int(ncol))
    for strict in (False, True):
        tr, _ = tails(r, R, b if strict else None); u = (tr - tb)/loop[:, None]          # per course: [start end, finish end], in loop lengths
        res['strict' if strict else 'loose'] = dict(median=float(np.median(u)), mean=float(u.mean()), p90=float(np.percentile(u, 90)), max=float(u.max()),
                                                    start_median=float(np.median(u[:, 0])), finish_median=float(np.median(u[:, 1])),
                                                    built_tail_median=float(np.median(tb/loop[:, None])), u=u)
    return res

def report(d):
    s = stats(d); res = {}
    for key, label in (('loose', 'held = touches any other course'), ('strict', 'held = persistent built interlooping')):
        v = s[key]
        print('%s [%s]: %d courses x %d wales, loop length median %.3f mm; unravelled at the sides (loop lengths): median %.2f, mean %.2f, 90th %.2f, max %.2f; built tail median %.2f loops'
              % (os.path.basename(os.path.normpath(d)), label, s['courses'], s['wales'], s['loop_mm'], v['median'], v['mean'], v['p90'], v['max'], v['built_tail_median']))
        res[key] = v['u']
    return res

def table(dirs):
    """Markdown table for the report (2026-12-12, task 77 DONE item 2): unravel at the cut sides of each fold, in loop lengths (K's estimate on the real cut
    Pattern 1 sample: about 1)."""
    rows = ['| fold | courses x wales | loop length mm | strict median | strict 90th | strict max | loose median | loose max |', '|---|---|---|---|---|---|---|---|']
    for d in dirs:
        s = stats(d); a, b = s['strict'], s['loose']
        rows.append('| %s | %d x %d | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f |' % (os.path.basename(os.path.normpath(d)), s['courses'], s['wales'], s['loop_mm'], a['median'], a['p90'], a['max'], b['median'], b['max']))
    return chr(10).join(rows)

if __name__ == '__main__':
    if sys.argv[1:2] == ['--table']: print(table(sys.argv[2:]))
    else:
        for d in sys.argv[1:]: report(d)
