"""Relaxed plan area per stitch over loop length squared (A/L^2), interior stitches only: the relaxation yardstick of REPORT_NOTES 6.61
(Singal et al. 2024 Supp. Tables 3, 5, 6 measure A/L^2 of plain knits; machine cotton stockinette 0.0497, garter/rib/seed = 0.55/0.55/0.79 of it).
    python scripts/tools/measure_relaxation.py <result folder> ... [--built]      (built = fab_axis.csv, L from the polyline instead of relaxed_l0.csv)
L = rest length of one course yarn / stitches per course. A = w x c: w = in-plane distance between the course's 1/4 and 3/4 arc-length points / (stitches/2),
c = in-plane spacing of the course centroids. Only the middle half of the courses and of each course is used; the plane is the PCA plane of that region
(removes a rigid tilt, not curl)."""
import sys, os, json, numpy as np


def area_ratio(X, crs, nc, ns, L):
    """(w, c, A/L^2) of the middle half; X (n, 3) axis points, crs (n,) course index, L loop length (rest length per stitch)."""
    lo, hi = nc//4, nc - nc//4
    mids = [X[crs == k][len(X[crs == k])//4: 3*len(X[crs == k])//4] for k in range(lo, hi)]
    allm = np.concatenate(mids); cen = allm.mean(0); e = np.linalg.svd(allm - cen)[2][:2]
    pr = lambda Y: (Y - cen) @ e.T
    ws = []
    for k in range(lo, hi):
        Y = X[crs == k]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]
        a, b = (Y[min(np.searchsorted(s, f*s[-1]), len(Y) - 1)] for f in (0.25, 0.75))
        ws.append(np.linalg.norm(pr(b) - pr(a))/(ns/2))
    cents = np.array([pr(m).mean(0) for m in mids]); c = np.linalg.norm(cents[-1] - cents[0])/(hi - 1 - lo)
    w = float(np.mean(ws)); return w, c, w*c/L**2


def loop_centres(Y, ns):
    """(ns, 3) mean point of each stitch window (equal arc-length shares of the course yarn); independent of the yarn's direction and loop phase."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]; j = np.minimum((s/s[-1]*ns).astype(int), ns - 1)
    return np.array([Y[j == i].mean(0) for i in range(ns)])


def area_ratio_surface(X, crs, nc, ns, L, per=2):
    """(w, c, A/L^2) from neighbouring loop centres in the middle half (medians), measured along the fabric: unchanged when the piece rolls or
    curls without stretching (15 Dec: the 16 x 16 jersey rolled into a near tube, where the plan measure area_ratio is meaningless).
    per = 2 measures over two stitches / two courses and halves: knit and purl loop centres sit on opposite faces in rib (wales), garter
    (courses) and seed (both), and that zigzag through the thickness is not fabric area; the cost is a chord error on a tight roll (per 1 vs 2 shows it)."""
    lo, hi = nc//4, nc - nc//4; a, b = ns//4, ns - ns//4
    C = [loop_centres(X[crs == k], ns) for k in range(lo, min(hi + per, nc))]
    for i in range(1, len(C)):          # courses are knitted back and forth: put every course in the first one's column order
        if np.linalg.norm(C[i][0] - C[i - 1][0]) > np.linalg.norm(C[i][-1] - C[i - 1][0]): C[i] = C[i][::-1]
    w = np.median([np.linalg.norm(Ck[a + per:b] - Ck[a:b - per], axis=1) for Ck in C[:hi - lo]])/per
    c = np.median([np.linalg.norm(C[i + per][a:b] - C[i][a:b], axis=1) for i in range(len(C) - per)])/per
    return float(w), float(c), float(w*c/L**2)


def measure(d, built=False):
    m = json.load(open(os.path.join(d, 'meta.json'))); nc, ns = int(m['courses']), int(m['stitches_per_course'])
    P = np.genfromtxt(os.path.join(d, 'fab_axis.csv' if built else 'relaxed_axis.csv'), delimiter=',', names=True)
    crs = P['course'].astype(int); X = np.c_[P['x'], P['y'], P['z']]; lo, hi = nc//4, nc - nc//4
    if built:
        Ls = [np.linalg.norm(np.diff(X[crs == k], axis=0), axis=1).sum() for k in range(lo, hi)]
    else:
        l0 = np.genfromtxt(os.path.join(d, 'relaxed_l0.csv'), delimiter=',', names=True); Ls = [l0['l0'][l0['course'] == k].sum() for k in range(lo, hi)]
    L = float(np.mean(Ls))/ns
    return (L,) + area_ratio(X, crs, nc, ns, L) + area_ratio_surface(X, crs, nc, ns, L) + area_ratio_surface(X, crs, nc, ns, L, 1)[2:] + (lo, hi - 1, nc)


if __name__ == '__main__':
    built = '--built' in sys.argv
    for d in (a for a in sys.argv[1:] if a != '--built'):
        L, w, c, r, ws, cs, rs, r1, lo, hi, nc = measure(d, built)
        print('%s%s: L %.3f mm | SURFACE (judged, over 2) w %.3f, c %.3f, A/L^2 %.4f | over 1 %.4f | plan w %.3f, c %.3f, A/L^2 %.4f (courses %d-%d of %d)' % (os.path.basename(os.path.normpath(d)), ' BUILT' if built else '', L, ws, cs, rs, r1, w, c, r, lo, hi, nc))
        # GHOST H 21 Dec (AUDIT A08): the relaxed stitch densities beside the input ones (CPI = 25.4 / course spacing, WPI = 25.4 / wale spacing, mm), so a
        # judge's counts (measured on relaxed fabric) can be compared with what the model relaxes to; plan = seen from above, surface = along the fabric
        try: mj = json.load(open(os.path.join(d, 'meta.json'))); st_ = mj.get('structure') or {}; ci, wi = st_.get('cpi') or mj.get('cpi'), st_.get('wpi') or mj.get('wpi')
        except Exception: ci = wi = None
        print('   relaxed counts: SURFACE CPI %.1f, WPI %.1f | PLAN CPI %.1f, WPI %.1f | input (as-knit grid) CPI %s, WPI %s' % (25.4/cs, 25.4/ws, 25.4/c, 25.4/w, ci, wi))
