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


def measure(d, built=False):
    m = json.load(open(os.path.join(d, 'meta.json'))); nc, ns = int(m['courses']), int(m['stitches_per_course'])
    P = np.genfromtxt(os.path.join(d, 'fab_axis.csv' if built else 'relaxed_axis.csv'), delimiter=',', names=True)
    crs = P['course'].astype(int); X = np.c_[P['x'], P['y'], P['z']]; lo, hi = nc//4, nc - nc//4
    if built:
        Ls = [np.linalg.norm(np.diff(X[crs == k], axis=0), axis=1).sum() for k in range(lo, hi)]
    else:
        l0 = np.genfromtxt(os.path.join(d, 'relaxed_l0.csv'), delimiter=',', names=True); Ls = [l0['l0'][l0['course'] == k].sum() for k in range(lo, hi)]
    L = float(np.mean(Ls))/ns
    return (L,) + area_ratio(X, crs, nc, ns, L) + (lo, hi - 1, nc)


if __name__ == '__main__':
    built = '--built' in sys.argv
    for d in (a for a in sys.argv[1:] if a != '--built'):
        L, w, c, r, lo, hi, nc = measure(d, built)
        print('%s%s: L %.3f mm, w %.3f, c %.3f, A %.3f mm2, A/L^2 %.4f (courses %d-%d of %d)' % (os.path.basename(os.path.normpath(d)), ' BUILT' if built else '', L, w, c, w*c, r, lo, hi, nc))
