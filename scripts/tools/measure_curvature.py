"""Curvature of a relaxed piece in 1/mm, comparable with tile_sim's natural curvature (+ = toward +z, the back). Review tool, 2026-12-09.
kx: a circle fitted (Kasa least squares) to every course in the x-z plane; ky: to every wale column in the y-z plane, a column being the vertices at the same
share of their course's length (relaxed and built files need not list the same vertices; the number of columns is the built width / W).
Prints the median over courses / columns for the whole piece and for the two outer stitches at each side (an edge roll shows there first), after
turning the relaxed piece back onto the built one (best rigid fit of the interior loops), since a free piece may turn as a whole.
    python scripts/tools/measure_curvature.py <run folder> ...      (folders with fab_axis.csv, relaxed_axis.csv, meta.json)"""
import json, os, sys
import numpy as np


def kasa(u, z, n=5):
    """Signed curvature of the least-squares circle through the points (u, z): + when its centre lies at +z of the points (needs n points)."""
    if len(u) < n: return np.nan
    P = np.c_[u, z] - [np.mean(u), np.mean(z)]; _, s, Vt = np.linalg.svd(P, full_matrices=False)
    if s[1] < 0.1*s[0]:          # shallow (near-straight) points: the circle fit is ill-conditioned there; a parabola across the main direction instead
        return 2*np.polyfit(P @ Vt[0], P @ Vt[1], 2)[0]*np.sign(Vt[1][1])
    D, E, F = np.linalg.lstsq(np.c_[u, z, np.ones_like(u)], -(u*u + z*z), rcond=None)[0]
    uc, zc = -D/2, -E/2; r2 = uc*uc + zc*zc - F
    return np.sign(zc - z.mean())/np.sqrt(r2) if r2 > 0 else np.nan


def loop_grid(d, axes):
    """One point per loop (mean of its vertices), courses x columns x 3. The loop zigzag of +-R would bias a circle fitted to the raw axis (a flat build read
    0.27 /mm instead of 0). Relaxed and built files need not list the same vertices: a column is the vertices at the same share of their course's length."""
    m = json.load(open(os.path.join(d, 'meta.json'))); W = m['W']
    B = np.loadtxt(os.path.join(d, 'fab_axis.csv'), delimiter=',', skiprows=1); A = np.loadtxt(os.path.join(d, axes), delimiter=',', skiprows=1)
    ncol = max(1, int(round(np.ptp(B[:, 1])/W))); t = np.zeros(len(A))
    for k in np.unique(A[:, 0]):          # share of the course's length at every vertex (rows of a course are in yarn order)
        i = np.flatnonzero(A[:, 0] == k); s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(A[i, 1:4], axis=0), axis=1))]; t[i] = s/max(s[-1], 1e-12)
    col = np.minimum((t*ncol).astype(int), ncol - 1); ks = np.unique(A[:, 0]); G = np.full((len(ks), ncol, 3), np.nan)
    for a, k in enumerate(ks):
        for j in range(ncol):
            q = (A[:, 0] == k) & (col == j)
            if q.any(): G[a, j] = A[q, 1:4].mean(0)
    return G


def align(G, G0):
    """G turned and moved onto G0 by the best rigid fit (Kabsch) of the interior loops (outer 2 rows / columns left out when the piece is big enough):
    a free piece may turn as a whole (nothing holds it since the corotation fix), which is not curl."""
    nr, nc = G.shape[:2]; r0, c0 = (2 if nr > 6 else 0), (2 if nc > 6 else 0)
    P, Q = G[r0:nr - r0, c0:nc - c0].reshape(-1, 3), G0[r0:nr - r0, c0:nc - c0].reshape(-1, 3); ok = ~(np.isnan(P).any(1) | np.isnan(Q).any(1)); P, Q = P[ok], Q[ok]
    mp, mq = P.mean(0), Q.mean(0); U, _, Vt = np.linalg.svd((P - mp).T @ (Q - mq)); d = np.sign(np.linalg.det(Vt.T @ U.T))
    Rm = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    return (G - mp) @ Rm.T + mq, float(np.degrees(np.arccos(np.clip((np.trace(Rm) - 1)/2, -1, 1))))


def stats(G):
    ok = lambda P: P[~np.isnan(P).any(1)]; nr, ncol = G.shape[:2]
    kx = [kasa(*ok(G[a][:, [0, 2]]).T) for a in range(nr)]
    kx_edge = [np.nanmean([kasa(*ok(G[a][e][:, [0, 2]]).T, n=3) for e in (slice(0, 3), slice(ncol - 3, ncol))]) for a in range(nr)]
    ky = [kasa(*ok(G[:, j][:, [1, 2]]).T) for j in range(ncol)]
    return np.nanmedian(kx), np.nanmedian(kx_edge), np.nanmedian(ky), np.nanmean([ky[0], ky[-1]])


def curvatures(d, axes='relaxed_axis.csv'):
    """(kx, kx at the outer stitches, ky, ky at the outer columns) of the relaxed piece after removing its rigid turn, and the turn in degrees."""
    G0 = loop_grid(d, 'fab_axis.csv'); G = G0 if axes == 'fab_axis.csv' else loop_grid(d, axes)
    Ga, turn = align(G, G0)
    return stats(Ga) + (turn,)


if __name__ == '__main__':
    for d in sys.argv[1:]:
        r, b = curvatures(d), curvatures(d, 'fab_axis.csv')          # built values for reference: a flat build reads 0
        print('%-22s kx %+.3f /mm (built %+.3f)   ky %+.3f /mm (built %+.3f)   edge stitches kx %+.3f, edge columns ky %+.3f   (rigid turn removed: %.0f deg)'
              % (os.path.basename(os.path.normpath(d)), r[0], b[0], r[2], b[2], r[1], r[3], r[4]))
