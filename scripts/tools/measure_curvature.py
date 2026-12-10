"""Curvature of a relaxed piece in 1/mm, comparable with tile_sim's natural curvature (+ = toward +z, the back). Review tool, 2026-12-09.
kx: a circle fitted (Taubin algebraic fit, Chernov's SVD form) to every course in the x-z plane; ky: to every wale column in the y-z plane, a column being the vertices at the
same share of their course's length (relaxed and built files need not list the same vertices; the number of columns is the built width / W).
Prints the median over courses / columns for the whole piece and for the two outer stitches at each side (an edge roll shows there first), after
turning the relaxed piece back onto the built one (best rigid fit of the interior loops), since a free piece may turn as a whole. Appended to that line:
the interquartile range over courses / columns and the number of points each edge fit used.
    python scripts/tools/measure_curvature.py <run folder> ...      (folders with fab_axis.csv, relaxed_axis.csv, meta.json)
Method sources (cited from the task brief; the original papers were NOT opened by the author of this code, so the page numbers are UNCHECKED here):
  Taubin G. (1991) IEEE Trans. Pattern Anal. Mach. Intell. 13(11):1115-1138 (the algebraic circle fit with the gradient-weighted constraint);
  Chernov N., Lesort C. (2005) J. Math. Imaging Vision 23:239-252 (least-squares circle fits; the SVD form of the Taubin fit used below).
  Rigid fit: Kabsch (1976) Acta Cryst. A32:922-923 (rotation by SVD of the covariance; the reflection is excluded by the determinant sign)."""
import json, os, sys
import numpy as np


def taubin(u, z, n=5):
    """Signed curvature of the Taubin circle through the points (u, z): + when its centre lies at +z of the points (needs n points).
    Chernov's SVD form: centre the points, Z = u^2 + z^2, Z0 = (Z - mean Z)/(2 sqrt(mean Z)), smallest right singular vector A of [Z0 u z] gives the circle
    A0 (u^2+z^2) + A1 u + A2 z + A3 = 0 with A0 -> 0 for collinear points, so a straight band reads curvature 0 with no switch to another model."""
    u = np.asarray(u, float); z = np.asarray(z, float)
    if len(u) < n: return np.nan
    X, Y = u - u.mean(), z - z.mean(); Z = X*X + Y*Y; Zm = Z.mean()
    if Zm <= 0: return np.nan
    Z0 = (Z - Zm)/(2*np.sqrt(Zm)); A = np.linalg.svd(np.c_[Z0, X, Y], full_matrices=False)[2][2].copy()
    A0 = A[0]/(2*np.sqrt(Zm)); A1, A2 = A[1], A[2]; A3 = -Zm*A0
    D2 = A1*A1 + A2*A2 - 4*A0*A3
    if D2 <= 0: return np.nan
    return float(-2*A0*np.sign(A2)/np.sqrt(D2)) if A2 != 0 else 0.0     # centre (-A1/2A0, -A2/2A0) is at +z of the points when -A2/A0 > 0


kasa = taubin          # old name, kept importable (tests and notes use it)


def loop_grid_from(B, A, W):
    """One point per loop (mean of its vertices), courses x columns x 3, from the built axis B and the axis A (arrays course,x,y,z). The loop zigzag of +-R would bias a
    circle fitted to the raw axis (a flat build read 0.27 /mm instead of 0). A column is the vertices at the same share of their course's length."""
    ncol = max(1, int(round(np.ptp(B[:, 1])/W))); t = np.zeros(len(A))
    for k in np.unique(A[:, 0]):          # share of the course's length at every vertex (rows of a course are in yarn order)
        i = np.flatnonzero(A[:, 0] == k); s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(A[i, 1:4], axis=0), axis=1))]; t[i] = s/max(s[-1], 1e-12)
    col = np.minimum((t*ncol).astype(int), ncol - 1); ks = np.unique(A[:, 0]); G = np.full((len(ks), ncol, 3), np.nan)
    for a, k in enumerate(ks):
        for j in range(ncol):
            q = (A[:, 0] == k) & (col == j)
            if q.any(): G[a, j] = A[q, 1:4].mean(0)
    return G


def loop_grid(d, axes):
    m = json.load(open(os.path.join(d, 'meta.json')))
    B = np.loadtxt(os.path.join(d, 'fab_axis.csv'), delimiter=',', skiprows=1); A = np.loadtxt(os.path.join(d, axes), delimiter=',', skiprows=1)
    return loop_grid_from(B, A, m['W'])


def rigid_fit(G, G0):
    """Best rigid motion (Kabsch) of the interior loops of G onto those of G0 (outer 2 rows / columns left out when the piece is big enough).
    Returns (Rm, mp, mq, turn_deg): a point X of the relaxed piece goes to (X - mp) @ Rm.T + mq (see apply_rigid)."""
    nr, nc = G.shape[:2]; r0, c0 = (2 if nr > 6 else 0), (2 if nc > 6 else 0)
    P, Q = G[r0:nr - r0, c0:nc - c0].reshape(-1, 3), G0[r0:nr - r0, c0:nc - c0].reshape(-1, 3); ok = ~(np.isnan(P).any(1) | np.isnan(Q).any(1)); P, Q = P[ok], Q[ok]
    mp, mq = P.mean(0), Q.mean(0); U, _, Vt = np.linalg.svd((P - mp).T @ (Q - mq)); d = np.sign(np.linalg.det(Vt.T @ U.T))
    Rm = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    return Rm, mp, mq, float(np.degrees(np.arccos(np.clip((np.trace(Rm) - 1)/2, -1, 1))))


def apply_rigid(X, Rm, mp, mq):
    return (X - mp) @ Rm.T + mq


def align(G, G0):
    """G turned and moved onto G0 by the best rigid fit of the interior loops: a free piece may turn as a whole (nothing holds it since the corotation fix), which is not curl."""
    Rm, mp, mq, turn = rigid_fit(G, G0)
    return apply_rigid(G, Rm, mp, mq), turn


def iqr(v):
    v = np.asarray(v, float); v = v[~np.isnan(v)]
    return float(np.subtract(*np.percentile(v, [75, 25]))) if len(v) else np.nan


def stats_detail(G):
    """Per-course / per-column values, the median summaries and the number of points of every edge fit."""
    ok = lambda P: P[~np.isnan(P).any(1)]; nr, ncol = G.shape[:2]
    kx = [taubin(*ok(G[a][:, [0, 2]]).T) for a in range(nr)]
    ex = [[ok(G[a][e][:, [0, 2]]) for e in (slice(0, 3), slice(ncol - 3, ncol))] for a in range(nr)]
    kx_edge = [np.nanmean([taubin(*p.T, n=3) for p in pr]) for pr in ex]
    n_edge_x = [len(p) for pr in ex for p in pr]
    ky = [taubin(*ok(G[:, j][:, [1, 2]]).T) for j in range(ncol)]
    n_edge_y = [len(ok(G[:, j][:, [1, 2]])) for j in (0, ncol - 1)]
    return dict(kx=kx, kx_edge=kx_edge, ky=ky, n_edge_x=n_edge_x, n_edge_y=n_edge_y,
                med=(np.nanmedian(kx), np.nanmedian(kx_edge), np.nanmedian(ky), np.nanmean([ky[0], ky[-1]])))


def stats(G):
    return stats_detail(G)['med']


def curvatures_from(B, A, W):
    """curvatures() on arrays; also returns the detail dict last."""
    G0 = loop_grid_from(B, B, W); G = loop_grid_from(B, A, W); Ga, turn = align(G, G0)
    det = stats_detail(Ga); return det['med'] + (turn,), det


def curvatures(d, axes='relaxed_axis.csv'):
    """(kx, kx at the outer stitches, ky, ky at the outer columns) of the relaxed piece after removing its rigid turn, and the turn in degrees."""
    return curvatures_detail(d, axes)[0]


def curvatures_detail(d, axes='relaxed_axis.csv'):
    G0 = loop_grid(d, 'fab_axis.csv'); G = G0 if axes == 'fab_axis.csv' else loop_grid(d, axes)
    Ga, turn = align(G, G0); det = stats_detail(Ga)
    return det['med'] + (turn,), det


if __name__ == '__main__':
    for d in sys.argv[1:]:
        (r, det), b = curvatures_detail(d), curvatures(d, 'fab_axis.csv')          # built values for reference: a flat build reads 0
        print('%-22s kx %+.3f /mm (built %+.3f)   ky %+.3f /mm (built %+.3f)   edge stitches kx %+.3f, edge columns ky %+.3f   (rigid turn removed: %.0f deg)'
              '   IQR kx %.3f ky %.3f edge-kx %.3f   edge fit points kx %s ky %s'
              % (os.path.basename(os.path.normpath(d)), r[0], b[0], r[2], b[2], r[1], r[3], r[4], iqr(det['kx']), iqr(det['ky']), iqr(det['kx_edge']),
                 '%d-%d' % (min(det['n_edge_x']), max(det['n_edge_x'])), '%d-%d' % (min(det['n_edge_y']), max(det['n_edge_y']))))
