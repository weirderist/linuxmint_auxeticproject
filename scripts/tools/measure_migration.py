"""Yarn length migration between loops (2026-12-09, review tool). The yarn is nearly inextensible here (strain ~0.01 %), so its arc length from the start of a
course is a material coordinate: if a crossing (a contact with another course) sits at arc position s in the built piece and s' after relaxation, s' - s of
yarn has slid through that crossing, and the change in the arc length between two neighbouring crossings is yarn that moved into or out of that stretch of loop
(Poincloux et al. 2018: the yarn slides from stitch to stitch, total length conserved, topology locked).
Crossings: runs of axis points closer than 2.3 R to another course; each run counts at its closest point. Built and relaxed crossings are matched in order
along each course; where a course-neighbour pair lost (or gained) crossings at the yarn ends (cut edges) only those end crossings are trimmed and the interior
is still matched (align(); a changed count is reported, and how many such pairs were kept).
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


END_TRIM_SLIP = 0.25          # UNSOURCED plausibility bound (2026-12-10): an end-trimmed alignment is accepted only when its mean |slid| is below this fraction of the
                              # median built spacing of that pair's crossings; otherwise the lost crossing is taken to be interior and the pair is dropped as before


def align(b, a):
    """Match two in-order crossing lists of one course-neighbour pair. Same count: (b, a, 0, 0) unchanged (the old rule). Different count: the longer list loses
    e = |len(b) - len(a)| crossings at its ENDS only (j at the start, e - j at the end, j chosen for the smallest mean |a - b|); the interior is matched in order.
    Returns (b kept, a kept, trimmed at start, trimmed at end) or None when fewer than 2 remain or the best trim fails the END_TRIM_SLIP check."""
    b, a = np.asarray(b, float), np.asarray(a, float)
    if len(b) == len(a): return (b, a, 0, 0) if len(b) >= 2 else None
    long_b = len(b) > len(a); L, S = (b, a) if long_b else (a, b); m, e = len(S), len(L) - len(S)
    if m < 2: return None
    best = min(range(e + 1), key=lambda j: float(np.mean(np.abs(L[j:j + m] - S))))
    Lk = L[best:best + m]
    if np.mean(np.abs(Lk - S)) >= END_TRIM_SLIP * float(np.median(np.diff(b))): return None
    return ((Lk, S) if long_b else (S, Lk)) + (best, e - best)


def matched(pb, pa):
    """({pair key: (built crossings kept, relaxed crossings kept, trimmed at start, trimmed at end)} for the course-neighbour pairs that can be matched, number of pairs
    whose count changed, number of those kept after trimming unmatched END crossings). A pair with the same count (>= 2) in both states is matched in order, as before;
    a pair whose count changed keeps its interior crossings when the extra crossings lie at the yarn ends (cut edges), see align()."""
    keep, changed, trimmed = {}, 0, 0
    for key in pb:
        if key not in pa: continue
        if len(pb[key]) != len(pa[key]) or len(pb[key]) < 2: changed += 1
        m = align(pb[key], pa[key])
        if m is None: continue
        if m[2] or m[3]: trimmed += 1
        keep[key] = m
    return keep, changed, trimmed


TRACK_WINDOW = 0.5          # geometric bound (2026-12-11): a built crossing is looked for in the relaxed state within +- this fraction of the median built spacing of that
                            # pair's crossings, on BOTH courses; beyond half a spacing two neighbouring crossings cannot be told apart (not a physical constant)


def _arc(P): return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


def tracked(Cb, Ca, R):
    """Crossing match that tolerates FOLDING (2026-12-11, K: 'do whatever is best'): folding makes and breaks contacts between courses, so the in-order match of
    matched() fails (Pattern 1 strip: 2 of 95 pairs). Each BUILT crossing of a course-neighbour pair (course arc s_b, neighbour arc t_b) is followed on its own: in the
    relaxed state the closest approach between the two courses is searched with course arc within s_b +- w and neighbour arc within t_b +- w (w = TRACK_WINDOW x the
    pair's median built crossing spacing); it is matched when that approach is still a contact (< 2.3 R), else it is LOST. New contacts elsewhere are ignored.
    Returns ({pair: (built arcs kept, relaxed arcs kept, first built crossing lost, last built crossing lost)}, crossings total, crossings lost)."""
    ks = sorted(Cb); keep, n_all, n_lost = {}, 0, 0
    for a, k in enumerate(ks):
        Pb, Pa = Cb[k], Ca[k]; sb_k, sa_k = _arc(Pb), _arc(Pa)
        for nb in (ks[a - 1] if a > 0 else None, ks[a + 1] if a + 1 < len(ks) else None):
            if nb is None: continue
            Qb, Qa = Cb[nb], Ca[nb]; tb_n, ta_n = _arc(Qb), _arc(Qa)
            d, idx = cKDTree(Qb).query(Pb); near = d < 2.3*R; i = 0; sb, tb = [], []
            while i < len(Pb):
                if near[i]:
                    j = i
                    while j + 1 < len(Pb) and near[j + 1]: j += 1
                    c = i + int(np.argmin(d[i:j + 1])); sb.append(sb_k[c]); tb.append(tb_n[idx[c]]); i = j + 1
                else: i += 1
            if len(sb) < 2: continue
            w = TRACK_WINDOW*float(np.median(np.diff(sb))); ok_b, ok_a = [], []
            for s0, t0 in zip(sb, tb):
                n_all += 1; mk = np.abs(sa_k - s0) < w; mn = np.abs(ta_n - t0) < w
                if mk.any() and mn.any():
                    dd, _ = cKDTree(Qa[mn]).query(Pa[mk]); c = int(np.argmin(dd))
                    if dd[c] < 2.3*R: ok_b.append(s0); ok_a.append(sa_k[np.flatnonzero(mk)[c]]); continue
                n_lost += 1; ok_b.append(np.nan); ok_a.append(np.nan)
            ok_b, ok_a = np.array(ok_b), np.array(ok_a); m = ~np.isnan(ok_b)
            if m.sum() < 2: continue
            keep[(k, nb)] = (ok_b[m], ok_a[m], int(not m[0]), int(not m[-1]))
    return keep, n_all, n_lost


def landmarks(Cb, Ca, R, method='track'):
    """{course: (s_built, s_relaxed, L_built, L_relaxed, lo, hi)}: the arc positions of every matched crossing of that course (with either neighbour), sorted along the built
    course, plus the yarn ends (0 and the course length); lo..hi = the built arc span where loops can be carried: the yarn ends, except that at an end where a pair of this
    course lost unmatched crossings the span stops at the outermost matched crossing. None for a course with no matched pair. Cb and Ca: same course keys and sampling."""
    pb, Lb = crossings(Cb, R); pa, La = crossings(Ca, R); keep = tracked(Cb, Ca, R)[0] if method == 'track' else matched(pb, pa)[0]; out = {}          # method 'order' = the in-order match (flat pieces, before 2026-12-11)
    for k in Cb:
        ks = [key for key in keep if key[0] == k]
        if not ks: out[k] = None; continue
        sb = np.concatenate([keep[key][0] for key in ks]); sa = np.concatenate([keep[key][1] for key in ks]); o = np.argsort(sb, kind='stable')
        lo = float(sb.min()) if any(keep[key][2] for key in ks) else 0.0; hi = float(sb.max()) if any(keep[key][3] for key in ks) else float(Lb[k])
        sb = np.r_[0.0, sb[o], Lb[k]]; sa = np.maximum.accumulate(np.clip(np.r_[0.0, sa[o], La[k]], 0.0, La[k]))          # crossings with the two neighbours interleave; a swap in order is flattened
        out[k] = (sb, sa, Lb[k], La[k], lo, hi)
    return out


def loop_material(Cb, Ca, R, bounds, method='track'):
    """{course: relative change of the yarn in each loop (array, one per loop; NaN for a loop outside the matched span) or None}. bounds = {course: arc positions of the
    loop boundaries in the BUILT course}. A loop boundary is carried to the relaxed course by the crossings around it (piecewise linear in arc between neighbouring
    crossings), so a loop's yarn after relaxation = the relaxed arc between its two carried boundaries; change = that / its built arc - 1 (negative = yarn slid out of the
    loop through its crossings). On a course that lost crossings at a cut end, loops reaching beyond the outermost matched crossing at that end are NaN (unknown)."""
    lm = landmarks(Cb, Ca, R, method); out = {}
    for k, b in bounds.items():
        if lm.get(k) is None: out[k] = None; continue
        sb, sa, _, _, lo, hi = lm[k]; b = np.asarray(b, float); a = np.interp(b, sb, sa); db = np.diff(b)
        v = np.where(db > 0, np.diff(a)/np.where(db > 0, db, 1.0) - 1.0, 0.0)
        tol = 1e-9 * max(1.0, float(sb[-1])); inside = (b[:-1] >= lo - tol) & (b[1:] <= hi + tol)
        out[k] = np.where(inside, v, np.nan)
    return out


def _sinker_middles(P, v, c, n):
    """(arc positions of the n - 1 sinker-loop middles of a course of n loops, course length), NaN where one is not found. Height = along the local wale direction v (n, 3) from the loop centres c. The middle of a sinker
    loop = half way between the points where the falling leg before it and the rising leg after it pass ONE level, midway between the sinker loop and the lower of the two needle-loop heads beside it: the legs are the
    steepest part of the loop, so both crossings are sharp, and one common level keeps loops of unequal height from shifting the middle."""
    s = _arc(P); L = s[-1]; ls = L/n; u = s/ls - 0.5; at = lambda A: np.stack([np.interp(u, np.arange(n), A[:, i]) for i in range(3)], 1); w = at(v); w /= np.linalg.norm(w, axis=1)[:, None]; h = np.sum((P - at(c))*w, 1)
    H = np.r_[0.0, np.cumsum(0.5*(h[1:] + h[:-1])*np.diff(s))]; lo, hi = np.maximum(s - 0.06*ls, 0), np.minimum(s + 0.06*ls, L); h = (np.interp(hi, s, H) - np.interp(lo, s, H))/(hi - lo)          # running mean over an eighth of a loop length
    T = []
    for i in range(n): m = np.flatnonzero((s >= i*ls) & (s <= (i + 1)*ls)); T.append(int(m[np.argmax(h[m])]))
    def cross(i, j, lev):
        k = np.arange(i, j + 1); g = h[k] - lev; z = np.flatnonzero(g[:-1]*g[1:] <= 0)
        if j <= i or not len(z): return np.nan
        q = z[len(z)//2]; f = g[q]/(g[q] - g[q + 1]) if g[q] != g[q + 1] else 0.0; return float(s[k[q]] + f*(s[k[q] + 1] - s[k[q]]))
    mid = []
    for a, b in zip(T, T[1:]):
        o = a + int(np.argmin(h[a:b + 1])); lev = 0.5*(h[o] + min(h[a], h[b])); mid.append(0.5*(cross(a, o, lev) + cross(o, b, lev)))
    return np.array(mid), float(L)


def loop_material_shape(Cb, Ca, n):
    """{course: relative change of the yarn in each of its n loops, in yarn order}, from the loops' own SHAPE (S10 22 Dec). A loop runs from the middle of one sinker loop to the middle of the next (the first and last from / to
    the yarn end), a sinker middle = half way between the legs on either side of it (_sinker_middles), measured the same way in the build and in the relaxed piece. No contacts are used: loop_material carried
    the boundaries by the crossings, and a touching point that wanders along the yarn read as yarn moving between loops (interior values of the m3 fabrics: median 5.8 % for jersey against 1.6 % here, 95th percentile
    up to 17 % against 1-4 %). The values of a course, weighted by the built loops, add up to its change of length. NaN where a leg is not found."""
    ks = sorted(Cb); cen = {}
    for w, C in (('b', Cb), ('a', Ca)):
        for k in ks:          # loop centres = means over equal arc shares, integrated along the yarn (counting vertices moved a centre when one lay on a border)
            s = _arc(C[k]); I = np.vstack([np.zeros(3), np.cumsum(0.5*(C[k][1:] + C[k][:-1])*np.diff(s)[:, None], axis=0)]); q = np.linspace(0.0, s[-1], n + 1); cen[w, k] = np.diff(np.stack([np.interp(q, s, I[:, i]) for i in range(3)], 1), axis=0)/(s[-1]/n)
    out = {}
    for r, k in enumerate(ks):
        lo, hi = ks[max(r - 1, 0)], ks[min(r + 1, len(ks) - 1)]; e = {}
        for w, C in (('b', Cb), ('a', Ca)):
            same = lambda q: cen[w, q] if np.linalg.norm(cen['b', q][0] - cen['b', k][0]) <= np.linalg.norm(cen['b', q][-1] - cen['b', k][0]) else cen[w, q][::-1]          # neighbours in this course's loop order (courses may run back and forth)
            v = same(hi) - same(lo); v = v/np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]; mid, L = _sinker_middles(C[k], v, cen[w, k], n); e[w] = np.r_[0.0, mid, L]
        out[k] = np.diff(e['a'])/np.diff(e['b']) - 1.0
    return out


def migration(d, method='track'):
    R = json.load(open(os.path.join(d, 'meta.json')))['R']
    Ca = courses(np.loadtxt(os.path.join(d, 'relaxed_axis.csv'), delimiter=',', skiprows=1))
    Cb = courses(np.loadtxt(os.path.join(d, 'fab_axis.csv'), delimiter=',', skiprows=1), {k: len(P) for k, P in Ca.items()})
    pb, Lb = crossings(Cb, R); pa, La = crossings(Ca, R)
    slid, gap = [], []
    if method == 'track': keep, n_all, n_lost = tracked(Cb, Ca, R); changed, trimmed = n_lost, sum(1 for v in keep.values() if v[2] or v[3])
    else: keep, changed, trimmed = matched(pb, pa); n_all = None
    used = len(keep)
    for sb, sa, _, _ in keep.values(): slid.append(sa - sb); gap.append(np.diff(sa)/np.diff(sb) - 1.0)
    total = [La[k]/Lb[k] - 1.0 for k in Lb if k in La]
    if not used: return dict(courses=len(pb), used=0, changed=changed, trimmed=0)
    slid, gap = np.concatenate(slid), np.concatenate(gap)
    return dict(method=method, crossings=n_all, courses=len(pb), used=used, changed=changed, trimmed=trimmed, slid_med=float(np.median(np.abs(slid))), slid_p95=float(np.percentile(np.abs(slid), 95)), slid_max=float(np.abs(slid).max()),
                gap_med=float(np.median(np.abs(gap))), gap_p95=float(np.percentile(np.abs(gap), 95)), gap_lo=float(gap.min()), gap_hi=float(gap.max()), length=float(np.median(total)), R=R)


if __name__ == '__main__':
    meth = 'order' if '--order' in sys.argv else 'track'
    for d in [a for a in sys.argv[1:] if a != '--order']:
        m = migration(d, meth); name = os.path.basename(os.path.normpath(d))
        if not m['used']: print('%-20s no course-neighbour pair could be matched (%s)' % (name, meth)); continue
        print(('%-20s yarn slid through a crossing: median %.3f mm, 95th %.3f, max %.3f (R %.3f mm) | yarn between crossings changed: median %.1f %%, 95th %.1f %%, range %+.0f..%+.0f %% |'
              ' course length %+.2f %% | %d course-neighbour pairs matched' % (name, m['slid_med'], m['slid_p95'], m['slid_max'], m['R'], 100*m['gap_med'], 100*m['gap_p95'], 100*m['gap_lo'], 100*m['gap_hi'], 100*m['length'], m['used']))
              + (' (tracked: %d of %d built crossings lost, %d pairs with a lost end crossing)' % (m['changed'], m['crossings'], m['trimmed']) if meth == 'track'
                 else ', %d with a changed crossing count (%d kept after trimming unmatched end crossings)' % (m['changed'], m['trimmed'])))
