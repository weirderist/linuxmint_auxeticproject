#!/usr/bin/env python3
"""build_knit.py - 8-unit-cell yarn-level weft-knit builder (replaces the nine-node builders).
Method: Wadekar, Perumal, Dion, Kontsos, Breen (2020), "An Optimized Yarn-Level Geometric Model for Finite Element Analysis of Weft-Knitted
Fabrics", Computer Aided Geometric Design.  8 unit cells (a leg spline and a head spline, uniform Catmull-Rom, nodes 0-6), initial control points
P = (a_x*W, a_y*C, a_z*R) from the paper's Table 1, optimised once with the paper's cost function (eq. 2-9, Table 5 weights), then tiled
(eq. 10) for any knit/purl pattern.  Defaults are the paper's: W = 16, C = 9, R = 1.  Cost is evaluated in units of R, as in the paper.

Usage: python3 build_knit.py --matrix "1 1 2 2 1/2 1 1 2 2" --tiles 4 --out run_knit [--name "my fabric"] [--id custom_id]
       (digits: 1 = knit stitch seen from the technical face = front loop = red in the grid PNGs, 2 = purl stitch = back loop = green; this is the ONE project convention (K, 2026-11-26: the fabrics
        are the same on both faces, so only consistency matters; shell_sim, shell_features, relax_state and png_to_matrix all use it). 'purl frame' / 'knit frame' are the names of the paper's
        Table 2 cell frames, not of the stitch: digit 1 is built in the paper's purl frame. Rows separated by '/', first row = bottom course)
       Optional physical sizing instead of W, C, R:  --ne 10 --cpi 14 --wpi 18   (W = 25.4/WPI, C = 25.4/CPI, R = d/2, d = 25.4/(28 sqrt Ne) mm)
Output: fab_axis.csv (course,x,y,z), fab_nodes.csv (control points), fab_tube.obj (swept tube), meta.json (written last, atomically).
Tube: circular cross-section of radius R swept along each course axis with rotation-minimising frames (double reflection method,
      Wang, Juttler, Zheng, Liu 2008, "Computation of Rotation Minimizing Frames", ACM Trans. Graphics 27(1)).

Choices the paper leaves open (each checked by measuring the yarn-to-yarn distance of the assembled fabric):
  * Its Table 3 and Table 4 disagree on some copies; Table 4's copy sources are used (same sign).
  * Leg Node 5 and Head Node 1 are held at (0.25W, C, 0) and (0.25W, 0, 0).
  * Optimised nodes stay inside their half-stitch cell (0 <= x <= W/2, 0 <= y <= C); the paper gives no explicit bounds.
  * K_Join: sigma = local chord length; rho, tau from C1 continuity at theta = pi/4 (the paper defers these to Breen et al. 1994).
"""
import argparse, hashlib, json, math, os, sys, time
from datetime import datetime
import numpy as np
from scipy.optimize import minimize
from scipy.ndimage import minimum_filter
from scipy.spatial.distance import cdist
from scipy.spatial import cKDTree

# ---- Table 1 of the paper (dimensionless coefficients a): x*W, y*C, z*R. None = fixed by neighbouring cells (copied)
T1 = {
 'A': {'LN': [(0, .20, 1.50), (.16, .25, 1.08), (.28, .41, 1.00), (.32, .72, 0.00), (.25, 1.00, 0.00)],
       'HN': [(.25, 0, 0), (.19, .33, -.63), (.23, .59, 1.00), (.34, .75, 2.08), (.50, .80, 2.33)]},
 'B': {'LN': [None, (.16, .25, 1.08), (.28, .41, 1.00), (.30, .72, -.33), (.25, 1.00, 0)],
       'HN': [(.25, 0, 0), (.19, .33, .83), (.23, .59, 1.50), (.34, .75, 2.00), (.50, .80, 2.08)]},
 'C': {'LN': [None, (.16, .25, .83), (.28, .41, 1.00), None, None],
       'HN': [None, None, (.23, .59, 1.00), (.34, .75, 2.08), (.50, .80, 2.33)]},
 'D': {'LN': [None, (.16, .25, .83), (.28, .41, 1.00), None, None],
       'HN': [None, None, (.23, .59, 1.50), (.34, .75, 2.08), (.50, .80, 2.33)]}}
GROUP = {1: 'A', 5: 'A', 2: 'B', 6: 'B', 3: 'C', 7: 'C', 4: 'D', 8: 'D'}
# ---- Table 4 (dependencies on previously optimised cells)
SRC_LN45 = {3: 1, 4: 2, 5: 1, 6: 2, 7: 1, 8: 2}
SRC_HN12 = {3: 2, 4: 1, 5: 1, 6: 2, 7: 2, 8: 1}
SRC_HN5 = {5: 1, 6: 2, 7: 3, 8: 4}
S_LEFT = {c: (1.0 if c <= 4 else -1.0) for c in range(1, 9)}                 # z-sign of Leg Node 0 (left neighbour P or K)
S_ABOVE = {1: 1., 2: -1., 3: 1., 4: -1., 5: 1., 6: -1., 7: 1., 8: -1.}        # z-sign of the stitch above (Table 2)
# paper constants (Table 5)
ALPHA, BETA, BETA0, GAMMA, GAMMA0, ETA = 1000.0, 1e-4, 1e6, 1.0, 0.75, 1000.0

def node_table(cid, Wn, Cn, solved):
    """Full set of 10 nodes of a cell (R-units, R = 1) from Table 1, overridden by copied nodes; plus the list of free variables."""
    g = T1[GROUP[cid]]
    N = {}
    for nm in ('LN', 'HN'):
        for i in range(5):
            a = g[nm][i]
            N[(nm, i+1)] = None if a is None else np.array([a[0]*Wn, a[1]*Cn, a[2]], float)
    N[('LN', 1)] = np.array([0.0, 0.20*Cn, 0.0]) if cid >= 5 else (N[('LN', 1)] if N[('LN', 1)] is not None else None)
    N[('LN', 5)] = np.array([0.25*Wn, Cn, 0.0]); N[('HN', 1)] = np.array([0.25*Wn, 0.0, 0.0])      # boundary nodes fixed (simplification, see notes)
    free = []
    if cid == 1: free.append(('LN', 1, [2]))
    if 2 <= cid <= 4:
        N[('LN', 1)] = np.array([0.0, 0.20*Cn, solved[1][('LN', 1)][2]])
    if cid in SRC_LN45:
        for i in (4, 5):
            N[('LN', i)] = solved[SRC_LN45[cid]][('LN', i)].copy()
        N[('LN', 5)] = np.array([0.25*Wn, Cn, 0.0])
    if cid in SRC_HN12:
        for i in (2,):
            N[('HN', i)] = solved[SRC_HN12[cid]][('HN', i)].copy()
    free += [('LN', 2, [0, 1, 2]), ('LN', 3, [0, 1, 2]), ('HN', 3, [0, 1, 2]), ('HN', 4, [0, 1, 2])]
    if cid in (1, 2): free += [('LN', 4, [0, 1, 2]), ('HN', 2, [0, 1, 2])]
    if cid in SRC_HN5: N[('HN', 5)] = np.array([0.5*Wn, 0.80*Cn, solved[SRC_HN5[cid]][('HN', 5)][2]])
    else: free.append(('HN', 5, [2]))
    return N, free

def assemble(cid, N, Cn):
    """Control points 0..6 of both splines, with the master-slave links (Table 3 and the text of section 3.1)."""
    L = np.zeros((7, 3)); H = np.zeros((7, 3))
    for i in range(1, 6): L[i] = N[('LN', i)]; H[i] = N[('HN', i)]
    L[0] = [2*L[1][0] - L[2][0], L[2][1], S_LEFT[cid]*L[2][2]]                    # LN0: reflection of LN2 about the x of LN1
    L[6] = [H[2][0], H[2][1] + Cn, S_ABOVE[cid]*H[2][2]]                          # LN6 follows HN2 (shifted one course up)
    H[0] = [L[4][0], L[4][1] - Cn, S_ABOVE[cid]*L[4][2]]                          # HN0 follows LN4 (shifted one course down)
    H[6] = [2*H[5][0] - H[4][0], H[4][1], H[4][2]]                                # HN6: reflection of HN4 about the x of HN5
    return L, H

def bezier_segments(P):
    """Uniform Catmull-Rom control points 0..6 -> 4 cubic Bezier segments between nodes 1..5."""
    segs = []
    for i in range(1, 5):
        P0, P1, P2, P3 = P[i-1], P[i], P[i+1], P[i+2]
        segs.append((P1, P1 + (P2 - P0)/6.0, P2 - (P3 - P1)/6.0, P2))
    return segs

TT = np.arange(100)/100.0
def sample(segs, n=100):
    t = (np.arange(n)/n)[:, None]
    out = []
    for b0, b1, b2, b3 in segs:
        out.append((1-t)**3*b0 + 3*(1-t)**2*t*b1 + 3*(1-t)*t**2*b2 + t**3*b3)
    return np.vstack(out)

def arclens(segs, n=100):
    t = (np.arange(n+1)/n)[:, None]; r = []
    for b0, b1, b2, b3 in segs:
        pts = (1-t)**3*b0 + 3*(1-t)**2*t*b1 + 3*(1-t)*t**2*b2 + t**3*b3
        r.append(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
    return np.array(r)

def kjoin(P):
    """Discrete joint curvature K_Join at nodes 1..5. sigma = local chord length; rho, tau fixed by C1 continuity at theta = pi/4 (the paper leaves them to Breen et al. 1994)."""
    ks = []
    for i in range(1, 6):
        u, v = P[i-1] - P[i], P[i+1] - P[i]
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        th = math.acos(max(-1.0, min(1.0, float(u @ v)/(lu*lv + 1e-12)))); sg = 0.5*(lu + lv)
        if th > math.pi/4: ks.append((2.0/sg)*math.cos(th/2))
        else:
            rho = -(1.0/sg)*math.sin(math.pi/8); tau = (2.0/sg)*math.cos(math.pi/8)
            ks.append(-(math.pi/4)**2*rho/max(th, 1e-6) + tau + (math.pi/4)*rho)
    return np.array(ks)

def fbend(P):
    f = 0.0
    for b0, b1, b2, b3 in bezier_segments(P):
        A, B = b0 - 2*b1 + b2, b1 - 2*b2 + b3
        f += 12.0*(A @ A + A @ B + B @ B)                                         # exact integral of |C''|^2 over a cubic Bezier
    return f + BETA0*float((kjoin(P)**4).sum())

def contacts(Lp, Hp, sep=12):
    D = cdist(Lp, Hp); n = D.shape[0]
    mins = np.argwhere(D <= minimum_filter(D, size=3, mode='nearest') + 1e-12)
    ctr = np.array([(D.shape[0]-1)/2, (D.shape[1]-1)/2])
    order = np.argsort(np.linalg.norm(mins - ctr, axis=1)); mins = mins[order]
    c1 = mins[0]; c2 = c1
    for m in mins[1:]:
        if np.linalg.norm(m - c1) >= sep: c2 = m; break
    return D, tuple(c1), tuple(c2)

def cost(v, cid, N0, free, Cn, L0, alpha, parts=False):
    N = {k: x.copy() for k, x in N0.items()}; k = 0
    for nm, i, comps in free:
        for c in comps: N[(nm, i)][c] = v[k]; k += 1
    L, H = assemble(cid, N, Cn)
    sl, sh = bezier_segments(L), bezier_segments(H)
    Lp, Hp = sample(sl), sample(sh)
    D, c1, c2 = contacts(Lp, Hp)
    D1, D2, Dm = D[c1], D[c2], D.min()
    fd = (D1 - 2.0)**2 + (D2 - 2.0)**2 + (0.0 if min(abs(Dm - D1), abs(Dm - D2)) < 1e-9 else (Dm - 2.0)**2)
    fb = fbend(L) + fbend(H)
    ln = np.concatenate([arclens(sl), arclens(sh)])
    fl = float(((GAMMA0*L0 - ln)**2).sum())
    fc = 1.0/(1.0 + math.hypot(c1[0]-c2[0], c1[1]-c2[1]))
    total = alpha*fd + BETA*fb + GAMMA*fl + ETA*fc
    if parts: return total, dict(D1=D1, D2=D2, Dmin=Dm, fd=fd, fb=fb, fl=fl, fc=fc)
    return total

def initial_chords(cid, N0, free, Cn):
    L, H = assemble(cid, N0, Cn)
    return np.array([np.linalg.norm(s[3]-s[0]) for s in bezier_segments(L)] + [np.linalg.norm(s[3]-s[0]) for s in bezier_segments(H)])

def optimise_cell(cid, Wn, Cn, solved, tol=0.03, max_rounds=6, verbose=True):
    N0, free = node_table(cid, Wn, Cn, solved)
    for (nm, i), val in N0.items():
        if val is None: raise ValueError('cell %d node %s%d undefined' % (cid, nm, i))
    v = np.array([N0[(nm, i)][c] for nm, i, comps in free for c in comps])
    L0 = initial_chords(cid, N0, free, Cn); alpha = ALPHA; info = None
    for rnd in range(max_rounds):
        bnds = []
        for nm, i, comps in free:
            for c in comps: bnds.append((0.0, 0.5*Wn) if c == 0 else ((0.0, Cn) if c == 1 else (None, None)))   # keep every node inside its half-stitch cell
        r = minimize(cost, np.clip(v, [b[0] if b[0] is not None else -1e9 for b in bnds], [b[1] if b[1] is not None else 1e9 for b in bnds]),
                     args=(cid, N0, free, Cn, L0, alpha), method='L-BFGS-B', bounds=bnds, options=dict(maxiter=600, ftol=1e-12, gtol=1e-8, maxfun=60000))
        v = r.x; _, info = cost(v, cid, N0, free, Cn, L0, alpha, parts=True)
        ok = abs(info['D1']-2) <= tol*2 and abs(info['D2']-2) <= tol*2 and info['Dmin'] >= 2*(1-tol)
        if verbose: print('   cell %d round %d alpha %.0e: D1 %.3f D2 %.3f Dmin %.3f  %s' % (cid, rnd+1, alpha, info['D1'], info['D2'], info['Dmin'], 'OK' if ok else 'repeat with larger alpha'), flush=True)
        if ok: break
        alpha *= 10.0
    k = 0; N = {key: x.copy() for key, x in N0.items()}
    for nm, i, comps in free:
        for c in comps: N[(nm, i)][c] = v[k]; k += 1
    return N, dict(info, ok=bool(ok), alpha=alpha)

def write_json_atomic(path, obj, **kw):
    """Write JSON so that a power cut leaves either the old file or the complete new one: temporary file in the same folder, fsync, rename (os.replace is atomic on one file system)."""
    tmp = '%s.tmp.%d' % (path, os.getpid())
    with open(tmp, 'w') as fh:
        json.dump(obj, fh, **kw); fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, path)

def optimise_all(Wn, Cn, cache_dir=None, verbose=True):
    key = 'cells_W%.4f_C%.4f.json' % (Wn, Cn)
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True); path = os.path.join(cache_dir, key)
        if os.path.exists(path):
            try:
                with open(path) as fh: raw = json.load(fh)
                return ({int(c): {(k.split(':')[0], int(k.split(':')[1])): np.array(x) for k, x in d.items()} for c, d in raw['cells'].items()},
                        {int(c): r for c, r in raw['report'].items()})
            except (ValueError, KeyError, TypeError, AttributeError) as e:      # a cache cut short by a power cut (written in place before 2026-11-25): rebuild it instead of failing every build
                print('cell cache %s unreadable (%s): optimising the cells again' % (path, e), flush=True)
    solved, rep = {}, {}
    for cid in range(1, 9):
        solved[cid], rep[cid] = optimise_cell(cid, Wn, Cn, solved, verbose=verbose)
    if cache_dir:
        cells_json = {str(c): {'%s:%d' % k: x.tolist() for k, x in d.items()} for c, d in solved.items()}
        rep_json = {str(c): {k: (v if isinstance(v, bool) else float(v)) for k, v in r.items()} for c, r in rep.items()}
        write_json_atomic(path, dict(cells=cells_json, report=rep_json))
    return solved, rep


CODE = {('P', 'P'): 0, ('K', 'K'): 1, ('P', 'K'): 2, ('K', 'P'): 3}      # (stitch above, stitch below) of Table 2 -> cell offset 0..3

def cell_id(T, r, t, side, swap_labels=False):
    """Unit cell for the left (side=-1) or right (+1) half of stitch (r,t). Missing neighbours copy the boundary stitch's own type."""
    S, Wd = len(T), len(T[0]); me = T[r][t]
    def nb(rr, tt):
        if rr < 0 or rr >= S or tt < 0 or tt >= Wd: return me
        return T[rr][tt]
    rel = lambda x: 'P' if x == me else 'K'                                # neighbour type seen in the purl frame of this stitch
    above, below, sd = rel(nb(r+1, t)), rel(nb(r-1, t)), rel(nb(r, t+side))
    if swap_labels: above, below = below, above
    return 1 + (4 if sd == 'K' else 0) + CODE[(above, below)]

def build_rows(T, cells, W, C, R, swap_labels=False, close_top=True):
    """Return one control-point polyline per course (mm), plus the cell ids used. Yarn row r = legs of stitches in row r + heads (crowns) held in row r+1."""
    S, Wd = len(T), len(T[0]); pz = lambda x: 1.0 if x == 1 else -1.0
    rows, used = [], set()
    Tx = [list(r) for r in T]
    if close_top: Tx.append(list(T[-1]))                                      # virtual row above the last course: closes the top loops
    for r in range(S):
        pts = []
        for t in range(Wd):
            for half in (-1, +1):
                pass
            cl = cell_id(Tx, r, t, -1, swap_labels); cr = cell_id(Tx, r, t, +1, swap_labels); used |= {cl, cr}
            hl = cell_id(Tx, r+1, t, -1, swap_labels) if (r+1 < len(Tx)) else None
            hr = cell_id(Tx, r+1, t, +1, swap_labels) if (r+1 < len(Tx)) else None
            if hl: used |= {hl, hr}
            p0 = pz(T[r][t]); p1 = pz(Tx[r+1][t]) if r+1 < len(Tx) else p0
            def G(nm, i, cid, half, p, row):
                x, y, z = cells[cid][(nm, i)]
                X = t*W + x*R if half < 0 else (t+1)*W - x*R
                return np.array([X, row*C + y*R, p*z*R])
            seq = [G('LN', i, cl, -1, p0, r) for i in range(1, 6)]
            if hl: seq += [G('HN', i, hl, -1, p1, r+1) for i in range(2, 6)] + [G('HN', i, hr, +1, p1, r+1) for i in (4, 3, 2)]
            seq += [G('LN', i, cr, +1, p0, r) for i in (5, 4, 3, 2, 1)]
            for q in seq:
                if pts and np.linalg.norm(q - pts[-1]) < 1e-9: continue
                pts.append(q)
        rows.append(np.array(pts))
    return rows, used

def catmull_rom(P, per=16):
    """Uniform Catmull-Rom through P; end tangents from reflected end points."""
    P = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); out = []
    t = (np.arange(per)/per)[:, None]
    for i in range(1, len(P)-2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        out.append(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t**2 + (-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-2][None]); return np.vstack(out)

def verify(curves, R, margin_x, arc_skip=3.0, border_rows=1):
    """Minimum distance between yarn axes (not on the same yarn within arc_skip*2R), interior of the fabric. Returns overall min and min by row gap."""
    pts = np.vstack(curves); rid = np.concatenate([[k]*len(c) for k, c in enumerate(curves)])
    arc = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] for c in curves])
    xmin, xmax = pts[:, 0].min()+margin_x, pts[:, 0].max()-margin_x
    cen = (pts[:, 0] >= xmin) & (pts[:, 0] <= xmax) & (rid >= border_rows) & (rid < len(curves)-border_rows)
    tree = cKDTree(pts); best = 1e9; byg = {}
    for i in np.where(cen)[0][::2]:
        dd, jj = tree.query(pts[i], k=40)
        for dist, j in zip(dd, jj):
            if j == i or j >= len(pts): continue
            if rid[j] == rid[i] and abs(arc[j]-arc[i]) < arc_skip*2*R: continue
            g = int(abs(rid[j]-rid[i])); byg[g] = min(byg.get(g, 1e9), dist); best = min(best, dist); break
    return best, byg


# ---------------------------------------------------------------- tube sweep
def _unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v/np.where(n < 1e-15, 1.0, n)

def rmf_frames(P):
    """Rotation-minimising frames (r, s) along polyline P by the double reflection method (Wang et al. 2008). Tangent t, with (r, s, t) right-handed."""
    n = len(P)
    T = _unit(np.gradient(P, axis=0))
    a = np.zeros(3); a[int(np.argmin(np.abs(T[0])))] = 1.0
    r = _unit((a - (a @ T[0])*T[0])[None])[0]
    Rr = np.empty((n, 3)); Rr[0] = r
    for i in range(n-1):
        v1 = P[i+1] - P[i]; c1 = v1 @ v1
        if c1 < 1e-24: Rr[i+1] = r; continue
        rL = r - (2.0/c1)*(v1 @ r)*v1
        tL = T[i] - (2.0/c1)*(v1 @ T[i])*v1
        v2 = T[i+1] - tL; c2 = v2 @ v2
        r = rL - (2.0/c2)*(v2 @ rL)*v2 if c2 > 1e-24 else rL
        r = r - (r @ T[i+1])*T[i+1]; r = r/ (np.linalg.norm(r) + 1e-15)          # remove numerical drift
        Rr[i+1] = r
    S = np.cross(T, Rr)
    return T, Rr, S

def sweep_tube(curve, R, sides, flat=None):
    """Circular tube of radius R about curve. Returns vertices, normals, triangles (0-based) with end caps.
    flat (2026-12-13, K: the soft layer must be visible): (normal n x 3, half-depth n) per curve point: the cross-section is squeezed to that half-depth along
    the contact normal (both sides) and keeps R across it, as soft fibre bulk flattens at a contact; 0 normal = round."""
    keep = np.r_[True, np.linalg.norm(np.diff(curve, axis=0), axis=1) > 1e-9]
    P = curve[keep]; n = len(P)
    T, Rr, S = rmf_frames(P)
    phi = 2*np.pi*np.arange(sides)/sides
    ring = np.cos(phi)[None, :, None]*Rr[:, None, :] + np.sin(phi)[None, :, None]*S[:, None, :]     # n x sides x 3 (unit normals)
    off = R*ring
    if flat is not None:
        nv, hd = flat[0][keep], flat[1][keep]; nv = nv - (nv*T).sum(1)[:, None]*T; nn = np.linalg.norm(nv, axis=1); ok = nn > 1e-9
        nv[ok] /= nn[ok, None]; nv[~ok] = 0.0; comp = (ring*nv[:, None, :]).sum(2)          # n x sides: share of each ring point along the contact normal
        off = off + ((np.where(ok, hd, R) - R)[:, None]*comp)[:, :, None]*nv[:, None, :]
    V = (P[:, None, :] + off).reshape(-1, 3); N = ring.reshape(-1, 3)
    i = np.arange(n-1)[:, None]; j = np.arange(sides)[None, :]
    a = (i*sides + j).ravel(); b = (i*sides + (j+1) % sides).ravel(); c = a + sides; d = b + sides
    F = np.vstack([np.c_[a, b, d], np.c_[a, d, c]])
    c0 = len(V); c1 = c0 + 1
    V = np.vstack([V, P[0], P[-1]]); N = np.vstack([N, -T[0], T[-1]])
    js = np.arange(sides); jn = (js+1) % sides; last = (n-1)*sides
    F = np.vstack([F, np.c_[jn, js, np.full(sides, c0)], np.c_[last+js, last+jn, np.full(sides, c1)]])
    return V, N, F

def decimate_curve(P, R, max_step=0.8, max_turn_deg=6.0):
    """Drop axis points that the tube does not need. A point is kept when the arc length since the last kept point reaches max_step x R, or the direction has turned
    by max_turn_deg since it. The ends are always kept. The axis CSVs are sampled about 0.2 R apart, far finer than a tube of 8 sides needs (a numerical choice, not sourced)."""
    P = np.asarray(P, float)
    if len(P) < 3: return P
    keep = [0]; arc = 0.0; cmax = np.cos(np.radians(max_turn_deg)); d0 = None
    for i in range(1, len(P) - 1):
        seg = P[i] - P[keep[-1]]; arc = np.linalg.norm(seg)
        if d0 is None: d0 = (P[i] - P[i-1]); d0 = d0/(np.linalg.norm(d0) + 1e-30)
        di = P[i+1] - P[i]; di = di/(np.linalg.norm(di) + 1e-30)
        if arc >= max_step*R or float(d0 @ di) < cmax: keep.append(i); d0 = None
    keep.append(len(P) - 1)
    return P[keep]

def smooth_coarse(P, R):
    """Drawing only (K 23 Dec 2026: the relaxed yarn looked blocky): the solver keeps one axis point per yarn radius, so its loops are polygons with corners of 12 to 24 degrees. A coarse curve gets the
    same spline as the as-knitted mesh, through its own points; a finely sampled one is returned as it is. No position, length or result changes."""
    P = np.asarray(P, float)
    return catmull_rom(P, 4) if len(P) > 2 and np.median(np.linalg.norm(np.diff(P, axis=0), axis=1)) > 0.5*R else P

def contact_flattening(curves, Cs, R, core):
    """Per point of each tube curve in Cs: (unit normal toward the nearest axis point of ANOTHER yarn piece, or of the same one more than 3 R away along it, and the
    half-depth max(core, d/2) when d < 2R, else R). Searched among the dense axis curves (curves) so the distance is not overestimated by the decimation."""
    from scipy.spatial import cKDTree
    pts = np.vstack(curves); cid = np.concatenate([np.full(len(c), k) for k, c in enumerate(curves)])
    arc = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] for c in curves]); tree = cKDTree(pts); out = []
    for k, C in enumerate(Cs):
        ac = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] if len(C) > 1 else np.zeros(1)
        nv = np.zeros((len(C), 3)); hd = np.full(len(C), float(R))
        K = min(64, len(pts)); dq, jq = tree.query(C, k=K, distance_upper_bound=2*R)          # vectorised (review 12-13: the per-point loop took minutes on big pieces)
        dq, jq = dq.reshape(len(C), K), jq.reshape(len(C), K); hit = np.isfinite(dq); jc = np.where(hit, jq, 0)
        ok = hit & ((cid[jc] != k) | (np.abs(arc[jc] - ac[:, None]) > 3*R)); first = np.argmax(ok, axis=1); has = ok.any(axis=1)
        full = ~has & hit[:, -1]          # all K neighbours excluded but more may lie within 2R: the exact search for these few points
        for i in np.where(full)[0]:
            js = [j for j in tree.query_ball_point(C[i], 2*R) if cid[j] != k or abs(arc[j] - ac[i]) > 3*R]
            if js: dd = np.linalg.norm(pts[js] - C[i], axis=1); m = int(np.argmin(dd)); jq[i, 0], dq[i, 0], first[i], has[i] = js[m], dd[m], 0, True
        sel = np.where(has)[0]; jm = jq[sel, first[sel]]; dm = dq[sel, first[sel]]; keep = dm > 1e-12; sel, jm, dm = sel[keep], jm[keep], dm[keep]
        nv[sel] = (pts[jm] - C[sel])/dm[:, None]; hd[sel] = np.maximum(core, 0.5*dm)
        out.append((nv, hd))
    return out

def write_obj(path, curves_tube, R, sides, header, vn_max=200000, obj_max=300000, decimate=True, flatten_core=None):
    """curves_tube: list of axis polylines. Always writes the binary mesh (path with .bin, read by the web viewer). The text OBJ is written only if the mesh has at most
    obj_max vertices (otherwise a stale OBJ of the same name is removed): for large meshes it is the slowest and largest file and nothing in the UI needs it.
    flatten_core: the stiff core radius (absolute units): cross-sections are flattened at contacts down to it (contact_flattening). None = round tubes.
    Returns (vertices, triangles)."""
    Vs, Fs, off = [], [], 0
    Ns = []
    if decimate: curves_tube = [smooth_coarse(cv, R) for cv in curves_tube]
    Cs = [decimate_curve(cv, R) if decimate else np.asarray(cv, float) for cv in curves_tube]
    flats = contact_flattening([np.asarray(c, float) for c in curves_tube], Cs, R, flatten_core) if flatten_core else [None]*len(Cs)          # flatten_core (x R absolute: the stiff core radius) = show the soft layer pressed at contacts
    for k, cv in enumerate(Cs):
        V, N, F = sweep_tube(cv, R, sides, flats[k])
        Vs.append(V); Ns.append(N); Fs.append(F + off); off += len(V)
    V = np.vstack(Vs); N = np.vstack(Ns); F = np.vstack(Fs) + 1
    base = os.path.splitext(path)[0]
    with open(base + '.bin.tmp', 'wb') as o:                                   # binary mesh: 'KMSH', version 1, nv, nf (uint32 LE), float32 xyz, uint32 triangle indices (0-based)
        o.write(b'KMSH'); np.array([1, len(V), len(F)], dtype='<u4').tofile(o); V.astype('<f4').tofile(o); (F - 1).astype('<u4').tofile(o); o.flush(); os.fsync(o.fileno())
    os.replace(base + '.bin.tmp', base + '.bin')                               # atomic (2026-11-26): a power cut left a truncated .bin that the viewer served for good
    if len(V) <= obj_max:
        with open(path, 'w') as f:
            f.write('# %s\n' % header)
            np.savetxt(f, V, fmt='v %.5f %.5f %.5f')
            if len(V) <= vn_max: np.savetxt(f, N, fmt='vn %.4f %.4f %.4f')
            np.savetxt(f, F, fmt='f %d %d %d')
    elif os.path.exists(path): os.remove(path)
    return len(V), len(F)


BASE_CELLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base_cells.json')
def rescaled_cells(T, Wn, Cn, swap_labels=False):
    """S10b 22 Dec: loop shapes for a setting whose own fit put two yarns too close: the cell fit never sees the distance between a stitch and its knit / purl neighbour (cells 5-8), and at some
    spacings it ends with them almost on one another (surprise-2, W/R 8.03: 0.03 x 2R). Seven fitted sets that do clear (base_cells.json) are stretched to this W and C and measured on
    the piece T itself: (smallest axis distance / 2R, (W, C) of the set, cells), the largest distance first. Geometry only: the relaxation decides the final shape."""
    best = None
    for b in json.load(open(BASE_CELLS)):
        q = np.array([Wn/b['W'], Cn/b['C'], 1.0]); cells = {int(c): {(k.split(':')[0], int(k.split(':')[1])): np.array(x)*q for k, x in d.items()} for c, d in b['cells'].items()}
        cv = [catmull_rom(p, 10) for p in build_rows(T, cells, Wn, Cn, 1.0, swap_labels=swap_labels)[0]]; P = np.vstack(cv); rid = np.concatenate([[k]*len(c) for k, c in enumerate(cv)])
        arc = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] for c in cv]); dd, jj = cKDTree(P).query(P, k=min(40, len(P)))
        gap = float(np.where((rid[jj] == rid[:, None]) & (np.abs(arc[jj] - arc[:, None]) < 6.0), np.inf, dd).min())/2          # a yarn within 3 diameters of itself does not count, as in verify
        if best is None or gap > best[0]: best = (gap, (b['W'], b['C']), cells)
    return best

def tile_matrix(M, n):
    return [[M[r % len(M)][c % len(M[0])] for c in range(n*len(M[0]))] for r in range(n*len(M))]

def fnum(x, nd=4): return float('%.*g' % (nd, x))

def main():
    a = argparse.ArgumentParser()
    a.add_argument('--matrix', required=True, help='rows separated by /, digits 1 (front) and 2 (back); first row = bottom course')
    a.add_argument('--W', type=float, default=16.0); a.add_argument('--C', type=float, default=9.0); a.add_argument('--R', type=float, default=1.0)
    a.add_argument('--ne', type=float); a.add_argument('--cpi', type=float); a.add_argument('--wpi', type=float)
    a.add_argument('--diameter', choices=('neckar', 'peirce'), default='neckar', help="yarn radius of a --ne build: 'neckar' = free radius at Neckar's packing density for the twist "
                   "(yarn_defaults; K 2026-12-08), 'peirce' = d = 1/(28 sqrt Ne) inch (the rule used before 2026-12-08)")
    a.add_argument('--tpi', type=float, default=0.0, help='yarn twist, turns per inch, for --diameter neckar; 0 = yarn_defaults.TWIST_MULT x sqrt(Ne) (placeholder)')
    a.add_argument('--yarn-diameter', type=float, default=0.0, help='MEASURED diameter of the free yarn, mm (S11 23 Dec 2026): replaces Neckar\'s radius for a yarn that was measured; the packing density then follows from the count. 0 = off')
    a.add_argument('--yarn-compression', default='', help='MEASURED compression curve "k,p" of the yarn, k in N/mm^2 (Singal et al. 2024, Supp. Eq. 5; yarn_defaults.measured_compression): stored in meta.json, used by the fold and the pull instead of Neckar\'s law')
    a.add_argument('--tiles', type=int, default=25, help='repeats of the matrix in x and y')
    a.add_argument('--out', default='run_knit'); a.add_argument('--cache', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cell_cache'))
    a.add_argument('--labels', choices=('swapped', 'printed'), default='swapped'); a.add_argument('--swap-types', action='store_true')
    a.add_argument('--per', type=int, default=16, help='curve samples per control-point interval (axis CSV)')
    a.add_argument('--name', default=None, help='human-readable label stored in meta.json (default: matrix and tiles)')
    a.add_argument('--id', default=None, help='result id stored in meta.json (default: timestamp + short hash); independent of --name and of the folder name')
    a.add_argument('--sides', type=int, default=8, help='tube cross-section polygon sides')
    a.add_argument('--tube-per', type=int, default=6, help='tube samples per control-point interval')
    a.add_argument('--tube-max-verts', type=int, default=3000000, help='tube is coarsened, then skipped, above this vertex count')
    a.add_argument('--obj-normals-max', type=int, default=200000, help='write vn lines to the OBJ only up to this many vertices (the viewer does not use them)')
    a.add_argument('--no-tube', action='store_true')
    g = a.parse_args()
    M0 = [[int(ch) for ch in row.replace(' ', '')] for row in g.matrix.split('/')]
    assert len({len(r) for r in M0}) == 1 and all(v in (1, 2) for r in M0 for v in r), 'matrix must be rectangular with digits 1 and 2'
    if g.swap_types: M0 = [[3 - v for v in r] for r in M0]
    W, C, R = g.W, g.C, g.R
    physical = False
    if (g.ne or g.cpi or g.wpi) and not (g.ne and g.cpi and g.wpi): sys.exit('error: give all of --ne --cpi --wpi, or none')
    if g.ne and g.cpi and g.wpi:
        R = 25.4/(28.0*math.sqrt(g.ne))/2; W = 25.4/g.wpi; C = 25.4/g.cpi; physical = True; R_section = R          # d = 1/(28 sqrt Ne) inch: Peirce's cotton-yarn diameter rule as commonly quoted; NOT in the project's source folder (checked 2026-11-26, Spencer has only 'diameter proportional to count'): UNSOURCED here
        if g.diameter == 'neckar':          # Wadekar's builder takes R as given: build at the yarn's free radius (Neckar); stiffness stays on Peirce's R (yarn_defaults.section_radius)
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import yarn_defaults as YD
            tpi = g.tpi or YD.default_tpi(g.ne); R, mu = YD.neckar_radius(g.ne, tpi)
            if g.yarn_diameter: R = g.yarn_diameter/2; mu = YD.packing_at(YD.tex_of(g.ne), R)
            neckar = dict(diameter_model='neckar', tpi=fnum(tpi, 4), twist_given=bool(g.tpi), packing=fnum(mu, 4), R_section=fnum(R_section, 6), R_peirce=fnum(R_section, 6), core_over_R=fnum(math.sqrt(mu/YD.MU_MAX), 4))
            if g.yarn_diameter: neckar['yarn_diameter_measured'] = g.yarn_diameter
            if g.yarn_compression: neckar['compression_measured'] = [float(v) for v in g.yarn_compression.split(',')]
            print('yarn radius: %s %.4f mm (packing %.3f at %.2f TPI%s) = %.3f x Peirce %.4f mm' % ('MEASURED free radius' if g.yarn_diameter else 'Neckar free radius', R, mu, tpi, '' if g.tpi else ', placeholder twist multiplier %.2f' % YD.TWIST_MULT, R/R_section, R_section))
        else: neckar = dict(diameter_model='peirce')
    print('W = %.4f  C = %.4f  R = %.4f   (W/R = %.2f, C/R = %.2f)' % (W, C, R, W/R, C/R))
    if physical and neckar.get('core_over_R'):          # S10b 22 Dec: geometry alone, on the first 12 x 12 stitches (seconds); 0.05 below the stiff core is an UNSOURCED margin
        gap = rescaled_cells([r[:12] for r in tile_matrix(M0, g.tiles)[:12]], W/R, C/R, g.labels == 'swapped')[0]
        if gap < neckar['core_over_R'] - 0.05: sys.exit('TOO DENSE: at CPI %g and WPI %g neighbouring yarns would start %.0f %% of a yarn thickness apart; this yarn cannot be pressed below %.0f %%. Use a finer yarn (higher Ne) or fewer wales and courses per inch.' % (g.cpi, g.wpi, 100*gap, 100*neckar['core_over_R']))
    t0 = time.time(); solved, rep = optimise_all(W/R, C/R, cache_dir=g.cache, verbose=True)
    opt_time = time.time()-t0
    print('unit cells ready (%.0f s). Contact distances in units of 2R:' % opt_time)
    for c in range(1, 9): print('   cell %d: D1 %.3f  D2 %.3f  Dmin %.3f  %s' % (c, rep[c]['D1']/2, rep[c]['D2']/2, rep[c]['Dmin']/2, 'converged' if rep[c]['ok'] else 'NOT fully converged'))
    sw = g.labels == 'swapped'
    T = tile_matrix(M0, g.tiles)
    rows, used = build_rows(T, solved, W, C, R, swap_labels=sw)
    curves = [catmull_rom(p, g.per) for p in rows]
    Ts = tile_matrix(M0, 3); rs, us = build_rows(Ts, solved, W, C, R, swap_labels=sw)       # 3 x 3 repeat sample for verification
    vmin, vby = verify([catmull_rom(p, 16) for p in rs], R, margin_x=2*W, border_rows=len(M0)); rescaled = None
    if physical and neckar.get('core_over_R') and vmin/(2*R) < neckar['core_over_R']:          # inside the stiff core: the relaxation would start from yarns that overlap
        gap, src, cells = rescaled_cells(T, W/R, C/R, sw)
        if gap > vmin/(2*R):
            print('the fitted loops come within %.3f x 2R (stiff core %.3f): loop shapes of W/R %.2f, C/R %.2f stretched to this setting instead (%.3f x 2R)' % (vmin/(2*R), neckar['core_over_R'], *src, gap), flush=True)
            rescaled = dict(from_W_over_R=src[0], from_C_over_R=src[1], fitted_min_over_2R=float(vmin/(2*R))); solved = cells; rows, used = build_rows(T, solved, W, C, R, swap_labels=sw); curves = [catmull_rom(p, g.per) for p in rows]
            rs, us = build_rows(Ts, solved, W, C, R, swap_labels=sw); vmin, vby = verify([catmull_rom(p, 16) for p in rs], R, margin_x=2*W, border_rows=len(M0))
    os.makedirs(g.out, exist_ok=True)
    np.savetxt(os.path.join(g.out, 'fab_axis.csv'), np.vstack([np.c_[np.full(len(c), k), c] for k, c in enumerate(curves)]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    np.savetxt(os.path.join(g.out, 'fab_nodes.csv'), np.vstack([np.c_[np.full(len(p), k), np.arange(len(p)), p] for k, p in enumerate(rows)]), delimiter=',', header='course,idx,x,y,z', comments='', fmt=['%d', '%d', '%.6f', '%.6f', '%.6f'])

    # ---- tube sweep (coarsened or skipped if too large for the viewer)
    tube = None
    if not g.no_tube:
        per, sides = max(2, g.tube_per), max(3, g.sides)
        est = lambda p, s: sum((len(r)-1)*p + 1 for r in rows)*s + 2*len(rows)
        while est(per, sides) > g.tube_max_verts and per > 2: per -= 1
        while est(per, sides) > g.tube_max_verts and sides > 4: sides -= 1
        if est(per, sides) > g.tube_max_verts:
            print('WARNING: tube would have about %d vertices (limit %d); fab_tube.obj not written. Use fewer --tiles.' % (est(per, sides), g.tube_max_verts))
        else:
            if (per, sides) != (g.tube_per, g.sides): print('note: tube coarsened to %d samples per interval, %d sides to stay under %d vertices' % (per, sides, g.tube_max_verts))
            tcurves = [catmull_rom(p, per) for p in rows]
            nv, nf = write_obj(os.path.join(g.out, 'fab_tube.obj'), tcurves, R, sides, 'build_knit.py tube, radius %.6f, %d sides, %d courses' % (R, sides, len(tcurves)), g.obj_normals_max)
            tube = dict(file='fab_tube.obj' if os.path.exists(os.path.join(g.out, 'fab_tube.obj')) else 'fab_tube.bin', radius=fnum(R, 6), sides=sides, samples_per_interval=per, vertices=nv, triangles=nf, frames='rotation-minimising (double reflection, Wang et al. 2008)')
            print('wrote %s/fab_tube.bin (%d vertices, %d triangles)%s' % (g.out, nv, nf, '' if os.path.exists(os.path.join(g.out, 'fab_tube.obj')) else ' (no text OBJ: mesh above 300000 vertices)'))

    bad = sorted(c for c in used if not rep[c]['ok'])
    status = 'PASS' if vmin >= 0.97*2*R else ('WARN (slight interpenetration)' if vmin >= 0.80*2*R else 'FAIL (yarns collide)')
    now = datetime.now()
    name = g.name or ('%s | %d x %d units' % (('Ne %g | CPI %g | WPI %g' % (g.ne, g.cpi, g.wpi)) if physical else ('W %.3g | C %.3g (R-units)' % (W, C)), g.tiles, g.tiles))
    rid = g.id or (now.strftime('%Y%m%d-%H%M%S') + '-' + hashlib.sha1(json.dumps([M0, g.tiles, W, C, R, g.labels, now.isoformat()]).encode()).hexdigest()[:4])
    units = 'mm' if physical else 'R-units (R = %g, dimensionless)' % R
    structure = dict(units=units, W=fnum(W, 6), C=fnum(C, 6), R=fnum(R, 6), W_over_R=fnum(W/R), C_over_R=fnum(C/R), yarn_diameter=fnum(2*R, 6),
                     contact_distance_2R=fnum(2*R, 6), ne=g.ne, cpi=g.cpi, wpi=g.wpi, labels=g.labels, swap_types=bool(g.swap_types),
                     matrix=M0, tiles=g.tiles, courses=len(rows), stitches_per_course=len(T[0]), **(neckar if physical else {}))
    unit_cells = dict(method='Wadekar et al. 2020, 8 unit cells; uniform Catmull-Rom, control points 0-6, nodes 1-5 interpolated',
                      optimiser='L-BFGS-B, node bounds 0<=x<=W/2, 0<=y<=C, contact tolerance 3%, alpha x10 per repeat',
                      weights=dict(alpha=ALPHA, beta=BETA, beta0=BETA0, gamma=GAMMA, gamma0=GAMMA0, eta=ETA), optimisation_seconds=fnum(opt_time, 3),
                      cells={str(c): dict(used=(c in used), converged=bool(rep[c]['ok']), D1_over_2R=fnum(rep[c]['D1']/2), D2_over_2R=fnum(rep[c]['D2']/2), Dmin_over_2R=fnum(rep[c]['Dmin']/2),
                                          final_alpha=fnum(rep[c]['alpha'], 3), nodes_in_R=({'%s%d' % k: [fnum(float(v), 5) for v in x] for k, x in solved[c].items()} if True else None))
                             for c in range(1, 9)})
    info = ['Name: %s' % name, 'Id: %s' % rid, 'Created: %s' % now.isoformat(timespec='seconds'),
            'Fabric: %d courses x %d stitches (matrix %dx%d, %d tiles)' % (len(rows), len(T[0]), len(M0), len(M0[0]), g.tiles),
            'Units: %s' % units,
            'W (wale spacing) = %.4f   C (course spacing) = %.4f   R (yarn radius) = %.4f' % (W, C, R),
            'W/R = %.2f   C/R = %.2f   yarn diameter 2R = %.4f' % (W/R, C/R, 2*R)]
    if physical: info.append('Ne %g   CPI %g   WPI %g' % (g.ne, g.cpi, g.wpi))
    info += ['Table 2 labels: %s   type swap: %s' % (g.labels, 'yes' if g.swap_types else 'no'),
             'Unit cells: 8, Catmull-Rom (nodes 0-6), L-BFGS-B; weights alpha %g beta %g beta0 %g gamma %g gamma0 %g eta %g' % (ALPHA, BETA, BETA0, GAMMA, GAMMA0, ETA)]
    for c in range(1, 9):
        info.append('  cell %d%s: D1 %.3f  D2 %.3f  Dmin %.3f (x2R)  %s' % (c, '' if c in used else ' (unused)', rep[c]['D1']/2, rep[c]['D2']/2, rep[c]['Dmin']/2, 'converged' if rep[c]['ok'] else 'NOT fully converged'))
    info.append('Verification (3x3 repeat): min axis distance %.1f%% of 2R -> %s' % (100*vmin/(2*R), status))
    if tube: info.append('Tube: radius %.4f, %d sides, %d vertices' % (R, tube['sides'], tube['vertices']))
    meta = dict(schema=2, id=rid, name=name, created=now.isoformat(timespec='seconds'),
                matrix=M0, tiles=g.tiles, courses=len(rows), stitches_per_course=len(T[0]), W=W, C=C, R=R, labels=g.labels, cells_used=sorted(used),
                cells_not_converged_used=bad, cells_rescaled=rescaled, min_axis_distance=float(vmin), min_axis_distance_over_2R=float(vmin/(2*R)),
                structure=structure, unit_cells=unit_cells, verification=dict(status=status.split()[0], min_axis_distance=float(vmin), over_2R=float(vmin/(2*R)), sample='3x3 repeat'),
                tube=tube, files=['fab_axis.csv', 'fab_nodes.csv'] + ([f for f in ('fab_tube.obj', 'fab_tube.bin') if os.path.exists(os.path.join(g.out, f))] if tube else []), info=info)
    if physical: meta.update(ne=g.ne, cpi=g.cpi, wpi=g.wpi, d=2*R)
    tmp = os.path.join(g.out, 'meta.json.tmp')
    json.dump(meta, open(tmp, 'w'), indent=1); os.replace(tmp, os.path.join(g.out, 'meta.json'))     # written last, atomically
    print('fabric: %d courses x %d stitches, cells used %s%s' % (len(rows), len(T[0]), sorted(used), ('; not fully converged: %s' % bad) if bad else ''))
    print('RESULT: minimum yarn-axis distance %.4f = %.1f%% of 2R (contact distance) -> %s' % (vmin, 100*vmin/(2*R), status))
    print('wrote %s/fab_axis.csv (%d points), fab_nodes.csv, meta.json  [id %s, name "%s"]' % (g.out, sum(len(c) for c in curves), rid, name))
    print('--- info ---'); print('\n'.join(info))

if __name__ == '__main__':
    main()