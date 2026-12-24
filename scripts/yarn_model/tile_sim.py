#!/usr/bin/env python3
"""tile_sim.py - periodic yarn-level tile solver (stage 1 of the two-scale pipeline). Reuses build_knit (geometry) and relax_solver (energy) unchanged.
Idea and procedure follow Sperl, Sanchez-Banderas, Li, Wojtan, Otaduy (2022), "Estimation of Yarn-Level Simulation Models for Production Fabrics", ACM TOG 41(4) 65:
  Sec 7.1  one periodic tile, coarse deformation q = (s, c, kappa) plus nodal yarn positions; Psi = (1/A) sum W_i                (eq. 8, 9)
  Sec 7.2  rest-shape estimation: alternate equilibrium solves with resetting rest length and rest curvature to the current state,
           rest length change bounded to 20 %; the paper reports that a stable, slightly pre-tensed rest state is essential
  Sec 5.1  stretch with zero orthogonal stress: compression c = argmin Psi (eq. 3); here nu = -eps_y / eps_x = c / s
  Sec 9.1  jersey knits showed curling in their yarn model as an offset bending stress at zero curvature; the paper leaves curling as future work.
What is NOT from the paper: this tile is one repeat of YOUR stitch matrix (not the paper's 8 cells), the energy is relax_solver's (Hookean stretch + Bergou
bending + vertex penalty contact, not the paper's two-phase stretch and barrier contact), no sliding constraint (rest lengths are fixed inside a solve),
and the natural-curvature search is this script's own addition: it minimises the tile energy over kappa as well, so kappa* is the curvature at zero bending stress.
Geometry: x = course direction (wale spacing W = 25.4/WPI), y = wale direction (course spacing C = 25.4/CPI). The tile is Lx = nx W by Ly = ny C. Each course is
cut out of a 3 x 3 repeat (periodicity check printed) and closed into a loop through its +x image. Contacts use the 3 x 3 neighbouring images.
Cylindrical bending (as in the paper, Sec 7.1): mode 'x' bends about an axis parallel to y (curvature along x), mode 'y' the reverse. Image of a vertex = rigid
rotation about the cylinder axis, so the lattice stays exactly periodic. A saddle (both curvatures at once) is not representable because the two lattice rotations
do not commute; kappa_x* and kappa_y* are therefore found one at a time, each with the other direction flat.
Sign: kappa > 0 bends toward +z (digit 1 = front loops are at +z). All unsourced inputs (mu is not used here; E, kc_ratio, ref_scale, ds) are as in relax_job.
Corotation of the rest curvature (relax_solver.corotate_kb0, used by shell_fold / relax_job / stretch_test since 2026-12-09) is NOT needed here: the home block of the tile never turns
as a rigid body (the periodic frame is fixed; only the neighbouring IMAGES are rotated by the macro angle q[2] = kappa L, a variable of the solve), so the fixed kb0 of the home vertices is
always in the frame it was made in, and the whole point of the search is the stress-free kappa* under that fixed frame. Revisit only if a tile is ever used with a large rigid turn of the loops.
Usage: python3 tile_sim.py --matrix "1 1/1 1" --ne 10 --cpi 14 --wpi 18 --out tile_out [--E 1122.5] [--kc-ratio 30] [--ref-scale 1] [--rounds 6] [--strain 0.05,0.1,0.2]
"""
import argparse, json, math, os, sys, time
import numpy as np
import jax, jax.numpy as jnp
from scipy.optimize import Bounds, minimize
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relax_solver as sv, build_knit as bk, yarn_defaults as YD, pn_solver as pn, scipy.sparse as sp
jax.config.update('jax_enable_x64', True)

BLK = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]          # image blocks; block index = (i+1)*3 + (j+1); (0,0) is block 4
sinc = lambda a: jnp.sinc(a/jnp.pi)

def xform(P, i, j, Lx, Ly, kap, mode):
    """Image (i, j) of the tile vertices P. mode 'x': rotation i*kap*Lx about the axis through (0, *, 1/kap) parallel to y, translation j*Ly along y.
    mode 'y': the same with the roles of x and y swapped. Written with sinc so kap = 0 is smooth: sin(a)/kap = i L sinc(a), (1-cos a)/kap = i L (a/2) sinc(a/2)^2."""
    if mode == 'x':
        a = i*kap*Lx; x, y, z = P[:, 0], P[:, 1], P[:, 2]
        return jnp.stack([x*jnp.cos(a) - z*jnp.sin(a) + i*Lx*sinc(a), y + j*Ly, x*jnp.sin(a) + z*jnp.cos(a) + i*Lx*0.5*a*sinc(a/2)**2], 1)
    a = j*kap*Ly; x, y, z = P[:, 0], P[:, 1], P[:, 2]
    return jnp.stack([x + i*Lx, y*jnp.cos(a) - z*jnp.sin(a) + j*Ly*sinc(a), y*jnp.sin(a) + z*jnp.cos(a) + j*Ly*0.5*a*sinc(a/2)**2], 1)

# ------------------------------------------------------------------ tile geometry
def build_tile(M, W, C, R, ds, cache, swap_labels=True):
    """One closed loop per course of one matrix repeat. Returns (list of (n,3) loops, Lx, Ly, periodicity residual)."""
    nx, ny = len(M[0]), len(M); Lx, Ly = nx*W, ny*C
    solved = CELLS or bk.optimise_all(W/R, C/R, cache_dir=cache, verbose=False)[0]
    rows, used = bk.build_rows(bk.tile_matrix(M, 3), solved, W, C, R, swap_labels=swap_labels)
    loops, res = [], 0.0
    for c in range(ny, 2*ny):
        P = bk.catmull_rom(rows[c], 16); i0 = int(np.argmax(P[:, 0] >= nx*W + 0.25*W))
        tgt = P[i0] + np.array([Lx, 0.0, 0.0]); j = i0 + 1 + int(np.argmin(np.linalg.norm(P[i0+1:] - tgt, axis=1)))
        res = max(res, float(np.linalg.norm(P[j] - tgt)))
        poly = P[i0:j+1].copy(); poly[-1] = poly[0] + [Lx, 0.0, 0.0]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(poly, axis=0), axis=1))]; n = max(8, int(round(s[-1]/ds)))
        u = np.arange(n)*s[-1]/n; loops.append(np.c_[[np.interp(u, s, poly[:, k]) for k in range(3)]].T)
    return loops, Lx, Ly, res

def topology(ns, N):
    """Segment and bend index arrays into the 9N image-stacked vertex array. Each yarn is a closed loop: vertex n-1 connects to image (+1, 0) of vertex 0."""
    seg, tri, o = [], [], 0
    for n in ns:
        ext = [(((k-1)//n)+1)*3*N + N + o + (k-1) % n for k in range(n+2)]        # block of image (i, 0) is (i+1)*3 + 1
        seg += [(ext[k], ext[k+1]) for k in range(1, n+1)]; tri += [(ext[k-1], ext[k], ext[k+1]) for k in range(1, n+1)]; o += n
    return np.array(seg), np.array(tri)

CELLS = None          # loop shapes of the built model (meta.json unit_cells): the fitted ones alone can start inside the stiff core, where build_knit takes stretched shapes instead (rescaled_cells)
TILE_STEP = 0.5          # largest move of a point per contact list, x R per coordinate (and of the repeat's size): the list of pairs() reaches further than two points and an image shift can move, so no contact is missed (the finite solver: CONTACT_STEP)
NEWTON = False          # --solver pn: solve() by the projected Newton of the finite pieces (pn_solver); L-BFGS had not brought even a 2 x 2 repeat to rest after 6 800 steps. Not used where the repeat is bent (q[2])
RS = None          # set from meta.json (structure.R_section) when --folder is a Neckar build: EA, EI on Peirce's radius as in the fold (2026-12-09)

class Tile:
    def __init__(s, loops, Lx, Ly, R, E, kc, ref_scale, kb_mode='x'):
        s.R, s.Lx, s.Ly, s.kc = R, Lx, Ly, kc; s.EA, s.EI = sv.section(E, RS or R)          # RS: the stiffness radius of a Neckar build (yarn_defaults.section_radius)
        s.ns = [len(l) for l in loops]; s.N = sum(s.ns); s.X = np.vstack(loops); s.seg, s.tri = topology(s.ns, s.N)
        s.yid = np.concatenate([[k]*n for k, n in enumerate(s.ns)]); s.off = np.r_[0, np.cumsum(s.ns)]
        s.q = np.zeros(3); s.mode = 'x'; s.vg = None
        s.l0 = s.seg_len(); s.l_base = s.l0.copy(); s.arc = np.concatenate([np.r_[0, np.cumsum(s.l0[o:o+n-1])] for o, n in zip(s.off[:-1], s.ns)])
        s.Ltot = np.array([s.l0[o:o+n].sum() for o, n in zip(s.off[:-1], s.ns)])
        s.kb0 = ref_scale*s.kb(); s.cell = np.zeros(9*s.N, int)
    def set_mode(s, mode):
        if mode == s.mode and s.vg is not None: return
        s.mode = mode; N, seg, tri, EA, EI, kc, R2, cell = s.N, s.seg, s.tri, s.EA, s.EI, s.kc, 2*s.R, s.cell
        tgt, cnt, Lx0, Ly0, Lk = np.zeros((1, 3)), np.ones(1), s.Lx, s.Ly, (s.Lx if mode == 'x' else s.Ly)
        def Efun(x, q, l0, lbar, kb0, pairs, pm, bfr=None, fr=None):
            X = x.reshape(-1, 3); Lx = Lx0*(1 + q[0]); Ly = Ly0*(1 + q[1]); kap = q[2]/Lk          # q[2] = kappa * L0 = bending angle across the tile
            Xall = jnp.concatenate([xform(X, i, j, Lx, Ly, kap, mode) for (i, j) in BLK])
            return sv._energy(Xall.ravel(), l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, R2, cell, tgt, cnt, 0.0, fr=fr, bfr=bfr, wv=jnp.tile(lbar, 9))          # bfr: bending friction, fr: contact friction (kes_cycle); None = off
        s.vg = jax.jit(jax.value_and_grad(Efun, argnums=(0, 1)))
        s.hvp = jax.jit(lambda x, q, dx, dq, *a: jax.jvp(lambda x, q: jax.grad(Efun, argnums=(0, 1))(x, q, *a), (x, q), (dx, dq))[1])
    def images(s):
        Lx, Ly = s.Lx*(1 + s.q[0]), s.Ly*(1 + s.q[1]); Lk = s.Lx if s.mode == 'x' else s.Ly
        return np.asarray(jnp.concatenate([xform(jnp.asarray(s.X), i, j, Lx, Ly, s.q[2]/Lk, s.mode) for (i, j) in BLK]))
    def seg_len(s):
        out = []; o = 0
        for n in s.ns:
            Y = s.X[o:o+n]; Z = np.vstack([Y, Y[:1] + [s.Lx, 0, 0]]); out.append(np.linalg.norm(np.diff(Z, axis=0), axis=1)); o += n
        return np.concatenate(out)
    def kb(s):
        Xall = s.images() if hasattr(s, 'mode') and hasattr(s, 'vg') else None
        if Xall is None:                                                    # called before the first mode is set: flat images by hand
            parts = [s.X + [i*s.Lx, j*s.Ly, 0] for (i, j) in BLK]; Xall = np.vstack(parts)
        e1 = Xall[s.tri[:, 1]] - Xall[s.tri[:, 0]]; e2 = Xall[s.tri[:, 2]] - Xall[s.tri[:, 1]]
        n1 = np.linalg.norm(e1, axis=1); n2 = np.linalg.norm(e2, axis=1)
        return 2.0*np.cross(e1, e2)/(n1*n2 + np.sum(e1*e2, 1) + 1e-12)[:, None]
    def lbar(s):
        out = []
        for o, n in zip(s.off[:-1], s.ns): l = s.l0[o:o+n]; out.append(0.5*(np.roll(l, 1) + l))
        return np.concatenate(out)
    def pairs(s, pad=4096, skin=1.5, skip_vert=6):
        """Vertex a of the tile with vertex b of image (i, j), closer than skin*2R; each unordered pair once; neighbours along one yarn skipped."""
        N = s.N; Xall = s.images(); Xt = Xall[4*N:5*N]; lists = cKDTree(Xall).query_ball_point(Xt, max(skin*2*s.R, 2*(sv.OUTER[0] if sv.OUTER else s.R) + (2*3**0.5 + 2**0.5)*TILE_STEP*s.R))
        cnt = np.array([len(l) for l in lists]); a = np.repeat(np.arange(N), cnt); b = np.concatenate([np.asarray(l, int) for l in lists])
        v, i, j = b % N, (b//N)//3 - 1, (b//N) % 3 - 1
        keep = (a < v) | ((a == v) & ((i > 0) | ((i == 0) & (j > 0))))
        same = (s.yid[a] == s.yid[v]) & (j == 0)
        keep &= ~(same & (np.abs(s.arc[a] - (s.arc[v] + i*s.Ltot[s.yid[v]])) < skip_vert*np.median(s.l_base)))
        pr = np.c_[4*N + a[keep], b[keep]]; n = max(pad, int(np.ceil(len(pr)/pad))*pad)
        out = np.zeros((n, 2), int); m = np.zeros(n); out[:len(pr)] = pr; m[:len(pr)] = 1.0
        return out, m, len(pr)
    def evalg(s, x, q, pr):
        fric = getattr(s, 'fric', None) or (s.crossing_friction if getattr(s, 'fsim', None) else None)          # contact friction (kes_cycle, set_friction): built once per contact list pr, anchored at the step start
        if fric is not None and getattr(s, '_frkey', None) is not pr: s._fr = fric(pr); s._frkey = pr
        v, (gx, gq) = s.vg(x, q, s.l0, s.lbar(), s.kb0, pr[0], pr[1], getattr(s, 'bfr', None), s._fr if fric is not None else None); return float(v), np.asarray(gx, float), np.asarray(gq, float)
    def set_friction(s, mu):
        """Coulomb friction at the crossings as in the finite pieces (relax_solver.friction_args; law: relax_solver.FRICTION_LAW): anchors in the frame of the flat built repeat, renewed at every pass.
        The memory of the anchors is not written to tile_state.npz: --start begins with fresh ones."""
        P = np.vstack([s.X_built + [i*s.Lx, j*s.Ly, 0] for i, j in BLK]); f = s.fsim = type('S', (), {})(); f.params = type('P', (), dict(mu=mu))(); f.R = s.R; f.fric_frame = (P, sv.corotation_neighbours(P, np.arange(len(P)), k=min(64, len(P)))); f.fric_anchor = None
    def crossing_friction(s, pr): return sv.friction_args(s.fsim, s.images().ravel(), pr[0], pr[1], s.kc, w=np.tile(s.lbar(), 9))
    def solve(s, free=(), maxiter=1500, rounds=4, verbose=False):
        """Minimise over nodal positions (and the coarse variables listed in free: 0 = s_x, 1 = s_y, 2 = bending angle). Contact pairs rebuilt between rounds."""
        free = list(free); n3 = 3*s.N
        for r in range(10*rounds):          # up to `rounds` passes that end on maxiter, more only while a point is still held by its limit (a fold on its way)
            pr = s.pairs(); z0 = np.r_[s.X.ravel(), s.q[free]]; w = TILE_STEP*s.R*np.r_[np.ones(n3), [(1/s.Lx, 1/s.Ly, np.inf)[k] for k in free]]
            def f(z):
                q = s.q.copy(); q[free] = z[n3:]; v, gx, gq = s.evalg(z[:n3], q, pr); return v, np.r_[gx, gq[free]]
            res = s.newton(free, pr) if NEWTON and s.q[2] == 0 and 2 not in free else minimize(f, z0, jac=True, method='L-BFGS-B', bounds=Bounds(z0 - w, z0 + w), options=dict(maxiter=maxiter, maxcor=30, ftol=1e-13, gtol=1e-9))
            X0 = s.images(); s.X = res.x[:n3].reshape(-1, 3).copy(); s.q[free] = res.x[n3:]; s.its = int(res.nit); s.passed = getattr(s, 'passed', 0) + s.crossed(X0, s.images())
            if verbose: print('     solve round %d: %d pairs, E %.6g, %d its' % (r+1, pr[2], res.fun, res.nit), flush=True)
            if not (np.abs(res.x - z0) >= 0.999*w).any() and (getattr(res, 'conv', res.nit < maxiter) or r + 1 >= rounds): break
        return float(res.fun)
    def newton(s, free, pr, maxiter=300):
        """One pass (one contact list) of pn_solver on the points and the repeat's size u = q L (mm), so that one box holds for both: every image is linear in (X, u), so H = A' H(images) A."""
        N, n3, L = s.N, 3*s.N, np.array([s.Lx, s.Ly])[free]; I = np.arange(27*N); b, v, c = I//(3*N), I//3 % N, I % 3; ij = np.array(BLK, float)
        A = sp.csr_matrix((np.ones(27*N), (I, 3*v + c)), (27*N, n3)); A = sp.hstack([A] + [sp.csr_matrix((ij[b, k]*(c == k)).reshape(-1, 1)) for k in free]).tocsr()
        lb = s.lbar(); s.evalg(s.X.ravel(), s.q, pr); bf, fr = getattr(s, 'bfr', None), s._fr if getattr(s, 'fric', None) or getattr(s, 'fsim', None) else None; a = (s.l0, lb, s.kb0, pr[0], pr[1], bf, fr); q0 = s.q.copy()
        def q(z): r = q0.copy(); r[free] = z[n3:]/L; return r
        def vg(z): E, (gx, gq) = s.vg(z[:n3], q(z), *a); return E, np.r_[np.asarray(gx, float), np.asarray(gq, float)[free]/L]
        def hv(z, w): dq = np.zeros(3); dq[free] = w[n3:]/L; hx, hq = s.hvp(z[:n3], q(z), w[:n3], dq, *a); return np.r_[np.asarray(hx, float), np.asarray(hq, float)[free]/L]
        def H(z): Lx, Ly = np.array([s.Lx, s.Ly])*(1 + q(z)[:2]); X = np.concatenate([z[:n3].reshape(-1, 3) + [i*Lx, j*Ly, 0] for i, j in BLK]); return A.T @ pn.assemble(X.ravel(), (s.l0, s.seg, s.tri, lb, s.kb0, pr[0], pr[1], s.EA, s.EI, s.kc, 2*s.R, s.cell, None, None, 0.0, None, 0.0, 0.0, fr, bf, None), wv=np.tile(lb, 9)) @ A
        r = pn.minimize(np.r_[s.X.ravel(), s.q[free]*L], (None,)*7 + (s.EA,), maxiter=maxiter, gtol=1e-7*s.EA, lim=TILE_STEP*s.R, ops=(vg, hv, H)); r.x[n3:] /= L; return r
    def crossed(s, X0, X1):
        """Strands that pass through each other on the straight way from X0 to X1 (3 x 3 images). 0 = none; above 0 after a large move = look at the shape, the real way was not straight."""
        seg = np.vstack([np.c_[np.arange(o, o + n - 1), np.arange(o + 1, o + n)] + b*s.N for b in range(9) for o, n in zip(s.off[:-1], s.ns)]); return sv.crossings(X0, X1, seg, np.tile(s.yid, 9), s.R)
    def checks(s):          # at rest? yarns apart? (a caller cannot see it from E alone)
        pr, m, _ = s.pairs(); a, b = pr[m > 0].T; X = s.images(); St = s.stress(); return dict(its=s.its, gx_max=St['gx_max'], sx=St['sx'], sy=St['sy'], q=s.q.tolist(), passed=s.passed, closest=float(np.linalg.norm(X[a] - X[b], axis=1).min()/(2*s.R)))
    def stress(s):
        """Coarse stress per rest area at the current state: dE/dq / (Lx Ly). q[2] is the bending angle, so the third entry is dE/d(kappa) / A = bending moment per area."""
        pr = s.pairs(); v, gx, gq = s.evalg(s.X.ravel(), s.q, pr); A = s.Lx*s.Ly
        return dict(E=v, sx=gq[0]/A, sy=gq[1]/A, m=gq[2]*(s.Lx if s.mode == 'x' else s.Ly)/A, gx_max=float(np.abs(gx).max()))          # dE/dkappa = dE/dq2 x L (q2 = kappa L); was / L before 2026-12-10 (stored 'm' of older tile_result.json files is off by L^2)
    def copy(s):
        import copy as cp; t = cp.copy(s); t.X, t.q, t.l0, t.kb0 = s.X.copy(), s.q.copy(), s.l0.copy(), s.kb0.copy()
        if getattr(s, 'fsim', None): t.fsim = cp.copy(s.fsim); t.fsim.fric_anchor = cp.deepcopy(s.fsim.fric_anchor); t._frkey = None          # each stretch direction keeps its own memory
        return t

# ------------------------------------------------------------------ Sperl Sec 7.2: rest-shape estimation
def rest_shape(t, rounds=6, a=1.0, bound=0.2, it_first=200, it_last=1500, log=print, free=(), each=None):
    """Alternate flat equilibrium solves (q = 0) with resetting l0 and kb0 a fraction a of the way to the current state (a = 1: fully). The change of l0 is bounded
    to +-bound of the baseline length (paper: 20 %). First rounds are short (contact forces are strong and localised), the last run toward convergence.
    free = (0, 1): the tile size is free too (zero mean in-plane stress, an infinite fabric at rest; 2026-12-08), otherwise held at the built size."""
    t.set_mode('x'); hist = []
    for k in range(rounds):
        its = int(it_first + (it_last - it_first)*k/max(1, rounds - 1)); E = t.solve(free, maxiter=its, rounds=2)
        St = t.stress(); l = t.seg_len(); kb = t.kb()
        t.l0 = np.clip(t.l0 + a*(l - t.l0), t.l_base*(1 - bound), t.l_base*(1 + bound)); t.kb0 = t.kb0 + a*(kb - t.kb0)
        hist.append(dict(t.checks(), round=k+1, E=E, max_dl0_rel=float(np.abs(t.l0/t.l_base - 1).max())))
        log('  rest round %d: E %.5g (%d its), flat stress sx %.4g sy %.4g, max |l0/l_base-1| %.3f' % (k+1, E, its, St['sx'], St['sy'], hist[-1]['max_dl0_rel'])); each and each(t)
    return hist

# ------------------------------------------------------------------ analyses
def natural_curvature(t0, mode, delta=0.05, maxiter=1500, log=print, size_free=False):
    """Bending about one axis, other direction flat. Returns kappa at zero bending stress (free minimisation), the flat bending moment per area, and the
    bending stiffness per area from central differences of the relaxed energy at +-delta (radians across the tile). size_free: the tile's in-plane size (q0, q1)
    relaxes in every solve (zero mean in-plane stress, as a cut piece); default False = held at the built size (2026-12-09: the finite pieces curl far less)."""
    t = t0.copy(); t.q[:] = 0; t.mode = None; t.vg = None; t.set_mode(mode); ax = 0 if mode == 'x' else 1; L = t.Lx if mode == 'x' else t.Ly; A = t.Lx*t.Ly
    t.X = t.X - np.r_[[t.X[:, k].mean() if k in (ax, 2) else 0.0 for k in range(3)]]; base = t.X.copy()          # centre the tile on the cylinder axis plane
    E = {}; fr = (0, 1) if size_free else ()
    for name, ang in (('0', 0.0), ('+', delta), ('-', -delta)):
        t.X = base.copy(); t.q[:] = 0; t.q[2] = ang; E[name] = t.solve(fr, maxiter=maxiter); log('   %s bend %+.3g rad: E %.6g' % (mode, ang, E[name]))
    k_b = (E['+'] + E['-'] - 2*E['0'])/(delta/L)**2/A; m0 = (E['+'] - E['-'])/(2*delta/L)/A
    kq = -m0/k_b if k_b > 0 else float('nan')
    t.X = base.copy(); t.q[:] = 0; Ef = t.solve(fr + (2,), maxiter=maxiter*2, rounds=6); kap = t.q[2]/L
    log('   %s: flat moment/area %.4g, stiffness/area %.4g -> quadratic kappa* %.4g; free minimisation kappa* %.4g (E %.6g -> %.6g)' % (mode, m0, k_b, kq, kap, E['0'], Ef))
    return dict(mode=mode, kappa_free=float(kap), kappa_quadratic=float(kq), kappa_free_times_R=float(kap*t.R), flat_moment_per_area=float(m0), bending_stiffness_per_area=float(k_b),
                E_flat=E['0'], E_free=Ef, E_plus=E['+'], E_minus=E['-'], delta=delta)

def poisson_curve(t0, strains, direction='x', maxiter=1500, log=print):
    """Stretch along x (or y) with the orthogonal stretch free (zero orthogonal stress, paper eq. 3). nu = -eps_perp / s."""
    t = t0.copy(); t.q[2] = 0; t.mode = None; t.vg = None; t.set_mode('x'); i_s, i_f = (0, 1) if direction == 'x' else (1, 0); out = []
    q0 = t0.q.copy()          # strains are measured from the start state (the free-size rest state may not be the built size; q0 = 0 gives the old behaviour)
    for s in strains:
        prev = t.q.copy(); t.q[i_s] = (1 + q0[i_s])*(1 + s) - 1; sc = np.ones(3); sc[i_s] = (1 + t.q[i_s])/(1 + prev[i_s]); t.X = t.X*sc
        E = t.solve((i_f,), maxiter=maxiter, rounds=4); eps = (1 + t.q[i_f])/(1 + q0[i_f]) - 1; out.append(dict(t.checks(), strain=float(s), eps_perp=float(eps), nu=float(-eps/s), E=E, X=np.round(t.X, 5).tolist()))
        log('   stretch %.3g along %s: orthogonal strain %+.4g, nu %+.4g, E %.6g' % (s, direction, eps, -eps/s, E))
    return out

GF_CM_PER_N_MM = 0.1/9.80665e-3          # 1 N mm = 10.197 gf cm: KES B (gf cm^2/cm) and HB (gf cm/cm) from N mm (per mm width) of an mm build
def kk_of(k, kappas): return min(kappas, key=lambda kk: abs(kk - k))
def kes_bending(t0, mode, kappas=(0.05, 0.15), maxiter=1500, log=print, size_free=False, dk=0.0125):
    """Virtual KES-FB2 pure bending of the endless tile (2026-12-10; to compare with measured fabric B, e.g. Assefa & Govindan 2024 Fig. 3, Ramaiah et al.).
    KES-FB2 bends a 20 x 1 cm strip to +-2.5 /cm and reports B = the slope of moment per width against curvature between 0.5 and 1.5 /cm, averaged over
    the + and - sides (Kawabata's definition; the paper's method p. 65 gives the +-2.5 /cm range). Here: the tile is solved at curvature 0 -> k1 -> k2 on each
    side (path following), the moment per width is dE/dkappa / area at each solved state (stress()['m'], the coarse gradient at fixed bending), and
    B = (m(k2) - m(k1)) / (k2 - k1). ELASTIC ONLY: the tile has no friction, so the hysteresis 2HB cannot come from it. Units: an mm build with EA in N gives
    B in N mm, converted with GF_CM_PER_N_MM. mode 'x' = curvature along x (the courses bend), 'y' = along y (the wales bend). Mode y is NOT valid in this tile
    (no yarn crosses the y boundary; see run_tile)."""
    t = t0.copy(); t.q[:] = 0; t.mode = None; t.vg = None; t.set_mode(mode); ax = 0 if mode == 'x' else 1; L = t.Lx if mode == 'x' else t.Ly
    t.X = t.X - np.r_[[t.X[:, k].mean() if k in (ax, 2) else 0.0 for k in range(3)]]; base = t.X.copy(); fr = (0, 1) if size_free else (); res = {}
    n0 = t.pairs()[2]; lost = False
    for sg in (1, -1):
        t.X = base.copy(); t.q[:] = 0; k = 0.0
        while k < kappas[-1] - 1e-12:          # small steps (dk): one jump of the bending angle moves the periodic images past each other and the tile solve has no step bound
            k = min(kappas[-1], k + dk); t.q[2] = sg*k*L; E = t.solve(fr, maxiter=maxiter)
            if any(abs(k - kk) < 1e-9 for kk in kappas):
                n = t.pairs()[2]; res[sg*kk_of(k, kappas)] = dict(E=E, m=t.stress()['m'], pairs=int(n)); lost |= n < 0.5*n0
                log('   kes %s kappa %+.3f /mm: E %.6g, moment/width %.5g, contact pairs %d (flat %d)' % (mode, sg*k, E, res[sg*kk_of(k, kappas)]['m'], n, n0))
    k1, k2 = kappas; Bp = (res[k2]['m'] - res[k1]['m'])/(k2 - k1); Bm = (res[-k1]['m'] - res[-k2]['m'])/(k2 - k1); B = 0.5*(Bp + Bm)          # - side: (m(-k1) - m(-k2)) / (-k1 - (-k2))
    log('   kes %s: B+ %.4g, B- %.4g, B %.4g (model units) = %.4g gf cm^2/cm if the build is in mm and N%s' % (mode, Bp, Bm, B, B*GF_CM_PER_N_MM, '  CONTACTS LOST (courses came apart): NOT VALID' if lost else ''))
    return dict(mode=mode, contacts_lost=bool(lost), kappas=list(kappas), B_plus=float(Bp), B_minus=float(Bm), B=float(B), B_gf_cm2_per_cm=float(B*GF_CM_PER_N_MM), points={str(k): v for k, v in res.items()}, size_free=size_free)

def kes_cycle(t0, mode, Mc, kmax=0.25, dk=0.0125, maxiter=1500, log=print, size_free=False, mu=0.0, beps=1e-3):
    """Virtual KES-FB2 CYCLE with bending friction (relax_solver.set_bend_friction, 2026-12-10): curvature 0 -> +kmax -> -kmax -> +kmax (KES: +-2.5 /cm) in
    steps dk; before every step the friction anchors are taken from the current state (stick / slip rule of bend_friction_args) in the fabric frame (Kabsch of
    each vertex's 64 nearest flat image-stacked vertices, so the turn of the bent tile is not counted as bending); the moment per width after each step includes
    the friction. mu > 0: Coulomb friction at the yarn crossings as in the fold (relax_solver.friction_args, anchors in the same fabric frame, soft-layer normal
    force), so 2HB contains both crossing friction and the fibres' couple M_c (fit M_c only WITH the crossing friction, else it is counted twice). beps: smoothing of
    the bending friction (radians). 2HB = width of the loop (ascending - descending branch) averaged at |kappa| = 0.05, 0.10, 0.15 /mm; B = mean branch slope between 0.05 and
    0.15 /mm. Units as kes_bending (gf cm/cm for 2HB). Mode x only (see run_tile)."""
    t = t0.copy(); t.q[:] = 0; t.mode = None; t.vg = None; t.set_mode(mode); ax = 0 if mode == 'x' else 1; L = t.Lx if mode == 'x' else t.Ly; A = t.Lx*t.Ly
    t.X = t.X - np.r_[[t.X[:, k].mean() if k in (ax, 2) else 0.0 for k in range(3)]]; fr = (0, 1) if size_free else ()
    t.q[:] = 0; P0all = np.asarray(t.images()); ixc = 4*t.N + np.arange(t.N)
    fake = type('S', (), {})(); fake.bf_frame = (P0all, sv.corotation_neighbours(P0all, ixc, k=min(64, len(P0all)))); sv.set_bend_friction(Mc, beps)
    if mu > 0:          # crossing friction: frame rows for every image-stacked vertex (pairs start at a centre vertex), tile vertex weights for the soft layer
        fake.params = type('P', (), dict(mu=mu))(); fake.R = t.R; fake.fric_frame = (P0all, sv.corotation_neighbours(P0all, np.arange(len(P0all)), k=min(64, len(P0all)))); w_all = np.tile(t.lbar(), 9)
    path = list(np.arange(dk, kmax + 1e-12, dk)) + list(np.arange(kmax - dk, -kmax - 1e-12, -dk)) + list(np.arange(-kmax + dk, kmax + 1e-12, dk))
    rec = []; n0 = t.pairs()[2]; lost = False
    try:
        for i, k in enumerate(path):
            xs = np.asarray(t.images()).ravel(); t.bfr = sv.bend_friction_args(fake, xs, t.tri)          # anchors at the step start (lagged)
            if mu > 0: t.fric = (lambda pr, xs=xs: sv.friction_args(fake, xs, pr[0], pr[1], t.kc, w=w_all)); t._frkey = None
            t.q[2] = k*L; E = t.solve(fr, maxiter=maxiter); m = t.stress()['m']; branch = 0 if i < len(path)//5 else (1 if i < 3*len(path)//5 else 2)
            rec.append((float(k), float(m), branch)); lost |= t.pairs()[2] < 0.5*n0
    finally:
        sv.set_bend_friction(0); t.bfr = None; t.fric = None
    def at(br, k): r = [(kk, mm) for kk, mm, b in rec if b == br and abs(kk - k) < 1e-9]; return r[0][1] if r else float('nan')
    w = [at(2, k) - at(1, k) for k in (-0.15, -0.10, -0.05, 0.05, 0.10, 0.15)]          # ascending (2) minus descending (1)
    slopes = [(at(b, 0.15) - at(b, 0.05))/0.10 for b in (1, 2)] + [(at(b, -0.05) - at(b, -0.15))/0.10 for b in (1, 2)]
    two_hb = float(np.nanmean(w)); B = float(np.nanmean(slopes))
    log('   kes cycle %s, mu %g, M_c %.3g (eps %g): 2HB %.4g (model units) = %.4g gf cm/cm; B %.4g = %.4g gf cm^2/cm%s' % (mode, mu, Mc, beps, two_hb, two_hb*GF_CM_PER_N_MM, B, B*GF_CM_PER_N_MM, '  CONTACTS LOST: NOT VALID' if lost else ''))
    return dict(mode=mode, Mc=Mc, mu=mu, beps=beps, two_HB=two_hb, two_HB_gf_cm_per_cm=two_hb*GF_CM_PER_N_MM, B=B, B_gf_cm2_per_cm=B*GF_CM_PER_N_MM, widths=w, contacts_lost=bool(lost), path=rec)

def run_tile(M, W, C, R, E=500.0, kc_ratio=30.0, ref_scale=1.0, ds_over_R=1.0, rounds=6, reset=1.0, strains=(0.05, 0.1, 0.2), delta=0.05, maxiter=1500, perturb=0.02,
             seed=0, do=('rest', 'curl', 'poisson'), cache=None, labels_swapped=True, log=lambda m: print(m, flush=True), save=None, max_verts=3000, free_size=False, curl_size_free=False, bend_friction=0.0, kes_mu=0.0, bend_friction_eps=1e-3, start=None, each=None, mu=0.0, mu_pull=0.0):
    cache = cache or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(bk.__file__))), 'cell_cache'); t0 = time.time()
    loops, Lx, Ly, res = build_tile(M, W, C, R, ds_over_R*R, cache, labels_swapped)
    log('tile %d x %d stitches, Lx %.4g Ly %.4g, %d courses, %d vertices; periodicity residual %.2g (%.2g R)' % (len(M[0]), len(M), Lx, Ly, len(loops), sum(len(l) for l in loops), res, res/R))
    if sum(len(l) for l in loops) > max_verts: sys.exit('tile has %d vertices, above --max-verts %d: use a smaller matrix or a larger --ds' % (sum(len(l) for l in loops), max_verts))
    t = Tile(loops, Lx, Ly, R, E, kc_ratio*E*math.pi*R, ref_scale); t.X_built = t.X.copy()          # as built, before the perturbation: the reference of the infinite view's strain
    if mu: t.set_mode('x'); t.set_friction(mu)
    t.X = t.X + perturb*R*np.random.default_rng(seed).standard_normal(t.X.shape)*np.array([0, 0, 1.0]); out = dict(Lx=Lx, Ly=Ly, R=R, n_vertices=t.N, periodicity_residual=res)
    if start:          # go on from an earlier run of the same tile (session limit, more rest rounds): its shape instead of the built one
        with np.load(start) as f: z = {k: f[k] for k in ('X_built', 'X', 'q', 'l0', 'kb0')}
        if z['X'].shape != t.X.shape or not np.allclose(z['X_built'], t.X_built, atol=1e-6): sys.exit('%s belongs to another tile' % start)
        t.X, t.q, t.l0, t.kb0 = z['X'], z['q'], z['l0'], z['kb0']; log('start from the shape in %s' % start)
    st0 = (t.set_mode('x'), t.stress())[1]; log('start: E %.6g (stretch+bend+contact), flat stress sx %.4g sy %.4g' % (st0['E'], st0['sx'], st0['sy'])); out['start'] = st0
    save and save(out)
    if 'rest' in do: out['rest'] = rest_shape(t, rounds, reset, log=log, free=(0, 1) if free_size else (), each=each); out['rest_state'] = dict(t.stress(), q=t.q.tolist()); save and save(out)
    if 'curl' in do:
        out['curl'] = []
        for m in ('x', 'y'): out['curl'].append(natural_curvature(t, m, delta, maxiter, log, size_free=curl_size_free)); save and save(out)
    if 'kescycle' in do:
        out['kes_cycle'] = [kes_cycle(t, 'x', bend_friction, maxiter=maxiter, log=log, size_free=curl_size_free, mu=kes_mu, beps=bend_friction_eps)]; save and save(out)
    if 'kes' in do:
        out['kes'] = [kes_bending(t, 'x', maxiter=maxiter, log=log, size_free=curl_size_free)]; save and save(out)          # mode x only: in mode y the course yarns do not cross the tile's y boundary, so only contacts with the images resist and on one side they open (2026-12-10: E -> 0 at negative curvature; also why k11_tref1 gave y stiffness 0)
    if 'poisson' in do:
        out['poisson_x'] = poisson_curve(t, strains, 'x', maxiter, log); save and save(out); out['poisson_y'] = poisson_curve(t, strains, 'y', maxiter, log)
        if mu_pull:          # the same rest state pulled again with friction: a cloth that was worked until it rested (Spencer 2001 p. 280: agitation overcomes the friction), then tested
            save and save(out); t.set_friction(mu_pull); out['poisson_y_mu'] = poisson_curve(t, strains, 'y', maxiter, log); save and save(out); out['poisson_x_mu'] = poisson_curve(t, strains, 'x', maxiter, log); t.fsim = None
    out['seconds'] = time.time() - t0; return out, t

def stitch_kappas(W, C, R, E, kc_ratio=30.0, ref_scale=0.5, maxiter=2500, rounds=3, cache=None, log=lambda m: print(m, flush=True)):
    """Natural curvatures (1/length, > 0 toward +z) of a digit-1 stitch, from the periodic tile of an all-digit-1 fabric: returns (kx, ky). A digit-2 stitch gets the negatives
    (front/back mirror symmetry of the model; checked on a purl tile: kx -0.2242 vs knit +0.2239, ky +0.211 vs -0.213 at ref_scale 0.5). Cached in tile_kappa_cache.json.
    kappa* scales with ref_scale (yarn set; sourced 0.4 since 2026-12-09, yarn_defaults.STANDARD). Units 1/mm for mm builds."""
    key = '%.5g|%.5g|%.5g|%.6g|%.5g|%.4g|%d|%d' % (W, C, R, E, kc_ratio, ref_scale, maxiter, rounds); cache = cache or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(bk.__file__))), 'cell_cache')
    cp = os.path.join(cache, 'tile_kappa_cache.json'); db = {}
    if os.path.exists(cp):
        try:
            with open(cp) as fh: db = json.load(fh)
        except ValueError as e: log('tile curvature cache %s unreadable (%s): computing again' % (cp, e))          # cut short by a power cut (written in place before 2026-11-25)
    if key in db: log('tile curvature from cache: kx %.4g ky %.4g' % tuple(db[key])); return tuple(db[key])
    log('tile analysis for the shell curvature (all digit-1 tile, ref_scale %g): a few minutes, cached afterwards' % ref_scale)
    out, t = run_tile([[1, 1], [1, 1]], W, C, R, E, kc_ratio, ref_scale, 1.0, rounds, 0.0, (), 0.05, maxiter, 0.02, 0, ('rest', 'curl'), cache, True, log=log)
    kx, ky = [c['kappa_free'] for c in out['curl']]; db[key] = [kx, ky]; os.makedirs(cache, exist_ok=True); bk.write_json_atomic(cp, db, indent=1); return kx, ky

def main():
    a = argparse.ArgumentParser(); a.add_argument('--folder', help='web UI result folder: matrix, W, C, R are read from its meta.json and the outputs are written into it'); a.add_argument('--max-verts', type=int, default=3000)
    a.add_argument('--matrix', help='rows separated by /, digits 1 and 2, first row = bottom course (one repeat = one tile)')
    a.add_argument('--ne', type=float); a.add_argument('--cpi', type=float); a.add_argument('--wpi', type=float)
    a.add_argument('--W', type=float, default=16.0); a.add_argument('--C', type=float, default=9.0); a.add_argument('--R', type=float, default=1.0)
    a.add_argument('--E', type=float, default=YD.STANDARD['E'], help='yarn modulus, MPa for mm results (default yarn_defaults.STANDARD E = 1122.5 MPa since 2026-12-11; was 500, then 3700 before 2026-11-26)'); a.add_argument('--kc-ratio', type=float, default=30.0)
    a.add_argument('--bend-scale', type=float, default=YD.STANDARD['bend_scale'], help='EI share of the solid rod (yarn_defaults; the finite run uses the same)')
    a.add_argument('--ref-scale', type=float, default=1.0, help='initial rest curvature = ref_scale x baseline curvature (paper: rest = registered geometry, so 1)')
    a.add_argument('--ds', type=float, default=1.0, help='vertex spacing in yarn radii'); a.add_argument('--rounds', type=int, default=6, help='rest-shape reset rounds (Sperl 7.2)')
    a.add_argument('--reset', type=float, default=1.0, help='fraction of the way l0 and kb0 move to the current state per reset')
    a.add_argument('--strain', default='0.05,0.1,0.2'); a.add_argument('--delta', type=float, default=0.05, help='bending angle across the tile for the stiffness difference (rad)')
    a.add_argument('--maxiter', type=int, default=1500); a.add_argument('--perturb', type=float, default=0.02); a.add_argument('--seed', type=int, default=0)
    a.add_argument('--contact-outer', choices=('off', 'auto'), default='off', help='auto (needs --folder of a mm Neckar build): the two-phase soft contact of shell_fold --contact-outer auto (soft layer out to the free radius, Neckar law, El Messiry modulus, stiff core); off = stiff contact at 2R as before 2026-12-09')
    a.add_argument('--curl-size-free', action='store_true', help='natural curvature with the in-plane size relaxing (zero mean in-plane stress, as a cut piece) instead of held at the built size')
    a.add_argument('--kes-mu', type=float, default=0.0, help='--do kescycle: Coulomb friction at the crossings (0.5 = yarn_defaults mu); fit M_c only with it'); a.add_argument('--bend-friction-eps', type=float, default=1e-3, help='--do kescycle: smoothing of the bending friction, radians')
    a.add_argument('--bend-friction', type=float, default=0.0, help='--do kescycle: frictional couple M_c of the yarn fibres (N mm per radian), relax_solver.set_bend_friction')
    a.add_argument('--start', action='store_true', help='go on from <folder>/tile_state.npz (written after every rest round) instead of the built shape')
    a.add_argument('--do', default='rest,curl,poisson'); a.add_argument('--free-size', action='store_true', help='rest state at zero mean in-plane stress (tile size free) instead of the built size'); a.add_argument('--labels', choices=('swapped', 'printed'), default='swapped'); a.add_argument('--out', help='output folder (default: --folder, else tile_out)')
    a.add_argument('--mu', type=float, default=0.0, help='friction at the crossings during rest and stretch (0 = none, as Singal et al. 2024)'); a.add_argument('--friction-law', choices=('sqrt', 'ipc'), default=sv.FRICTION_LAW); a.add_argument('--mu-pull', type=float, default=0.0, help='after the stretch curves: the same again from the same rest state with this friction')
    a.add_argument('--solver', choices=('lbfgs', 'pn'), default='lbfgs', help='pn = projected Newton, as the finite pieces')
    g = a.parse_args(); W, C, R = g.W, g.C, g.R; sv.BEND_SCALE = g.bend_scale; global NEWTON; NEWTON = g.solver == 'pn'; sv.FRICTION_LAW = g.friction_law
    if g.folder:
        meta = json.load(open(os.path.join(g.folder, 'meta.json'))); M = meta['matrix']; W, C, R = meta['W'], meta['C'], meta['R']; g.out = g.out or g.folder
        if (meta.get('structure') or {}).get('swap_types'): M = [[3 - v for v in r] for r in M]
        g.labels = meta.get('labels', g.labels); global RS, CELLS; RS = (meta.get('structure') or {}).get('R_section')
        CELLS = {int(c): {(k[:-1], int(k[-1])): np.array(x, float) for k, x in v['nodes_in_R'].items()} for c, v in ((meta.get('unit_cells') or {}).get('cells') or {}).items() if v.get('nodes_in_R')} or None
    elif not g.matrix: sys.exit('give --matrix or --folder')
    else: M = [[int(ch) for ch in row.replace(' ', '')] for row in g.matrix.split('/')]
    if g.folder: pass
    elif g.ne and g.cpi and g.wpi: R = 25.4/(28.0*math.sqrt(g.ne))/2; W = 25.4/g.wpi; C = 25.4/g.cpi
    elif g.ne or g.cpi or g.wpi: sys.exit('give all of --ne --cpi --wpi, or none')
    if g.contact_outer == 'auto':          # the same soft contact as the finite fold (shell_fold): set before the tile's energy is compiled
        if not g.folder: sys.exit('--contact-outer auto needs --folder')
        r_out = YD.outer_cap(meta)[0]; mu0 = YD.free_packing(meta, r_out); sv.set_core(YD.core_ratio(meta)); sv.set_outer(r_out, sv.outer_stiffness_modulus(YD.YARN_EC, r_out), mu0)
        print('two-phase contact: soft layer out to 2 x %.4f mm (free packing %s), stiff core from 2 x %.2f R, compression modulus %.2f N/mm^2' % (r_out, mu0, sv.CORE, YD.YARN_EC), flush=True)
    g.out = g.out or 'tile_out'; os.makedirs(g.out, exist_ok=True); rp = os.path.join(g.out, 'tile_result.json'); t_start = time.time()
    def state(t): f = os.path.join(g.out, 'tile_state.npz'); np.savez(f + '.tmp.npz', X_built=t.X_built, off=t.off, X=t.X, q=t.q, l0=t.l0, kb0=t.kb0, ns=t.ns, Lx=t.Lx, Ly=t.Ly, R=t.R); os.replace(f + '.tmp.npz', f)
    def save(o, status='running'):
        d = dict(o, status=status, args=vars(g), matrix=M, elapsed=time.time() - t_start); json.dump(d, open(rp + '.tmp', 'w'), indent=1); os.replace(rp + '.tmp', rp)
    out, t = run_tile(M, W, C, R, g.E, g.kc_ratio, g.ref_scale, g.ds, g.rounds, g.reset, tuple(float(x) for x in g.strain.split(',')), g.delta, g.maxiter, g.perturb, g.seed, tuple(g.do.split(',')), None, g.labels == 'swapped', save=save, max_verts=g.max_verts, free_size=g.free_size, curl_size_free=g.curl_size_free, bend_friction=g.bend_friction, kes_mu=g.kes_mu, bend_friction_eps=g.bend_friction_eps, start=os.path.join(g.out, 'tile_state.npz') if g.start else None, each=state, mu=g.mu, mu_pull=g.mu_pull)
    save(out, 'done')
    np.savetxt(os.path.join(g.out, 'tile_axis.csv'), np.vstack([np.c_[np.full(n, k), t.X[o:o+n]] for k, (o, n) in enumerate(zip(t.off[:-1], t.ns))]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    state(t)
    print('done in %.0f s; wrote %s/tile_result.json, tile_axis.csv, tile_state.npz' % (out['seconds'], g.out))

if __name__ == '__main__':
    main()