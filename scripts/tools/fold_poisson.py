"""Poisson's Ratio test (K, S8 19 Dec): the fold (biaxial) Poisson's ratios of a RELAXED piece, from its geometry alone, no pull.
A biaxial load (bursting-type) opens every fold; the shortcut here takes the end state as known: the folded piece opens to the length it has along
its own surface. So, per axis, unfolding strain eps = full / folded - 1, and the secant Poisson's ratios between the folded and the fully open state:
  nu_x = -eps_y / eps_x   (pull along x = the course direction, lateral y)
  nu_y = -eps_x / eps_y   (pull along y = the wale direction, lateral x)
  nu_A = (1 - (1 + eps_A) / (1 + eps_p)) / eps_p   (area: the lateral strain the whole-piece AREA gain implies per unit strain along the axis that opens
         most, eps_p = max(eps_x, eps_y); equals nu of that axis when the folds are uniform over the piece)
Negative = auxetic (NPR). A ratio is reported only when its pull-axis strain is >= FLOOR.
MEASURE: every stitch window (equal arc shares of the course yarn, ordered by built position) is split 2 x 2 at its median built x and y; samples on a
half-stitch grid are the mean of the four quarter cells around each grid node, i.e. every sample averages ONE STITCH x ONE COURSE of yarn. Two samples per
stitch see a fold that turns between rows (garter's 2-course accordion: one sample per stitch sits on its slopes and misses it); the one-stitch average
cancels the knitted loop's own 3-D shape, which repeats every stitch and is not a fold (without it plain jersey showed 28-36 % false unfolding).
FOLDED length along a line = sum of chords over ONE PATTERN REPEAT (the smallest period of the stitch matrix along that axis); FULL = the path through every
stitch of the same span; BASELINE = the same chords in the as-knit flat build (judge's CPI / WPI). A fold repeats with the knit / purl pattern (H-TM, REPORT_NOTES
6.19), so the chord over one repeat spans one whole fold, while slow curl or roll of a small piece bends a chord of length p by only ~p^2 / (24 r^2): curl is not
counted as fold (a plain-axis chord over 1 stitch shows no fold). LIMIT: a pattern that does not repeat inside the piece (random, one Anas tile) has one chord
across the piece, so its edge curl IS counted (flagged). AREA: the same, with quads over one repeat (folded) and over every stitch (full).
The ratios are the fold-only answer: unfolding never shortens a line, so they are <= 0 or not defined (no fold along the pull axis). Baseline lengths and
areas (the flat build at the judge's CPI / WPI) are reported beside them, not used in the ratios: they carry the in-plane relaxation of the loops as well.
    python scripts/tools/fold_poisson.py <relaxed folder> ...      (writes <folder>/fold_poisson.json)"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'yarn_model'))
import stretch_report as SR

TURN_MAX = 20.0      # degrees between repeat chords above which the line is called rolled (UNSOURCED: a flag for the reader, changes no value)
SUB = 2
FLOOR = 0.07          # the NOISE FLOOR, measured (S8 19 Dec): the largest unfolding strain on plain jersey (no knit / purl change, so no fold by H-TM; residual curl
                      # and loop shape), t-jersey-12-pn x 0.069 / y 0.015, t-jersey-24-bar-pn 0.021 / 0.064. Below it a strain is not told apart from no fold


def period(M, axis):
    """Smallest repeat of matrix M (rows = courses, columns = stitches) along axis 1 (x, across the stitches) or 0 (y, along the courses)."""
    M = np.asarray(M); n = M.shape[axis]
    return next(p for p in range(1, n + 1) if n % p == 0 and np.array_equal(M, np.roll(M, -p, axis=axis)))


def grid(A, Ab, nc, ns, sub=2):
    """(G, Gb), each (nc*sub, ns*sub, 3): relaxed and as-built mean point of every sub-cell of every stitch window (the window split sub x sub at its
    own median built x and y, so no sub-cell is empty). sub 2 puts a sample on each side of a fold crease between rows; 1 sample per stitch sits on the
    slopes of a 2-row accordion (garter) and misses it."""
    Pb = SR.material_coords(A, Ab); crs = A[:, 0].astype(int); G = np.full((nc*sub, ns*sub, 3), np.nan); Gb = G.copy()
    for k in range(nc):
        m = crs == k; Y, Yb = A[m, 1:4], Pb[m]
        if len(Y) < ns*sub*sub: continue
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]; j = np.minimum((s/s[-1]*ns).astype(int), ns - 1)
        o = np.argsort([Yb[j == i, 0].mean() for i in range(ns)])          # courses are knitted back and forth: order by built x
        for c, i in enumerate(o):
            w = j == i; qx = np.digitize(Yb[w, 0], np.quantile(Yb[w, 0], np.arange(1, sub)/sub)); qy = np.digitize(Yb[w, 1], np.quantile(Yb[w, 1], np.arange(1, sub)/sub))
            for a in range(sub):
                for b in range(sub):
                    q = (qx == a) & (qy == b)
                    if q.any(): G[k*sub + b, c*sub + a], Gb[k*sub + b, c*sub + a] = Y[w][q].mean(0), Yb[w][q].mean(0)
    return G, Gb


def stitch_average(G):
    """Mean of each 2 x 2 block of quarter cells (G from grid(sub=2)): samples every half stitch, each averaging one stitch x one course of yarn."""
    return 0.25*(G[:-1, :-1] + G[:-1, 1:] + G[1:, :-1] + G[1:, 1:])


def _chords(L, p):
    """(folded, full) length of one line L (n, 3) over its whole repeats of p points."""
    m = (len(L) - 1)//p
    if m < 1: return np.nan, np.nan
    seg = lambda Q: float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())
    return seg(L[:m*p + 1:p]), seg(L[:m*p + 1])


def _area(G, py, px, step=None):
    """Sum of 3-D triangle areas of grid G (rows, cols, 3) over its whole py x px repeats, sampled every (py, px) points (folded) or every point (step 1, full)."""
    ny, nx = (G.shape[0] - 1)//py*py, (G.shape[1] - 1)//px*px
    if ny < 1 or nx < 1: return np.nan
    sy, sx = (py, px) if step is None else (step, step)
    Q = G[:ny + 1:sy, :nx + 1:sx]; a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, :-1], Q[1:, 1:]
    t = lambda u, v, w: 0.5*np.linalg.norm(np.cross(v - u, w - u), axis=-1)
    return float(np.sum(t(a, b, d) + t(a, d, c)))          # NaN if a sub-cell is missing: reported, not hidden


def _turn(L, p):
    """Median angle (degrees) between consecutive repeat chords of line L: ~0 on a folded but flat-lying piece, ~p / r on a piece rolled to radius r."""
    C = np.diff(L[:(len(L) - 1)//p*p + 1:p], axis=0)
    if len(C) < 2: return np.nan
    u = C/np.linalg.norm(C, axis=1, keepdims=True); return float(np.degrees(np.median(np.arccos(np.clip((u[1:]*u[:-1]).sum(1), -1, 1)))))


def ratios(ex, ey, eA):
    d = lambda num, den: (-num/den if den >= FLOOR else None)
    ep = max(ex, ey)
    return dict(nu_x=d(ey, ex), nu_y=d(ex, ey), nu_area=((1 - (1 + eA)/(1 + ep))/ep if ep >= FLOOR else None))


def work_average(W, V):
    """K S8 20 Dec: a curling fabric shows NPR while it unrolls, but cheaply; what counts is the WORK it takes. Work-weighted mean NPR = (integral of nu dW) / (work spanned):
    trapezoids over consecutive points with both values known (gaps skipped). Returns (mean, work spanned) or (None, 0) when fewer than two usable points."""
    num = den = 0.0
    for (w0, v0), (w1, v1) in zip(zip(W, V), list(zip(W, V))[1:]):
        if None in (w0, v0, w1, v1) or w1 <= w0: continue
        num += 0.5*(v0 + v1)*(w1 - w0); den += w1 - w0
    return (num/den, den) if den > 0 else (None, 0.0)


def auxeticity(W, V):
    """K S8 20 Dec: OVERALL AUXETICITY of a work-NPR curve whose V are TANGENT NPRs (the response to each extra bit of work): mean = (integral of nu dW) / W_span (work-weighted
    mean NPR), share = fraction of the work spent while nu < 0 (zero crossings split linearly), strength = (integral of min(nu, 0) dW) / W_span. Trapezoids; a point repeated at
    the same W makes a step. Returns dict(mean, share, strength, work) or None values when fewer than two usable points."""
    num = neg = dep = den = 0.0
    P = [(w, v) for w, v in zip(W, V) if w is not None and v is not None]
    for (w0, v0), (w1, v1) in zip(P, P[1:]):
        dw = w1 - w0
        if dw <= 0: continue
        num += 0.5*(v0 + v1)*dw; den += dw
        if v0 < 0 and v1 < 0: neg += dw; dep += 0.5*(v0 + v1)*dw
        elif (v0 < 0) != (v1 < 0):          # crosses zero inside the segment
            f = v0/(v0 - v1); wn = f*dw if v0 < 0 else (1 - f)*dw; neg += wn; dep += 0.5*min(v0, v1)*wn
    return dict(mean=num/den, share=neg/den, strength=dep/den, work=den) if den > 0 else dict(mean=None, share=None, strength=None, work=0.0)


def measure(G, Gb, px, py, sub=1):
    """All lengths (mm), areas (mm^2), strains and ratios. px / py: pattern repeats in stitches / courses; G / Gb carry sub samples per stitch.
    The full / folded excess of the FLAT BUILD (loop shape between samples, no fold) is divided out: eps = (S / F) / (S_b / F_b) - 1."""
    out = dict(repeat_x_stitches=px, repeat_y_courses=py, samples_per_stitch=sub)
    qx, qy = min(px*sub, G.shape[1] - 1), min(py*sub, G.shape[0] - 1)          # a repeat longer than the piece: one chord across the piece (curl flagged)
    for name, p, lines in (('x', qx, [(G[k], Gb[k]) for k in range(G.shape[0])]), ('y', qy, [(G[:, i], Gb[:, i]) for i in range(G.shape[1])])):
        F = S = Fb = Sb = 0.0; n = 0; tw = []
        for L, Lb in lines:
            if not (np.isfinite(L).all() and np.isfinite(Lb).all()): continue
            f, s_ = _chords(L, p); fb, sb = _chords(Lb, p)
            if np.isfinite(f): F, S, Fb, Sb, n = F + f, S + s_, Fb + fb, Sb + sb, n + 1; tw.append(_turn(L, p))
        e = (S/F)/(Sb/Fb) - 1
        out[name] = dict(folded_mm=F/n, full_mm=F/n*(1 + e), baseline_mm=Fb/n, repeats=(len(lines[0][0]) - 1)//p, eps=e, eps_baseline=Fb/F - 1,
                         lines=n, chord_turn_deg=float(np.nanmedian(tw)) if np.isfinite(tw).any() else None)
    q = lambda H, step=None: _area(H, qy, qx, step)
    Af, As, Abf, Abs = q(G), q(G, 1), q(Gb), q(Gb, 1); e = (As/Af)/(Abs/Abf) - 1
    out['area'] = dict(folded_mm2=Af, full_mm2=Af*(1 + e), baseline_mm2=Abf, eps=e, eps_baseline=Abf/Af - 1)
    out['surface'] = ratios(out['x']['eps'], out['y']['eps'], e)
    out['curl_counted'] = [a for a in ('x', 'y') if out[a]['repeats'] < 2 or (out[a]['chord_turn_deg'] or 0) > TURN_MAX]
    return out


def run(d):
    m = json.load(open(os.path.join(d, 'meta.json'))); nc, ns = int(m['courses']), int(m['stitches_per_course'])
    A = np.loadtxt(os.path.join(d, 'relaxed_axis.csv'), delimiter=',', skiprows=1); Ab = np.loadtxt(os.path.join(d, 'fab_axis.csv'), delimiter=',', skiprows=1)
    G, Gb = (stitch_average(H) for H in grid(A, Ab, nc, ns, SUB)); M = m['matrix']
    out = measure(G, Gb, period(M, 1), period(M, 0), SUB)
    out.update(source='scripts/tools/fold_poisson.py', floor=FLOOR, courses=nc, stitches=ns, axes='x = along the courses (across the wales), y = along the wales')
    json.dump(out, open(os.path.join(d, 'fold_poisson.json'), 'w'), indent=1)
    return out


def _self_check():
    """Synthetic sheets with known answers (assert-based; runs in < 1 s)."""
    ny, nx, p = 13, 25, 1.0
    yy, xx = np.mgrid[0:ny, 0:nx].astype(float); flat = np.stack([xx*p, yy*p, 0*xx], -1)
    # corrugation along x with a 2-stitch repeat (rib-like): z alternates +-h; y flat -> eps_y 0, nu_x = 0, nu_y undefined
    h = 0.5; G = flat.copy(); G[..., 2] = h*((xx % 2)*2 - 1)
    r = measure(G, flat, 2, 1); ex = np.hypot(p, 2*h)/p - 1
    assert abs(r['x']['eps'] - ex) < 1e-9 and abs(r['y']['eps']) < 1e-12 and r['surface']['nu_x'] == 0 and r['surface']['nu_y'] is None, r
    # egg-box (folds both ways, same depth): nu_x = nu_y = -1, area gain = (1 + e)^2 to first order
    G2 = flat.copy(); G2[..., 2] = h*((xx % 2)*2 - 1) + h*((yy % 2)*2 - 1)
    r2 = measure(G2, flat, 2, 2); assert abs(r2['surface']['nu_x'] + 1) < 1e-9 and abs(r2['surface']['nu_y'] + 1) < 1e-9 and r2['surface']['nu_area'] < 0, r2
    # rolled plain sheet (1-stitch repeat), radius 4: no fold counted although the plan length collapses
    R = 4.0; G3 = np.stack([R*np.sin(xx*p/R), yy*p, R*(1 - np.cos(xx*p/R))], -1)
    r3 = measure(G3, flat, 1, 1); assert r3['x']['eps'] == 0 and r3['surface']['nu_x'] is None and r3['surface']['nu_area'] is None, r3
    # the same wiggle in the flat build (loop shape, no fold) is divided out
    W = flat.copy(); W[..., 2] = 0.2*((xx % 2)*2 - 1); r4 = measure(W, W, 2, 1); assert abs(r4['x']['eps']) < 1e-12 and abs(r4['area']['eps']) < 1e-12, r4
    # a long repeat on a rolled sheet: the roll enters the chords, so the axis is flagged
    r5 = measure(G3, flat, 6, 1); assert r5['x']['eps'] > 0.05 and 'x' in r5['curl_counted'] and 'y' not in r5['curl_counted'], r5
    # a one-stitch wiggle sampled at half stitches (loop shape) is removed by the stitch average
    Z = np.stack(np.mgrid[0:2*ny, 0:2*nx].astype(float)[::-1], -1)*0.5; Z = np.concatenate([Z, 0.3*((np.indices(Z.shape[:2]).sum(0) % 2)*2 - 1)[..., None]], -1)
    Zb = Z.copy(); Zb[..., 2] = 0; r6 = measure(stitch_average(Z), stitch_average(Zb), 1, 1, 2); assert abs(r6['x']['eps']) < 1e-12 and abs(r6['y']['eps']) < 1e-12, r6
    print('fold_poisson self-check OK')


if __name__ == '__main__':
    if len(sys.argv) == 1 or sys.argv[1] == '--self-check': _self_check(); sys.exit()
    for d in sys.argv[1:]:
        r = run(d); s = r['surface']; f = lambda v: 'n/a' if v is None else '%+.3f' % v; x, y, a = r['x'], r['y'], r['area']
        print('%s: repeat %d x %d | x folded %.2f full %.2f base %.2f eps %.3f turn %s | y folded %.2f full %.2f base %.2f eps %.3f turn %s | area folded %.1f full %.1f base %.1f eps %.3f | nu_x %s nu_y %s nu_A %s%s' % (
            os.path.basename(os.path.normpath(d)), r['repeat_x_stitches'], r['repeat_y_courses'], x['folded_mm'], x['full_mm'], x['baseline_mm'], x['eps'], x['chord_turn_deg'],
            y['folded_mm'], y['full_mm'], y['baseline_mm'], y['eps'], y['chord_turn_deg'], a['folded_mm2'], a['full_mm2'], a['baseline_mm2'], a['eps'], f(s['nu_x']), f(s['nu_y']), f(s['nu_area']),
            ' | CURL COUNTED along ' + ','.join(r['curl_counted']) if r['curl_counted'] else ''))
