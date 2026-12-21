"""fabric_strain.py - in-surface strain of the fabric per stitch, from stitch (loop) centres (2026-12-08, K: 'colour strain map' in the simulator).
Each loop = one stitch of one course; its centre = the mean of its yarn vertices. Course-direction strain e_c = |G[i, j+1] - G[i, j-1]| / (same as built) - 1 (one-sided at the edges),
wale-direction e_w the same along i, area strain = (1 + e_c)(1 + e_w) - 1. 3D distances: the strain of the fabric surface (a fold that keeps lengths shows ~0), not the projected size.
Used by webui/runview.py (field 'fabric') and sim_suite.py (the infinite view)."""
import numpy as np

def loop_centres(curves, ids, ncol):
    """(ncourse, ncol, 3) mean vertex position per loop; NaN where a loop has no vertex. ids[i][k] = loop (column) of vertex k of course i."""
    G = np.full((len(curves), ncol, 3), np.nan)
    for i, (P, v) in enumerate(zip(curves, ids)):
        n = np.bincount(v, minlength=ncol)[:ncol]
        for a in range(3): G[i, :, a] = np.where(n > 0, np.bincount(v, P[:, a], minlength=ncol)[:ncol] / np.maximum(n, 1), np.nan)
    return G

def _span(G, axis, surface=True):
    """Length from the neighbour on one side to the neighbour on the other side along `axis` (one-sided at the ends).
    surface=True (GHOST H 21 Dec, AUDIT A29): ALONG the surface, |G[i+1] - G[i]| + |G[i] - G[i-1]|, so a crease between neighbouring loops that keeps
    the loop-to-loop distances reads ~0, as the module note says; surface=False: the CHORD |G[i+1] - G[i-1]| used before, which reads a crease of
    turning angle theta as compression 1 - cos(theta / 2) (90 deg: -29 %) - garter / rib / Anas pleats showed as compression."""
    n = G.shape[axis]
    if n < 2: return np.full(G.shape[:2], np.nan)
    lo = np.clip(np.arange(n) - 1, 0, n - 1); hi = np.clip(np.arange(n) + 1, 0, n - 1)
    if not surface: return np.linalg.norm(np.take(G, hi, axis) - np.take(G, lo, axis), axis=-1)
    mid = np.arange(n)
    return np.linalg.norm(np.take(G, hi, axis) - np.take(G, mid, axis), axis=-1) + np.linalg.norm(np.take(G, mid, axis) - np.take(G, lo, axis), axis=-1)

def grid_strain(G0, G1, surface=True):
    """(e_course, e_wale, area) per loop from the as-built centres G0 and the shown centres G1 (both (ncourse, ncol, 3)); surface: see _span."""
    with np.errstate(invalid='ignore', divide='ignore'):
        ec = _span(G1, 1, surface) / _span(G0, 1, surface) - 1.0; ew = _span(G1, 0, surface) / _span(G0, 0, surface) - 1.0
    return ec, ew, (1.0 + ec) * (1.0 + ew) - 1.0

def per_vertex(grid, ids):
    """Loop values (ncourse, ncol) spread to every vertex: one array per course concatenated, in file order."""
    return np.concatenate([grid[i][v] for i, v in enumerate(ids)])

if __name__ == '__main__':          # self-check: a 10 % course stretch and a pure fold (lengths kept) of a 6 x 8 loop grid
    jj, ii = np.meshgrid(np.arange(8.0), np.arange(6.0)); G0 = np.stack([jj, ii, 0 * ii], -1)
    ec, ew, a = grid_strain(G0, G0 * [1.1, 1.0, 1.0]); assert np.allclose(ec, 0.1) and np.allclose(ew, 0) and np.allclose(a, 0.1)
    th = jj * 0.2; G1 = np.stack([np.sin(th) / 0.2, ii, (1 - np.cos(th)) / 0.2], -1)          # rolled about y, arc length kept
    ec, ew, a = grid_strain(G0, G1); assert np.abs(ec).max() < 0.01 and np.allclose(ew, 0), ec
    c45 = np.cos(np.pi / 4); G2 = np.stack([jj * c45, ii, (jj % 2) * c45], -1)          # GHOST H 21 Dec: an ACCORDION, 90 deg creases at every loop, loop-to-loop lengths kept
    ec, ew, a = grid_strain(G0, G2); assert np.abs(ec).max() < 1e-12 and np.allclose(ew, 0), ec          # along the surface: no strain
    ec, ew, a = grid_strain(G0, G2, surface=False); assert np.allclose(ec[:, 1:-1], c45 - 1), ec          # the old chord reading: -29 % 'compression'
    P = [np.c_[np.arange(16.0) / 2, np.full(16, i), np.zeros(16)] for i in range(3)]; ids = [(np.arange(16) // 2) for _ in range(3)]
    G = loop_centres(P, ids, 8); assert np.allclose(G[1, 3], [3.25, 1, 0]) and per_vertex(np.arange(24.0).reshape(3, 8), ids).shape == (48,)
    print('ALL OK')

def loop_ids(fine, flat, W, ncol):
    """Loop (column) index of every solver vertex, per course, from the BUILD's loop boundaries (loop_grade.course_boundaries: control points on x = k W of the
    fine as-built curve, else the first crossing; as webui/runview.py). fine: as-built course curves (fab_axis.csv), flat: the solver's flat courses (same order)."""
    import loop_grade as lg
    out = []
    for P, X in zip(fine, flat):
        beta = lg.course_boundaries(np.asarray(P, float), np.asarray(X, float), W, ncol)[1]; out.append(np.clip(np.searchsorted(beta, np.arange(len(X)), side='right') - 1, 0, ncol - 1))
    return out

def loop_spacing_report(flat, now, ids, ncol, band):
    """Spacing between ACTUAL LOOP CENTRES (each loop's own vertices: course i, loop j), as Munden's kc / kw count loops (2026-12-10, review: the W x C cell grid of
    relax_solver.loop_spacing mixes two courses per cell and smooths distortion). Wale spacing = neighbours along a course (i, j)-(i, j+1) (Munden kw); course
    spacing = neighbours across courses (i, j)-(i+1, j) (kc). Edge pairs touch the first / last course or loop column. Returns medians / p95 as spacing_report."""
    G0, G1 = loop_centres(flat, ids, ncol), loop_centres(now, ids, ncol); nI, nJ = G0.shape[:2]
    def ratio(a0, b0, a1, b1): return np.abs(np.linalg.norm(b1 - a1, axis=-1)/np.linalg.norm(b0 - a0, axis=-1) - 1.0)
    rw = ratio(G0[:, :-1], G0[:, 1:], G1[:, :-1], G1[:, 1:]); rc = ratio(G0[:-1], G0[1:], G1[:-1], G1[1:])
    I, J = np.meshgrid(np.arange(nI), np.arange(nJ - 1), indexing='ij'); ew = (I == 0) | (I == nI - 1) | (J == 0) | (J + 1 == nJ - 1)
    I2, J2 = np.meshgrid(np.arange(nI - 1), np.arange(nJ), indexing='ij'); ec = (J2 == 0) | (J2 == nJ - 1) | (I2 == 0) | (I2 + 1 == nI - 1)
    rw, ew, rc, ec = rw.ravel(), ew.ravel(), rc.ravel(), ec.ravel(); kw, kc = np.isfinite(rw), np.isfinite(rc)
    r = np.r_[rw[kw], rc[kc]]; edge = np.r_[ew[kw], ec[kc]]
    med = lambda v: float(np.median(v)) if len(v) else None; p95 = lambda v: float(np.percentile(v, 95)) if len(v) else None
    return dict(method='loop centres (build loop identity)', largest=float(r.max()) if len(r) else 0.0, median=med(r), p95=p95(r), share_beyond_band=float((r > band).mean()) if len(r) else 0.0, band=float(band),
                edge_pairs=int(edge.sum()), interior_pairs=int((~edge).sum()), edge_p95=p95(r[edge]), edge_median=med(r[edge]), interior_median=med(r[~edge]), interior_p95=p95(r[~edge]),
                interior_wale_spacing_median=med(rw[kw & ~ew]), interior_course_spacing_median=med(rc[kc & ~ec]))
