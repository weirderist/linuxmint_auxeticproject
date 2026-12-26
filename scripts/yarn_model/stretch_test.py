#!/usr/bin/env python3
"""stretch_test.py - uniaxial tensile test of a RELAXED yarn-level fabric to rupture (task 13; 2026-12-07, to break 2026-12-08 at K's request): the Poisson's ratio curve
nu(eps) = -eps_trans / eps_long and the grip force, from the settled fabric until it tears.
Mirrors the physical strip test of data/pattern1_npr (ends gripped, sides free, width tracked at mid-gauge): a band of axis points at each end of the stretch axis is held
(relax_solver.relax fixed=, both solvers); the far grip moves in steps; every step is relaxed with the same energy as the fold (contact, friction, bend limit).
Start: the source fabric re-relaxed with the grips on and no pull, repeated until it is settled (--settle rounds, up to --settle-tries times).
Yarn rupture: the yarn is linear up to its breaking strain (yarn_defaults.BREAK_STRAIN, 6.25 %: Xiong et al. 2026, cotton linear up to the peak), so the strain-limit penalty is OFF here.
After each step every segment stretched beyond the breaking strain is cut (the yarn becomes two pieces; the bending at the two new ends is removed) and the same grip position is
relaxed again, so the load moves to the neighbours; repeated until no segment is over (at most --cut-rounds). The pieces of a cut yarn keep its id (Yarn.origin), so the broken
ends are not pushed apart as two different yarns. The test stops when the fabric has torn: after the first break the grip force has fallen below --tear-frac of its peak
(UNSOURCED threshold), or at --max-strain.
CLAMPS (2026-12-11): the points whose BUILT (flat) position lies within --grip rows of the built ends (stretch_report.grip_sets), i.e. the end rows of the fabric wherever
the fold carried them, held rigidly; the far clamp is translated along the pull. (Before: the points near the folded piece's extreme coordinates, a tip, not a row.)
Grip force: the reaction along the pull, dE/du by central difference of the total energy INCLUDING contact friction for a rigid shift of a clamp (N, lengths in mm, E in
MPa); force = mean of the two clamps' reactions, their sum (0 at equilibrium) recorded as force_imbalance_N. stretch_report tares it at step 0 (load cell zeroed).
STRAINS (tape marks): a fixed set of stitches, the TAPE RECTANGLE (stretch_report.tape_sets): bands at 1/4 and 3/4 of the material gauge (inside the middle half of the
width) and at 1/4 and 3/4 of the material width (inside the middle half of the gauge), clear of the clamps and the cut sides. eps_long / eps_trans = change of the plan-
view (camera from above, as the Tracker measurement) distances between the band centroids against step 0; nu = -eps_trans / eps_long (secant, as the measured data).
Also recorded: the 3-D width, the older full-width extent and the height range of the tape region (folded -> flat shows the fabric unfolding).
YARN: linear to its break; --yarn-tenacity (yarn_defaults.YARN_TENACITY, sourced there) sets the axial modulus so the yarn breaks at its measured LOAD at the breaking
strain, with the bending share rescaled so EI is unchanged. The first break is located (material position along the gauge, rec first_break) and the state just before
the cut is saved (precut_grip*.csv). Solves stop at strict convergence, by the project's stall rule, or at --rounds. Rest lengths fixed (no slip / plastic set / creep).
Corotation (--corotate, default on): the rest curvature kb0 turns with the fabric (relax_solver.corotate_kb0) from the loaded relaxed frame; see corot_reference / corot_apply. Every step is saved as it is reached (stretch_curve.csv, stretch_summary.json, axis_grip<strain>.csv): a stopped run keeps its curve.
BIAXIAL (--direction biaxial, S8 19 Dec, K's clip test; needs --align): the piece is clipped all round its edge by one clip per stitch (clip_groups), where it lies (folded: the clips sit at different heights). Stage 1 LEVEL: every clip
moves vertically (rigidly) to the average clip height, in --level-stages stages, each relaxed with all clips fixed (so the folds can be removed). Stage 2 PULL: every clip moves outward at the same rate along its own in-plane direction
(side centres straight out, corners at 45 deg), every step relaxed, yarn breaks cut as above, to the tear or --max-strain (traverse over the half size Lh). Per step: total and per-side force (dE/ds of the clip shifts), work, strains
of the interior bands vs the relaxed piece (biax_measure), the folds still left (fold_poisson on the current course positions) and the step where they are gone (unfold_end). Writes biaxial_curve.csv, biaxial_summary.json, axis_biax*.csv.
Usage: python stretch_test.py --src <relaxed result folder> --out <folder> [--direction wale|course] [--solver lbfgs|fire]; then stretch_report.py <folder> for the graphs.
The source folder is only read (relax_state.load is NOT used: it rewrites state.json)."""
import argparse, copy, csv, json, os, pickle, sys, time
import numpy as np
T0 = time.time()          # job start: per-step wall time in the log (S6: solver / hardware benchmark)
GRIP_H = 1e-7          # x R: step of the central difference that gives the clamp / clip forces (S10b 22 Dec). Pressed yarns overlap their stiff core by only ~1e-5 R: the 1e-3 R used before added up to kc h / 4 = 1.5 N for every contact at a clamp, so pulls at rest looked unbalanced
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relax_solver as sv, relax_state as rs, yarn_defaults as YD
from stretch_report import material_coords, grip_sets, tape_sets, tape_measure, tape_strains, pull_fraction          # MATERIAL clamps and the tape rectangle (2026-12-11)

def load_relaxed(src, p, no_turns=False):
    """Sim from relaxed_axis.csv + relaxed_l0.csv (same vertices per course); kb0 from the fold / relax checkpoint when its size matches, else None. no_turns: leave out the selvedge turn yarns (A/B pull, S7)."""
    meta = json.load(open(os.path.join(src, 'meta.json'))); R = meta['R']
    A = np.loadtxt(os.path.join(src, 'relaxed_axis.csv'), delimiter=',', skiprows=1); L = np.loadtxt(os.path.join(src, 'relaxed_l0.csv'), delimiter=',', skiprows=1)
    yarns = []
    for c in np.unique(A[:, 0]).astype(int):
        X = A[A[:, 0] == c, 1:].copy(); l0 = L[L[:, 0] == c, 2].copy()
        if len(l0) != len(X) - 1: sys.exit('course %d: %d points but %d rest lengths' % (c, len(X), len(l0)))
        yarns.append(rs.Yarn(c, X, l0, np.zeros(len(l0)), np.zeros(len(X), bool), None))
    sim = rs.Sim(os.path.abspath(src), R, yarns, p); kb0 = None; nt = sv.add_turns_from(sim, src, edges_only=no_turns); yarns = sim.yarns          # S6: selvedge turn yarns (relaxed_turns.csv) after the courses, as in the fold (kb0 rows match)
    if nt: print('edges: %d selvedge turn yarns and %d cast-on / bind-off yarns loaded (relaxed_turns.csv)' % (sum(-1000 < y.course < 0 for y in yarns), sum(y.course <= -1000 for y in yarns)), flush=True)
    nrow = sum(len(y.X) - 2 for y in yarns); ft = os.path.join(src, 'relaxed_turns.csv')
    ntr = 0; ncr = sum(len(y.X) - 2 for y in yarns if y.course >= 0)
    if no_turns and os.path.exists(ft): At = np.loadtxt(ft, delimiter=',', skiprows=1, ndmin=2); At = At[At[:, 0] > -1000]; ntr = len(At) - 2*len(np.unique(At[:, 0]))          # rows the turns add between the courses and the edge yarns in the checkpoint kb0
    for f in ('fold_checkpoint.npz', 'checkpoint.npz'):
        fp = os.path.join(src, f)
        if os.path.exists(fp):
            with np.load(fp) as z:
                if 'kb0' not in z.files: continue
                if z['kb0'].shape == (nrow, 3): kb0 = z['kb0'].copy(); break
                if ntr and z['kb0'].shape == (nrow + ntr, 3): kb0 = np.delete(z['kb0'], np.s_[ncr:ncr + ntr], axis=0); print('--no-turns: kb0 = the %d course and edge-yarn rows of the checkpoint (%d turn rows dropped)' % (nrow, ntr), flush=True); break
    if kb0 is None: print('kb0: no checkpoint of matching size (kb0 None)', flush=True)
    return sim, meta, kb0

UNRAVEL_GATE = 1.0          # GHOST H 21 Dec (AUDIT A45): mean strict cut-side unravel in loop lengths above which a source state is refused (mu-0.2 jersey 12: 3.56; mu 0.5: 0.11)
def source_gate(src):
    """(ok, reasons) for a relaxed source folder (GHOST H 21 Dec, AUDIT A25 / A43 / A45): refused when state.json's post-run check says 'failed'
    (the Munden spacing / strain checks; fold_summary 'state' is only the solver status) or the cut-side unravel (fold_summary 'unravel'
    strict mean, loop lengths) exceeds UNRAVEL_GATE. A folder without these files passes (synthetic / older fixtures)."""
    why = []
    def jl(n):
        try: return json.load(open(os.path.join(src, n), encoding='utf-8'))
        except Exception: return None
    st, fs = jl('state.json') or {}, jl('fold_summary.json') or {}
    if isinstance(st, dict) and st.get('state') == 'failed':
        f = ((st.get('summary') or {}).get('checks') or {}).get('failures') if isinstance(st.get('summary'), dict) else None
        why.append('state.json says failed%s' % (': ' + '; '.join(str(x)[:120] for x in f) if f else ''))
    um = (((fs.get('unravel') or {}).get('strict') or {}).get('mean')) if isinstance(fs, dict) else None
    if um is not None and um > UNRAVEL_GATE: why.append('cut-side unravel (strict mean) %.2f loop lengths > %.1f' % (um, UNRAVEL_GATE))
    return (not why), why

def align_rotation(P, B):
    """Proper rotation Q (det +1) minimising |Q (P - mean P) - (B - mean B)| (Kabsch 1976)."""
    U, _, Vt = np.linalg.svd((P - P.mean(0)).T @ (B - B.mean(0))); d = np.sign(np.linalg.det(Vt.T @ U.T))
    return Vt.T @ np.diag([1.0, 1.0, d]) @ U.T

def marks(P, ax, tr, lo, hi):
    """OLD spatial bands (kept for reference only; NOT used since 2026-12-11: fixed in space, so eps_long followed the grip). See stretch_report.marker_sets."""
    g = hi - lo; s = P[:, ax]
    a = s[np.abs(s - (lo + 0.25*g)) < 0.05*g].mean(); b = s[np.abs(s - (lo + 0.75*g)) < 0.05*g].mean()
    mid = P[(s > lo + 0.25*g) & (s < lo + 0.75*g), tr]
    return a, b, float(np.percentile(mid, 98) - np.percentile(mid, 2))

def seg_strains(sim): return [np.linalg.norm(np.diff(y.X, axis=0), axis=1)/y.l0 - 1.0 if len(y.l0) else np.zeros(0) for y in sim.yarns]

def cut_over(sim, limit, rule='all'):
    """Cut every segment stretched beyond limit: the yarn is split into pieces (same vertices, same order, so all per-vertex arrays stay valid); kb0 loses the two new end vertices.
    rule 'weakest' (GHOST H 21 Dec, opt-in): per yarn piece only the MOST strained segment over the limit is cut; the caller re-solves and calls again. A straightened
    course carries nearly uniform tension, so under 'all' every segment passes the limit in the same step and the yarn is shredded (production jersey course
    -nt: 270 segments of one course at the first break step, 3240 in all); a real yarn breaks once, at its weakest point, and the rest unloads.
    Returns the number of cuts."""
    kb0 = sim.kb0; ys, kb, base, n = [], [], 0, 0
    for y, e in zip(sim.yarns, seg_strains(sim)):
        m = len(y.X); ni = max(m - 2, 0); kby = kb0[base:base + ni]; base += ni; bad = np.where(e > limit)[0]
        if rule == 'weakest' and len(bad) > 1: bad = bad[[int(np.argmax(e[bad]))]]          # GHOST H: one break per yarn piece per cut round
        if not len(bad): ys.append(y); kb.append(kby); continue
        n += len(bad)
        for a, b in zip([0] + [int(c) + 1 for c in bad], [int(c) for c in bad] + [m - 1]):          # piece = vertices a..b
            q = rs.Yarn(y.course, y.X[a:b + 1].copy(), y.l0[a:b].copy(), y.theta[a:b].copy(), y.pinned[a:b + 1].copy(), None if y.s is None else y.s[a:b + 1].copy())
            q.origin = y.origin; ys.append(q); kb.append(kby[a:b - 1] if b - 1 > a else kby[:0])          # interior vertices a+1..b-1 = kby rows a..b-2
    if n: sim.yarns = ys; sim.kb0 = np.concatenate(kb).reshape(-1, 3); sim.corot_in = None          # 2026-12-12: the in-energy corotation reference has the old rows; the next corot_apply (solve) sets it again
    return n

CLIP_COVER = 0.5          # S8 20 Dec: a clip grips the middle half of its stitch, the rest of the edge is free (smoke 4: clips covering the whole edge left no free yarn between neighbours, whose 7 deg direction difference broke 50 end segments in the first 0.25 mm). UNSOURCED numerical choice
CLIP_DEPTH = 2.0          # S8 20 Dec: a clip holds the first 2 stitch pitches in from its side (MATERIAL coordinates, as the uniaxial production --grip 2): a rolled edge is made of those rows, so the clip holds the roll whole (smokes 5-7: a half-pitch clip dragged the roll core through its own wraps; a WORLD-position jaw on a curled piece took up to 5761 points and tore it). UNSOURCED numerical choice
def clip_groups(Bxy, xmin, xmax, ymin, ymax, W, C, cover=CLIP_COVER, depth=CLIP_DEPTH, corner=0.0):
    """S8 19 Dec (K), BIAXIAL clips: the edge points (material x / y within half a pitch of a side; a corner point goes to the side it is nearer to, distance / pitch) grouped into clips of ONE stitch:
    points within `depth` pitches of a side; bottom / top sides binned by material x (width W), left / right by material y (width C; the last bin takes any sliver); each clip keeps only the points in the middle `cover` of its bin (gaps of free fabric between clips). Returns [(point indices, side, in-plane pull direction)]: K's rule, the side centres
    pull straight out, the corners at 45 deg (bottom: th = 45 deg x (x_c - x_mid) / half width, d = (sin th, -cos th); top (sin, cos); left th from y, (-cos, sin); right (cos, sin))."""
    x, y = Bxy[:, 0], Bxy[:, 1]; d = np.c_[(y - ymin)/C, (ymax - y)/C, (x - xmin)/W, (xmax - x)/W]; side = d.argmin(1); edge = d.min(1) <= depth; out = []          # NaN rows (turn yarns) are never edge
    for k, name in enumerate(('bottom', 'top', 'left', 'right')):
        sel = np.flatnonzero(edge & (side == k)); t, lo, hi, p = (x, xmin, xmax, W) if k < 2 else (y, ymin, ymax, C)
        if corner > 0:          # GHOST G 2026-12-20: a free CORNER square (corner x pitch from both perpendicular sides; cruciform-style, as membrane biaxial specimens leave the corners free, MSAJ/M-02): without it a yarn segment joins clips of two sides (6 + 4 one-vertex bridges on every 12 / 24 jersey) and breaks at the first 2 % step
            sel = sel[(t[sel] - lo >= corner*p - 1e-9) & (hi - t[sel] >= corner*p - 1e-9)]
        b = np.minimum(np.floor((t[sel] - lo)/p + 1e-9).astype(int), max(int(round((hi - lo)/p)), 1) - 1)
        for v in np.unique(b):
            i = sel[b == v]; i = i[np.abs(t[i] - (lo + (v + 0.5)*p)) <= 0.5*cover*p + 1e-9] if cover < 1 else i          # free yarn between neighbouring clips
            if not len(i): continue
            a = np.clip(np.pi/4*(t[i].mean() - 0.5*(lo + hi))/(0.5*(hi - lo)), -np.pi/4, np.pi/4); s_, c_ = np.sin(a), np.cos(a)
            out.append((i, name, np.array([(s_, -c_), (s_, c_), (-c_, s_), (c_, s_)][k])))
    return out

def probe_constants(D, Lx, Ly):
    """S8 20 Dec (K: under a four-side pull every fabric "opens", so -eps_y/eps_x is negative for any fabric; what separates an auxetic is the FORCE: a non-auxetic builds
    up load on the sides it is held by, an auxetic gives way). Tangent in-plane constants from two probes of the current state (the elastic-constant route of biaxial membrane
    testing, MSAJ/M-02): probe a (0 = x, 1 = y) moves both sides of axis a out by h, the other pair held (free to slide along a); D[a][b] = d(total force on one side of pair b)/dh.
    Q[a][b] = d sigma_b / d eps_a with sigma = side force / side width (N/mm) and eps_a = 2h / L_a: Q[a][b] = D[a][b] L_a / (2 L_other(b)).
    sigma_x = Q11 eps_x + Q12 eps_y, sigma_y = Q21 eps_x + Q22 eps_y (Q11 = Q[0][0], Q21 = Q[0][1], Q12 = Q[1][0], Q22 = Q[1][1]).
    nu_xy = Q21 / Q22 (pull along x, sigma_y = 0), nu_yx = Q12 / Q11; Ex, Ey = uniaxial tangent moduli; B = equibiaxial modulus (sigma_x + sigma_y) / (2 eps);
    nu_area = 1 - (Ex + Ey) / (2 B) (isotropic sheet: B = E / (1 - nu), so this is nu itself). nu < 0 <=> the held sides go slack when the other axis is pulled (auxetic)."""
    L = (Lx, Ly); Q = [[D[a][b]*L[a]/(2*L[1 - b]) for b in (0, 1)] for a in (0, 1)]; Q11, Q21, Q12, Q22 = Q[0][0], Q[0][1], Q[1][0], Q[1][1]
    Ex, Ey = Q11 - Q12*Q21/Q22, Q22 - Q12*Q21/Q11; B = 0.5*(Q11 + Q12 + Q21 + Q22)
    return dict(pnu_xy=Q21/Q22, pnu_yx=Q12/Q11, pnu_area=1 - 0.5*(Ex + Ey)/B, Q11=Q11, Q12=Q12, Q21=Q21, Q22=Q22, E_x=Ex, E_y=Ey, B_biax=B)

def tension_split(tx, ty, D, Lx, Ly, ds):
    """S8 20 Dec (K: one axis finishes unfolding before the other and is then stretched in its locked phase while the other still unfolds). EQUAL-TENSION drive = load
    ratio 1:1 (MSAJ/M-02 biaxial testing runs at set warp / weft load ratios): per step, side moves (hx, hy) >= 0, the larger = ds, chosen so that the edge tensions
    t_x = F(x side) / Ly and t_y = F(y side) / Lx (N/mm) are equal after the step, linear prediction from the last probe D (D[a][b] = d F(side of pair b) / dh_a, probe_constants).
    An axis that has finished unfolding is stiff, so at the unfolding tension it barely moves and waits; both axes enter the locked phase together.
    Returns (hx, hy, rule); rule 'equal' = no usable stiffness (equal moves, as the displacement drive)."""
    m = tx - ty; cx = D[0][0]/Ly - D[0][1]/Lx; cy = D[1][0]/Ly - D[1][1]/Lx; tiny = 1e-12*(abs(D[0][0]) + abs(D[1][1]) + 1e-300)/min(Lx, Ly)
    g = lambda hx, hy: abs(m + cx*hx + cy*hy); cand = []
    if abs(cy) > tiny: cand.append((ds, float(np.clip(-(m + cx*ds)/cy, 0, ds))))
    if abs(cx) > tiny: cand.append((float(np.clip(-(m + cy*ds)/cx, 0, ds)), ds))
    if not cand: return ds, ds, 'equal'
    hx, hy = min(cand, key=lambda h: g(*h)); return hx, hy, 'tension'

def biax_measure(P, Bxy, xb, yb):
    """S8 19 Dec (K), BIAXIAL strains from the interior: Lx = |cx(B2) - cx(B1)| along WORLD x, B1 / B2 = the points with material x in [20, 30] % / [70, 80] % of the material x range and material y in
    [25, 75] %; Ly likewise with the roles swapped; A = Lx Ly. xb / yb = (min, max) of the material x / y. Interior bands stay clear of the clips and the cut sides (as the tape rectangle)."""
    fx, fy = (Bxy[:, 0] - xb[0])/(xb[1] - xb[0]), (Bxy[:, 1] - yb[0])/(yb[1] - yb[0]); band = lambda f, a: (f >= a) & (f <= a + 0.1); mid = lambda f: (f >= 0.25) & (f <= 0.75)
    L = lambda f, o, j: float(abs(P[band(f, 0.7) & mid(o), j].mean() - P[band(f, 0.2) & mid(o), j].mean()))
    Lx, Ly = L(fx, fy, 0), L(fy, fx, 1); return dict(Lx=Lx, Ly=Ly, A=Lx*Ly)

def interior_index(sim): return sv.interior_index(sim)          # shared with relax_job (relax_solver, 2026-12-10 review); a function, not an alias, so a stubbed relax_solver in tests still imports
def corot_reference(sim, kb0=None):
    """Reference for corotation (relax_solver.corotate_kb0), taken from the loaded relaxed piece BEFORE any cut: P0 = its positions, kb_full = its rest curvature (already in that
    frame) per vertex of the ORIGINAL vertex set (zero rows at yarn ends), nb = the 64 nearest reference vertices of each interior vertex. A cut keeps all vertices and their
    order and only turns interior vertices into ends, so these arrays stay valid; corot_apply picks the rows of the vertices that are interior NOW."""
    P0 = np.vstack([y.X for y in sim.yarns]); ix = interior_index(sim); kb = sim.kb0 if kb0 is None else kb0
    kb_full = np.zeros((len(P0), 3)); kb_full[ix] = kb
    nb = np.zeros((len(P0), min(64, len(P0))), int); nb[ix] = sv.corotation_neighbours(P0, ix)
    return dict(P0=P0, kb_full=kb_full, nb=nb)

def corot_apply(sim, ref):
    """sim.kb0 = the reference curvature turned with the fabric (Kabsch rotation of each vertex's reference neighbourhood), for the interior vertices of the CURRENT (possibly cut) yarns.
    Only kb0 changes: positions, and so the grips, are untouched."""
    ix = interior_index(sim); X = np.vstack([y.X for y in sim.yarns])
    sv.set_corot(sim, X, ref['P0'], ref['kb_full'][ix], ref['nb'][ix])          # corotate_chunked (blocks of 40 000 vertices) + the reference for the in-energy corotation (2026-12-12)

def main():
    A = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    A.add_argument('--src', required=True); A.add_argument('--out', required=True)
    A.add_argument('--accept-failed-source', action='store_true', help='GHOST H 21 Dec (AUDIT A45): pull even if the source relaxation failed its checks (state.json) or unravelled; recorded in source_gate.json')
    A.add_argument('--direction', choices=('wale', 'course', 'biaxial'), default='wale', help='stretch axis: wale = y (along the wales), course = x; biaxial = K\'s clip test (S8 19 Dec; needs --align): all edge clips level, then pull outward (see the module docstring)')
    A.add_argument('--uni-start', choices=('relaxed', 'built'), default='relaxed', help='uniaxial: start from the relaxed (curled) piece, or lay it FLAT as knitted first (Singal 2024 SI p. 17 reset: briefly stretched across, curl out) and let the settle with free sides bring back what friction allows (S9 20 Dec)')
    A.add_argument('--biax-start', choices=('relaxed', 'built'), default='relaxed', help='biaxial: start from the relaxed piece (clips where it lies) or from the FLAT as-knitted piece with the clips fixed there and the interior relaxed (a rolled jersey: edges unrolled by hand before clipping; S8 20 Dec)')
    A.add_argument('--biax-control', choices=('tension', 'displacement'), default='tension', help='biaxial drive (S8 20 Dec, K): tension = equal edge tension on x and y each step (load ratio 1:1, MSAJ/M-02; tension_split, needs --biax-probe > 0), so an axis that has finished unfolding waits for the other; displacement = every side moves the same distance (runs before 20 Dec 16:00)')
    A.add_argument('--biax-probe', type=float, default=0.005, help='biaxial: tangent probe size as a fraction of the half size (S8 20 Dec, K: NPR from the forces; stretch_test.probe_constants); 0 = off. Numerical choice')
    A.add_argument('--biax-axis', choices=('both', 'x', 'y'), default='both', help='S11 23 Dec: STRIP BIAXIAL pull: only the two sides of this axis move out (straight, all clips alike); the other two sides keep their distance and their clips slide freely along the pull (the probe\'s own clip condition, but a whole pull instead of +-0.5 %%). Two strip pulls (x and y) give the in-plane constants: scripts/tools/biaxial_strips.py')
    A.add_argument('--clip-corner', type=float, default=0.0, help='GHOST G: biaxial clips leave a free corner square of this many pitches (0 = off, the S8 set-up: 6 segments join clips of two sides and break at the first step)')
    A.add_argument('--biax-probe-reset', action='store_true', help='GHOST G: restore the friction anchors and kb0 before EVERY probe solve (S8 restores them only after all four; -h then starts from the +h slip)')
    A.add_argument('--biax-probe-diag', action='store_true', help='GHOST G diagnostic: at every biaxial state also probe with h/2, with the friction anchors reset before every probe solve, forward differences and mu 0 (columns *_c_h2, *_cr, *_fr, *_fr_h2, *_m0); changes no default')
    A.add_argument('--level-stages', type=int, default=5, help='biaxial: K\'s rule, every clip is moved vertically to the AVERAGE clip height so the folds can be removed, in this many stages (each relaxed with all clips fixed; numerical choice)')
    A.add_argument('--step', type=float, default=0.05, help='grip strain per solve while the yarn is far from breaking (numerical choice)')
    A.add_argument('--roller', action='store_true', help='uniaxial, with --level-stages 0: ROLLER JAWS, the gripped rows keep their place along the pull and their height but slide freely across it, so folded ends can open too (S15 26 Dec; default off = locked jaws, every result before)')
    A.add_argument('--no-pull', action='store_true', help='uniaxial: the same steps and rounds without moving the jaws: the drift of an unpulled twin (S15 26 Dec); eps_grip is then only the step label')
    A.add_argument('--start-step', type=float, default=0.0, help='uniaxial: grip strain per solve up to 0.1, for the first phase of large pieces (0 = --step from the start)')
    A.add_argument('--fine-step', type=float, default=0.01, help='grip strain per solve once a yarn passes half its breaking strain or has broken (numerical choice)')
    A.add_argument('--max-strain', type=float, default=5.0, help='safety stop (grip strain) if the fabric never tears')
    A.add_argument('--break-strain', type=float, default=None, help='a segment stretched beyond this breaks (default yarn_defaults.BREAK_STRAIN, 6.25 %% since S9 21 Dec, sourced there; a resume keeps the value of the run)')
    A.add_argument('--tear-frac', type=float, default=0.05, help='torn when, after the first break, the grip force falls below this share of its peak since the first break (UNSOURCED)')
    A.add_argument('--cut-rule', choices=('all', 'weakest'), default='weakest', help="DEFAULT 'weakest' since S9 21 Dec (K adopted D4). GHOST H 21 Dec: 'all' (before) cuts every segment over the break strain after a step; 'weakest' cuts only the most strained one of each yarn piece per cut round, then re-solves (a uniformly tensioned yarn breaks once, not into hundreds of pieces)")
    A.add_argument('--cut-rounds', type=int, default=20, help='most cut + re-relax rounds at one grip position')
    A.add_argument('--grip', type=float, default=1.0, help='grip band at each end, in stitch rows (course spacing C) or columns (W)')
    A.add_argument('--solver', choices=('lbfgs', 'fire', 'pn'), default='lbfgs'); A.add_argument('--maxiter', type=int, default=YD.STANDARD['maxiter']); A.add_argument('--rounds', type=int, default=20)
    A.add_argument('--friction-law', choices=['sqrt', 'ipc'], default=None, help='Coulomb smoothing (relax_solver.FRICTION_LAW; ghost 2026-12-16; unset = env AUX_FRICTION_LAW or sqrt): sqrt = as before; ipc = Li et al. 2020 f1, full mu Fn from the drag lag eps on (no re-slide creep)')
    A.add_argument('--corot-blend', default='', help='d0,d1: continuous corotation fallback across det(Hn + cof Hn) in [d0, d1] (relax_solver.COROT_BLEND; ghost 2026-12-16; e.g. 1e-9,1e-2); empty = env AUX_COROT_BLEND or off (as before)')
    A.add_argument('--no-turns', dest='no_turns', action='store_true', default=True, help='DEFAULT since S8 (K 19 Dec "remove that selvedge"): pull WITHOUT the selvedge turn yarns and edge ties of the relaxation (cut sides, free yarn ends, as a specimen cut from fabric; S7 A/B: the turns held the sides and gave a spurious early break). Kept so old commands still parse')
    A.add_argument('--turns', dest='no_turns', action='store_false', help='keep the selvedge turn yarns and edge ties of the relaxation in the pull (before S8); a --resume of a pull made with them needs this flag')
    A.add_argument('--align', action='store_true', help='S6: turn the relaxed piece RIGIDLY (proper Kabsch rotation of the course vertices onto their built flat positions; positions and kb0 together) before the pull, so the jaws pull along the fabric course / wale and not along a world axis of a piece that tumbled while relaxing (t-garter-12 lay ~120 deg turned: its course pull ran through the thickness)')
    A.add_argument('--pull-ties', choices=('all', 'selvedge'), default='all', help='knitted-edge ties in the pull (ghost 2026-12-16): all = as relaxed (before); selvedge = drop the bind-off / cast-on ties, whose rest length is the built CHORD across a loop head: in a course pull they stretch with the grip (27 %% at 30 %% grip on a 12 x 12 jersey, never checked for break) and carried ~99 %% of the force')
    A.add_argument('--settle', type=int, default=200, help='rounds per settle try for step 0 (grips on, no pull)'); A.add_argument('--settle-tries', type=int, default=5, help='settle tries until step 0 is converged')
    A.add_argument('--bend-scale', type=float, default=YD.STANDARD['bend_scale'], help='EI share of the solid rod (yarn_defaults); give the value the fabric was relaxed with')
    A.add_argument('--E', type=float, default=YD.STANDARD['E']); A.add_argument('--mu', type=float, default=YD.STANDARD['mu']); A.add_argument('--kc-ratio', type=float, default=YD.STANDARD['kc_ratio'])
    A.add_argument('--tension', type=float, default=YD.STANDARD['tension_cN'], help='knitting tension, cN: only calibrates the soft contact phase, as in shell_fold')
    A.add_argument('--contact-outer', default='auto', help='off | auto (r_est of the BUILT geometry, fab_axis.csv, as shell_fold) | <x R>')
    A.add_argument('--contact-law', choices=('source', 'neckar', 'linear'), default='source', help="soft-phase force (relax_solver.outer_law); 'source' = the law the fabric was folded with")
    A.add_argument('--tpi', type=float, default=0.0, help='yarn twist, turns per inch: free yarn radius from Neckar packing (0 = OUTER_MAX_R)')
    A.add_argument('--outer-pct', type=float, default=90.0);A.add_argument('--core', type=float, default=0.0, help='stiff core x R; 0 = auto as shell_fold --core'); A.add_argument('--bend-min', type=float, default=0.0, help='x R, 0 = off (see relax_job --bend-min)')
    A.add_argument('--friction-frame', action=argparse.BooleanOptionalAction, default=True, help='contact friction anchors in the fabric frame (2026-12-10, needs --corotate); after the first yarn cut the anchors are global again')
    A.add_argument('--ref-scale', type=float, default=YD.STANDARD['ref_scale'], help='only when the source has no checkpoint kb0: rest curvature = this x the relaxed curvature')
    A.add_argument('--corot-inside', action=argparse.BooleanOptionalAction, default=True, help='2026-12-12 (K): the corotated rest curvature is part of the energy (relax_solver.COROT_INSIDE), so FIRE and L-BFGS minimise the same function; a resume of an older checkpoint keeps the lagged turn')
    A.add_argument('--corotate', action=argparse.BooleanOptionalAction, default=True, help="the rest curvature turns with the fabric (relax_solver.corotate_kb0; Bergou et al. 2008), updated every 4 rounds as in shell_fold. Default ON (2026-12-09): the source piece was relaxed that way, and a curled or folded piece pulled in a fixed global frame would pay spurious bending energy when loops turn. --no-corotate = fixed global kb0 (old behaviour)")
    A.add_argument('--yarn-tenacity', type=float, default=None, help='yarn breaking tenacity, cN/tex (default: by the count and twist in meta.json, yarn_defaults.yarn_tenacity = IS 834:2006 Table 1 band (hosiery yarn) x Assefa 2024 twist factor, sourced there; 0 = off): the axial modulus is set so the yarn breaks at this LOAD at --break-strain, and the bending share is rescaled so EI is unchanged')
    A.add_argument('--level-rounds', type=int, default=0, help='solver rounds per stage of the jaw levelling (0 = --rounds, as before). Set 100 when --rounds is lowered to save time: with --rounds 40 the levelling ran one stage further and the pull started from another state (ghost I, 22 Dec 2026)')
    A.add_argument('--stall-tol', type=float, default=YD.STANDARD['stall_tol'], help='a solve stops when the relative energy change per round stays below this (and --stall-move), checked over each 4-round chunk: the project stall rule (yarn_defaults; UNSOURCED numerical)')
    A.add_argument('--stall-move', type=float, default=YD.STANDARD['stall_move'], help='largest vertex move per round for the stall rule, x R (yarn_defaults; UNSOURCED numerical)')
    A.add_argument('--resume', action='store_true', help='continue from <out>/stretch_state.pkl (saved after every settle try and every strain step; 2026-12-10, Kaggle sessions end at 12 h)')
    A.add_argument('--stop-at-break', action='store_true', help='stop after the step with the FIRST yarn break is recorded (with its pre-cut state): the graphs run from zero force to the break (K, task 77), so a Simulate does not run on to the tear (2026-12-12)')
    A.add_argument('--max-force', type=float, default=0.0, help='uniaxial: stop after the first step whose force, above the force of step 0, passes this many N (a test that ends at a set force: Singal et al. 2024, 30 N on 31 stitches); 0 = off')
    A.add_argument('--probe', action='store_true', help='with --resume: TANGENT probe at the saved equilibrium (no step, state unchanged): the far jaw moved by du, the interior follows by the linear response H_ff dx = -H_fb e (MINRES on Hessian-vector products), giving the incremental force dF/du and the incremental Poisson ratio nu_t = -d eps_trans / d eps_long of the tape rectangle, with friction (stick) and without (free). Writes stretch_probe.csv (docs/research/FORCE_METHOD.md). Use --max-strain 0 to settle a fold without pulling first')
    A.add_argument('--probe-every', type=int, default=0, help='during the pull: run the tangent probe (see --probe) at step 0 and after every N-th step, so the measured (secant) curve gets the incremental nu_t and dF/du beside it, with the stick / free friction bracket (0 = off)')
    A.add_argument('--probe-tol', type=float, default=1e-6, help='MINRES relative tolerance of the probe (UNSOURCED numerical)')
    A.add_argument('--probe-maxiter', type=int, default=5000, help='MINRES iteration cap of the probe (UNSOURCED numerical)')
    A.add_argument('--hold-probe', action='store_true', help='with --hold: first print the energy for UNIFORM shifts of all free points along the pull (a slow mode check, 2026-12-12); the state is not changed by the probe')
    A.add_argument('--clamp-flat', type=int, default=0, help='JAWS (K 2026-12-13/14: clamp the ends as a person does): before step 0 the jaw faces close on the gripped rows in N stages, pressing them to the flat as-knit thickness profile with the fabric free to spread in-plane (hand-smoothed), then the jaws lock (no slip). The folds open in a small band at the ends and the body keeps its fold (waist). 0 = clamps held as folded (old runs). N is a numerical choice')
    A.add_argument('--balance-tol', type=float, default=0.1, help='EQUILIBRIUM (session 2, 2026-12-13): after each step keep solving at the same grip until the two clamp reactions balance, |imbalance| <= tol x |force| + --balance-floor (Newton: at rest the grips pull equally); 0 = off (runs before 2026-12-13: one solve per step, imbalance often > force, REPORT_NOTES 6.12 / 6.18). Numerical choice (UNSOURCED)')
    A.add_argument('--balance-floor', type=float, default=0.02, help='absolute part of the balance test, N (0.4 %% of an Ne 10 yarn break load; for steps where the force is ~0; UNSOURCED numerical)')
    A.add_argument('--balance-max', type=int, default=10, help='most extra solves per step for the balance test; a step that still is not balanced is recorded balanced=False')
    A.add_argument('--jaw-rounds', type=int, default=0, help='rounds per jaw-closing stage (0 = --settle). Session 2: on a small curled Anas piece 20 rounds per stage left 6-20 %% transient yarn strain and the closing stalled at 22 %%; the neighbours need longer to follow (numerical)')
    A.add_argument('--predictor', choices=('material', 'secant'), default='material', help="start guess of each pull step: 'material' (default, every run so far: the free points shifted in proportion to their material position along the gauge) or 'secant' (session 2: the previous step's increment extrapolated, the predictor of predictor-corrector continuation, Allgower & Georg 1990; fewer solve rounds expected, to be compared before it becomes the default; falls back to 'material' after a yarn cut or a resume)")
    A.add_argument('--hold', type=int, default=0, help='with --resume: N more solves at the CURRENT grip (no step), recording force, imbalance and tape strains after each in <out>/hold.csv; the run is not advanced (convergence check, 2026-12-12)')
    g = A.parse_args()
    if g.hold and not g.resume: sys.exit('--hold needs --resume (it checks a saved state)')
    if g.probe and not g.resume: sys.exit('--probe needs --resume (it probes a saved equilibrium; settle first with --max-strain 0)')
    if (g.roller or g.no_pull) and (g.direction == 'biaxial' or g.level_stages or g.clamp_flat): sys.exit('--roller needs a uniaxial pull with --level-stages 0 and no --clamp-flat (--no-pull too)')
    if g.biax_axis != 'both' and (g.direction != 'biaxial' or g.biax_control == 'tension'): sys.exit('--biax-axis x / y needs --direction biaxial --biax-control displacement')
    if g.direction == 'biaxial' and not g.align: sys.exit('--direction biaxial needs --align (the clip directions are world x / y = the material x / y of the built fabric)')
    CK = os.path.join(g.out, 'stretch_state.pkl')
    if any(os.path.exists(os.path.join(g.out, f)) for f in ('stretch_curve.csv', 'biaxial_curve.csv')) and not (g.resume and os.path.exists(CK)): sys.exit('%s already holds a stretch test; never overwritten (use --resume to continue it)' % g.out)
    os.makedirs(g.out, exist_ok=True); sv.SOLVER = g.solver; sv.COROT_INSIDE = bool(g.corot_inside)
    sv.FRICTION_LAW = g.friction_law or sv.FRICTION_LAW; sv.COROT_BLEND = tuple(float(v) for v in g.corot_blend.split(',')) if g.corot_blend else sv.COROT_BLEND; sv.set_law(sv.LAW)          # ghost 2026-12-16 opt-ins (re-trace the energy)
    if not g.resume:          # GHOST H 21 Dec (AUDIT A45): never pull a state that failed its own checks or has unravelled, unless accepted on purpose (recorded)
        _ok, _why = source_gate(g.src)
        if not _ok and not g.accept_failed_source: sys.exit('source state refused (AUDIT A45): ' + ' | '.join(_why) + ' -> fix the relaxation, or pass --accept-failed-source to pull it anyway (recorded in source_gate.json)')
        json.dump(dict(ok=_ok, reasons=_why, accepted=bool(g.accept_failed_source and not _ok), unravel_gate=UNRAVEL_GATE), open(os.path.join(g.out, 'source_gate.json'), 'w'), indent=1)
    meta = json.load(open(os.path.join(g.src, 'meta.json'))); R = meta['R']
    E_given, bend_given, yarn = g.E, g.bend_scale, None
    _ys = os.path.join(g.out, 'stretch_summary.json')
    if g.yarn_tenacity is None and g.resume and os.path.exists(_ys) and (json.load(open(_ys)).get('yarn') or {}).get('tenacity_cN_tex'):          # a resume keeps the run's own yarn (a later change of the default must not refuse or alter it)
        g.yarn_tenacity = float(json.load(open(_ys))['yarn']['tenacity_cN_tex']); print('yarn tenacity: %.6g cN/tex, kept from the run being resumed' % g.yarn_tenacity, flush=True)
    if g.break_strain is None and g.resume and os.path.exists(_ys) and json.load(open(_ys)).get('break_strain'):          # a resume keeps the run's own breaking strain (runs before S9 21 Dec: 7 %)
        g.break_strain = float(json.load(open(_ys))['break_strain']); print('breaking strain: %.4g, kept from the run being resumed' % g.break_strain, flush=True)
    own = None          # ghost I 22 Dec 2026: a BIAXIAL resume keeps its yarn too (its summary has no yarn record; after the default strength changed, 13.5 -> 13.0 cN/tex, every biaxial --resume was refused)
    if g.direction == 'biaxial' and g.resume and g.yarn_tenacity is None and os.path.exists(CK):
        with open(CK, 'rb') as fh: own = pickle.load(fh).get('cfg') or {}
        if g.break_strain is None and own.get('break_strain'): g.break_strain = float(own['break_strain'])
    if g.break_strain is None: g.break_strain = YD.BREAK_STRAIN; print('yarn breaking strain %.4g (yarn_defaults.BREAK_STRAIN)' % g.break_strain, flush=True)
    if g.yarn_tenacity is None:          # S6 18 Dec: by count and twist (yarn_defaults.yarn_tenacity, IS 13683 Table 1 bands x twist factor; flagged when extrapolated)
        g.yarn_tenacity, tnote = YD.yarn_tenacity(float(meta['ne']), g.tpi or (meta.get('structure') or {}).get('tpi')) if meta.get('ne') else (YD.YARN_TENACITY, 'no count in meta.json: the Ne 10 value'); print('yarn tenacity: ' + tnote, flush=True)
    if g.yarn_tenacity and meta.get('ne'):          # YARN FIX (2026-12-11, K: "if the yarn is at fault fix it"): E 500 MPa breaks an Ne 10 yarn at 2.3 N, real Ne 10 cotton ring yarn at ~5.1 N
        Rs = YD.section_radius(meta); tex = YD.tex_of(float(meta['ne'])); Fb = g.yarn_tenacity*tex/100.0; E_eff = Fb/(np.pi*Rs**2*g.break_strain)
        g.bend_scale = bend_given*E_given/E_eff; g.E = E_eff
        yarn = dict(tenacity_cN_tex=g.yarn_tenacity, tex=tex, break_load_N=Fb, break_strain=g.break_strain, section_mm2=np.pi*Rs**2, E_axial_MPa=E_eff, bend_scale=g.bend_scale, E_given_MPa=E_given, bend_scale_given=bend_given)
        print('yarn: breaking load %.2f N (%.2f cN/tex x %.1f tex) at %.1f %% -> axial modulus %.0f MPa on the Peirce section %.4f mm^2 (given %.0f); bending share %.4f keeps EI (%.4f x %.0f MPa as given)' % (
            Fb, g.yarn_tenacity, tex, 100*g.break_strain, E_eff, np.pi*Rs**2, E_given, g.bend_scale, bend_given, E_given), flush=True)
    elif g.yarn_tenacity: print('yarn: no count (ne) in meta.json: axial modulus as given (%.0f MPa)' % g.E, flush=True)
    if own and own.get('E') and own.get('bend_scale'):
        g.E, g.bend_scale = float(own['E']), float(own['bend_scale']); print('yarn: axial modulus %.0f MPa and bending share %.4f, kept from the biaxial run being resumed' % (g.E, g.bend_scale), flush=True)
        if yarn: g.yarn_tenacity = g.E*yarn['section_mm2']*g.break_strain*100.0/yarn['tex']; yarn.update(tenacity_cN_tex=g.yarn_tenacity, break_load_N=g.yarn_tenacity*yarn['tex']/100.0, break_strain=g.break_strain, E_axial_MPa=g.E, bend_scale=g.bend_scale)
    sv.BEND_SCALE = g.bend_scale; EA, EI = sv.section(g.E, YD.section_radius(meta)); kc = YD.k_contact(g.E, R, g.kc_ratio, None)
    p = rs.Params(mu=g.mu, EA=EA, EI=EI, GJ=0.0, k_contact=kc, ref_scale=g.ref_scale)
    sv.set_limit(None)          # linear to the break, then cut (cut_over): no stiffening penalty
    sim, meta, kb0 = load_relaxed(g.src, p, g.no_turns); sv.set_bend_min(g.bend_min*R); sv.set_core(g.core or (YD.core_ratio(meta) if g.contact_outer != 'off' else None))
    ney = sum(y.course <= -1000 for y in sim.yarns)          # S10: the edge yarns stay in the pull: the selvedges are cut off, the first and last courses are still bound
    if g.no_turns: sv.set_ties(None); print('edges: --no-turns: no selvedge turn yarns and no edge ties (cut sides)' + ('; first and last courses closed by real yarn' if ney else '; FIRST AND LAST COURSES OPEN: a course pull unroves (Spencer 3.3.1)'), flush=True)          # edge_ties.csv indexes the turn vertices
    elif os.path.exists(os.path.join(g.src, 'edge_ties.csv')): print('edges: the knitted-sample ties of the relaxation (%d)' % sv.use_edges(sim, g.src, meta['W'], 'knitted'), flush=True)          # the sample keeps its selvedge, cast-on and bind-off
    if g.pull_ties == 'selvedge' and sv.TIES is not None:          # ghost 2026-12-16: keep the selvedge ties only (knit_edges lists them first, one per course pair)
        nc_ = sum(y.course >= 0 for y in sim.yarns); k = (nc_ - 1)*(2 if any(y.course < 0 for y in sim.yarns) else 1); t = tuple(np.asarray(a) for a in sv.TIES); sv.set_ties((t[0][:k], t[1][:k], t[2][:k])); print('edges: bind-off / cast-on ties dropped for the pull (--pull-ties selvedge): %d selvedge ties kept' % k, flush=True)          # S6: with turn yarns the selvedge entries are 2 welds per course pair
    for k, y in enumerate(sim.yarns): y.origin = k
    if g.align:          # a rigid rotation changes no energy term (no gravity, no fixed frame in the relaxed state); kb0 is a world-frame vector per interior vertex, so it turns with the positions
        P_ = np.vstack([y.X for y in sim.yarns if y.course >= 0]); c_ = np.concatenate([np.full(len(y.X), y.course) for y in sim.yarns if y.course >= 0])
        B_ = material_coords(np.c_[c_, P_], np.loadtxt(os.path.join(g.src, 'fab_axis.csv'), delimiter=',', skiprows=1)); Q_ = align_rotation(P_, B_); m_ = P_.mean(0)
        for y in sim.yarns: y.X = (y.X - m_) @ Q_.T + m_
        if kb0 is not None: kb0 = kb0 @ Q_.T
        print('align: relaxed piece turned rigidly by %.1f deg onto its built frame (Kabsch)' % np.degrees(np.arccos(np.clip((np.trace(Q_) - 1)/2, -1, 1))), flush=True)
    if kb0 is not None: sim.kb0 = kb0; kb_note = 'from the source checkpoint (plastic set kept)'
    else: kb_note = 'NO checkpoint: %g x the relaxed curvature (the relaxed shape is nearly stress-free; an approximation)' % g.ref_scale
    sv.baseline_curvature(sim, sv.pack(sim)[2])          # kb0 fixed now, before any cut
    cref = corot_reference(sim) if g.corotate else None          # reference = the loaded relaxed frame (P0 = loaded positions)
    if cref is not None and g.friction_frame:          # 2026-12-10: contact friction anchors in the fabric frame (as shell_fold / relax_job); after a yarn is cut the vertex set changes and
        sim.fric_frame = (cref['P0'], sv.corotation_neighbours(cref['P0'], np.arange(len(cref['P0'])))); sim.fric_anchor = None          # friction_args falls back to global anchors (printed below)
    r_out = None
    if g.contact_outer != 'off':
        if g.contact_outer == 'auto':
            B = np.loadtxt(os.path.join(g.src, 'fab_axis.csv'), delimiter=',', skiprows=1); r_out = min(sv.effective_radius([B[B[:, 0] == c, 1:] for c in np.unique(B[:, 0])], R, g.outer_pct), YD.outer_cap(meta, g.tpi)[0])          # a yarn property: never inflated for a loose fabric
        else: r_out = float(g.contact_outer)*R
        law = g.contact_law; co = {}
        if law == 'source':          # as the fabric was relaxed: a fold from before 2026-12-08 records no law and used the linear one
            fs = os.path.join(g.src, 'fold_summary.json'); co = (json.load(open(fs)).get('contact_outer') or {}) if os.path.exists(fs) else {}
            law = co.get('law', 'linear') if co else 'neckar'
        mu0 = YD.free_packing(meta, r_out) if law == 'neckar' else None
        rule = (co.get('stiffness_rule') or 'tension') if g.contact_law == 'source' and co else ('modulus' if meta.get('structure', {}).get('units') == 'mm' else 'tension')          # as the fabric was relaxed
        ten = rs.strain_at(0.01*g.tension/EA); comp = YD.measured_compression(meta, r_out); k_out = sv.outer_stiffness_modulus(YD.YARN_EC, r_out) if rule == 'modulus' else sv.outer_stiffness(ten*EA, R, r_out, mu0)
        if comp: mu0, k_out = comp
        sv.set_outer(r_out, k_out, mu0)
        print('contact law: %s' % ('MEASURED compression curve, p %.2f, core %.4f mm' % mu0[1:] if comp else 'Neckar, free packing %.3f at %.3f R' % (mu0, r_out/R) if mu0 else 'linear soft layer'), flush=True)
    sim.crossings = 0
    st = meta.get('structure', {}); ax, tr = (1, 0) if g.direction == 'wale' else (0, 1)
    pitch = st.get('C' if ax == 1 else 'W') or meta.get('C' if ax == 1 else 'W')
    # MATERIAL clamps and tape rectangle (2026-12-11, K: "make sure the poisson's ratio calculation is perfect"): every vertex gets its BUILT (flat) position at the same
    # arc fraction of its course (the yarn barely stretches, so that is a material coordinate). The clamps hold the end ROWS of the fabric wherever the fold carried them
    # (before: the points within one row of the folded piece's extreme coordinates = 39 points at each end TIP of the folded Pattern 1 strip), and the tape rectangle is a
    # fixed set of stitches clear of clamps and cut sides (stretch_report.tape_sets).
    P = np.vstack([y.X for y in sim.yarns]); cid = np.concatenate([np.full(len(y.X), y.course) for y in sim.yarns])
    Fb_ = np.vstack([np.loadtxt(os.path.join(g.src, f_), delimiter=',', skiprows=1) for f_ in ('fab_axis.csv', 'fab_edges.csv') if os.path.exists(os.path.join(g.src, f_))])          # + the built edge yarns (relax_solver.edge_yarns)
    Pb = material_coords(np.c_[cid, P], Fb_)
    if ney and not np.isfinite(Pb[cid <= -1000]).all(): sys.exit('edge yarns: fab_edges.csv is missing in the source folder')
    off_ = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; cs_ = sorted(y.course for y in sim.yarns if y.course >= 0); ci_ = {y.course: k for k, y in enumerate(sim.yarns) if y.course >= 0}
    for k, y in enumerate(sim.yarns):          # S6: selvedge turn yarns are not in fab_axis.csv: material position interpolated between their two welded course ends (same side), so a turn sits in ONE jaw (nearest-vertex by position split a turn of the rolled jersey between both jaws and tore it)
        if y.course >= 0 or y.course <= -1000: continue
        n = -y.course - 1; a, b = ci_[cs_[n]], ci_[cs_[n + 1]]; ea, eb = (off_[a + 1] - 1, off_[b + 1] - 1) if n % 2 == 0 else (off_[a], off_[b])
        f_ = np.linspace(0.0, 1.0, len(y.X))[:, None]; Pb[off_[k]:off_[k + 1]] = (1 - f_)*Pb[ea] + f_*Pb[eb]
    if ney and g.no_turns: sv.set_ties(sv.edge_end_ties(sim, Pb)); print('edges: %d edge yarns, their ends tied to the edge courses' % ney, flush=True)
    near, far = grip_sets(np.where((cid >= 0)[:, None], Pb, np.nan), ax, g.grip, pitch)          # jaws and tape marks are placed on the COURSES (stretch_report sees only those) ...
    if ney: s_ = Pb[:, ax]; ey_ = cid <= -1000; near |= ey_ & (s_ <= s_[near].max()); far |= ey_ & (s_ >= s_[far].min())          # ... and hold the edge yarn that lies in them
    fixed = np.repeat(near | far, 3); fixed[tr::3] &= not g.roller; farv, nearv = np.where(far)[0], np.where(near)[0]
    M = tape_sets(np.where((cid >= 0)[:, None], Pb, np.nan), ax, near & (cid >= 0), far & (cid >= 0)); frm = pull_fraction(Pb, ax, M, near, far); lo, hi = float(P[near, ax].mean()), float(P[far, ax].mean())          # grip-strain gauge = distance between the clamp centroids along the pull (a curled
                                                                                                            # clamped row of the folded strip spans 13 mm: its inner edge is no jaw line). Bookkeeping
                                                                                                            # of the step size only: the strains are the tape rectangle's
    if not os.path.exists(os.path.join(g.out, 'material_coords.csv')): np.savetxt(os.path.join(g.out, 'material_coords.csv'), np.c_[cid, Pb][cid >= 0], delimiter=',', header='course,bx,by,bz', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    cfg = dict(roller=bool(g.roller), no_pull=bool(g.no_pull), align=bool(g.align), grips='material', E=g.E, bend_scale=g.bend_scale, break_strain=g.break_strain, grip=g.grip, direction=g.direction, corot_inside=bool(g.corot_inside), clamp_flat=int(g.clamp_flat), no_turns=bool(g.no_turns), level_stages=int(g.level_stages), biax_control=(g.biax_control if g.direction == 'biaxial' else 'displacement'), biax_axis=(g.biax_axis if g.direction == 'biaxial' else 'both'), edge_yarns=int(ney))          # a resume must match (checkpoints); biax_control: older checkpoints = displacement
    print('tensile test of %s to rupture, %s direction, %d axis points, clamps %d + %d points (the first / last %.3g built row(s)), tape rectangle %d / %d / %d / %d points, solver %s, kb0 %s, soft contact %s, yarn breaks at %.1f %%' % (
        g.src, g.direction, len(P), near.sum(), far.sum(), g.grip, len(M['A']), len(M['B']), len(M['C']), len(M['D']), g.solver, kb_note, ('off' if r_out is None else '2 x %.3f R' % (r_out/R)), 100*g.break_strain), flush=True)
    rec = dict(src=os.path.abspath(g.src), direction=g.direction, solver=g.solver, E=g.E, mu=g.mu, kc_ratio=g.kc_ratio, break_strain=g.break_strain, tear_frac=g.tear_frac, cut_rule=g.cut_rule, bend_min=g.bend_min,
               r_out_over_R=(None if r_out is None else r_out/R), grip_rows=g.grip, axis=ax, grip_lo=float(lo), grip_hi=float(hi), pitch_long=float(pitch),
               pitch_trans=float(st.get('W' if ax == 1 else 'C') or meta.get('W' if ax == 1 else 'C')), step=g.step, fine_step=g.fine_step, kb0=kb_note, corotate=bool(g.corotate), started=time.strftime('%Y-%m-%dT%H:%M:%S'), rows=[],
               grips='material', clamp_points=[int(near.sum()), int(far.sum())], tape_points={k: int(len(v)) for k, v in M.items() if k != 'gauge'}, bend_scale=g.bend_scale, yarn=yarn,
               stall_tol=g.stall_tol, stall_move=g.stall_move, balance=dict(tol=g.balance_tol, floor_N=g.balance_floor, max_solves=g.balance_max), predictor=g.predictor, material_markers=True, no_turns=bool(g.no_turns), edge_yarns=int(ney), grip_h=GRIP_H, gauge_mm=hi - lo, core_over_R=(float(sv.CORE) if getattr(sv, 'CORE', None) else None))
    getP = lambda: np.vstack([y.X for y in sim.yarns])
    def setP(Q):
        o = 0
        for y in sim.yarns: y.X = Q[o:o + len(y.X)].copy(); o += len(y.X)
    def solve(rounds=None, fx=None):
        """Relax at the current clamp positions: chunks of up to 4 rounds (kb0 re-turned before each when corotating, once more at the end), until strict convergence,
        the project's stall rule (relative energy change < stall_tol per round AND largest vertex move < stall_move x R per round, over a chunk; yarn_defaults), or the
        round cap. Returns (energy, converged, stalled)."""
        total = rounds or g.rounds; done = 0; stalled = False
        while done < total:
            n = min(4, total - done); Xb = getP()
            if cref is not None: corot_apply(sim, cref)
            Eb = sv.energy_parts(sim, kc, g.E)['total']          # after the re-turn: the chunk's change is relaxation at a fixed kb0 (the lagged re-turn's own jump is not counted)
            sv.relax(sim, g.E, kc, maxiter=g.maxiter, rounds=n, step=sv.CONTACT_STEP, fixed=fixed if fx is None else fx); done += n
            if sim.last_converged: break
            Ea = sv.energy_parts(sim, kc, g.E)['total']; mv = float(np.abs(getP() - Xb).max()) if len(Xb) else 0.0
            if g.stall_tol > 0 and abs(Ea - Eb) < g.stall_tol*n*max(abs(Ea), 1e-30) and mv < g.stall_move*n*R: stalled = True; break
        conv = bool(sim.last_converged)
        if cref is not None: corot_apply(sim, cref); sim.last_converged = conv
        return sv.energy_parts(sim, kc, g.E)['total'], conv, stalled
    def force():
        """(grip force N, imbalance N): reaction along the pull at each grip by central difference of the total energy INCLUDING contact friction (review 2026-12-11:
        friction was left out) for a rigid shift of that grip; force = mean of the far grip's pull and the near grip's (sign-flipped) pull, imbalance = their sum
        (0 at equilibrium: a measure of how unsettled the step is). Positions and the friction memory are left unchanged."""
        h = GRIP_H*R; fE, x = sv.energy_function(sim, kc, g.E); X = x.reshape(-1, 3)
        def pull(idx):
            Ep = []
            for sgn in (1.0, -1.0): Q2 = X.copy(); Q2[idx, ax] += sgn*h; Ep.append(fE(Q2.ravel()))
            return (Ep[0] - Ep[1])/(2*h)
        Ff, Fn = pull(farv), pull(nearv); return 0.5*(Ff - Fn), Ff + Fn
    def save_axis(eg, pre='axis_grip'): np.savetxt(os.path.join(g.out, '%s%.3f.csv' % (pre, eg)), np.vstack([np.c_[np.full(len(y.X), y.course), y.X] for y in sim.yarns if y.course >= 0]),          # courses only (S6: turn yarns are in stretch_state.pkl)
                                   delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    def save():
        with open(os.path.join(g.out, 'stretch_curve.csv'), 'w', newline='') as f:
            keys = list(dict.fromkeys(k for r in rows for k in r))          # every column of any row (the break row adds the *_precut ones)
            w = csv.DictWriter(f, fieldnames=keys, restval=''); w.writeheader(); w.writerows(rows)
        rec['rows'] = rows; json.dump(rec, open(os.path.join(g.out, 'stretch_summary.json'), 'w'), indent=1)
    def run_probe(eg, m0, Lg):
        """Tangent probe (session 2, 14 Dec; K: "build the fabric strain and npr tester properly"; docs/research/FORCE_METHOD.md): linear response of the
        current equilibrium to a far-jaw move du: H_ff dx = -H_fb e (MINRES on Hessian-vector products), giving dF/du and nu_t = -d eps_trans / d eps_long of
        the tape rectangle, with friction (stick) and without (free); one row per mode appended to stretch_probe.csv. Positions and friction memory unchanged."""
        from scipy.sparse.linalg import LinearOperator, minres
        if cref is not None: corot_apply(sim, cref)
        X0 = getP(); n3 = X0.size; eb = np.zeros(n3); eb[3*farv + ax] = 1.0; en = np.zeros(n3); en[3*nearv + ax] = 1.0
        fr_ = np.repeat(~(near | far), 3); pp = os.path.join(g.out, 'stretch_probe.csv'); new = not os.path.exists(pp); s_ = 1e-3
        with open(pp, 'a') as fh:
            if new: fh.write('eps_grip,friction,valid,k_t_N_per_mm,near_reaction_N_per_mm,dF_deps_grip_N,deps_long_du,deps_trans_du,nu_t,minres_info,minres_iters,seconds,rel_residual' + chr(10))
            for mode in ('stick', 'free'):
                t0 = time.time(); hvp, _ = sv.energy_hvp(sim, kc, g.E, friction=(mode == 'stick')); Hb = hvp(eb); it = [0]
                def mv(v):
                    it[0] += 1; w = np.zeros(n3); w[fr_] = v; return hvp(w)[fr_]
                dxf, info = minres(LinearOperator((int(fr_.sum()),) * 2, matvec=mv, dtype=float), -Hb[fr_], rtol=g.probe_tol, maxiter=g.probe_maxiter)
                dx = eb.copy(); dx[fr_] = dxf; Hd = hvp(dx); kt = float(eb @ Hd); kn = float(en @ Hd)
                D = dx.reshape(-1, 3); tp = tape_strains(tape_measure(X0 + s_*D, ax, M), m0); tm = tape_strains(tape_measure(X0 - s_*D, ax, M), m0)
                dl, dt = (tp['eps_long'] - tm['eps_long'])/(2*s_), (tp['eps_trans'] - tm['eps_trans'])/(2*s_); nut = -dt/dl if abs(dl) > 1e-12 else float('nan')
                rr = float(np.linalg.norm(Hd[fr_])/max(np.linalg.norm(Hb[fr_]), 1e-300))          # |H_ff dx_f + H_fb e| / |H_fb e|: on a singular (mechanism) H_ff MINRES returns a least-squares answer with info 0 but a large residual
                ok = bool(info == 0 and kt > 0 and abs(kt + kn) < 0.1*kt and rr < 1e-3)          # 1e-3 UNSOURCED numerical          # session 2 (first fold probe, 14 Dec): at zero load a folded piece is a MECHANISM (folds open at ~0 force): the far jaw's pull never reaches the near jaw (near reaction ~0) and nu_t is meaningless; valid only when the jaw reactions balance (10 %, UNSOURCED)
                fh.write('%.4f,%s,%s,%.6g,%.6g,%.6g,%.6g,%.6g,%.6g,%d,%d,%.1f' % (eg, mode, ok, kt, kn, kt*Lg, dl, dt, nut, info, it[0], time.time() - t0) + ',%.3g' % rr + chr(10)); fh.flush()
                print(('' if ok else 'INVALID (jaw reactions do not balance: a mechanism at this load) ') + 'probe (%s) at grip %.3f: dF/du %.4g N/mm (near %.4g), dF/d eps_grip %.4g N, tape d eps_long/du %.4g /mm, d eps_trans/du %+.4g /mm, nu_t %+.4f, MINRES info %d after %d products, %.0f s'
                      % (mode, eg, kt, kn, kt*Lg, dl, dt, nut, info, it[0], time.time() - t0), flush=True)
    def edge_load():          # S10: what the cast-on / bind-off yarns carry across the middle of the gauge (N, along the pull) and their largest strain: a bound edge must not be what is being tested
        T, em = 0.0, 0.0; Q = getP(); m_ = 0.5*(float(Q[near, ax].mean()) + float(Q[far, ax].mean()))
        for y, e in zip(sim.yarns, seg_strains(sim)):
            if y.course > -1000 or not len(e): continue
            a_, b_ = y.X[:-1, ax], y.X[1:, ax]; x_ = (a_ - m_)*(b_ - m_) < 0; T += float((EA*e*np.abs(b_ - a_)/np.maximum(np.linalg.norm(np.diff(y.X, axis=0), axis=1), 1e-12))[x_].sum()); em = max(em, float(e.max()))
        return dict(edge_force_N=T, edge_max_strain=em) if ney else {}
    emax = lambda: max((float(e.max()) for e in seg_strains(sim) if len(e)), default=0.0)
    def checkpoint(phase, **kv):          # the whole state (yarn pieces after cuts, kb0, friction memory, corotation reference) + the loop variables, atomically
        tmp = CK + '.tmp'
        ci, sim.corot_in = getattr(sim, 'corot_in', None), None          # second review 12-12: the in-energy reference (n x 64 indices) is rebuilt before every solve; not pickled
        try:
            with open(tmp, 'wb') as fh: pickle.dump(dict(phase=phase, sim=sim, cref=cref, cfg=cfg, **kv), fh)
        finally: sim.corot_in = ci
        os.replace(tmp, CK)
    S = None
    if g.resume and os.path.exists(CK):
        with open(CK, 'rb') as fh: S = pickle.load(fh)
        sc = dict({'align': False}, **(S.get('cfg') or {}))          # checkpoints from before --align were made unaligned
        ci = bool(sc.get('corot_inside', False))          # a resume keeps the run's OWN scheme (checkpoints made before 2026-12-12 have no key: lagged turn)
        if ci != bool(g.corot_inside): print('resume: the checkpoint was made %s the in-energy corotation: kept that way' % ('with' if ci else 'without (lagged turn)'), flush=True)
        sv.COROT_INSIDE = ci; g.corot_inside = ci; cfg['corot_inside'] = ci; sc = dict(sc, corot_inside=ci)
        sc = dict({'roller': False, 'no_pull': False, 'clamp_flat': 0, 'no_turns': False, 'level_stages': 0, 'biax_control': 'displacement', 'biax_axis': 'both', 'edge_yarns': 0}, **sc)          # checkpoints from before 2026-12-13: clamps held as folded; before S7: turns kept
        if int(sc['clamp_flat']) != int(g.clamp_flat): print('resume: the checkpoint was made with clamp-flat %d: kept that way' % int(sc['clamp_flat']), flush=True)
        g.clamp_flat = int(sc['clamp_flat']); cfg['clamp_flat'] = g.clamp_flat          # a resume keeps the run's own clamping (the clamps were placed at its start)
        bad = [k for k in cfg if (abs(sc[k] - cfg[k]) > 1e-9*max(1.0, abs(cfg[k])) if isinstance(cfg[k], float) and isinstance(sc.get(k), (int, float)) else sc.get(k) != cfg[k])]
        if bad: sys.exit('--resume: the checkpoint was made with other settings (%s: %s vs now %s); start a new test in a new folder' % (', '.join(bad), [sc.get(k) for k in bad], [cfg[k] for k in bad]))          # incl. checkpoints from before the material clamps (2026-12-11)
        sim, cref = S['sim'], S['cref']; print('RESUMED from %s: phase %s%s' % (CK, S['phase'], (', grip strain %.3f' % S['eg']) if S['phase'] == 'steps' else ', %d settle tries done' % S.get('tries', 0)), flush=True)
    elif g.resume: print('--resume: no %s, starting from the beginning' % CK, flush=True)
    if g.direction == 'biaxial':          # S8 19 Dec (K): BIAXIAL CLIP TEST (module docstring). After the shared resume load / cfg guard above; the uniaxial path below is untouched. sim / cref are main's (a resume rebinds them)
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); import fold_poisson as FP          # folds still left each step (scripts/tools/fold_poisson.py)
        okc = cid >= 0; Bxy = np.where(okc[:, None], Pb[:, :2], np.nan); xb, yb = (float(np.nanmin(Bxy[:, 0])), float(np.nanmax(Bxy[:, 0]))), (float(np.nanmin(Bxy[:, 1])), float(np.nanmax(Bxy[:, 1])))
        Wp, Cp = float(st.get('W') or meta['W']), float(st.get('C') or meta['C']); SIDES = ('bottom', 'top', 'left', 'right'); xm, ym = 0.5*sum(xb), 0.5*sum(yb); Lh = 0.5*0.5*((xb[1] - xb[0]) + (yb[1] - yb[0]))          # half size = 0.5 x mean(x extent, y extent)
        clips = clip_groups(Bxy, *xb, *yb, Wp, Cp, corner=getattr(g, 'clip_corner', 0.0)); sd = np.full(len(cid), -1); Dpt = np.zeros((len(cid), 3))          # sd = side index of a clip point (-1 free), Dpt = its in-plane pull direction
        for i_, side_, d_ in clips: sd[i_] = SIDES.index(side_); Dpt[i_, :2] = d_
        cm = sd >= 0; fixed = np.repeat(cm, 3); nclip = {s_: sum(c_[1] == s_ for c_ in clips) for s_ in SIDES}          # every clip point is fixed in every solve
        Gxy = np.where((cid <= -1000)[:, None], Pb[:, :2], Bxy); gx = np.nan_to_num(np.c_[(Gxy[:, 0] - xm)/(0.5*(xb[1] - xb[0])), (Gxy[:, 1] - ym)/(0.5*(yb[1] - yb[0]))])          # start guess of a free point: its share of the traverse, from its material offset from the centre
        if g.biax_axis != 'both':          # strip pull: Dpt = the drive, so fbiax / work / breaks below all refer to the moved pair
            a_ = 'xy'.index(g.biax_axis); mvs = (sd == 2) | (sd == 3) if a_ == 0 else (sd == 0) | (sd == 1); Dpt[:] = 0; Dpt[mvs, a_] = np.where((sd == 3) | (sd == 1), 1.0, -1.0)[mvs]
            fixed = fixed.reshape(-1, 3); fixed[cm & ~mvs, a_] = False; fixed = fixed.ravel()
        fab = np.loadtxt(os.path.join(g.src, 'fab_axis.csv'), delimiter=',', skiprows=1)
        print('biaxial clip test of %s: %d clips (%s), Lh %.3f mm (half size), %d level stages, solver %s' % (g.src, len(clips), nclip, Lh, g.level_stages, g.solver), flush=True)
        if g.biax_control == 'tension' and g.biax_probe <= 0: print('WARNING: --biax-control tension needs the probe stiffness (--biax-probe > 0): every step will move both axes equally', flush=True)
        def folds():          # (x, y) unfolding strain still left (fold_poisson.measure on the CURRENT course positions); (None, None) on any failure: never stops the pull
            try:
                G, Gb = (FP.stitch_average(H) for H in FP.grid(np.c_[cid, getP()][okc], fab, int(meta['courses']), int(meta['stitches_per_course']), 2))
                r_ = FP.measure(G, Gb, FP.period(meta['matrix'], 1), FP.period(meta['matrix'], 0), 2); return float(r_['x']['eps']), float(r_['y']['eps'])
            except Exception as e_: print('fold measure failed: %r' % (e_,), flush=True); return None, None
        def fbiax():          # [total, bottom, top, left, right] force N = dE/ds by central difference of the total energy (friction included) when the clips of that set are shifted +-h along their own directions; positive = the fabric resists
            h = GRIP_H*R; fE, x = sv.energy_function(sim, kc, g.E); X = x.reshape(-1, 3)
            return [(fE((X + h*Dpt*m_[:, None]).ravel()) - fE((X - h*Dpt*m_[:, None]).ravel()))/(2*h) for m_ in [cm] + [sd == k_ for k_ in range(4)]]
        Nrm = np.zeros((len(cid), 3))
        for k_, v_ in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))): Nrm[sd == k_, :2] = v_          # outward normal of each clip point's side
        def fnorm():          # total force along the outward normal on each side [bottom, top, left, right], dE/ds as fbiax
            h = GRIP_H*R; fE, x = sv.energy_function(sim, kc, g.E); X = x.reshape(-1, 3)
            return np.array([(fE((X + h*Nrm*m_[:, None]).ravel()) - fE((X - h*Nrm*m_[:, None]).ravel()))/(2*h) for m_ in [sd == k_ for k_ in range(4)]])
        def fxy():          # S8 20 Dec: forces conjugate to the per-axis side moves of the equal-tension drive: dE/dh with every clip moved h x (Dpt_x, 0) resp. (0, Dpt_y)
            h = GRIP_H*R; fE, x = sv.energy_function(sim, kc, g.E); X = x.reshape(-1, 3)
            return [(fE((X + h*Dpt*e_*cm[:, None]).ravel()) - fE((X - h*Dpt*e_*cm[:, None]).ravel()))/(2*h) for e_ in (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))]
        def tens():          # edge tensions N/mm: mean normal force on the x sides / their width Ly, and on the y sides / Lx; widths = the current clip-line distances
            Q_ = getP(); fn = fnorm(); Lxc, Lyc = float(abs(Q_[sd == 3, 0].mean() - Q_[sd == 2, 0].mean())), float(abs(Q_[sd == 1, 1].mean() - Q_[sd == 0, 1].mean()))
            return 0.5*(fn[2] + fn[3])/Lyc, 0.5*(fn[0] + fn[1])/Lxc, Lxc, Lyc
        def probe():          # K S8 20 Dec: NPR from FORCES. Per axis: move that pair of sides out by +-hp (central difference), the other pair held but free to slide along the axis (roller clips); relax; the state is restored after
            if g.biax_probe <= 0 or g.biax_axis != 'both': return {}
            Qs = getP(); keep = {a_: copy.deepcopy(getattr(sim, a_, None)) for a_ in ('fric_anchor', 'bf_anchor', 'kb0')}; hp = g.biax_probe*Lh; Lc = [float(abs(Qs[sd == 3, 0].mean() - Qs[sd == 2, 0].mean())), float(abs(Qs[sd == 1, 1].mean() - Qs[sd == 0, 1].mean()))]; D = [[0.0, 0.0], [0.0, 0.0]]          # friction anchors persist across solves: a probe must leave no history
            asym = {}          # GHOST H 21 Dec (AUDIT A38): forward / backward asymmetry per probe
            try:
                for a_, (mv, hd) in enumerate((((sd == 2) | (sd == 3), (sd == 0) | (sd == 1)), ((sd == 0) | (sd == 1), (sd == 2) | (sd == 3)))):
                    # S10b 22 Dec: the base force F0n is SOLVED at h = 0 under this probe's own clip condition (held sides free to slide): an evaluation of the step's state left the relaxation common to +h and -h in F0n and read as asymmetry ~1. The history is restored: the probe values do not change
                    h0_ = {a2_: copy.deepcopy(getattr(sim, a2_, None)) for a2_ in keep}; fm = np.zeros((len(cm), 3), bool); fm[cm, :] = True; fm[hd, a_] = False; setP(Qs); solve(fx=fm.ravel()); F0n = fnorm()
                    for a2_, v2_ in h0_.items(): setattr(sim, a2_, v2_)
                    Fs = []
                    for sg_ in (1.0, -1.0):
                        if getattr(g, 'biax_probe_reset', False):          # GHOST G: every probe solve starts from the base state's friction anchors / kb0 (no +h -> -h -> y history; REPORT_NOTES S8 09:20 'no history')
                            for a2_, v2_ in keep.items(): setattr(sim, a2_, copy.deepcopy(v2_))
                        Q = Qs.copy(); Q[mv, :2] += sg_*hp*Nrm[mv, :2]; fm = np.zeros((len(cm), 3), bool); fm[cm, :] = True; fm[hd, a_] = False
                        setP(Q); solve(fx=fm.ravel())
                        if emax() > g.break_strain: raise RuntimeError('a yarn passed the break strain in the probe')
                        Fs.append(fnorm())
                    dF = (Fs[0] - Fs[1])/(2*hp); D[a_] = [0.5*(dF[2] + dF[3]), 0.5*(dF[0] + dF[1])]          # [d F_x-side, d F_y-side] / dh
                    mi, hi_ = ((2, 3), (0, 1)) if a_ == 0 else ((0, 1), (2, 3)); fw, bw = (Fs[0] - F0n)/hp, (F0n - Fs[1])/hp          # moved-side (main) and held-side (cross) terms
                    am = lambda ix: float(abs(np.mean(fw[list(ix)]) - np.mean(bw[list(ix)]))/(abs(np.mean(fw[list(ix)])) + abs(np.mean(bw[list(ix)])) + 1e-300))
                    asym['probe_asym_%s' % 'xy'[a_]] = am(mi); asym['probe_asym_cross_%s' % 'xy'[a_]] = am(hi_)          # 0 = linear; ~1 = the +h and -h responses disagree
                out = probe_constants(D, *Lc); out.update(probe_h_mm=hp, probe_Lx=Lc[0], probe_Ly=Lc[1], **asym); Z['D'] = D          # the equal-tension drive (tension_split) uses the latest stiffness
            except Exception as e_: print('probe failed: %r' % (e_,), flush=True); out = {}
            setP(Qs)
            for a_, v_ in keep.items(): setattr(sim, a_, v_)
            if getattr(g, 'biax_probe_diag', False) and out: out.update(probe_diag(hp, Lc))
            return out
        def probe_diag(hp, Lc):          # GHOST G 2026-12-20 DIAGNOSTIC (opt-in --biax-probe-diag; changes no default): the same state probed several ways to measure the friction part of the probe.
            # variants: c_h2 = as probe() with h/2 (anchors carried through the 4 solves); cr = central +-h, every solve starts from the base state AND its friction anchors;
            # fr / fr_h2 = forward (F(+h) - F(0)) / h from the base state (loading only: no friction reversal), h and h/2; m0 = cr with mu 0 in the probe solves (elastic part)
            res = {}; Qs = getP(); keep = {a_: copy.deepcopy(getattr(sim, a_, None)) for a_ in ('fric_anchor', 'bf_anchor', 'kb0')}; mu_keep = sim.params.mu
            def restore():
                setP(Qs)
                for a_, v_ in keep.items(): setattr(sim, a_, copy.deepcopy(v_))
            rst = bool(getattr(g, 'biax_probe_reset', False))          # S10b 22 Dec: c_h2 follows the main probe's own reset rule, so h against h/2 differs in h only; with the reset on, cr IS the main probe and is left out
            for name, h_, reset, fwd, mu0 in (('c_h2', 0.5*hp, rst, False, False),) + (() if rst else (('cr', hp, True, False, False),)) + (('fr', hp, True, True, False), ('fr_h2', 0.5*hp, True, True, False), ('m0', hp, True, False, True)):
                t0 = time.time()
                try:
                    if mu0: sim.params.mu = 0.0
                    restore(); F0 = None; D = [[0.0, 0.0], [0.0, 0.0]]
                    for a_, (mv, hd) in enumerate((((sd == 2) | (sd == 3), (sd == 0) | (sd == 1)), ((sd == 0) | (sd == 1), (sd == 2) | (sd == 3)))):
                        if fwd: restore(); fm = np.zeros((len(cm), 3), bool); fm[cm, :] = True; fm[hd, a_] = False; solve(fx=fm.ravel()); F0 = fnorm()          # the base SOLVED at h = 0 under this probe's clip condition, as in probe()
                        Fs = []
                        for sg_ in ((1.0,) if fwd else (1.0, -1.0)):
                            if reset: restore()
                            Q = Qs.copy(); Q[mv, :2] += sg_*h_*Nrm[mv, :2]; fm = np.zeros((len(cm), 3), bool); fm[cm, :] = True; fm[hd, a_] = False
                            setP(Q); solve(fx=fm.ravel())
                            if emax() > g.break_strain: raise RuntimeError('a yarn passed the break strain in the probe')
                            Fs.append(fnorm())
                        dF = (Fs[0] - F0)/h_ if fwd else (Fs[0] - Fs[1])/(2*h_); D[a_] = [0.5*(dF[2] + dF[3]), 0.5*(dF[0] + dF[1])]
                    pc = probe_constants(D, *Lc); res.update({'%s_%s' % (k_, name): pc[k_] for k_ in ('pnu_xy', 'pnu_yx', 'pnu_area', 'Q11', 'Q21', 'Q12', 'Q22')})
                    if fwd: res['F0_%s' % name] = [float(v) for v in F0]
                except Exception as e_: print('probe_diag %s failed: %r' % (name, e_), flush=True)
                finally: sim.params.mu = mu_keep; restore()
                print('probe_diag %s: nu_xy %s nu_yx %s Q11 %s Q22 %s (%.0f s)' % (name, res.get('pnu_xy_' + name), res.get('pnu_yx_' + name), res.get('Q11_' + name), res.get('Q22_' + name), time.time() - t0), flush=True)
            return res
        def mkrow(step, F5, E, conv, stl, nbs, **kw):          # one curve row: strains against the relaxed reference, folds left, phase, forces, work
            rx, ry = folds(); Q = getP(); m_ = biax_measure(Q, Bxy, xb, yb); r0 = Z['m_ref']; ex, ey, eA = m_['Lx']/r0['Lx'] - 1, m_['Ly']/r0['Ly'] - 1, m_['A']/r0['A'] - 1; F5 = F5 or [None]*5
            if rx is not None and ry is not None and np.isfinite([rx, ry]).all(): Z['phase'] = 'unfolding' if max(rx, ry) >= FP.FLOOR else 'after_unfolding'          # a failed measure keeps the last phase
            tx_, ty_ = (tens()[:2] if step != 'relaxed' else (None, None)); ax_ = lambda v: None if v is None or not np.isfinite(v) else ('unfolding' if v >= FP.FLOOR else 'after_unfolding')
            r = dict(step=step, phase=('relaxed' if step == 'relaxed' else Z['phase']), phase_x=ax_(rx), phase_y=ax_(ry), control=g.biax_control, pull_axis=g.biax_axis, s_x_mm=Z.get('sx', Z['s']), s_y_mm=Z.get('sy', Z['s']), tension_x_N_mm=tx_, tension_y_N_mm=ty_, drive=Z.get('rule'), s_mm=Z['s'], eg=Z['s']/Lh, force_N=F5[0], force_bottom_N=F5[1], force_top_N=F5[2], force_left_N=F5[3], force_right_N=F5[4], **(dict(zip(('normal_bottom_N', 'normal_top_N', 'normal_left_N', 'normal_right_N'), map(float, fnorm()))) if step != 'relaxed' else {}), work_J=Z['W']/1000, work_kgfm=Z['W']/1000/9.80665,
                     **m_, eps_x=ex, eps_y=ey, eps_A=eA, **FP.ratios(ex, ey, eA), fold_rem_x=rx, fold_rem_y=ry, max_yarn_strain=emax(), breaks=Z['nb'], breaks_step=nbs, energy=E, **{'e_' + k_: v_ for k_, v_ in sv.energy_parts(sim, kc, g.E).items() if k_ in ('stretch', 'bend', 'contact')}, converged=conv, stalled=stl, seconds=time.time() - T0, **kw)          # S8 21:50: energy parts per step (the unfolding end = bending- to stretching-dominated crossover, Ding et al. 2023)
            if step != 'relaxed' and Z['phase'] == 'after_unfolding' and Z['ue'] is None: Z['ue'] = {k_: r[k_] for k_ in ('step', 's_mm', 'eg', 'force_N', 'work_J', 'eps_x', 'eps_y', 'eps_A')}          # the first step with the folds gone
            return r
        def saveb():
            with open(os.path.join(g.out, 'biaxial_curve.csv'), 'w', newline='') as f_:
                w_ = csv.DictWriter(f_, fieldnames=list(dict.fromkeys(k_ for r_ in Z['rows'] for k_ in r_)), restval=''); w_.writeheader(); w_.writerows(Z['rows'])
            pre = [r_ for r_ in Z['rows'] if r_['step'] != 'relaxed' and not r_['breaks']]          # K S8 20 Dec: work-weighted mean of the FORCE NPRs up to the first break
            oa = {k_: FP.auxeticity([r_['work_J'] for r_ in pre], [r_.get(k_) for r_ in pre]) for k_ in ('pnu_xy', 'pnu_yx', 'pnu_area')}; nwa = {k_: v_['mean'] for k_, v_ in oa.items()}
            json.dump(dict(src=os.path.abspath(g.src), pull_axis=g.biax_axis, nu_work_average=nwa, overall_auxeticity=oa, clips=nclip, Lh_mm=Lh, level_stages=Z['nlev'], level_stop=Z.get('level_stop'), start=Z.get('start', 'relaxed'), reference=Z['m_ref'], reference_built=biax_measure(Pb, Bxy, xb, yb), extents_built=dict(x=xb, y=yb), unfold_end=Z['ue'], first_break=Z['fb'], peak=Z['pk'], torn_at=Z['torn'], finished=Z.get('fin')), open(os.path.join(g.out, 'biaxial_summary.json'), 'w'), indent=1, default=float)
        if S is not None and S['phase'] in ('biax_level', 'biax_steps'): Z = S['Z']; print('biaxial resume: %d level stages and %d steps done' % (Z['lvl'], max(len(Z['rows']) - 2, 0)), flush=True)
        else:
            if g.biax_start == 'built':          # S8 20 Dec (bx-probe-jersey-24: the 24 x 24 jersey's edges are 10 mm rolls; clips on the roll core dragged it through its own wraps, 2.9 kN, breaks at 0.5 mm):
                Q = getP(); ok_ = np.isfinite(Pb).all(1); Q[ok_] = Pb[ok_]; setP(Q)          # as a person UNROLLS the edge by hand and then clips it: the piece starts FLAT as knitted, clips fixed there, the interior relaxes around them
                E0_, c0_, s0_ = solve(); print('start from the flat as-knitted piece (edges unrolled by hand, clipped): settled E %.6g, converged %s, stalled %s, largest yarn strain %.2f %%' % (E0_, c0_, s0_, 100*emax()), flush=True)
            Z = dict(phase='unfolding', s=0.0, W=0.0, F=None, nb=0, ue=None, fb=None, pk=None, torn=None, lvl=0, nlev=g.level_stages, rows=[], start=g.biax_start); Q = getP(); Z['m_ref'] = biax_measure(Q, Bxy, xb, yb)          # reference = the RELAXED (or clipped-flat) state before levelling
            zc = np.array([Q[i_, 2].mean() for i_, _, _ in clips]); Z['nlev'] = max(g.level_stages, int(np.ceil(np.abs(zc.mean() - zc).max()/R))) if g.level_stages > 0 else 0          # S8 smoke 22:20: at most ONE yarn radius of height change per stage
            dzp = np.zeros(len(cm))
            for (i_, _, _), z_ in zip(clips, zc): dzp[i_] = zc.mean() - z_
            if g.biax_start == 'built': Z['nlev'] = 0          # already level (flat)
            Z['dz'] = dzp/max(Z['nlev'], 1)          # S8 20 Dec: each clip (with the rows it holds) moves RIGIDLY to the average clip height; the free gaps between clips (CLIP_COVER) take up the differences, stop at resistance guards the rest
            Z['rows'].append(mkrow('relaxed', None, sv.energy_parts(sim, kc, g.E)['total'], None, None, 0)); saveb()
        if Z['torn'] is not None: print('already TORN at traverse %.3f mm: nothing to continue' % Z['torn']['s_mm'], flush=True); return
        for k in range(Z['lvl'], Z['nlev']):          # STAGE 1: LEVEL
            Q = getP(); Qk = Q.copy()
            Q[:, 2] += Z['dz']
            zf = np.zeros((len(cm), 3), bool); zf[cm, 2] = True          # while levelling a clip holds only its HEIGHT (in-plane free: the edge unrolls as under a hand), fixed fully for the pull
            setP(Q); E, conv, stl = solve(fx=zf.ravel()); Q = getP(); em = emax()
            print('level stage %d / %d: clip height spread now %.4f mm, largest yarn strain %.2f %%, E %.6g, converged %s, stalled %s, t %.0f s' % (k + 1, Z['nlev'], np.ptp([Q[i_, 2].mean() for i_, _, _ in clips]), 100*em, E, conv, stl, time.time() - T0), flush=True)
            if em > 0.5*g.break_strain:          # S8 20 Dec 01:20 (smoke 3: stages 1-5 < 0.1 %, then a rolled edge pressed flat stretched yarn to 292 %): STOP AT RESISTANCE as the jaw plates do (clamp_flat): undo this stage, clips stay where they are
                setP(Qk); Z['level_stop'] = dict(stage=k + 1, of=Z['nlev'], yarn_strain=em, spread_mm=float(np.ptp([Qk[i_, 2].mean() for i_, _, _ in clips]))); Z['nlev'] = k; checkpoint('biax_level', Z=Z)
                print('levelling STOPS at resistance: stage %d would stretch a yarn to %.2f %% (> half the break strain); undone, clip height spread left %.4f mm' % (k + 1, 100*em, Z['level_stop']['spread_mm']), flush=True); break
            Z['lvl'] = k + 1; checkpoint('biax_level', Z=Z)
        if len(Z['rows']) < 2:          # step 0 = levelled
            E, conv, stl = solve(); F5 = fbiax(); Z['F'] = F5[0]; Z['FXY'] = fxy() if g.biax_control == 'tension' else None; Z['rows'].append(mkrow(0, F5, E, conv, stl, 0, **probe())); Z['pk'] = dict(step=0, s_mm=0.0, eg=0.0, force_N=F5[0], work_J=0.0, work_kgfm=0.0); saveb(); save_axis(0.0, 'axis_biax'); checkpoint('biax_steps', Z=Z)
        while Z['s']/Lh < g.max_strain - 1e-12:          # STAGE 2: PULL
            dd = min(g.fine_step if (Z['nb'] or emax() > 0.5*g.break_strain) else g.step, g.max_strain - Z['s']/Lh); ds = dd*Lh; step = len(Z['rows']) - 1; Q0 = getP(); hx, hy = ds*(g.biax_axis != 'y'), ds*(g.biax_axis != 'x'); Z['rule'] = 'displacement'
            if g.biax_control == 'tension':          # K S8 20 Dec: equal edge tension on both axes (tension_split): an axis done unfolding waits for the other
                if Z.get('D') is not None: tx_, ty_, Lxc, Lyc = tens(); hx, hy, Z['rule'] = tension_split(tx_, ty_, Z['D'], Lxc, Lyc, ds)
                else: Z['rule'] = 'equal (no probe stiffness yet)'
                print('equal-tension drive (%s): side moves x %.4f mm, y %.4f mm' % (Z['rule'], hx, hy), flush=True)
            H_ = np.array([hx, hy]); Q = Q0 + np.c_[gx*H_, np.zeros(len(gx))]; mv_ = Dpt.any(1); Q[mv_, :2] = Q0[mv_, :2] + Dpt[mv_, :2]*H_
            setP(Q); Z['s'] += ds; Z['sx'] = Z.get('sx', Z['s'] - ds) + hx; Z['sy'] = Z.get('sy', Z['s'] - ds) + hy; E, conv, stl = solve(); nstep = 0; Fp = None
            if emax() > g.break_strain:          # the state AT the break, before any cut: its force is the force at break
                Fp = fbiax()[0]; Wpre = Z['W'] + (0.5*(Z['F'] + Fp)*ds if Z.get('FXY') is None else sum(0.5*(a_ + b_)*h_ for a_, b_, h_ in zip(Z['FXY'], fxy(), (hx, hy)))); save_axis(Z['s']/Lh, 'precut_biax')
                if Z['fb'] is None: Z['fb'] = dict(step=step, s_mm=Z['s'], eg=Z['s']/Lh, force_N=Fp, work_J=Wpre/1000)
            for _ in range(g.cut_rounds):
                c = cut_over(sim, g.break_strain, g.cut_rule)
                if not c: break
                nstep += c; E, conv, stl = solve()
            Z['nb'] += nstep; F5 = fbiax(); F = F5[0]
            if Z.get('FXY') is None: Z['W'] += 0.5*(Z['F'] + (F if Fp is None else Fp))*ds          # S10: up to the PRE-cut force (the cuts happen at a fixed traverse and do no work); the post-cut force made the work of a break step too low
            else: FXY = fxy(); Z['W'] += sum(0.5*(a_ + b_)*h_ for a_, b_, h_ in zip(Z['FXY'], FXY, (hx, hy))); Z['FXY'] = FXY          # work of the per-axis moves
            Z['F'] = F
            for f_, w_ in [(F, Z['W'])] + ([(Fp, Wpre)] if Fp is not None else []):          # the peak counts the pre-cut force too (as the uniaxial Fmax)
                if f_ > Z['pk']['force_N']: Z['pk'] = dict(step=step, s_mm=Z['s'], eg=Z['s']/Lh, force_N=f_, work_J=w_/1000, work_kgfm=w_/1000/9.80665)
            Z['rows'].append(mkrow(step, F5, E, conv, stl, nstep, **probe(), **({} if Fp is None else dict(force_N_precut=Fp)))); r = Z['rows'][-1]
            print('biaxial step %d: traverse %.3f mm (%.3f of the half size), force %.4g N (bottom %.3g top %.3g left %.3g right %.3g), work %.4g J, eps x %+.4f y %+.4f A %+.4f, FORCE NPR xy %s yx %s area %s, folds left x %s y %s (%s), largest yarn strain %.2f %%, breaks %d (+%d), E %.6g, converged %s, stalled %s, t %.0f s' % (
                step, Z['s'], Z['s']/Lh, F, *F5[1:], Z['W']/1000, r['eps_x'], r['eps_y'], r['eps_A'], *['%.3f' % r[k_] if r.get(k_) is not None else '-' for k_ in ('pnu_xy', 'pnu_yx', 'pnu_area')], r['fold_rem_x'], r['fold_rem_y'], r['phase'], 100*r['max_yarn_strain'], Z['nb'], nstep, E, conv, stl, time.time() - T0), flush=True)
            save_axis(Z['s']/Lh, 'axis_biax'); saveb(); checkpoint('biax_steps', Z=Z)
            ld = (lambda r_: None if r_.get('tension_x_N_mm') is None else r_['tension_x_N_mm'] + r_['tension_y_N_mm']) if g.biax_control == 'tension' else (lambda r_: r_['force_N'])          # the load the tear rule watches: edge tensions under the equal-tension drive
            i1 = next((i for i, r_ in enumerate(Z['rows']) if r_['breaks']), len(Z['rows'])); Fpost = max([ld(r_) for r_ in Z['rows'][max(i1 - 1, 0):] if ld(r_) is not None] or [0.0])          # as the uniaxial tear rule
            # S8 20 Dec (bx-tension-jersey-24): the flat start carries a NEGATIVE total force; a negative peak must not count as torn
            if Z['nb'] and Fpost > 0 and ld(r) < g.tear_frac*Fpost: Z['torn'] = dict(step=step, s_mm=Z['s'], eg=Z['s']/Lh, force_N=F); saveb(); checkpoint('biax_steps', Z=Z); print('TORN at traverse %.3f mm: force %.4g N < %.0f %% of the peak %.4g N, %d yarn breaks' % (Z['s'], F, 100*g.tear_frac, Fpost, Z['nb']), flush=True); break
            if g.stop_at_break and Z['nb']: print('STOPPED after the first yarn break (traverse %.3f mm, --stop-at-break)' % Z['s'], flush=True); break          # S10 22 Dec: ignored by the biaxial branch before; the pilot broke after 30 min and then pulled a torn piece for 11 h
        Z['fin'] = time.strftime('%Y-%m-%dT%H:%M:%S'); saveb(); return
    if S is None or S['phase'] in ('settle', 'jaw'):
        if S is None and g.uni_start == 'built':          # S9 20 Dec (K): Singal's reset before every counted run (SI p. 17: "reset to their initial resting length and briefly stretched in
            Q = getP(); ok_ = np.isfinite(Pb).all(1); Q[ok_] = Pb[ok_]; setP(Q)          # their transverse direction", then 5 min rest) takes the edge curl out; here the piece is laid FLAT as knitted, the jaws
            P = getP(); lo, hi = float(P[near, ax].mean()), float(P[far, ax].mean()); rec.update(grip_lo=lo, grip_hi=hi, uni_start='built')          # close on the flat ends, and the settle below lets the free sides curl back as far as friction allows
            print('uniaxial start from the FLAT as-knitted piece (Singal reset: curl taken out, then the settle lets it return): gauge %.3f mm, height range %.3f mm' % (hi - lo, float(np.ptp(P[:, 2]))), flush=True)
        if g.clamp_flat > 0 and (S is None or S['phase'] == 'jaw'):          # JAWS (K 2026-12-13/14: clamp as a person does in a tensile tester; the folds open in a small band at the ends, the body takes a waist)
            # Real-life sequence (ISO 13934-1 / ASTM D5035 strip test: two flat, parallel jaw faces close on the specimen end, then hold it without slip).
            # JAW PLATES (session 2, 2026-12-14; replaces the 12-13 rule that drove the gripped rows to the single-layer as-knit profile: on Liu half and on
            # a small Anas piece it stalled at 22-23 %% with 6-145 %% transient yarn strain, because a folded end cannot unfold completely with fixed yarn
            # lengths - a real jaw squeezes the pleats into stacked layers and they unfold only as far as they can). Per jaw: two plates parallel to the
            # fabric's mean plane, centred on the end's mean height, close in N stages from the end's folded height to one as-knit layer. In each stage the
            # gripped points beyond a plate are put ON it and held there in z (the plate's contact), all other coordinates stay free (no friction while
            # closing: the hand smooths the end); a second pass re-applies the plates. A stage that breaks a yarn or passes yarns is undone and halved;
            # when even a small stage fails the jaw has reached the fabric's RESISTANCE and stops there (not an error): the final gap / one layer =
            # the number of stacked layers in the jaw. Then LOCKED: all coordinates of the gripped points fixed (no slip) for the settle and the pull.
            P0 = getP(); jaw = near | far; J = [(idx, float(P0[idx, 2].mean()), float(np.ptp(P0[idx, 2])), float(np.ptp(Pb[idx, 2]))) for idx in (nearv, farv)]
            if S is not None:          # resume inside the closing (session 2 review: a large piece's closing can outlast a Kaggle session; it is checkpointed after every good stage)
                J = [(idx, *S['jaw_J'][n]) for n, idx in enumerate((nearv, farv))]; P0 = None
            def press(gaps):          # put gripped points beyond the plates on them; return the z-fixed mask of the points on a plate
                Q = getP(); fz = np.zeros(3*len(Q), bool)
                for (idx, zc, _, _), gp in zip(J, gaps):
                    z = Q[idx, 2]; lo_, hi_ = zc - 0.5*gp, zc + 0.5*gp; on = (z <= lo_) | (z >= hi_); Q[idx, 2] = np.clip(z, lo_, hi_); fz[3*idx[on] + 2] = True
                setP(Q); return fz
            w0, t, dt, k = (S['jaw_w0'], S['jaw_t'], S['jaw_dt'], S['jaw_k']) if S is not None else ([float(np.ptp(P0[idx, tr])) for idx in (nearv, farv)], 0.0, 1.0/g.clamp_flat, 0); stopped = None
            while t < 1.0 - 1e-12:
                tn = min(1.0, t + dt); keep = copy.deepcopy(sim); x0 = sim.crossings; gaps = [g0 + tn*(g1 - g0) for (_, _, g0, g1) in J]
                for _ in range(2): Ek, ck, sk = solve(g.jaw_rounds or g.settle, press(gaps))
                em = emax(); k += 1; ok = em <= g.break_strain and sim.crossings == x0
                print('jaw closing %.3f -> %.3f (gaps %s mm): E %.6g, largest yarn strain %.2f %%, pass-throughs %d, converged %s, stalled %s%s' % (t, tn, ['%.2f' % v for v in gaps], Ek, 100*em, sim.crossings, ck, sk, '' if ok else ': UNDONE, half the stage'), flush=True)
                if ok:
                    t = tn; dt = min(2*dt, 1.0/g.clamp_flat); checkpoint('jaw', jaw_t=t, jaw_dt=dt, jaw_k=k, jaw_w0=w0, jaw_J=[j_[1:] for j_ in J])
                    if os.environ.get('STRETCH_TEST_STOP_JAW') == '1': sys.exit('test hook: stopped after a jaw stage')          # tests only (as SHELL_RUN_STUB): exercises the jaw resume
                else:
                    sim = keep; dt /= 2
                    if dt < 1.0/(16*g.clamp_flat): stopped = t; print('jaws stop at %.3f of the way: the pressed end resists (stacked layers); locked there' % t, flush=True); break
            gf = [g0 + t*(g1 - g0) for (_, _, g0, g1) in J]
            P = getP(); lo, hi = float(P[near, ax].mean()), float(P[far, ax].mean())          # jaws locked here: the gauge is measured between the CLOSED jaws
            w1 = [float(np.ptp(P[idx, tr])) for idx in (nearv, farv)]; wb = [float(np.ptp(Pb[idx, tr])) for idx in (nearv, farv)]
            rec.update(grip_lo=lo, grip_hi=hi); rec['clamp_flat'] = dict(stages=g.clamp_flat, solves=k, rounds_each=g.jaw_rounds or g.settle, rule='jaw plates: close from the folded height towards one as-knit layer, points beyond a plate held on it in z, all else free; stop at resistance; then all coordinates locked (no slip)', closed_fraction=t, stopped_at_resistance=stopped is not None, gap_final_mm=gf, gap_one_layer_mm=[j_[3] for j_ in J], layers=[(a_/b_ if b_ > 0 else None) for a_, b_ in zip(gf, [j_[3] for j_ in J])],
                                     jaw_width_folded_mm=w0, jaw_width_closed_mm=w1, jaw_width_built_mm=wb)
            print('jaws closed: gripped width %s mm (folded %s, as knitted %s); gauge %.3f mm' % (['%.2f' % v for v in w1], ['%.2f' % v for v in w0], ['%.2f' % v for v in wb], hi - lo), flush=True)
        if S is None and g.level_stages > 0 and g.clamp_flat == 0:          # S8 19 Dec (K): CLIP JAWS as in the biaxial test: each jaw's points in clips of one stitch across (material transverse
            Q = getP(); pt = float(rec['pitch_trans']); cl = []                # position), clipped where the fabric lies, every clip moved vertically to the AVERAGE clip height in --level-stages stages
            for idx in (nearv, farv):
                b_ = np.floor((Pb[idx, tr] - Pb[idx, tr].min())/pt + 1e-9).astype(int); cl += [idx[b_ == v] for v in np.unique(b_)]
            zc = np.array([Q[i_, 2].mean() for i_ in cl]); dzp = np.where(near | far, zc.mean() - Q[:, 2], 0.0); nst = max(g.level_stages, int(np.ceil(np.abs(dzp).max()/R))); dz = dzp/nst; sp0 = float(np.ptp(zc))          # <= 1 R per stage, per POINT (S8 23:55, as the biaxial)
            zf = np.zeros((len(near), 3), bool); zf[near | far, 2] = True          # levelling: the jaw clips hold only their height (in-plane free), then the jaws lock as before
            for k_ in range(nst):
                Q = getP()
                Q[:, 2] += dz
                Qk = getP(); setP(Q); El, cl_c, cl_s = solve(g.level_rounds or None, fx=zf.ravel()); em = emax(); print('jaw clips level stage %d / %d: E %.6g, converged %s, stalled %s, largest yarn strain %.2f %%' % (k_ + 1, nst, El, cl_c, cl_s, 100*em), flush=True)
                if em > 0.5*g.break_strain: setP(Qk); print('jaw clips STOP at resistance (stage %d undone, as the biaxial)' % (k_ + 1), flush=True); break
            Q = getP(); rec['level'] = dict(stages=nst, clips=len(cl), clip_height_spread_mm=[sp0, float(np.ptp([Q[i_, 2].mean() for i_ in cl]))], rule="K S8: clips as the fabric lies, moved to the average clip height")
            print('jaw clips levelled: %d clips, height spread %.3f -> %.3f mm' % (len(cl), *rec['level']['clip_height_spread_mm']), flush=True); checkpoint('settle', tries=0, c0=False, s0=False, E0=None)
        tries, c0, s0, E0 = (S['tries'], S.get('c0', False), S.get('s0', False), S.get('E0')) if (S and S['phase'] == 'settle') else (0, False, False, None)          # c0 / E0 kept (review 2026-12-11)
        while tries < g.settle_tries and not (c0 or s0):          # settled = strictly converged or stalled (the fold was already settled; 2026-12-11: before, only strict convergence ended it, ~60 h on the strip)
            E0, c0, s0 = solve(g.settle); tries += 1; checkpoint('settle', tries=tries, c0=c0, s0=s0, E0=E0)
        if E0 is None: E0 = sv.energy_parts(sim, kc, g.E)['total']          # old checkpoints (no E0 stored): the energy of the restored state
        if not (c0 or s0): print('WARNING: step 0 did not settle in %d x %d rounds: the curve includes settling' % (tries, g.settle), flush=True)
        rec['settle'] = dict(tries=tries, rounds_each=g.settle, converged=c0, stalled=s0)
        P = getP(); m0 = tape_measure(P, ax, M); lo0, Lg = lo, hi - lo; save_axis(0.0)
        rec['gauge_jaws_mm'] = float(Lg); rec['gauge_inner_mm'] = float(P[far, ax].min() - P[near, ax].max())          # session 2: a tester's gauge length = between the jaws' INNER edges; the steps move the far jaw by eps_grip x gauge_jaws_mm (centroid distance)          # step 0 = the reference of the tape strains and of stretch_report's maps
        if rec['gauge_inner_mm'] <= 0.0 or Lg <= 0.0:          # ghost 2026-12-17: a tightly rolled piece clamped flat had its jaws OVERLAP (inner gauge -5.27 mm, centroid gauge 1.38 mm vs built ~16 mm): every "step" then pressed jaw on jaw (175-6844 N at 2.65 % stale yarn strain) - not a tensile test
            rec['refused'] = 'jaws overlap along the pull at step 0 (inner gauge %.3f mm, centroid gauge %.3f mm): no tensile test possible from this state; relax the piece with its ends held flat (shell_fold --bar-ends) first' % (rec['gauge_inner_mm'], Lg)
            json.dump(rec, open(os.path.join(g.out, 'stretch_summary.json'), 'w'), indent=1); sys.exit('REFUSED: ' + rec['refused'])
        F0, I0 = force(); rows = [dict(eps_grip=0.0, **tape_strains(m0, m0), nu=None, force_N=F0, force_imbalance_N=I0, max_yarn_strain=emax(), max_tie_strain=sv.tie_strain_max(sim), breaks=0, breaks_step=0, energy=E0, converged=c0, stalled=s0, crossings=sim.crossings)]
        rec['tape_step0'] = m0
        print('step 0 (clamps on, no pull, %d settle tries): E %.6g, converged %s, stalled %s, force %.4g N (imbalance %.3g), tape rectangle %.3f x %.3f mm (plan), height range %.3f mm' % (tries, E0, c0, s0, F0, I0, m0['L'], m0['W'], m0['z']), flush=True)
        save(); eg, nb, Fmax = 0.0, 0, 0.0
        if g.probe_every: run_probe(0.0, m0, Lg)
        checkpoint('steps', rows=rows, rec=rec, lo0=lo0, Lg=Lg, m0=m0, hi=hi, eg=eg, nb=nb, Fmax=Fmax)
    else:
        rows, lo0, Lg, m0, hi, eg, nb, Fmax = (S[k] for k in ('rows', 'lo0', 'Lg', 'm0', 'hi', 'eg', 'nb', 'Fmax'))
        rec = S['rec']; rec.setdefault('resumed', []).append(time.strftime('%Y-%m-%dT%H:%M:%S'))
        if rec.get('cut_rule', 'all') != g.cut_rule: rec.setdefault('cut_rule_changes', []).append(dict(at_grip=float(S.get('eg', 0.0)), was=rec.get('cut_rule', 'all'), now=g.cut_rule)); rec['cut_rule'] = g.cut_rule          # GHOST H: record the rule actually used from here on
        if rec.get('torn_at_grip_strain') is not None: print('already TORN at grip strain %.3f: nothing to continue' % rec['torn_at_grip_strain'], flush=True); return          # review 2026-12-11
        if g.probe: run_probe(eg, m0, Lg); return          # positions, friction memory and the checkpoint are untouched
        if g.hold:          # convergence check at a fixed grip (2026-12-12): does the state still change, and does the imbalance fall?
            if g.hold_probe:          # 2026-12-12: is the unbalanced residual a uniform shift of the interior along the pull? E(d) with friction, d in units of R
                fE, x = sv.energy_function(sim, kc, g.E); X = x.reshape(-1, 3); free = ~(near | far); E0p = fE(x)
                for dd in (-2.0, -1.0, -0.5, -0.2, -0.1, -0.05, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0):
                    Q = X.copy(); Q[free, ax] += dd*R; print('probe: uniform shift %+.2f R along the pull: dE %+.6g' % (dd, fE(Q.ravel()) - E0p), flush=True)
            hp = os.path.join(g.out, 'hold.csv'); new = not os.path.exists(hp)
            with open(hp, 'a') as fh:
                if new: fh.write('eps_grip,solve,force_N,force_imbalance_N,eps_long,eps_trans,nu,energy,converged,stalled' + chr(10))
                for k in range(g.hold):
                    E, conv, stl = solve(); F, Fimb = force(); ts = tape_strains(tape_measure(getP(), ax, M), m0); el, et = ts['eps_long'], ts['eps_trans']
                    nu = -et/el if np.isfinite(el) and abs(el) > 1e-9 else float('nan')
                    fh.write('%.4f,%d,%.6g,%.6g,%.6g,%.6g,%.6g,%.8g,%s,%s' % (eg, k + 1, F, Fimb, el, et, nu, E, conv, stl) + chr(10)); fh.flush()
                    print('hold %d at grip %.3f: force %.4g N (imbalance %.3g), tape eps_long %.4f eps_trans %+.4f nu %+.4f, E %.8g, converged %s, stalled %s' % (k + 1, eg, F, Fimb, el, et, nu, E, conv, stl), flush=True)
            return          # the run itself is not advanced (no checkpoint written)
    Lm = 0.0 if g.no_pull else Lg
    prev = None          # (positions at the last step, its grip increment): the secant predictor's memory; not checkpointed (a resume starts with the material guess)
    while eg < g.max_strain - 1e-12:
        d = min(g.fine_step if (nb or emax() > 0.5*g.break_strain) else g.start_step if g.start_step and eg < 0.1 - 1e-9 else g.step, g.max_strain - eg); P = getP(); Pnow = P.copy()
        if g.predictor == 'secant' and prev is not None and prev[0].shape == P.shape:          # continuation predictor (Allgower & Georg): extrapolate the last increment, scaled to this step
            P = P + (P - prev[0])*(d/prev[1]); P[near | far] = Pnow[near | far]; P[far, ax] += d*Lm          # the jaws move exactly as before
        else: P[:, ax] += frm*d*Lm;          # start guess from the MATERIAL position along the gauge (pull_fraction); the far clamp moves RIGIDLY by d x gauge, the near clamp stays
        prev = (Pnow, d)
        setP(P); hi += d*Lm; eg = round(eg + d, 6); E, conv, stl = solve(); nstep = 0; pre = None
        if emax() > g.break_strain:          # the state AT the break, before any cut (review 2026-12-11), saved as positions too (precut_grip*.csv) so stretch_report can recompute it
            Pp = getP(); np.savetxt(os.path.join(g.out, 'precut_grip%.3f.csv' % eg), np.vstack([np.c_[np.full(len(y.X), y.course), y.X] for y in sim.yarns if y.course >= 0]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
            Fp, Ip = force(); pre = dict(force_N_precut=Fp, force_imbalance_N_precut=Ip, max_yarn_strain_precut=emax(), closest_over_2R_precut=sv.min_axis_distance(sim)/(2*R), **{k + '_precut': v for k, v in tape_strains(tape_measure(Pp, ax, M), m0).items()})
            if not nb and 'first_break' not in rec:          # WHERE the first yarn breaks: material position along the gauge (0 = near clamp, 1 = far clamp; outside = at a clamp)
                locs, o = [], 0
                for y, e in zip(sim.yarns, seg_strains(sim)): locs += [o + int(i) for i in np.where(e > g.break_strain)[0]]; o += len(y.X)
                gl, gh = M['gauge']; frs = [round(float((0.5*(Pb[i, ax] + Pb[i + 1, ax]) - gl)/(gh - gl)), 3) for i in locs]
                rec['first_break'] = dict(grip_strain=eg, segments=len(locs), gauge_frac=frs[:20], course=[int(cid[i]) for i in locs[:20]])
        for _ in range(g.cut_rounds):
            c = cut_over(sim, g.break_strain, g.cut_rule)
            if not c: break
            if getattr(sim, 'fric_frame', None) is not None and not getattr(sim, '_ff_note', False): print('note: a yarn was cut: the vertex set changed, so the friction anchors are GLOBAL from here on', flush=True); sim._ff_note = True
            nstep += c; E, conv, stl = solve()
        F, Fimb = force(); nbal = 0
        while g.balance_tol > 0 and abs(Fimb) > g.balance_tol*abs(F) + g.balance_floor and nbal < g.balance_max:          # not at rest yet: the slow interior mode (6.18)
            E, conv, stl = solve(); nbal += 1; F, Fimb = force()
            if emax() > g.break_strain: break          # a yarn went over while settling: the next step's cut pass handles it
        bal = abs(Fimb) <= g.balance_tol*abs(F) + g.balance_floor
        nb += nstep; Fmax = max(Fmax, F, (pre or {}).get('force_N_precut', 0.0)); P = getP()
        ts = tape_strains(tape_measure(P, ax, M), m0); el, et = ts['eps_long'], ts['eps_trans']
        rows.append(dict(eps_grip=eg, **ts, nu=(-et/el if np.isfinite(el) and np.isfinite(et) and abs(el) > 1e-9 else None), force_N=F, force_imbalance_N=Fimb, max_yarn_strain=emax(), max_tie_strain=sv.tie_strain_max(sim), breaks=nb, breaks_step=nstep, energy=E, converged=conv, stalled=stl, balanced=bal, balance_solves=nbal, crossings=sim.crossings, closest_over_2R=sv.min_axis_distance(sim)/(2*R), **edge_load(), **(pre or {})))          # closest: yarns pressed into each other (core 0.69) would show here
        print('grip %.3f: tape eps_long %.4f eps_trans %+.4f nu %s (height range %.2f mm), force %.4g N (imbalance %.3g), largest yarn strain %.2f %% (ties %.2f %%), breaks %d (+%d), E %.6g, converged %s, stalled %s, balanced %s after %d extra solves, pass-throughs %d, t %.0f s' % (
            eg, el, et, ('%+.3f' % rows[-1]['nu']) if rows[-1]['nu'] is not None else '-', ts['z_range'], F, Fimb, 100*rows[-1]['max_yarn_strain'], 100*rows[-1]['max_tie_strain'], nb, nstep, E, conv, stl, bal, nbal, sim.crossings, time.time() - T0), flush=True)
        save_axis(eg); save()
        checkpoint('steps', rows=rows, rec=rec, lo0=lo0, Lg=Lg, m0=m0, hi=hi, eg=eg, nb=nb, Fmax=Fmax)
        if g.probe_every and (len(rows) - 1) % g.probe_every == 0: run_probe(eg, m0, Lg)          # after the checkpoint: a probe never changes the state
        i1 = next((i for i, r in enumerate(rows) if r.get('breaks')), len(rows)); Fpost = max([float(r['force_N']) for r in rows[max(i1 - 1, 0):]] or [0.0])          # S6 18 Dec (K): the tear rule counts the peak from the last step before the first yarn break on, so a jaw-jam spike earlier cannot end the pull early
        if nb and F < g.tear_frac*Fpost: rec['torn_at_grip_strain'] = eg; checkpoint('steps', rows=rows, rec=rec, lo0=lo0, Lg=Lg, m0=m0, hi=hi, eg=eg, nb=nb, Fmax=Fmax); print('TORN at grip strain %.3f: force %.4g N < %.0f %% of the peak %.4g N, %d yarn breaks' % (eg, F, 100*g.tear_frac, Fpost, nb), flush=True); break
        if g.max_force and F - float(rows[0]['force_N']) > g.max_force: rec['stopped_at_force_N'] = F; print('STOPPED at grip strain %.3f: force %.4g N above step 0 passes --max-force %g' % (eg, F - float(rows[0]['force_N']), g.max_force), flush=True); break
        if g.stop_at_break and nb and rec.get('torn_at_grip_strain') is None: rec['stopped_at_first_break'] = eg; print('STOPPED after the first yarn break (grip strain %.3f, --stop-at-break)' % eg, flush=True); break
    rec['peak_force_N'] = Fmax; rec['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save()

if __name__ == '__main__':
    main()
