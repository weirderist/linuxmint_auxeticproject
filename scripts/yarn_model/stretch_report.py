#!/usr/bin/env python3
"""stretch_report.py - strain maps and the Poisson's ratio curve of a stretch test (stretch_test.py output) as PNG images (Pillow; the venv has no matplotlib). 2026-12-08, task 13.
Local strain: the gauge (between the grips) is cut into cells of --cell stitches x --cell courses in the step-0 state (grips on, no pull). In each cell the in-plane affine map from step 0 to the
pulled state is fitted to the yarn axis points (least squares); the stretch of the material lines along the wales and the courses gives eps_long and eps_trans. In-plane = the fabric seen from
above, as the phone video + Tracker measurement of data/pattern1_npr saw it. Local nu = -eps_trans / eps_long. The whole-fabric nu is stretch_test's (marker bands, as tape marks).
Usage: python stretch_report.py <stretch folder> [--measured data/pattern1_npr/data.csv] [--cell 2]
Writes into the folder: stretch_cells.csv, graphs_vs_force.png (K's three graphs: nu, longitudinal and transverse strain against the grip force, 0 to the first break), nu_curve.png (nu, transverse strain, grip force to rupture with the yarn breaks), map_grip<strain>.png (eps_long | eps_trans | local nu, on the pulled shape)."""
import argparse, csv, glob, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BLUE, RED, GREY = np.array([33, 102, 172]), np.array([178, 24, 43]), (190, 190, 190)

def font(n):
    try: return ImageFont.load_default(size=n)
    except TypeError: return ImageFont.load_default()

def axis(path): return np.loadtxt(path, delimiter=',', skiprows=1)[:, 1:4]

def marker_sets(P0, ax, lo, hi):
    """MATERIAL marker sets chosen ONCE at step 0 (review 2026-12-11): (points within +-5 % of the gauge of 1/4 of it, the same at 3/4, all points between).
    Before, the bands were fixed in SPACE in the current stretched span, so their mean moved with the grip and eps_long equalled the grip strain; now the
    same yarn points are followed, like tape marks on the fabric. Cuts keep every vertex and its order, so the indices stay valid."""
    g = hi - lo; s = P0[:, ax]
    return (np.flatnonzero(np.abs(s - (lo + 0.25*g)) < 0.05*g), np.flatnonzero(np.abs(s - (lo + 0.75*g)) < 0.05*g),
            np.flatnonzero((s > lo + 0.25*g) & (s < lo + 0.75*g)))

def marks_at(P, ax, tr, M):
    """(marker a, marker b, transverse extent 2nd-98th percentile of the middle set) of positions P for the marker sets M."""
    mid = P[M[2], tr]; return float(P[M[0], ax].mean()), float(P[M[1], ax].mean()), float(np.percentile(mid, 98) - np.percentile(mid, 2))

def material_strains(f, rec, files=None):
    """{grip strain: (eps_long, eps_trans)} recomputed from the saved axis_grip*.csv with the material markers of step 0 (works for runs made before the fix)."""
    ax = rec['axis']; tr = 1 - ax; P0 = axis(os.path.join(f, 'axis_grip0.000.csv')); M = marker_sets(P0, ax, rec['grip_lo'], rec['grip_hi'])
    a0, b0, w0 = marks_at(P0, ax, tr, M); out = {}
    for p in files or glob.glob(os.path.join(f, 'axis_grip*.csv')):
        P = axis(p)
        if len(P) != len(P0): continue
        a, b, w = marks_at(P, ax, tr, M); out[round(float(re.search(r'axis_grip([0-9.]+)\.csv$', p).group(1)), 6)] = ((b - a)/(b0 - a0) - 1.0, w/w0 - 1.0)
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
        out.append(dict(i=int(i), j=int(j), corners=corners, el=float(np.linalg.norm(F[:, 0]) - 1), et=float(np.linalg.norm(F[:, 1]) - 1)))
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
    for v in np.linspace(xa, xb, 6): d.line([(X(v), y1), (X(v), y1 + 5)], fill='black'); d.text((X(v) - 12, y1 + 8), '%.2f' % v, fill='black', font=font(12))
    for v in np.linspace(ya, yb, 6): d.line([(x0 - 5, Y(v)), (x0, Y(v))], fill='black'); d.text((x0 - 48, Y(v) - 7), '%+.2f' % v, fill='black', font=font(12))
    if ya < 0 < yb: d.line([(x0, Y(0)), (x1, Y(0))], fill=(200, 200, 200))
    d.text(((x0 + x1)/2 - 60, y1 + 26), xl, fill='black', font=font(14))          # the y quantity is in the title (yl kept for the call sites)
    for n, (sx, sy, rgb, kind, label) in enumerate(series):
        k = np.isfinite(sx) & np.isfinite(sy); P = [(X(a), Y(b)) for a, b in zip(sx[k], sy[k])]
        if kind == 'line' and len(P) > 1: d.line(P, fill=rgb, width=3)
        for q in P: r = 4 if kind == 'line' else 2; d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=rgb)
        d.text((x1 - 230, y0 + 10 + 20*n), label, fill=rgb, font=font(13))

def main():
    A = argparse.ArgumentParser(description=__doc__.split('\n')[0]); A.add_argument('folder')
    A.add_argument('--measured', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'pattern1_npr', 'data.csv')); A.add_argument('--cell', type=float, default=2.0); A.add_argument('--map-every', type=float, default=0.05, help='grip strain between strain maps (the last step always gets one)')
    g = A.parse_args(); f = g.folder; rec = json.load(open(os.path.join(f, 'stretch_summary.json')))
    ax = rec['axis']; tr = 1 - ax; lo, hi = rec['grip_lo'], rec['grip_hi']; pl, pt = g.cell*rec['pitch_long'], g.cell*rec['pitch_trans']
    P0 = axis(os.path.join(f, 'axis_grip0.000.csv')); rows_out = []; files = sorted(glob.glob(os.path.join(f, 'axis_grip*.csv')), key=lambda p: float(re.search(r'axis_grip([0-9.]+)\.csv$', p).group(1)))
    for p in files:
        eg = float(re.search(r'axis_grip([0-9.]+)\.csv$', p).group(1))
        if eg == 0 or (abs(eg/g.map_every - round(eg/g.map_every)) > 1e-6 and p != files[-1]): continue          # maps every --map-every of grip strain, and the last step
        cs = cells(P0, axis(p), ax, tr, lo, hi, pl, pt)
        draw_map(cs, eg, os.path.join(f, 'map_grip%.3f.png' % eg), '(%s, cells %g x %g stitches, strains against step 0)' % (rec['direction'], g.cell, g.cell))
        rows_out += [dict(eps_grip=eg, i=c['i'], j=c['j'], eps_long=c['el'], eps_trans=c['et']) for c in cs]
    if rows_out:
        with open(os.path.join(f, 'stretch_cells.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(rows_out[0])); w.writeheader(); w.writerows(rows_out)
    if not rec.get('material_markers'):          # runs made before 2026-12-11: eps_long / eps_trans recomputed with material markers from the saved positions
        ms = material_strains(f, rec, files)
        for r in rec['rows']:
            k = round(float(r['eps_grip']), 6)
            if k in ms: r['eps_long'], r['eps_trans'] = ms[k]
        print('strains recomputed with MATERIAL markers from %d saved steps (the run predates the fix)' % len(ms))
    R = [r for r in rec['rows'] if r['eps_long'] and r['eps_long'] == r['eps_long']]; el = np.array([r['eps_long'] for r in R]); et = np.array([r['eps_trans'] for r in R])
    allr = rec['rows']; eg_all = np.array([r['eps_grip'] for r in allr]); F = np.array([r.get('force_N', np.nan) for r in allr], float); brk = np.array([r.get('breaks', 0) for r in allr])
    series_nu = [(el, -et/el, (178, 24, 43), 'line', 'model (marker bands)')]; series_et = [(el, et, (178, 24, 43), 'line', 'model')]
    if g.measured and os.path.exists(g.measured):
        M = [r for r in csv.DictReader(open(g.measured)) if r.get('usable') == '1']
        ml = np.array([float(r['eps_long']) for r in M]); mt = np.array([float(r['eps_trans']) for r in M])
        series_nu.append((ml, -mt/ml, (90, 90, 90), 'dot', 'measured (usable rows)')); series_et.append((ml, mt, (90, 90, 90), 'dot', 'measured (usable rows)'))
    img = Image.new('RGB', (1000, 1330), 'white'); d = ImageDraw.Draw(img)
    fs = [(eg_all, F, (33, 102, 172), 'line', 'grip force')]
    if (brk > 0).any(): k = np.diff(np.r_[0, brk]) > 0; fs.append((eg_all[k], F[k], (178, 24, 43), 'dot', 'steps with yarn breaks (total %d)' % brk.max()))
    if np.isfinite(F).any(): chart(d, (90, 950, 960, 1280), fs, 'grip strain', 'force (N)', 'grip force (N) to rupture%s' % (('; torn at grip strain %.2f' % rec['torn_at_grip_strain']) if rec.get('torn_at_grip_strain') is not None else ('; not torn (stopped at %.2f)' % eg_all.max())))
    chart(d, (90, 70, 960, 400), series_nu, 'longitudinal strain (wale)' if ax == 1 else 'longitudinal strain (course)', 'Poisson\'s ratio', 'Poisson\'s ratio  nu = -eps_trans / eps_long')
    chart(d, (90, 520, 960, 850), series_et, 'longitudinal strain', 'transverse strain', 'transverse strain (positive = widens: auxetic)')
    # K 2026-12-10 (task 77, point 6): THREE graphs from zero external force up to the force at break: nu, longitudinal strain, transverse strain against the
    # grip force, in step order up to the first step with a yarn break (after it the force falls and the curve would fold back)
    ok = np.array([r.get('eps_long') is not None and r['eps_long'] == r['eps_long'] for r in allr])          # step 0 (zero force, zero strain) included
    b1 = int(np.argmax(brk > 0)) if (brk > 0).any() else len(allr) - 1
    if (brk > 0).any() and allr[b1].get('force_N_precut') is not None:          # the break step at the moment of break (before the cut and re-relax), review 2026-12-11
        F = F.copy(); F[b1] = allr[b1]['force_N_precut']; allr = [dict(r) for r in allr]; allr[b1].update(eps_long=allr[b1]['eps_long_precut'], eps_trans=allr[b1]['eps_trans_precut'])
    sel = np.flatnonzero(ok[:b1 + 1] & np.isfinite(F[:b1 + 1]))
    if len(sel) >= 2:
        Fs = F[sel]; L = np.array([allr[i]['eps_long'] for i in sel], float); T = np.array([allr[i]['eps_trans'] for i in sel], float); brk_note = ('; first yarn break at %.3g N' % F[b1]) if (brk > 0).any() else '; no yarn break reached'
        im2 = Image.new('RGB', (1000, 1330), 'white'); d2 = ImageDraw.Draw(im2); red = (178, 24, 43)
        nz = L != 0          # nu is undefined at zero strain (step 0)
        chart(d2, (90, 70, 960, 400), [(Fs[nz], -T[nz]/L[nz], red, 'line', 'model (marker bands)')], 'grip force (N)', "Poisson's ratio", "Poisson's ratio nu = -eps_trans / eps_long, 0 to break%s" % brk_note)
        chart(d2, (90, 510, 960, 840), [(Fs, L, red, 'line', 'model')], 'grip force (N)', 'longitudinal strain', 'longitudinal strain (%s, marker bands), 0 to break' % ('wale' if ax == 1 else 'course'))
        chart(d2, (90, 950, 960, 1280), [(Fs, T, red, 'line', 'model')], 'grip force (N)', 'transverse strain', 'transverse strain (positive = widens: auxetic), 0 to break')
        im2.save(os.path.join(f, 'graphs_vs_force.png')); print('wrote graphs_vs_force.png (%d steps up to %s)' % (len(sel), 'the first break' if (brk > 0).any() else 'the last step'))
    img.save(os.path.join(f, 'nu_curve.png')); print('wrote nu_curve.png, %d strain maps, stretch_cells.csv in %s' % (len(set(r['eps_grip'] for r in rows_out)), f))

if __name__ == '__main__':
    main()
