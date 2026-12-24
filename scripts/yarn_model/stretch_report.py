#!/usr/bin/env python3
"""stretch_report.py - strain maps and the Poisson's ratio curve of a stretch test (stretch_test.py output) as PNG images (Pillow; the venv has no matplotlib). 2026-12-08, task 13.
Local strain: the gauge (between the grips) is cut into cells of --cell stitches x --cell courses in the step-0 state (grips on, no pull). In each cell the in-plane affine map from step 0 to the
pulled state is fitted to the yarn axis points (least squares); the stretch of the material lines along the wales and the courses gives eps_long and eps_trans. In-plane = the fabric seen from
above, as the phone video + Tracker measurement of data/pattern1_npr saw it. Local nu = -eps_trans / eps_long. The whole-fabric nu is stretch_test's (marker bands, as tape marks).
Singal protocol (Singal et al. 2024, Nat. Commun., Supp. Table 12 p. 43 and Methods: clamp-mark strain, pins at the narrowest waist, linear fit to 30 N): nu_singal_fit in report_summary.json, eps_trans_waist / nu_waist in nu_protocols.csv.
Usage: python stretch_report.py <stretch folder> [--benchmark data/benchmarks/<curve>.csv ...] [--measured data/pattern1_npr/data.csv] [--cell 2]
Writes into the folder: stretch_cells.csv, graphs_vs_force.png (K's three graphs: nu, longitudinal and transverse strain against the grip force, 0 to the first break), nu_curve.png (nu, transverse strain, grip force to rupture with the yarn breaks), map_grip<strain>.png (eps_long | eps_trans | local nu, on the pulled shape), two_phase_uniaxial.csv + report_summary['two_phase'] (S9 21 Dec: unfolding / after-unfolding split by the energy crossover, work-weighted nu per phase)."""
import argparse, csv, glob, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BLUE, RED, GREY = np.array([33, 102, 172]), np.array([178, 24, 43]), (190, 190, 190)

def font(n):
    try: return ImageFont.load_default(size=n)
    except TypeError: return ImageFont.load_default()

def axis(path): return np.loadtxt(path, delimiter=',', skiprows=1)[:, 1:4]

def material_coords(A_now, A_built):
    """MATERIAL coordinates (2026-12-11): for every row of A_now (course, x, y, z) its BUILT (flat) position at the same arc fraction of its course in A_built
    (fab_axis.csv). The yarn barely stretches (~0.05 %) and slides through crossings by ~1 R, so the arc fraction is a material coordinate at the scale of a stitch.
    Returns an (N, 3) array in the row order of A_now."""
    cn = A_now[:, 0].astype(int); cb = A_built[:, 0].astype(int); out = np.full((len(A_now), 3), np.nan)
    for k in np.unique(cn):
        Pn = A_now[cn == k, 1:4]; Pk = A_built[cb == k, 1:4]
        if not len(Pk): continue
        sn = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Pn, axis=0), axis=1))]; sk = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Pk, axis=0), axis=1))]
        f = sn/max(sn[-1], 1e-12)*sk[-1]; out[cn == k] = np.c_[[np.interp(f, sk, Pk[:, j]) for j in range(3)]].T
    return out

def grip_sets(Pb, ax, grip, pitch):
    """(near, far) clamp masks: the points whose BUILT position along the pull lies within grip x pitch of the built ends, i.e. the first / last stitch row(s) of
    the FABRIC wherever the fold carried them. Before 2026-12-11 the same rule was applied to the current (folded) positions: on the folded Pattern 1 strip that
    held only 39 points at each end tip (each end course spans 13 mm along the pull there)."""
    s = Pb[:, ax]; return s <= np.nanmin(s) + grip*pitch, s >= np.nanmax(s) - grip*pitch

def tape_sets(Pb, ax, near, far):
    """The TAPE RECTANGLE, a fixed set of stitches chosen in material (built) coordinates, as tape marks stuck on the fabric (data/pattern1_npr: Tracker followed
    tape marks; the measured tape rectangle is about 1.64 x longer than wide, the middle half of the model strip ~1.7). Gauge = the material length between the
    clamps; width = the material width (2nd-98th percentile). A / B: points within +-5 % of the gauge around 1/4 and 3/4 of it, inside the middle half of the width;
    C / D: points within +-5 % of the width around 1/4 and 3/4 of it, inside the middle half of the gauge. Both pairs stay clear of the clamps AND of the cut
    sides (unravelled ends, edge curl), as tape marks inside the sample do. MID: the middle half of the gauge, full width (the older extent width, kept as a check).
    Index arrays (cuts keep every vertex and its order, so they stay valid)."""
    tr = 1 - ax; free = ~(near | far) & np.isfinite(Pb).all(1); s, t = Pb[:, ax], Pb[:, tr]
    slo, shi = float(s[near].max()), float(s[far].min()); g = shi - slo
    tlo, thi = np.percentile(t[free], [2, 98]); w = thi - tlo
    in_t = (t > tlo + 0.25*w) & (t < tlo + 0.75*w); in_s = (s > slo + 0.25*g) & (s < slo + 0.75*g)
    f = lambda m: np.flatnonzero(free & m)
    return dict(A=f((np.abs(s - (slo + 0.25*g)) < 0.05*g) & in_t), B=f((np.abs(s - (slo + 0.75*g)) < 0.05*g) & in_t),
                C=f((np.abs(t - (tlo + 0.25*w)) < 0.05*w) & in_s), D=f((np.abs(t - (tlo + 0.75*w)) < 0.05*w) & in_s), MID=f(in_s), gauge=(slo, shi))

def pull_fraction(Pb, ax, M, near, far):
    """Share of the far clamp's displacement given to each point in the start guess of a stretch step, from its MATERIAL position along the gauge (0 at the
    near clamp, 1 at the far clamp). 2026-12-11: the guess used the CURRENT position, and on the folded strip a curled clamped end row lies next to free
    points of the next row at the same height: those were jumped 0.31 mm (1.7 R) past the clamped yarn they touch, the contact penalty then stretched one
    segment to 128 % and the test stopped as torn at grip strain 0.10. Material neighbours touch, and their fractions differ by about their material
    distance / gauge, so the guess is smooth everywhere."""
    slo, shi = M['gauge']; fr = np.clip((Pb[:, ax] - slo)/(shi - slo), 0.0, 1.0); fr[near] = 0.0; fr[far] = 1.0
    return fr

def tape_measure(P, ax, M):
    """Plan-view (camera from above, as the measurement) tape length L (centroid B - centroid A along the pull) and width W (centroid D - centroid C across),
    the 3-D width W3 (|centroid D - centroid C|), the extent of MID across (2nd-98th percentile, the older width) and the height range z of MID (folded vs flat)."""
    tr = 1 - ax; nan = float('nan')
    c = lambda k: P[M[k]].mean(0) if len(M[k]) else np.full(3, np.nan)
    A, B, C, D = c('A'), c('B'), c('C'), c('D'); mid = P[M['MID']]
    pct = lambda v: float(np.percentile(v, 98) - np.percentile(v, 2)) if len(v) else nan
    return dict(L=float(B[ax] - A[ax]), W=float(D[tr] - C[tr]), W3=float(np.linalg.norm(D - C)), ext=pct(mid[:, tr]), z=pct(mid[:, 2]))

def tape_strains(m, m0):
    """Engineering strains of the tape rectangle against step 0 (the Tracker data are engineering strains against t = 0)."""
    r = lambda a, b: (a/b - 1.0) if (np.isfinite(a) and np.isfinite(b) and b != 0) else float('nan')
    return dict(eps_long=r(m['L'], m0['L']), eps_trans=r(m['W'], m0['W']), eps_trans_3d=r(m['W3'], m0['W3']), eps_trans_extent=r(m['ext'], m0['ext']), z_range=m['z'])

STEP_RE = re.compile(r'axis_grip([0-9.]+)\.csv$'); PRE_RE = re.compile(r'precut_grip([0-9.]+)\.csv$')

def recompute(f, rec):
    """ONE definition for every run (also runs made before 2026-12-11): the tape-rectangle strains of every saved step (axis_grip*.csv) and every saved
    pre-cut state (precut_grip*.csv), from the saved positions. Material coordinates from material_coords.csv, else from the folder's fab_axis.csv."""
    A0 = np.loadtxt(os.path.join(f, 'axis_grip0.000.csv'), delimiter=',', skiprows=1); mc = os.path.join(f, 'material_coords.csv')
    Pb = np.loadtxt(mc, delimiter=',', skiprows=1)[:, 1:4] if os.path.exists(mc) else material_coords(A0, np.loadtxt(os.path.join(f, 'fab_axis.csv'), delimiter=',', skiprows=1))
    ax = rec['axis']; near, far = grip_sets(Pb, ax, rec.get('grip_rows', 1.0), rec['pitch_long']); M = tape_sets(Pb, ax, near, far); m0 = tape_measure(A0[:, 1:4], ax, M)
    out = dict(steps={}, precut={}, m0=m0, counts={k: int(len(v)) for k, v in M.items() if k != 'gauge'})
    for key, rx, pat in (('steps', STEP_RE, 'axis_grip*.csv'), ('precut', PRE_RE, 'precut_grip*.csv')):
        for p in glob.glob(os.path.join(f, pat)):
            mm_ = rx.search(p)
            if not mm_: continue
            P = np.loadtxt(p, delimiter=',', skiprows=1)[:, 1:4]
            if len(P) == len(A0): out[key][round(float(mm_.group(1)), 3)] = tape_strains(tape_measure(P, ax, M), m0)
    return out

def cells(P0, P, ax, tr, lo, hi, pl, pt, min_pts=6):
    """Cells of pl x pt (step-0 units) between lo and hi along the stretch axis: dicts with i, j, corners (4 x 2, pulled, (long, trans)), el, et."""
    a0, a = P0[:, [ax, tr]], P[:, [ax, tr]]; m = (a0[:, 0] > lo) & (a0[:, 0] < hi); t0 = a0[m, 1].min()
    il = np.floor((a0[:, 0] - lo)/pl).astype(int); it = np.floor((a0[:, 1] - t0)/pt).astype(int); out = []
    for i, j in sorted(set(zip(il[m], it[m]))):
        k = m & (il == i) & (it == j)
        if k.sum() < min_pts: continue
        sv = np.linalg.svd(a0[k] - a0[k].mean(0), compute_uv=False)/np.sqrt(k.sum())
        if sv[1] < 0.1*min(pl, pt): continue          # points nearly on one line: the 2-D map is not determined
        M = np.linalg.lstsq(np.c_[a0[k], np.ones(k.sum())], a[k], rcond=None)[0]; F = M[:2].T
        c0 = np.array([lo + (i + 0.5)*pl, t0 + (j + 0.5)*pt]); corners = np.c_[c0 + 0.5*np.array([[-pl, -pt], [pl, -pt], [pl, pt], [-pl, pt]]), np.ones(4)] @ M
        out.append(dict(i=int(i), j=int(j), corners=corners, el=float(F[0, 0] - 1), et=float(F[1, 1] - 1)))          # 2026-12-12: plan-view components along the fixed axes, as the tape rectangle (the column norm = line stretch counted shear as widening: c1 57 % vs 29 % of cells 'widening')
    return out

def colour(v, vmax):
    if v is None or not np.isfinite(v): return GREY
    t = float(np.clip(v/vmax, -1, 1)) if vmax > 0 else 0.0; c = (BLUE if t < 0 else RED)*abs(t) + 255*(1 - abs(t)); return tuple(int(x) for x in c)

def draw_map(cs, eg, path, note):
    """Three panels (eps_long, eps_trans, local nu) on the pulled cell shapes; long axis upwards."""
    pts = np.vstack([c['corners'] for c in cs]); lmin, lmax = pts[:, 0].min(), pts[:, 0].max(); tmin, tmax = pts[:, 1].min(), pts[:, 1].max()
    H = 640; s = H/(lmax - lmin); Wp = int((tmax - tmin)*s) + 1; pad, top, bar = 30, 70, 60
    img = Image.new('RGB', (3*Wp + 4*pad, top + H + bar + 30), 'white'); d = ImageDraw.Draw(img)
    el = np.array([c['el'] for c in cs]); et = np.array([c['et'] for c in cs]); nu = np.where(np.abs(el) > 0.01, -et/np.where(el == 0, 1, el), np.nan)
    v1 = max(float(np.percentile(np.abs(el), 98)), 1e-6); v2 = max(float(np.percentile(np.abs(et), 98)), 1e-6)
    panels = [('wale strain (along the pull)', el, v1, '%+.2f'), ('course strain (across)', et, v2, '%+.2f'), ('local Poisson\'s ratio', nu, 2.0, '%+.1f')]
    d.text((pad, 8), 'grip strain %.2f   %s' % (eg, note), fill='black', font=font(18))
    for p, (title, vals, vmax, fmt) in enumerate(panels):
        x0 = pad + p*(Wp + pad); d.text((x0, 40), title, fill='black', font=font(16))
        for c, v in zip(cs, vals):
            q = [(x0 + (t - tmin)*s, top + (lmax - l)*s) for l, t in c['corners']]; d.polygon(q, fill=colour(v, vmax), outline=(120, 120, 120))
        y = top + H + 15
        for k in range(101): d.rectangle([x0 + k*Wp/101, y, x0 + (k + 1)*Wp/101, y + 14], fill=colour((k/50 - 1)*vmax, vmax))
        d.text((x0, y + 18), fmt % -vmax, fill='black', font=font(13)); d.text((x0 + Wp/2 - 8, y + 18), '0', fill='black', font=font(13)); d.text((x0 + Wp - 40, y + 18), fmt % vmax, fill='black', font=font(13))
    d.text((pad + 2*(Wp + pad), top + H + 50), 'grey: wale strain below 1 %', fill=(90, 90, 90), font=font(12))
    img.save(path)

def chart(d, box, series, xl, yl, title):
    """Line / dot chart in box (x0, y0, x1, y1); series = [(xs, ys, rgb, 'line'|'dot', label)]."""
    x0, y0, x1, y1 = box; xs = np.concatenate([s[0] for s in series]); ys = np.concatenate([s[1] for s in series]); ok = np.isfinite(xs) & np.isfinite(ys)
    xa, xb = min(0.0, float(xs[ok].min())*1.05), max(float(xs[ok].max()), 0.1)*1.05;          # x may start below 0 (review 2026-12-11: step 0's grip force is slightly negative)
    ya, yb = min(float(ys[ok].min()), 0.0), max(float(ys[ok].max()), 0.0); m = 0.08*(yb - ya or 1); ya, yb = ya - m, yb + m
    X = lambda v: x0 + (v - xa)/(xb - xa)*(x1 - x0); Y = lambda v: y1 - (v - ya)/(yb - ya)*(y1 - y0)
    d.rectangle(box, outline='black'); d.text((x0, y0 - 24), title, fill='black', font=font(16))
    dig = lambda span: int(min(6, max(2, np.ceil(-np.log10(max(span, 1e-12))) + 2)))          # enough decimals for small strains / forces (0.001 was printed +0.00)
    fx, fy = '%%.%df' % dig(xb - xa), '%%+.%df' % dig(yb - ya)
    for v in np.linspace(xa, xb, 6): d.line([(X(v), y1), (X(v), y1 + 5)], fill='black'); d.text((X(v) - 14, y1 + 8), fx % v, fill='black', font=font(12))
    for v in np.linspace(ya, yb, 6): d.line([(x0 - 5, Y(v)), (x0, Y(v))], fill='black'); d.text((x0 - 58, Y(v) - 7), fy % v, fill='black', font=font(12))
    if ya < 0 < yb: d.line([(x0, Y(0)), (x1, Y(0))], fill=(200, 200, 200))
    d.text(((x0 + x1)/2 - 60, y1 + 26), xl, fill='black', font=font(14))          # the y quantity is in the title (yl kept for the call sites)
    for n, (sx, sy, rgb, kind, label) in enumerate(series):
        k = np.isfinite(sx) & np.isfinite(sy); P = [(X(a), Y(b)) for a, b in zip(sx[k], sy[k])]
        if kind == 'line' and len(P) > 1: d.line(P, fill=rgb, width=3)
        for q in P: r = 4 if kind == 'line' else 2; d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=rgb)
        d.text((x0 + (n % 2)*(x1 - x0)//2, y1 + 42 + 16*(n//2)), label, fill=rgb, font=font(13))          # legend BELOW the axis label, two columns (2026-12-12: inside the box it covered the benchmark points and ran off the right edge)

def break_point(rows, b1, eb):
    """The state AT the first yarn break: linear interpolation in the largest yarn strain between the last step before the break (largest strain < eb) and the
    pre-cut state of the break step (largest strain > eb), to the breaking strain eb; quantities force_N, eps_long, eps_trans (and the other tape strains).
    Returns (dict, how). Older runs: the pre-cut values as recorded (no interpolation), or the post-cut break row."""
    prev, r = rows[b1 - 1], rows[b1]; keys = ('force_N', 'eps_long', 'eps_trans', 'eps_trans_3d', 'eps_trans_extent', 'z_range')
    if r.get('force_N_precut') is not None and r.get('max_yarn_strain_precut') is not None and prev.get('max_yarn_strain') is not None:
        e0, e1 = float(prev['max_yarn_strain']), float(r['max_yarn_strain_precut']); phi = float(np.clip((eb - e0)/(e1 - e0), 0.0, 1.0)) if e1 > e0 else 1.0
        out = {k: (prev[k] + phi*(r[k + '_precut'] - prev[k])) if (prev.get(k) is not None and r.get(k + '_precut') is not None) else float('nan') for k in keys}
        out.update(eps_grip=prev['eps_grip'] + phi*(r['eps_grip'] - prev['eps_grip']), max_yarn_strain=eb, phi=phi)
        return out, 'interpolated to the breaking strain %.3f between grip %.3f (largest yarn strain %.4f) and the pre-cut state of grip %.3f (%.4f)' % (eb, prev['eps_grip'], e0, r['eps_grip'], e1)
    if r.get('force_N_precut') is not None:
        out = {k: r.get(k + '_precut', float('nan')) for k in keys}; out.update(eps_grip=r['eps_grip'], max_yarn_strain=r.get('max_yarn_strain'))
        return out, 'pre-cut state of the break step (older run: not interpolated)'
    out = {k: r.get(k, float('nan')) for k in keys}; out.update(eps_grip=r['eps_grip'], max_yarn_strain=r.get('max_yarn_strain'))
    return out, 'post-cut break step (older run: the force is after the cut)'

def waist_profile(P, Pb, ax, tr, nb=12):
    """WAIST (session 2, K: the jaws open the ends flat and the body takes a waist that pops out when pulled): the piece cut into nb material bands along
    the pull (built position); in each band the plan-view width across the pull (2nd to 98th percentile of the across coordinate, so a stray end does
    not count). Returns (band centre as a fraction 0 .. 1 of the material length, width mm)."""
    a, b = Pb[:, ax].min(), Pb[:, ax].max(); k = np.clip(((Pb[:, ax] - a)/(b - a)*nb).astype(int), 0, nb - 1)
    w = np.array([np.subtract(*np.percentile(P[k == i, tr], [98, 2])) if (k == i).sum() > 4 else np.nan for i in range(nb)])
    return (np.arange(nb) + 0.5)/nb, w

# Singal protocol (Singal et al. 2024, Nat. Commun., Supp. Table 12 p. 43 and Methods: clamp-mark strain, pins at the narrowest waist, linear fit to 30 N).
SINGAL_BAND_RANGE = (0.2, 0.8)          # UNSOURCED: material positions (0 = near jaw, 1 = far jaw) searched for the narrowest waist; keeps the bands touching the jaws out
SINGAL_F_CAP_N, SINGAL_STITCHES = 30.0, 31          # Singal: 30 N on a sample 31 stitches wide; scaling the cap in proportion to the model's width in stitches is UNSOURCED

def singal_fit(eps_L, eps_T, force, F_cap):
    """Singal et al. 2024 (Nat. Commun., Supp. Table 12 p. 43 and Methods): nu = -slope of the least-squares line eps_T = a + b eps_L over the points with force <= F_cap
    (None = no cap). Returns (nu, n_points, (eps_L min, eps_L max)) or None when fewer than 2 finite points (or no spread of eps_L) remain."""
    L, T, F = (np.asarray(v, float) for v in (eps_L, eps_T, force))
    m = np.isfinite(L) & np.isfinite(T) & (np.isfinite(F) & (F <= F_cap) if F_cap is not None else True)
    if m.sum() < 2 or np.ptp(L[m]) < 1e-12: return None
    return float(-np.polyfit(L[m], T[m], 1)[0]), int(m.sum()), (float(L[m].min()), float(L[m].max()))

def until_cap(force, F_cap, i0, i1):
    """End index of the steps i0 .. i1 - 1 up to the FIRST one past F_cap (i1 when none is, or without a cap). S10 22 Dec: Singal pulls 'until reaching its maximum force (30 N)' (Nat. Commun. 2024,
    arXiv:2302.13467v2 p. 17), so nothing after the first crossing is in the paper's data; the fit took later steps too when the force dipped below the cap again."""
    return next((i for i in range(i0, i1) if F_cap and np.isfinite(force[i]) and force[i] > F_cap), i1)

def tester_gauge(rec):
    """(gauge a tester measures between the jaws' inner edges (mm), how). S10 22 Dec: jaw centroid distance minus the grip depth (half a depth per jaw), which IS the distance between the inner edges of a flat
    clamped piece. Before: the smallest distance between any two clamped points (gauge_inner_mm), which a curled piece makes meaningless (garter wale m3: 0.23 mm of 8.8, so every clamp strain was 38 x too large)."""
    gj, gi = rec.get('gauge_jaws_mm'), rec.get('gauge_inner_mm'); d = (rec.get('grip_rows') or 0)*(rec.get('pitch_long') or 0)
    if gj and d and gj > 1.5*d: return gj - d, 'jaw centroids minus the grip depth'
    return (gi, 'nearest clamped points (older rule)') if (gj and gi and gi > 0) else (gj, 'jaw centroids')

def work_nu(eps_L, eps_T, force, upto_frac=1.0):
    """K S8 20 Dec OVERALL AUXETICITY of a UNIAXIAL pull, derivative-free (ghost G 20 Dec): with dW = F d eps_L and the tangent nu_t = -d eps_T / d eps_L,
    nu_W = (1 / W) integral nu_t dW = - integral F d eps_T / integral F d eps_L EXACTLY (trapezoids on the logged points: no tangent, no smoothing; at constant F it is
    the end secant, for a linear sheet it is nu). upto_frac < 1 keeps only the segments whose cumulative work is <= upto_frac x the total (robustness to the near-break
    steps, where the force, and so the weight, is largest). Returns (nu_W, work integral in N x strain) or (None, 0.0)."""
    L, T, F = (np.asarray(v, float) for v in (eps_L, eps_T, force)); m = np.isfinite(L) & np.isfinite(T) & np.isfinite(F); L, T, F = L[m], T[m], F[m]
    if len(L) < 2: return None, 0.0
    Fm = 0.5*(F[1:] + F[:-1]); wx, wy = Fm*np.diff(L), Fm*np.diff(T); cw = np.cumsum(wx)
    k = cw <= upto_frac*cw[-1] + 1e-15 if upto_frac < 1 else np.ones(len(wx), bool)
    W = float(wx[k].sum()); return (-float(wy[k].sum())/W, W) if W > 0 else (None, 0.0)

def singal_widths(f, files, ax, tr, nb=12):
    """Narrowest-waist width (mm) of every saved step: min over the bands of waist_profile whose centre lies in SINGAL_BAND_RANGE. Material coordinates from
    material_coords.csv, else from the fab_axis.csv fallback. Returns ({grip strain: width}, None) or (None, reason)."""
    mc = os.path.join(f, 'material_coords.csv'); fa = [q for q in (os.path.join(f, 'fab_axis.csv'),) if os.path.exists(q)]
    if not os.path.exists(mc) and not fa: return None, 'no material_coords.csv / fab_axis.csv'
    try:
        P0 = np.loadtxt(os.path.join(f, 'axis_grip0.000.csv'), delimiter=',', skiprows=1)
        Pb = np.loadtxt(mc, delimiter=',', skiprows=1)[:, 1:4] if os.path.exists(mc) else material_coords(P0, np.loadtxt(fa[0], delimiter=',', skiprows=1))
        out = {}
        for p in files:
            Pk = axis(p)
            if len(Pk) != len(Pb): continue          # yarn cut: the point set changed
            sx, wy = waist_profile(Pk, Pb, ax, tr, nb); sel = (sx >= SINGAL_BAND_RANGE[0]) & (sx <= SINGAL_BAND_RANGE[1]) & np.isfinite(wy)
            if sel.any(): out[round(float(STEP_RE.search(p).group(1)), 3)] = float(wy[sel].min())
        return out, None
    except Exception as e: return None, str(e)

# CENTRE-LINE protocol (S6 18 Dec, K's pull-method check): Singal 2024 SI p. 19 (pins near the waist, clamp marks), p. 38 (nu_yx from the x = course pulls, nu_xy
# from the y = wale pulls, linear fits); Poincloux 2018 (stitch centres tracked; zero strain where the force becomes repeatable).
FIRST_LOAD_FRAC = 0.01          # UNSOURCED: zero strain at the first step whose tared force exceeds 1 % of the (scaled) 30 N fit cap

def centre_line_widths(f, files, ax, tr, pitch):
    """Width across the pull between the CENTRE LINES of the second stitch line in from each side, averaged over the middle third of the piece along the pull
    (built position): the outer lines and the rows next to each clamp are left out. Lines parallel to the pull: courses (course pull; by course id) or wales (wale pull;
    built across-position / pitch). Returns ({grip strain: width mm}, None) or (None, reason)."""
    try:
        A0 = np.loadtxt(os.path.join(f, 'axis_grip0.000.csv'), delimiter=',', skiprows=1); mc = os.path.join(f, 'material_coords.csv')
        Pb = np.loadtxt(mc, delimiter=',', skiprows=1)[:, 1:4] if os.path.exists(mc) else material_coords(A0, np.loadtxt(os.path.join(f, 'fab_axis.csv'), delimiter=',', skiprows=1))
        a, b = np.nanmin(Pb[:, ax]), np.nanmax(Pb[:, ax]); mid = (Pb[:, ax] >= a + (b - a)/3) & (Pb[:, ax] <= a + 2*(b - a)/3)
        if ax == 0: line = np.searchsorted(np.unique(A0[:, 0]), A0[:, 0])          # course pull: lines = courses
        else: d_ = Pb[:, tr] - np.nanmin(Pb[:, tr]); line = np.minimum(np.floor(d_/pitch + 1e-9).astype(int), max(int(round(float(np.nanmax(d_))/pitch)), 1) - 1)          # wale pull: lines = wale columns (S10b: the points ON the far edge belong to the last column; as a column of their own they made the outermost stitches the 'second line in')
        n = int(line.max()); lo_, hi_ = mid & (line == 1), mid & (line == n - 1)
        if n < 3 or lo_.sum() < 2 or hi_.sum() < 2: return None, 'fewer than 4 stitch lines across'
        out = {}
        for p in files:
            Pk = axis(p)
            if len(Pk) != len(Pb): continue          # yarn cut: the point set changed
            out[round(float(STEP_RE.search(p).group(1)), 3)] = float(abs(Pk[hi_, tr].mean() - Pk[lo_, tr].mean()))
        return out, None
    except Exception as e: return None, str(e)

def read_curve(bf):
    """A published curve file (CSV: strain, nu; comment lines start with #) as an (n, 2) array."""
    return np.array([[float(v) for v in ln.split(',')[:2]] for ln in open(bf) if ln.strip() and not ln.lstrip().startswith(('#', 'eps'))], float).reshape(-1, 2)

def singal_score(B, xs, ys):
    """RMS and mean (model - paper) of the model's secant nu (ys at strain xs, zero strain excluded) over the paper's points B (strain, nu) inside the model's strain
    range. Returns dict(rms, bias, points, strain_range) or None when the ranges do not overlap."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); kk = np.isfinite(xs) & np.isfinite(ys) & (xs > 0); xs, ys = xs[kk], ys[kk]; o = np.argsort(xs); xs, ys = xs[o], ys[o]
    inr = (B[:, 0] >= xs[0]) & (B[:, 0] <= xs[-1]) if len(xs) > 1 else np.zeros(len(B), bool)
    if not inr.any(): return None
    d = np.interp(B[inr, 0], xs, ys) - B[inr, 1]
    return dict(rms=float(np.sqrt(np.mean(d**2))), bias=float(np.mean(d)), points=int(inr.sum()), strain_range=[float(B[inr, 0].min()), float(B[inr, 0].max())])

def paper_two_phase(bf):
    """Singal's curve split at ITS OWN force knee (two_phase.knee on the paper's force vs strain, as the model; K S9 21 Dec): eps_T = -nu eps_L from the binned secant nu,
    a zero point added; phase 1 work-nu from 0 to the knee, phase 2 work-nu with both strains re-zeroed at the knee (finite strain). None when fewer than 6 points."""
    R = np.array([[float(v) for v in ln.split(',')[:3]] for ln in open(bf) if ln.strip() and not ln.lstrip().startswith(('#', 'eps'))], float).reshape(-1, 3)
    if len(R) < 6: return None
    eb = _two_phase_mod().knee(R[:, 0], R[:, 2])
    if eb is None: return None
    L, T, F = np.r_[0.0, R[:, 0]], np.r_[0.0, -R[:, 1]*R[:, 0]], np.r_[0.0, R[:, 2]]; k = int(np.searchsorted(L, eb))
    tb, fb = float(np.interp(eb, L, T)), float(np.interp(eb, L, F)); rz = lambda e, e0: (1.0 + e)/(1.0 + e0) - 1.0
    L1, T1, F1 = np.r_[L[:k], eb], np.r_[T[:k], tb], np.r_[F[:k], fb]; L2, T2, F2 = np.r_[0.0, rz(L[k:], eb)], np.r_[0.0, rz(T[k:], tb)], np.r_[fb, F[k:]]
    return dict(knee_strain=float(eb), knee_force_N=fb, nu_phase1_work=work_nu(L1, T1, F1)[0], nu_phase2_work=work_nu(L2, T2, F2)[0])

def _two_phase_mod():
    """scripts/tools/two_phase.py (imported late: it imports fold_poisson, which imports this module)."""
    import sys; d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')
    if d not in sys.path: sys.path.append(d)
    import two_phase as TP; return TP

def uniaxial_two_phase(s, Ft, S, egg, etw, Fcap):
    """S9 21 Dec (K): TWO-PHASE split of a UNIAXIAL pull from the curled relaxed piece: PHASE 1 = UNFOLDING (curl and folds open, little force), PHASE 2 = AFTER UNFOLDING
    (loops locked, steep force to the first yarn break). The boundary is the energy crossover of two_phase.boundary (Ding et al. 2023, arXiv:2307.12360: the first step in
    which more than half of the step's external work is stored as yarn STRETCHING energy, and stays so for two more steps, interpolated inside the step; the force knee is
    reported as the cross-check). Inputs per step before the first break: s grip displacement (mm), Ft tared force (N), S stretching energy (N mm), egg / etw Singal
    clamp / narrowest-waist strains against step 0. External work W = trapezoid of Ft over s (N mm). Phase 1 strains are zeroed at step 0, phase 2 strains are RE-ZEROED at
    the boundary (finite strain: (1 + e) / (1 + e_b) - 1). Returns a dict; k is None when the stretching share never crosses ('no boundary': the force knee is only an estimate)."""
    TP = _two_phase_mod(); s, Ft, S, egg, etw = (np.asarray(v, float) for v in (s, Ft, S, egg, etw))
    W = np.r_[0.0, np.cumsum(0.5*(Ft[1:] + Ft[:-1])*np.diff(s))]; dW = np.diff(W)
    share = np.r_[np.nan, np.diff(S)/np.where(dW > 1e-12, dW, np.nan)]          # share of each step's external work stored as stretching energy (0 at step 0)
    B, _ = TP.boundary([dict(step=i, s_mm=s[i], work_J=W[i]/1000, e_stretch=S[i], force_N=Ft[i], breaks=0) for i in range(len(s))])
    rz = lambda e, e0: (1.0 + np.asarray(e, float))/(1.0 + e0) - 1.0; L0, T0 = rz(egg, egg[0]), rz(etw, etw[0])
    out = dict(k=None, share=share, W=W, estimates=(B or {}).get('estimates', {}), nu_overall_work=work_nu(L0, T0, Ft)[0], eps_long_from0=L0, eps_trans_from0=T0)
    # K S9 21 Dec 07:40: "when work done (per distance) increases steeply, that is the next phase: removing folds and curls is easy, so the work stays small" -> the PRIMARY
    # boundary is the knee of the work rate = the force knee (two_phase.knee, continuous two-segment fit of force vs traverse); the energy crossover is the cross-check.
    est = (B or {}).get('estimates', {}); kn = est.get('force_knee'); sb, meth = (kn['s'], 'force_knee') if kn else ((B['s'], 'energy') if (B and B['method'] == 'energy') else (None, None))
    if sb is None: return out
    k = int(np.clip(np.searchsorted(s, sb), 1, len(s) - 1)); t = float(np.clip((sb - s[k - 1])/max(s[k] - s[k - 1], 1e-12), 0, 1)); out['method'] = meth
    B = dict(s=float(sb), estimates=est); lerp = lambda a: float(a[k - 1] + t*(a[k] - a[k - 1])); eb, tb, Fb, Wb = lerp(egg), lerp(etw), lerp(Ft), lerp(W)
    L1, T1, F1 = np.r_[L0[:k], rz(eb, egg[0])], np.r_[T0[:k], rz(tb, etw[0])], np.r_[Ft[:k], Fb]
    L2, T2, F2 = np.r_[0.0, rz(egg[k:], eb)], np.r_[0.0, rz(etw[k:], tb)], np.r_[Fb, Ft[k:]]
    out.update(k=k, frac=t, s_mm=B['s'], eps_grip_tester=eb, eps_trans_waist=tb, force_N=Fb, work_to_boundary_Nmm=Wb, work_phase2_Nmm=float(W[-1] - Wb), estimates=B['estimates'],
               work_share_phase1=float(Wb/W[-1]) if W[-1] > 0 else None, nu_phase1_work=work_nu(L1, T1, F1)[0], nu_phase1_secant=float(-T1[-1]/L1[-1]) if abs(L1[-1]) > 1e-9 and np.isfinite(T1[-1]) else None,
               nu_phase2_work=work_nu(L2, T2, F2)[0], nu_phase2_fit=singal_fit(L2, T2, F2, Fcap), eps_long_after=L2[1:], eps_trans_after=T2[1:])
    # GHOST H 21 Dec (AUDIT A37): reliability of the phase comparison. Phase 2 is the near-jammed regime (small longitudinal increments at high force), where the
    # work-weighted nu with strains re-zeroed at the knee is ill-conditioned (copies: 3.03, -4.52; curled vs flat start of one cell 0.43 vs 1.09). And the knee of a
    # two-segment fit moves with the END of the data: the model runs to the first break, Singal's runs stop at 30 N on 31 stitches (Fcap here), so the knee is
    # also given on the model's data truncated at Fcap (the paper's window). ILL_SPAN 0.02 and |nu| > 1 are UNSOURCED screening values.
    n2 = int(len(L2) - 1); span2 = float(L2[-1]) if len(L2) > 1 and np.isfinite(L2[-1]) else None; nu2 = out.get('nu_phase2_work')
    mcap = (Ft <= Fcap) if Fcap else np.ones(len(Ft), bool); kc_ = TP.knee(s[mcap], Ft[mcap]) if mcap.sum() >= 6 else None
    out.update(phase2_points=n2, phase2_points_under_cap=int((F2[1:] <= Fcap).sum()) if Fcap else n2, phase2_eps_long_span=span2,
               phase2_ill_conditioned=bool(span2 is None or span2 < 0.02 or (nu2 is not None and abs(nu2) > 1.0)),
               knee_s_mm_capped=kc_, knee_eps_grip_tester_capped=(float(np.interp(kc_, s, egg)) if kc_ is not None else None))
    return out

def stretch_energy_series(f, rec, mj, files, rows):
    """Yarn STRETCHING energy (N mm) of each saved step from the saved axis points: E_s = sum EA/2 (l - l0)^2 / l0 over the course yarns' segments, as relax_solver._energy
    (Hooke; EA = E pi R_section^2 with the run's E (stretch_summary 'E') and yarn_defaults.section_radius; rest lengths relaxed_l0.csv, fixed during a pull). Turn yarns and
    ties are not in the axis files (a --no-turns pull has none). Returns (energies, EA)."""
    import yarn_defaults as YD
    EA = float(rec['E'])*np.pi*YD.section_radius(mj)**2; L = np.loadtxt(os.path.join(f, 'relaxed_l0.csv'), delimiter=',', skiprows=1); fmap = {round(float(STEP_RE.search(p).group(1)), 3): p for p in files}; out = []
    for r in rows:
        P = np.loadtxt(fmap[round(float(r['eps_grip']), 3)], delimiter=',', skiprows=1); same = P[1:, 0] == P[:-1, 0]
        if same.sum() != len(L) or not np.array_equal(P[:-1, 0][same], L[:, 0]): raise ValueError('axis points of grip %s do not match relaxed_l0.csv (%d segments vs %d)' % (r['eps_grip'], same.sum(), len(L)))
        l = np.linalg.norm(np.diff(P[:, 1:4], axis=0), axis=1)[same]; out.append(float(0.5*EA*np.sum((l - L[:, 2])**2/L[:, 2])))
    return np.array(out), EA

def looped_share(P, crs, free, stitches):
    """Share (0 .. 1) of the stitches between the clamps still looped into the next course (S10 22 Dec): plan-view crossings of neighbouring courses, 4 per stitch as knitted and at
    least 2 while the loops hold each other. P (n, 3), crs = course ids, free = points between the clamps, stitches = per course. Curl, and 4 crossings where 2 suffice, only add: a loss is understated, never overstated."""
    ids = np.unique(crs); fr = {c: float(free[crs == c].mean()) for c in ids}; have = need = 0.0; o = lambda p, q, r: (q[..., 0] - p[..., 0])*(r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1])*(r[..., 0] - p[..., 0])
    for c, d in zip(ids[:-1], ids[1:]):
        if min(fr[c], fr[d]) < 0.5: continue          # a course held by a clamp
        A, B = P[(crs == c) & free, :2], P[(crs == d) & free, :2]; a, b, u, v = A[:-1, None], A[1:, None], B[None, :-1], B[None, 1:]; n = 2*stitches*min(fr[c], fr[d])
        have += min(float(((o(a, b, u)*o(a, b, v) < 0) & (o(u, v, a)*o(u, v, b) < 0)).sum()), n); need += n
    return have/need if need else float('nan')

def main():
    A = argparse.ArgumentParser(description=__doc__.split('\n')[0]); A.add_argument('folder')
    A.add_argument('--measured', default=None, help='own measured curve of K (data/pattern1_npr/data.csv), overlaid only when given: K 2026-12-12 dropped it as a target ("incredibly crude")'); A.add_argument('--benchmark', action='append', default=[], help='published curve to overlay (CSV: eps_long, nu; comment lines start with #; the label is the file name); e.g. data/benchmarks/hu2011_fig2d_course.csv (graph estimates)'); A.add_argument('--cell', type=float, default=2.0); A.add_argument('--map-every', type=float, default=0.05, help='grip strain between strain maps (the last step always gets one)')
    g = A.parse_args(); f = g.folder; rec = json.load(open(os.path.join(f, 'stretch_summary.json')))
    ax = rec['axis']; tr = 1 - ax; lo, hi = rec['grip_lo'], rec['grip_hi']; pl, pt = g.cell*rec['pitch_long'], g.cell*rec['pitch_trans']
    P0 = axis(os.path.join(f, 'axis_grip0.000.csv')); rows_out = []
    files = sorted((p for p in glob.glob(os.path.join(f, 'axis_grip*.csv')) if STEP_RE.search(p)), key=lambda p: float(STEP_RE.search(p).group(1)))
    for p in files:
        eg = float(STEP_RE.search(p).group(1))
        if eg == 0 or (abs(eg/g.map_every - round(eg/g.map_every)) > 1e-6 and p != files[-1]): continue          # maps every --map-every of grip strain, and the last step
        cs = cells(P0, axis(p), ax, tr, lo, hi, pl, pt)
        draw_map(cs, eg, os.path.join(f, 'map_grip%.3f.png' % eg), '(%s, cells %g x %g stitches, strains against step 0)' % (rec['direction'], g.cell, g.cell))
        rows_out += [dict(eps_grip=eg, i=c['i'], j=c['j'], eps_long=c['el'], eps_trans=c['et']) for c in cs]
    if rows_out:
        with open(os.path.join(f, 'stretch_cells.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(rows_out[0])); w.writeheader(); w.writerows(rows_out)
    # strains: ONE definition for every run, the material tape rectangle, recomputed from the saved positions (stretch_test writes the same values online)
    notes = []
    if rec.get('grips') != 'material': notes.append('WARNING: this run held the piece by its extreme coordinates (before 2026-12-11), not by its end rows: on a folded piece that is not a clamp; strains recomputed, the test itself is not valid')
    tp = recompute(f, rec); rows = [dict(r) for r in rec['rows']]; dev = []
    for r in rows:
        k = round(float(r['eps_grip']), 3); s = tp['steps'].get(k)
        if s is None: r.update(eps_long=float('nan'), eps_trans=float('nan')); continue
        if rec.get('grips') == 'material' and r.get('eps_long') is not None and np.isfinite(r['eps_long']): dev.append(abs(float(r['eps_long']) - s['eps_long']))
        r.update(s); sp = tp['precut'].get(k)
        if sp is not None: r.update({q + '_precut': v for q, v in sp.items()})
    if dev: print('check: tape strains recomputed from the saved positions = the run\'s own values (largest difference %.2g)' % max(dev))
    el_all = np.array([r['eps_long'] for r in rows], float); et_all = np.array([r['eps_trans'] for r in rows], float)
    eg_all = np.array([r['eps_grip'] for r in rows]); F = np.array([r.get('force_N', np.nan) for r in rows], float); brk = np.array([r.get('breaks', 0) for r in rows])
    ok = np.isfinite(el_all) & (np.abs(el_all) > 1e-9)
    series_nu = [(el_all[ok], -et_all[ok]/el_all[ok], (178, 24, 43), 'line', 'model (tape rectangle)')]; series_et = [(el_all[ok], et_all[ok], (178, 24, 43), 'line', 'model')]
    if g.measured and os.path.exists(g.measured):
        Mm = [r for r in csv.DictReader(open(g.measured)) if r.get('usable') == '1']
        ml = np.array([float(r['eps_long']) for r in Mm]); mt = np.array([float(r['eps_trans']) for r in Mm])
        series_nu.append((ml, -mt/ml, (90, 90, 90), 'dot', 'measured (usable rows)')); series_et.append((ml, mt, (90, 90, 90), 'dot', 'measured (usable rows)'))
    cols = [(33, 160, 44), (230, 120, 0), (120, 60, 170), (0, 150, 170), (200, 60, 120)]
    protos = set()
    for i, bf in enumerate(g.benchmark):          # 2026-12-12 (K: published results are the benchmark, as a comparable example; their yarn is NOT ours)
        B = np.array([[float(v) for v in ln.split(',')[:2]] for ln in open(bf) if ln.strip() and not ln.lstrip().startswith(('#', 'eps'))], float).reshape(-1, 2)
        if len(B): series_nu.append((B[:, 0], B[:, 1], cols[i % len(cols)], 'dot', os.path.splitext(os.path.basename(bf))[0] + (' (theory, rigid Miura)' if 'theory' in bf else ' (published, other yarn)')))
        pl = [ln.split(':', 1)[1].split()[0] for ln in open(bf) if ln.startswith('# protocol:')]; protos.add(pl[0] if pl else 'tape')
    # session 2 (K: 'perfect strain, NPR values'): each paper measured differently; the model is also drawn with THAT paper's definitions (Smith, Wootton & Evans
    # 1999: for nonlinear materials nu depends on how strain is defined). tape = central marks both ways (Liu eq. 6-7); grip_marks = axial from the grips, transverse
    # from central marks (Hu, KES); grip_width = axial from the grips, the whole width at mid-gauge (Anas, scale behind the specimen). All engineering, secant vs step 0.
    try:          # the clamp centroids of the COURSES alone: the cast-on / bind-off yarns lie outside the first / last course and shifted the gauge of a wale pull (garter 10.67 instead of 8.80 mm)
        nr_, fr_ = grip_sets(np.loadtxt(os.path.join(f, 'material_coords.csv'), delimiter=',', skiprows=1)[:, 1:4], ax, rec['grip_rows'], rec['pitch_long']); jc_ = float(P0[fr_, ax].mean() - P0[nr_, ax].mean())
    except (OSError, KeyError, IndexError): jc_ = None
    gj = rec.get('gauge_jaws_mm'); gt_, gt_how = tester_gauge(dict(rec, gauge_jaws_mm=jc_) if (gj and jc_) else rec); gsc = (gj/gt_) if (gj and gt_) else 1.0          # tester gauge = between the jaws' inner edges (runs before session 2: centroid distance, gsc 1)
    if gj: notes.append('tester gauge %.2f mm (%s; nearest clamped points %.2f mm)' % (gt_, gt_how, rec.get('gauge_inner_mm') or float('nan')))
    egg = eg_all*gsc          # grip strain against the tester gauge (protocol curves only; the force chart and file names keep eps_grip)
    etx_all = np.array([r.get('eps_trans_extent', np.nan) if r.get('eps_trans_extent') is not None else np.nan for r in rows], float); gk = np.abs(eg_all) > 1e-9
    alt = dict(grip_marks=(egg[gk], -et_all[gk]/egg[gk], (0, 110, 110), 'line', 'model, Hu protocol (grip strain, central marks)'),
               grip_width=(egg[gk], -etx_all[gk]/egg[gk], (140, 80, 20), 'line', 'model, Anas protocol (grip strain, mid width)'))
    series_nu += [alt[k] for k in sorted(protos) if k in alt]
    pf = os.path.join(f, 'stretch_probe.csv')          # session 2, 14 Dec: tangent probe (stretch_test --probe / --probe-every); TANGENT nu_t, drawn apart from the secant curves (Smith 1999)
    if os.path.exists(pf):
        Pq = list(csv.DictReader(open(pf))); kk = np.isfinite(el_all) & np.isfinite(eg_all); o = np.argsort(eg_all[kk])
        for mode, colr in (('stick', (200, 30, 30)), ('free', (240, 150, 150))):
            Z = np.array([[float(q['eps_grip']), float(q['nu_t'])] for q in Pq if q['friction'] == mode and q['nu_t'] not in ('', 'nan') and (q['valid'] == 'True' if 'valid' in q else abs(float(q['k_t_N_per_mm']) + float(q['near_reaction_N_per_mm'])) < 0.1*float(q['k_t_N_per_mm']))], float).reshape(-1, 2)
            if len(Z) and kk.sum() > 1:
                series_nu.append((np.interp(Z[:, 0], eg_all[kk][o], el_all[kk][o]), Z[:, 1], colr, 'dot', 'model TANGENT nu_t (%s friction, probe)' % mode))
                notes.append('tangent probe (%s): nu_t %s at grip %s' % (mode, ' '.join('%+.3f' % v for v in Z[:, 1]), ' '.join('%.3f' % v for v in Z[:, 0])))
    def zero_cross(x, y):          # first strain where nu goes from < 0 to >= 0 (linear interpolation), None if it never does
        for i in range(1, len(x)):
            if np.isfinite(y[i - 1]) and np.isfinite(y[i]) and y[i - 1] < 0 <= y[i]: return float(x[i - 1] + (x[i] - x[i - 1])*(-y[i - 1])/(y[i] - y[i - 1]))
        return None
    curves = dict(tape=(el_all[ok], -et_all[ok]/el_all[ok]), grip_marks=alt['grip_marks'][:2], grip_width=alt['grip_width'][:2])
    for bf in g.benchmark:          # session 2: score each paper against the model measured THE PAPER'S way (RMS over the paper's points inside the model's range, zero crossings)
        if 'theory' in bf: continue
        B = np.array([[float(v) for v in ln.split(',')[:2]] for ln in open(bf) if ln.strip() and not ln.lstrip().startswith(('#', 'eps'))], float).reshape(-1, 2)
        pl = [ln.split(':', 1)[1].split()[0] for ln in open(bf) if ln.startswith('# protocol:')]; pk = pl[0] if pl else 'tape'
        if pk not in curves: continue          # 'singal' (preconditioned clamp / waist strains) is scored below, once those strains exist
        mx, my = (np.asarray(c, float) for c in curves[pk]); kk = np.isfinite(mx) & np.isfinite(my)
        if kk.sum() < 2 or not len(B): continue
        o = np.argsort(mx[kk]); xs, ys = mx[kk][o], my[kk][o]; inr = (B[:, 0] >= xs[0]) & (B[:, 0] <= xs[-1]) & (B[:, 0] > 0)
        if not inr.any(): continue
        d = np.interp(B[inr, 0], xs, ys) - B[inr, 1]; zb, zm = zero_cross(B[:, 0], B[:, 1]), zero_cross(xs, ys)
        notes.append('vs %s (%s protocol): RMS nu difference %.3f over %d points (strain %.2f-%.2f); zero crossing model %s, paper %s' % (
            os.path.splitext(os.path.basename(bf))[0], pk, float(np.sqrt(np.mean(d**2))), int(inr.sum()), B[inr, 0].min(), B[inr, 0].max(),
            'none' if zm is None else '%.2f' % zm, 'none' if zb is None else '%.2f' % zb))
    sw, sw_err = singal_widths(f, files, ax, tr); wk = np.array([sw.get(round(float(e_), 3), np.nan) for e_ in eg_all], float) if sw else None
    if wk is not None and np.isfinite(wk[0]) and wk[0] > 0: etw_all = wk/wk[0] - 1.0
    else: etw_all = np.full(len(eg_all), np.nan); notes.append('Singal protocol skipped: narrowest-waist widths not computed (%s)' % (sw_err or 'no step-0 width'))
    with open(os.path.join(f, 'nu_protocols.csv'), 'w', newline='') as fh:
        fh.write('# eps_grip = jaw extension / gauge between the inner jaw edges (scale %.4f vs the centroid gauge)' % gsc + chr(10))
        fh.write('eps_grip,eps_long_tape,eps_trans_tape,eps_trans_midwidth,nu_tape,nu_grip_marks,nu_grip_width,eps_trans_waist,nu_waist' + chr(10))
        for e_, l_, t_, x_, w_ in zip(egg, el_all, et_all, etx_all, etw_all):
            q = lambda num, den: (-num/den) if abs(den) > 1e-9 and np.isfinite(num) else float('nan')
            fh.write('%.4f,%.6g,%.6g,%.6g,%.6g,%.6g,%.6g,%.6g,%.6g' % (e_, l_, t_, x_, q(t_, l_), q(t_, e_), q(x_, e_), w_, q(w_, e_)) + chr(10))
    img = Image.new('RGB', (1000, 1380), 'white'); d = ImageDraw.Draw(img)
    fs = [(eg_all, F, (33, 102, 172), 'line', 'grip force')]
    if (brk > 0).any(): k = np.diff(np.r_[0, brk]) > 0; fs.append((eg_all[k], F[k], (178, 24, 43), 'dot', 'steps with yarn breaks (total %d)' % brk.max()))
    if np.isfinite(F).any(): chart(d, (90, 950, 960, 1280), fs, 'grip strain', 'force (N)', 'grip force (N) to rupture%s' % (('; torn at grip strain %.2f' % rec['torn_at_grip_strain']) if rec.get('torn_at_grip_strain') is not None else ('; not torn (stopped at %.2f)' % eg_all.max())))
    if ok.sum() >= 1:
        chart(d, (90, 70, 960, 400), series_nu, 'longitudinal strain (wale)' if ax == 1 else 'longitudinal strain (course)', 'Poisson\'s ratio', 'Poisson\'s ratio  nu = -eps_trans / eps_long (tape rectangle)')
        chart(d, (90, 520, 960, 850), series_et, 'longitudinal strain', 'transverse strain', 'transverse strain (positive = widens: auxetic)')
    img.save(os.path.join(f, 'nu_curve.png'))
    mc = os.path.join(f, 'material_coords.csv'); fa = [q for q in (os.path.join(f, 'fab_axis.csv'), os.path.join(rec.get('src') or '', 'fab_axis.csv')) if os.path.exists(q)]
    if os.path.exists(mc) or fa:          # the waist profile at step 0 and at three later grips (before the first break); Kaggle folders carry no material_coords.csv
        Pb = np.loadtxt(mc, delimiter=',', skiprows=1)[:, 1:4] if os.path.exists(mc) else material_coords(np.loadtxt(os.path.join(f, 'axis_grip0.000.csv'), delimiter=',', skiprows=1), np.loadtxt(fa[0], delimiter=',', skiprows=1)); eb1 = float(eg_all[int(np.argmax(brk > 0))]) if (brk > 0).any() else np.inf; pre = [p for p in files if float(STEP_RE.search(p).group(1)) < eb1]
        pick = [pre[0]] + [pre[int(round(q*(len(pre) - 1)))] for q in (1/3, 2/3, 1.0)] if len(pre) > 1 else pre[:1]
        wl, ws = [], []
        for p in dict.fromkeys(pick):
            Pk = axis(p)
            if len(Pk) != len(Pb): continue          # yarn cut: the point set changed
            sx, wy = waist_profile(Pk, Pb, ax, tr); e = float(STEP_RE.search(p).group(1)); wl.append((e, sx, wy))
        if wl:
            with open(os.path.join(f, 'waist.csv'), 'w', newline='') as fh:
                fh.write('eps_grip,band_frac,width_mm' + chr(10)); [fh.write('%.3f,%.4f,%.5f' % (e, a_, b_) + chr(10)) for e, sx, wy in wl for a_, b_ in zip(sx, wy)]
            img2 = Image.new('RGB', (1000, 520), 'white'); d2 = ImageDraw.Draw(img2); pal = [(33, 102, 172), (33, 160, 44), (230, 120, 0), (178, 24, 43)]
            chart(d2, (90, 60, 960, 400), [(sx, wy, pal[i % 4], 'line', 'grip strain %.2f' % e) for i, (e, sx, wy) in enumerate(wl)], 'material position along the pull (0 = near jaw, 1 = far jaw)', 'width (mm)', 'width across the pull (plan view): the waist')
            img2.save(os.path.join(f, 'waist.png'))
            e0, sx0, w0 = wl[0]; mid = np.nanmin(w0[len(w0)//4: 3*len(w0)//4]); ends = np.nanmean([w0[0], w0[-1]])
            notes.append('waist at step 0 (clamps on, no pull): narrowest middle width %.2f mm vs %.2f mm at the jaws (ratio %.2f; < 1 = a waist)' % (mid, ends, mid/ends))
    # K 2026-12-10 (task 77, point 6) and 2026-12-11: THREE graphs from zero external force to the force AT the first yarn break: nu, longitudinal and transverse
    # strain against the grip force. Force tared at step 0 (grips on, no pull: a tensile tester zeroes its load cell with the specimen mounted); the last point is
    # the state at the break (break_point); before it, every step with no yarn broken.
    F0 = F[0] if np.isfinite(F[0]) else 0.0; has_b = bool((brk > 0).any()); b1 = int(np.argmax(brk > 0)) if has_b else len(rows)
    pts = [dict(kind='step', **{q: r.get(q) for q in ('eps_grip', 'force_N', 'force_imbalance_N', 'eps_long', 'eps_trans', 'eps_trans_3d', 'eps_trans_extent', 'z_range', 'max_yarn_strain', 'converged', 'stalled')}) for r in rows[:b1]]
    how = None
    if has_b and b1 >= 1:
        bp, how = break_point(rows, b1, float(rec.get('break_strain', 0.07))); pts.append(dict(kind='first yarn break', **bp)); notes.append('break point: ' + how)
        # Snag check (2026-12-11, v2): yarns pressed ONTO the stiff core is normal under load (v2: closest = core from 40 % grip on, yarn strain rising smoothly to
        # 7 %), so it is reported, not warned. A snag shows as the largest yarn strain JUMPING far past the breaking strain in one step (w3: 0.02 % -> 128 %) or
        # yarns pushed THROUGH the core. Thresholds 1.5 x break strain and 0.97 x core: UNSOURCED screening values (they separate w3 from v1 / v2 by a wide margin).
        pc = rows[b1].get('closest_over_2R_precut'); ep = rows[b1].get('max_yarn_strain_precut')
        core = rec.get('core_over_R') or 0.69; eb_ = float(rec.get('break_strain', 0.07))
        if ep is not None and ep > 1.5*eb_: notes.append('WARNING: the largest yarn strain jumped to %.3f in the breaking step (%.1f x the breaking strain): a contact snag or start-guess jump, not the yarn reaching its strength' % (ep, ep/eb_))
        c1_ = next((r['closest_over_2R'] for r in rows[:b1] if r.get('closest_over_2R')), None)          # S10b 22 Dec: the same closest distance at the first step = a pair held in the clamped rows since the start (both m4 wale pulls), not a snag of the pull
        if None not in (pc, c1_) and pc < 0.97*core and pc >= 0.99*c1_: notes.append('note: the closest two yarns (axes %.4f x 2R, core %.4f) were as close at the first step (%.4f): pressed in the relaxed or clamped state, not a snag that formed during the pull' % (pc, core, c1_))
        elif pc is not None and pc < 0.97*core: notes.append('WARNING: at the break two yarns were pushed through the stiff core (closest axes %.4f x 2R < 0.97 x core %.4f): possible snag' % (pc, core))
        elif pc is not None and pc < core: notes.append('note: at the break the yarns were pressed onto the stiff core (closest axes %.4f x 2R, core %.4f): normal under load' % (pc, core))
        fb = rec.get('first_break')
        if fb: notes.append('first break: %d segment(s), at %s of the gauge (0 = near clamp, 1 = far clamp; outside 0..1 = at a clamp), course(s) %s' % (fb.get('segments', 0), fb.get('gauge_frac'), fb.get('course')))
    Fq = np.array([r.get('force_N') if r.get('force_N') is not None else np.nan for r in rows[:b1]], float)
    if not has_b and np.isfinite(Fq).sum() >= 3:          # 2026-12-12 (8 x 8 Simulate course pull): the force can peak and fall with no yarn broken (loops pulled out)
        ip = int(np.nanargmax(Fq)); fl = Fq[np.isfinite(Fq)][-1]
        if Fq[ip] - F0 > 0 and fl - F0 < 0.8*(Fq[ip] - F0): notes.append('no yarn break: the force peaked at %.3g N (tared) at grip strain %.3g and fell to %.3g N by the last step: the fabric came apart by loops pulling out or slipping, not by a yarn break' % (Fq[ip] - F0, rows[ip].get('eps_grip'), fl - F0))
    for q in pts:
        q['force_tared_N'] =(q['force_N'] - F0) if q.get('force_N') is not None else None
        q['imbalance_ratio'] = abs(q['force_imbalance_N']/q['force_N']) if q.get('force_imbalance_N') is not None and q.get('force_N') and abs(q['force_N']) > 1e-12 else None          # 2026-12-12: |sum of grip reactions| / mean grip force (0 at equilibrium; friction is pair-relative)
        q['nu'] = (-q['eps_trans']/q['eps_long']) if (q.get('eps_long') is not None and q.get('eps_trans') is not None and np.isfinite(q['eps_long']) and abs(q['eps_long']) > 1e-9) else None
    ir = [q['imbalance_ratio'] for q in pts if q.get('imbalance_ratio') is not None and q.get('force_tared_N') is not None and q['force_tared_N'] > 0.05*max(p_.get('force_tared_N') or 0 for p_ in pts)]
    if ir: notes.append('equilibrium: grip-force imbalance / force, median %.2f, largest %.2f over the loaded steps%s' % (float(np.median(ir)), max(ir), (': %d of %d points above 0.5 are NOT equilibrated (the interior lags the grips; more rounds per step needed)' % (sum(x > 0.5 for x in ir), len(ir))) if max(ir) > 0.5 else ''))
    cf = rec.get('clamp_flat')          # how the ends were held (session 2): folded clamps, the old forced-flat rule, or the jaw press
    if not cf: notes.append('clamps: end rows held as they lay folded (no jaw press)')
    elif cf.get('jaw_width_closed_mm'): notes.append('jaws: closed in %d stages (pressed flat in thickness, free to spread, then locked); gripped width folded %s -> closed %s mm (as knitted %s)' % (
        cf.get('stages', 0), '/'.join('%.1f' % v for v in cf['jaw_width_folded_mm']), '/'.join('%.1f' % v for v in cf['jaw_width_closed_mm']), '/'.join('%.1f' % v for v in cf['jaw_width_built_mm'])))
    else: notes.append('clamps: OLD forced-flat rule (before 2026-12-13 18:30: rows placed at their as-knit width), %d stages' % cf.get('stages', 0))
    bl = [r.get('balanced') for r in rows[1:b1] if r.get('balanced') not in (None, '')]          # session 2: runs with the grip-balance test (stretch_test --balance-tol)
    if bl: notes.append('balance test: %d of %d steps at rest (the two grips pull equally within the tolerance)' % (sum(str(x) == 'True' for x in bl), len(bl)))
    try:          # 2026-12-12: WHY the width changes (width_split.py): the yarn network's own contraction across vs the opening of the folds
        import width_split as WS
        _, wr = WS.split(f); lw = [r for r in wr if r['grip'] <= (pts[-1].get('eps_grip') or wr[-1]['grip']) + 1e-9][-1]
        notes.append('width split at grip %.2f (width_split.py): plan width %+.1f %% = network across %+.1f %% x folds opening %+.1f %%; fold ratio across %.2f -> %.2f (1 = flat)' % (lw['grip'], 100*lw['eps_W'], 100*lw['eps_S'], 100*lw['eps_fold'], wr[0]['fold_trans'], lw['fold_trans']))
    except Exception as e: notes.append('width split not computed: %s' % e)
    keys = list(dict.fromkeys(k for q in pts for k in q))
    with open(os.path.join(f, 'graphs_vs_force.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=keys, restval=''); w.writeheader(); w.writerows(pts)
    # does the fabric UNFOLD and stretch before it breaks (K 2026-12-11)? Tape rectangle at step 0 against the last state before / at the first break
    last = pts[-1] if pts else None; summ = dict(notes=notes, tape_step0=tp['m0'], tape_points=tp['counts'], force_tare_N=F0, first_break=(last if has_b else None))
    if last is not None and len(pts) >= 2:
        z0 = tp['m0']['z']; zl = last.get('z_range')
        summ['unfold'] = dict(tape_length_change=last.get('eps_long'), tape_width_change_plan=last.get('eps_trans'), tape_width_change_3d=last.get('eps_trans_3d'), height_range_step0_mm=z0, height_range_last_mm=zl)
        notes.append('before the %s: tape rectangle length %+.1f %%, plan width %+.1f %% (3-D width %+.1f %%), height range of the tape region %.2f -> %.2f mm' % (
            'first yarn break' if has_b else 'last step', 100*(last.get('eps_long') or float('nan')), 100*(last.get('eps_trans') or float('nan')), 100*(last.get('eps_trans_3d') or float('nan')), z0, zl if zl is not None else float('nan')))
    # Singal protocol: eps_L = grip strain on the tester gauge (egg), eps_T = narrowest-waist width strain; fit over the steps before the first break with force <= F_cap
    sg = None; ns = None; mj = {}
    try:
        mp_ = [q for q in (os.path.join(f, 'meta.json'), os.path.join(str(rec.get('src') or ''), 'meta.json')) if os.path.isfile(q)]          # GHOST H 21 Dec (AUDIT A33): a pull written to its
        mj = json.load(open(mp_[0])); mt = mj.get('matrix'); tl = int(mj.get('tiles') or 1)          # own --out (local lane: sim_suite strain/<dir>) has no meta.json: without the source's, the cap fell back to an UNSCALED 30 N and the first-load zero moved          # ghost review: matrix may be the repeat (plain patterns: 2 x 2, tiles 6)
        ns = (int(mj.get('courses') or len(mt)*tl) if ax == 0 else int(mj.get('stitches_per_course') or len(mt[0])*tl)) if (mt or mj.get('courses')) else None          # stitches across the width: course pull -> number of courses, wale pull -> number of wales
    except Exception: pass
    Fcap = SINGAL_F_CAP_N*ns/SINGAL_STITCHES if ns else None
    if np.isfinite(etw_all).any():
        Ft = F - F0; nb_ = until_cap(Ft, Fcap, 0, b1); sg = singal_fit(egg[:nb_], etw_all[:nb_], Ft[:nb_], Fcap)
        notes.append('Singal protocol (Singal et al. 2024, Nat. Commun., Supp. Table 12 p. 43 and Methods: clamp-mark strain, pins at the narrowest waist, linear fit to 30 N): %s; force cap %s (UNSOURCED width scaling of 30 N x stitches/31; bands %.1f-%.1f UNSOURCED)' % (
            ('nu = %.3f from %d points, strain %.3f to %.3f' % (sg[0], sg[1], sg[2][0], sg[2][1])) if sg else 'fewer than 2 usable points, no fit',
            ('%.1f N (%d stitches across)' % (Fcap, ns)) if Fcap else 'none (stitch count not in meta.json: all steps before the first break)', *SINGAL_BAND_RANGE))
    # S8 19 Dec: Singal protocol from a PRECONDITIONED start. Singal 2024 SI p. 17: a first full run is discarded "to break apart initial fiber connections and handling
    # bias", the fabric is reset to its resting length and briefly stretched across, and each counted run starts from that relaxed state with the dynamometer zeroed.
    # A small simulated piece starts rolled instead, and its unrolling (length up at ~zero force) would enter the fit. Same clamp-mark / waist-pin strains and cap, both
    # re-zeroed at the first loaded step (FIRST_LOAD_FRAC, the centre-line protocol's origin). Unloading is not simulated (K 16 Dec), so this is the cheap analog.
    sgp = None
    if np.isfinite(etw_all).any():
        Ft = F - F0; thr = FIRST_LOAD_FRAC*(Fcap if Fcap else SINGAL_F_CAP_N)
        j0 = next((i for i in range(min(b1, len(etw_all))) if np.isfinite(Ft[i]) and Ft[i] > thr and np.isfinite(etw_all[i])), None)
        if j0 is not None:
            eLp = (1.0 + egg)/(1.0 + egg[j0]) - 1.0; eTp = (1.0 + etw_all)/(1.0 + etw_all[j0]) - 1.0; nc_ = until_cap(Ft, Fcap, j0, b1); fp = singal_fit(eLp[j0:nc_], eTp[j0:nc_], Ft[j0:nc_], Fcap)
            sgp = dict(nu=fp[0] if fp else None, points=fp[1] if fp else 0, strain_range=list(fp[2]) if fp else None, first_load_grip_strain=float(egg[j0]), first_load_force_N=float(Ft[j0]))
            try:          # GHOST H 21 Dec (AUDIT A30): the judge's graph on the HEADLINE strains: nu of the preconditioned Singal protocol (clamp / waist strains re-zeroed at
                # the first load, secant) against the tared force, beside the tape-rectangle nu of graphs_vs_force.png, so the graph and the headline number use one estimator
                xs_ = Ft[j0:b1]; ys_ = np.where(np.abs(eLp[j0:b1]) > 1e-9, -eTp[j0:b1]/np.where(np.abs(eLp[j0:b1]) > 1e-9, eLp[j0:b1], 1.0), np.nan)
                yt_ = np.array([r.get('nu') if r.get('nu') is not None else np.nan for r in rows[j0:b1]], float)
                img3 = Image.new('RGB', (1000, 560), 'white'); d3 = ImageDraw.Draw(img3)
                chart(d3, (90, 60, 960, 420), [(xs_, ys_, (178, 24, 43), 'line', 'Singal protocol, preconditioned (headline): secant nu'), (Ft[j0:b1], yt_, (120, 120, 120), 'dot', 'tape rectangle nu (graphs_vs_force.png), from step 0')],
                      'tared grip force (N)', 'nu', 'Poisson ratio by the headline protocol (fit %s) vs force, first load to first break' % (('%.3f' % fp[0]) if fp else 'none'))
                img3.save(os.path.join(f, 'nu_singal_vs_force.png'))
            except Exception as e_: notes.append('nu_singal_vs_force.png not drawn: %s' % str(e_)[:120])
            bt_, bf_ = ((rec.get('balance') or {}).get('tol', 0.1) or 0.1), ((rec.get('balance') or {}).get('floor_N', 0.02) or 0.02)          # GHOST H 21 Dec (AUDIT A14): the same fit on the
            Im_ = np.array([r.get('force_imbalance_N', np.nan) if r.get('force_imbalance_N') is not None else np.nan for r in rows], float)          # EQUILIBRATED steps only (the balance
            ok_ = np.isfinite(Im_) & (np.abs(Im_) <= bt_*np.abs(F) + bf_); ok_[j0] = True          # loop's own rule |imbalance| <= tol |F| + floor; the zero step is kept)
            fb_ = singal_fit(eLp[j0:nc_][ok_[j0:nc_]], eTp[j0:nc_][ok_[j0:nc_]], Ft[j0:nc_][ok_[j0:nc_]], Fcap)
            sgp.update(nu_balanced_only=fb_[0] if fb_ else None, points_balanced_only=fb_[1] if fb_ else 0, steps_unbalanced=int((~ok_[j0:b1]).sum()))
            sgp.update(nu_work_to_break=work_nu(eLp[j0:b1], eTp[j0:b1], Ft[j0:b1])[0], nu_work_no_last10=work_nu(eLp[j0:b1], eTp[j0:b1], Ft[j0:b1], 0.9)[0], nu_work_to_cap=work_nu(eLp[j0:nc_], eTp[j0:nc_], Ft[j0:nc_])[0])
            notes.append('OVERALL AUXETICITY, uniaxial (K S8 20 Dec: work-weighted mean tangent nu = - integral F d eps_T / integral F d eps_L, exact, no derivative; same strains): to the first break %s, without the last 10 %% of the work %s, to the force cap %s' % tuple(
                ('%.3f' % sgp[k_]) if sgp[k_] is not None else 'none' for k_ in ('nu_work_to_break', 'nu_work_no_last10', 'nu_work_to_cap')))
            notes.append('Singal protocol, PRECONDITIONED start (SI p. 17; strains re-zeroed at the first load, grip strain %.3f, %.3g N): nu = %s%s' % (
                egg[j0], Ft[j0], ('%.3f' % fp[0]) if fp else 'none', (' from %d points, strain %.3f to %.3f' % (fp[1], *fp[2])) if fp else ''))
    summ['singal_preconditioned'] = sgp
    # S9 20 Dec: FULL-CURVE score against Singal's raw runs (data/benchmarks/singal2024_*.csv, protocol 'singal'): the model's secant nu on the SAME preconditioned
    # clamp / waist strains (zero at the first load, as Singal's counted runs start relaxed with the dynamometer zeroed), RMS over the paper's points in the model's range.
    summ['singal_curve'] = {}
    for bf in g.benchmark:
        if not any(ln.startswith('# protocol: singal') for ln in open(bf)) or not sgp: continue
        B = np.array([[float(v) for v in ln.split(',')[:2]] for ln in open(bf) if ln.strip() and not ln.lstrip().startswith(('#', 'eps'))], float).reshape(-1, 2)
        j0_ = next(i for i in range(len(egg)) if abs(egg[i] - sgp['first_load_grip_strain']) < 1e-12)
        xs = ((1.0 + egg)/(1.0 + egg[j0_]) - 1.0)[j0_:b1]; ys = -(((1.0 + etw_all)/(1.0 + etw_all[j0_]) - 1.0)[j0_:b1])/np.where(np.abs(xs) > 1e-9, xs, np.nan)
        sc = singal_score(B, xs, ys)
        if sc is None: notes.append('vs %s (singal protocol): no overlap of strain ranges' % os.path.basename(bf)); continue
        nm = os.path.splitext(os.path.basename(bf))[0]; summ['singal_curve'][nm] = sc
        notes.append('vs %s (singal protocol, preconditioned strains): RMS nu difference %.3f, mean model - paper %+.3f, over %d points (strain %.2f-%.2f)' % (nm, sc['rms'], sc['bias'], sc['points'], *sc['strain_range']))
    # S9 21 Dec (K): TWO-PHASE split of this uniaxial pull (uniaxial_two_phase: UNFOLDING then AFTER UNFOLDING, boundary = the energy crossover of Ding et al. 2023, stretching
    # energy recomputed per step from the saved axis points). Work-weighted nu of each phase and overall; Singal score again with the strains re-zeroed at the boundary.
    summ['two_phase'] = None; summ['singal_curve_after_unfolding'] = {}; cw, cw_err = centre_line_widths(f, files, ax, tr, rec['pitch_trans'])
    try:
        Lg = rec.get('gauge_jaws_mm') or rec.get('gauge_mm'); Ftt = F - F0
        if b1 < 4 or not Lg or not np.isfinite(Ftt[:b1]).all(): raise ValueError('fewer than 4 steps before the first break, or no gauge / force')
        S_, EA_ = stretch_energy_series(f, rec, mj, files, rows[:b1]); u = uniaxial_two_phase(eg_all[:b1]*Lg, Ftt[:b1], S_, egg[:b1], etw_all[:b1], Fcap); kb_ = u['k']
        gs_ = lambda s_: None if s_ is None else float(s_)/Lg          # a traverse in mm as a grip strain on the run's own (centroid) gauge
        tpd = dict(method=u.get('method') or 'none', boundary_grip_strain=gs_(u.get('s_mm')), boundary_grip_strain_tester=u.get('eps_grip_tester'), estimates_grip_strain={m: gs_((v or {}).get('s')) for m, v in u['estimates'].items()},
                   share_threshold=_two_phase_mod().SHARE, gauge_mm=float(Lg), EA_N=EA_, e_stretch_step0_Nmm=float(S_[0]), energy_logged_step0_Nmm=rows[0].get('energy'), work_ext_to_last_step_Nmm=float(u['W'][-1]),
                   nu_overall_work_from_step0=u['nu_overall_work'], nu_work_to_break_preconditioned=(sgp or {}).get('nu_work_to_break'), no_turns=bool(rec.get('no_turns')))
        if kb_ is not None:
            fit2 = u['nu_phase2_fit']; tpd.update(force_at_boundary_N=u['force_N'], work_phase1_J=u['work_to_boundary_Nmm']/1000, work_phase2_J=u['work_phase2_Nmm']/1000, work_share_phase1=u['work_share_phase1'],
                       nu_phase1_work=u['nu_phase1_work'], nu_phase1_secant_at_boundary=u['nu_phase1_secant'], nu_phase2_work=u['nu_phase2_work'], nu_phase2_fit=fit2[0] if fit2 else None,
                       nu_phase2_fit_points=fit2[1] if fit2 else 0, nu_phase2_fit_strain_range=list(fit2[2]) if fit2 else None, force_cap_N=Fcap)
            tpd.update({k_: u.get(k_) for k_ in ('phase2_points', 'phase2_points_under_cap', 'phase2_eps_long_span', 'phase2_ill_conditioned', 'knee_s_mm_capped', 'knee_eps_grip_tester_capped')})          # GHOST H (A37)
        wc_ = np.array([(cw or {}).get(round(float(e_), 3), np.nan) for e_ in eg_all[:b1]], float)          # S10b 22 Dec: the waist width counts the outermost stitches, which come loose at a cut side and flare out near the break (pb-rib-12-wale-m4: waist phase 2 -0.43 while every inner wale moved in); same split on the centre-line width
        uc = uniaxial_two_phase(eg_all[:b1]*Lg, Ftt[:b1], S_, egg[:b1], wc_/wc_[0] - 1.0, Fcap) if np.isfinite(wc_).all() and wc_[0] > 0 else {}
        tpd.update(nu_phase1_work_centre=uc.get('nu_phase1_work'), nu_phase2_work_centre=uc.get('nu_phase2_work'), nu_overall_work_centre=uc.get('nu_overall_work'))
        if uc.get('phase2_ill_conditioned'): tpd['phase2_ill_conditioned'] = True          # the same screen (A37: span < 0.02 or |nu| > 1) on the centre-line width: a phase-2 value that depends on the width used is not a result
        try:          # GHOST H 21 Dec (AUDIT A36): a GEOMETRIC curl marker beside the energy crossover: the height range of the tape region (2nd-98th percentile of z of
            # MID) per step over the same region's height range in the FLAT build (material_coords.csv / fab_axis.csv). The crossover marks bending -> stretching (yarn
            # jamming, just before the break in every judged cell); this ratio says how much curl / fold is still there. CURL_OUT = 1.25 is an UNSOURCED threshold.
            mcf_ = os.path.join(f, 'material_coords.csv'); A0_ = np.loadtxt(os.path.join(f, 'axis_grip0.000.csv'), delimiter=',', skiprows=1)
            Pb_ = np.loadtxt(mcf_, delimiter=',', skiprows=1)[:, 1:4] if os.path.exists(mcf_) else material_coords(A0_, np.loadtxt(os.path.join(f, 'fab_axis.csv'), delimiter=',', skiprows=1))
            nr_, fr_ = grip_sets(Pb_, ax, rec.get('grip_rows', 1.0), rec['pitch_long']); M_ = tape_sets(Pb_, ax, nr_, fr_); zf_ = float(np.subtract(*np.percentile(Pb_[M_['MID'], 2], [98, 2])))
            zr_ = np.array([r.get('z_range', np.nan) if r.get('z_range') is not None else np.nan for r in rows[:b1]], float); rat_ = zr_/zf_ if zf_ > 0 else zr_*np.nan
            ko_ = next((i for i in range(len(rat_)) if np.isfinite(rat_[i]) and rat_[i] <= 1.25), None)
            tpd['curl_marker'] = dict(z_flat_mm=zf_, ratio_step0=float(rat_[0]) if len(rat_) else None, ratio_last_before_break=float(rat_[-1]) if len(rat_) else None,
                                      curl_out_threshold=1.25, curl_out_grip_strain=(float(eg_all[ko_]) if ko_ is not None else None), note='height range of the tape region / its flat-build value; UNSOURCED threshold')
        except Exception as e_: tpd['curl_marker'] = dict(error=str(e_)[:200])
        summ['two_phase'] = tpd; fm_ = lambda v: 'none' if v is None else '%.3f' % v
        kn_ = tpd['estimates_grip_strain'].get('force_knee')
        notes.append('TWO-PHASE (uniaxial, K S9 21 Dec; boundary = %s (K 21 Dec: the work rate rises steeply = the force knee; cross-check: energy crossover, more than %g of a step work stored as yarn stretching, Ding et al. 2023, at %s): %s; overall work-nu from step 0 %s (preconditioned %s)' % (
            tpd['method'], tpd['share_threshold'], fm_(tpd['estimates_grip_strain'].get('energy')),
            ('boundary at grip strain %.3f (tester %.3f), %.3g N: phase 1 work-nu %s (secant %s), phase 2 work-nu %s (linear fit %s), phase 1 work %.3g J = %.0f %% of %.3g J' % (
                tpd['boundary_grip_strain'], tpd['boundary_grip_strain_tester'], tpd['force_at_boundary_N'], fm_(tpd['nu_phase1_work']), fm_(tpd['nu_phase1_secant_at_boundary']), fm_(tpd['nu_phase2_work']), fm_(tpd['nu_phase2_fit']),
                tpd['work_phase1_J'], 100*tpd['work_share_phase1'], (tpd['work_phase1_J'] + tpd['work_phase2_J']))
             if kb_ is not None else 'no boundary (still unfolding at the first break; the force knee is only an estimate)'), fm_(tpd['nu_overall_work_from_step0']), fm_(tpd['nu_work_to_break_preconditioned'])))
        notes.append('two-phase work-nu on the CENTRE-LINE width (without the outermost stitches, which can flare at a cut side): phase 1 %s, phase 2 %s, overall %s' % tuple(fm_(tpd[k_]) for k_ in ('nu_phase1_work_centre', 'nu_phase2_work_centre', 'nu_overall_work_centre')))
        if not tpd['no_turns']: notes.append('two-phase: this pull has selvedge turn yarns / ties: their stretching energy is NOT in the axis files, so the recomputed stretching energy is the courses only')
        with open(os.path.join(f, 'two_phase_uniaxial.csv'), 'w', newline='') as fh:
            fh.write('eps_grip,force_tared_N,e_stretch_Nmm,work_ext_Nmm,stretch_share,phase,eps_long_from0,eps_trans_from0,eps_long_after,eps_trans_after' + chr(10)); nan_ = float('nan')
            for i in range(b1):
                ph = 'unfolding' if (kb_ is None or i < kb_) else 'after_unfolding'; aft = (u['eps_long_after'][i - kb_], u['eps_trans_after'][i - kb_]) if (kb_ is not None and i >= kb_) else (nan_, nan_)
                if kb_ is not None and i == kb_: fh.write('%.4f,%.6g,,%.6g,,boundary,%.6g,%.6g,0,0' % (tpd['boundary_grip_strain'], u['force_N'], u['work_to_boundary_Nmm'], u['eps_long_from0'][kb_ - 1] + u['frac']*(u['eps_long_from0'][kb_] - u['eps_long_from0'][kb_ - 1]), u['eps_trans_waist']) + chr(10))
                fh.write('%.4f,%.6g,%.6g,%.6g,%.6g,%s,%.6g,%.6g,%.6g,%.6g' % (eg_all[i], Ftt[i], S_[i], u['W'][i], u['share'][i], ph, u['eps_long_from0'][i], u['eps_trans_from0'][i], *aft) + chr(10))
        if kb_ is not None:
            for bf in g.benchmark:          # K S9 21 Dec: compare AFTER-CURL values: each curve split at its OWN force knee; per-phase work-weighted nu (no small-strain secant noise)
                if not any(ln.startswith('# protocol: singal') for ln in open(bf)): continue
                pt = paper_two_phase(bf); nm = os.path.splitext(os.path.basename(bf))[0]
                if pt is None: notes.append('vs %s (two-phase): paper curve too short for a knee' % nm); continue
                pt.update(model_knee_strain_tester=u.get('eps_grip_tester'), model_nu_phase1_work=u['nu_phase1_work'], model_nu_phase2_work=u['nu_phase2_work'],
                          d_nu_phase2=None if u['nu_phase2_work'] is None or pt['nu_phase2_work'] is None else u['nu_phase2_work'] - pt['nu_phase2_work'],
                          model_knee_strain_tester_capped=u.get('knee_eps_grip_tester_capped'), model_phase2_points_under_cap=u.get('phase2_points_under_cap'),
                          model_phase2_ill_conditioned=u.get('phase2_ill_conditioned'))          # S9 21 Dec (ghost H A37): the paper's knee is on its 30 N window, so the model's knee on the same window is the fair one
                summ['singal_curve_after_unfolding'][nm] = pt
                notes.append('vs %s TWO-PHASE (each curve split at its own force knee): knee strain model %.3f / paper %.3f; phase 1 work-nu model %s / paper %s; AFTER UNFOLDING (phase 2) work-nu model %s / paper %s; SAME FORCE WINDOW (A37): model knee on data <= the scaled cap %s, model phase-2 points under the cap %s, ill-conditioned %s' % (
                    nm, u['eps_grip_tester'], pt['knee_strain'], fm_(u['nu_phase1_work']), fm_(pt['nu_phase1_work']), fm_(u['nu_phase2_work']), fm_(pt['nu_phase2_work']), fm_(u.get('knee_eps_grip_tester_capped')), u.get('phase2_points_under_cap'), u.get('phase2_ill_conditioned')))
    except Exception as e: notes.append('two-phase split not computed: %s: %s' % (type(e).__name__, e))
    try:          # S10 22 Dec: is it still a KNIT at the first yarn break? With free first / last courses a course pull can draw the loops out of one another (unroving): the courses end as straight
        # parallel yarns, so the force, and any widening after the force knee (phase-2 nu -9 .. -29), are no longer properties of the fabric. Flag only: changes no value. 5 % is an UNSOURCED screening value.
        A0_ = np.loadtxt(os.path.join(f, 'axis_grip0.000.csv'), delimiter=',', skiprows=1); mcf_ = os.path.join(f, 'material_coords.csv')
        Pb_ = np.loadtxt(mcf_, delimiter=',', skiprows=1)[:, 1:4] if os.path.exists(mcf_) else material_coords(A0_, np.loadtxt(os.path.join(f, 'fab_axis.csv'), delimiter=',', skiprows=1))
        nr_, fr_ = grip_sets(Pb_, ax, rec.get('grip_rows', 1.0), rec['pitch_long']); st_ = int(mj['stitches_per_course']); pf_ = {round(float(STEP_RE.search(p).group(1)), 3): p for p in files}
        sh_ = [looped_share(axis(pf_[round(float(r['eps_grip']), 3)]), A0_[:, 0], ~(nr_ | fr_), st_) for r in rows[:b1]]; kl_ = next((i for i, v in enumerate(sh_) if v < 0.95), None)
        summ['looped_share'] = dict(step0=sh_[0], last_before_break=sh_[-1], first_loss_grip_strain=None if kl_ is None else float(eg_all[kl_]), first_loss_force_N=None if kl_ is None else float(F[kl_] - F0))
        if kl_ is not None: notes.append('WARNING: UNROVED before the first yarn break: loops pulled out of one another from grip strain %.3f (%.3g N) on; %.0f %% of the stitches between the clamps still looped at the last step before the break. After that point the force and the strains are those of loose parallel yarns, not of a knitted fabric' % (eg_all[kl_], F[kl_] - F0, 100*sh_[-1]))
    except Exception as e: notes.append('looped share not computed: %s: %s' % (type(e).__name__, e))
    # CENTRE-LINE protocol: eps_L = clamp-to-clamp strain (tester gauge) and eps_T = centre-line width strain, BOTH zeroed at the first loaded step (unrolling / slack
    # before it reported apart); linear fit from there to the force cap, before the first break.
    cl = None
    if cw:
        wc = np.array([cw.get(round(float(e_), 3), np.nan) for e_ in eg_all], float); Ft = F - F0; thr = FIRST_LOAD_FRAC*(Fcap if Fcap else SINGAL_F_CAP_N)
        i0 = next((i for i in range(min(b1, len(wc))) if np.isfinite(Ft[i]) and Ft[i] > thr and np.isfinite(wc[i]) and wc[i] > 0), None)
        if i0 is not None:
            eL = (1.0 + egg)/(1.0 + egg[i0]) - 1.0; eT = wc/wc[i0] - 1.0; ne_ = until_cap(Ft, Fcap, i0, b1); fit = singal_fit(eL[i0:ne_], eT[i0:ne_], Ft[i0:ne_], Fcap)
            cl = dict(nu=fit[0] if fit else None, points=fit[1] if fit else 0, strain_range=list(fit[2]) if fit else None, first_load_grip_strain=float(egg[i0]),
                      first_load_force_N=float(Ft[i0]), width_first_load_mm=float(wc[i0]), width_step0_mm=float(wc[0]) if np.isfinite(wc[0]) else None)
            with open(os.path.join(f, 'nu_centre.csv'), 'w', newline='') as fh:
                fh.write('eps_grip,force_tared_N,eps_long_from_first_load,eps_trans_centre_from_first_load,nu' + chr(10))
                for i in range(i0, min(b1, len(wc))): fh.write('%.4f,%.6g,%.6g,%.6g,%.6g' % (egg[i], Ft[i], eL[i], eT[i], (-eT[i]/eL[i]) if abs(eL[i]) > 1e-9 else float('nan')) + chr(10))
            notes.append('CENTRE-LINE protocol (Singal 2024 SI pp. 19, 38; Poincloux 2018): width between the 2nd stitch lines in from each side, middle third; strain zero at the first load (grip strain %.3f, %.3g N; taken up before it: unrolling / slack): nu = %s, linear fit to the force cap, %d points%s' % (
                egg[i0], Ft[i0], ('%.3f' % fit[0]) if fit else 'none', fit[1] if fit else 0, (', strain %.3f to %.3f' % fit[2]) if fit else ''))
        else: notes.append('CENTRE-LINE protocol: no loaded step before the first break')
    else: notes.append('CENTRE-LINE protocol skipped (%s)' % cw_err)
    summ['centre_line'] = cl
    # S6 18 Dec (K): STRENGTH as a strip test reports it. Peak force from the first yarn break on (the pull runs on to the tear unless --stop-at-break), and both forces
    # per unit width: nominal width = stitches across x 25.4 mm / (CPI for a course pull, WPI for a wale pull), the judge's densities (strip tests quote N per 50 mm, ISO 13934-1).
    try: dens = float(mj.get('cpi') if ax == 0 else mj.get('wpi'))
    except Exception: dens = None
    wn = ns*25.4/dens if (ns and dens) else None; fbF = pts[-1].get('force_tared_N') if has_b else None
    post = [(float(r[k]) - F0, r['eps_grip'], r.get('breaks')) for r in rows[b1:] for k in ('force_N',) if r.get(k) is not None] if has_b else []          # pre-cut states hold a yarn past its breaking strain: not a fabric state, left out
    eb_ = float(rec.get('break_strain') or 0.07); atb = []          # GHOST H 21 Dec (AUDIT A20): the AT-BREAK state of every later break step (interpolated in the largest yarn
    for i_ in range(b1 + 1, len(rows)):          # strain to the breaking strain, as break_sites does) is a fabric state too; leaving it out put the peak below the in-gauge break force
        r_, q_ = rows[i_], rows[i_ - 1]
        if r_.get('force_N_precut') is None or r_.get('max_yarn_strain_precut') is None or q_.get('force_N') is None or q_.get('max_yarn_strain') is None: continue
        e1_, e2_, F1_, F2_ = float(q_['max_yarn_strain']), float(r_['max_yarn_strain_precut']), float(q_['force_N']), float(r_['force_N_precut'])
        Fb_ = F2_ if e2_ <= e1_ else F1_ + (F2_ - F1_)*min(max((eb_ - e1_)/(e2_ - e1_), 0.0), 1.0); atb.append((Fb_ - F0, r_['eps_grip'], r_.get('breaks')))
    pk = max(post + atb + ([(fbF, pts[-1].get('eps_grip'), 1)] if fbF is not None else []), default=None, key=lambda t: t[0])
    went_on = has_b and len(rows) > b1 + 1
    st = dict(width_nominal_mm=wn, width_plan_step0_mm=float(np.subtract(*np.percentile(P0[:, tr], [98, 2]))), first_break_force_N=fbF,
              peak_force_N=pk[0] if (pk and went_on) else None, peak_grip_strain=pk[1] if (pk and went_on) else None, breaks_at_peak=pk[2] if (pk and went_on) else None,
              torn_at_grip_strain=rec.get('torn_at_grip_strain'), last_grip_strain=float(eg_all[-1]), pulled_past_first_break=went_on)
    for k in ('first_break_force', 'peak_force'):
        st[k + '_N_per_cm'] = st[k + '_N']/(wn/10.0) if (wn and st[k + '_N'] is not None) else None; st[k + '_N_per_50mm'] = st[k + '_N_per_cm']*5.0 if st[k + '_N_per_cm'] is not None else None
    summ['strength'] = st
    notes.append('strength: first break %s, peak %s; nominal width %s (stitches across / %s x 25.4 mm)' % (
        ('%.3g N = %.3g N/cm = %.3g N per 50 mm' % (fbF, st['first_break_force_N_per_cm'], st['first_break_force_N_per_50mm'])) if (fbF is not None and wn) else (fbF if fbF is None else '%.3g N' % fbF),
        ('%.3g N = %.3g N/cm at grip strain %.3f after %s yarn breaks%s' % (pk[0], st['peak_force_N_per_cm'] or float('nan'), pk[1], pk[2], ('; torn at %.3f' % rec['torn_at_grip_strain']) if rec.get('torn_at_grip_strain') is not None else '; NOT torn by the last step (peak may be later)')) if st['peak_force_N'] is not None
        else 'not reached (the pull stopped at the first break)', ('%.1f mm' % wn) if wn else 'unknown', 'CPI' if ax == 0 else 'WPI'))
    summ['tester_gauge'] = dict(mm=gt_, rule=gt_how, nearest_points_mm=rec.get('gauge_inner_mm'), jaw_centroids_mm=gj)
    summ.update(nu_singal_fit=sg[0] if sg else None, singal_fit_points=sg[1] if sg else 0, singal_fit_strain_range=list(sg[2]) if sg else None, singal_F_cap_N=Fcap)
    json.dump(summ, open(os.path.join(f, 'report_summary.json'), 'w'), indent=1, default=float)
    sel = [q for q in pts if q.get('force_tared_N') is not None and q.get('eps_long') is not None and np.isfinite(q['eps_long'])]
    if len(sel) >= 2:
        Fs = np.array([q['force_tared_N'] for q in sel], float); L = np.array([q['eps_long'] for q in sel], float); T = np.array([q['eps_trans'] for q in sel], float)
        nz = np.abs(L) > 1e-9; red = (178, 24, 43); tail = ('; first yarn break at %.4g N' % Fs[-1]) if has_b else '; no yarn break reached'
        im2 = Image.new('RGB', (1000, 1380), 'white'); d2 = ImageDraw.Draw(im2)
        brk_pt = lambda ys: [(Fs[-1:], ys[-1:], (0, 0, 0), 'dot', 'first yarn break')] if has_b else []
        chart(d2, (90, 70, 960, 400), [(Fs[nz], -T[nz]/L[nz], red, 'line', 'model (tape rectangle)')] + (brk_pt(-T/np.where(nz, L, np.nan)) if has_b else []), 'grip force above step 0 (N)', "Poisson's ratio", "Poisson's ratio nu = -eps_trans / eps_long, 0 to break%s" % tail)
        chart(d2, (90, 510, 960, 840), [(Fs, L, red, 'line', 'model')] + brk_pt(L), 'grip force above step 0 (N)', 'longitudinal strain', 'longitudinal strain (%s, tape rectangle), 0 to break' % ('wale' if ax == 1 else 'course'))
        chart(d2, (90, 950, 960, 1280), [(Fs, T, red, 'line', 'model')] + brk_pt(T), 'grip force above step 0 (N)', 'transverse strain', 'transverse strain (plan, positive = widens: auxetic), 0 to break')
        im2.save(os.path.join(f, 'graphs_vs_force.png')); print('wrote graphs_vs_force.png / .csv (%d points up to %s)' % (len(sel), 'the first yarn break' if has_b else 'the last step'))
    for n_ in notes: print(n_)
    print('wrote nu_curve.png, report_summary.json, %d strain maps, stretch_cells.csv in %s' % (len(set(r['eps_grip'] for r in rows_out)), f))

if __name__ == '__main__':
    main()
