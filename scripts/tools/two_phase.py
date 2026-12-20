"""Two-phase Poisson's ratio curve (K's method, S8 19 Dec 21:15 and 21:40): mechanical work against NPR x, NPR y and NPR by area for a fabric without pulling it,
from (i) the fabric's UNFOLDING TEST (scripts/tools/fold_poisson.py: folded and as-knit lengths) and (ii) a CACHED BIAXIAL CLIP TEST of a JERSEY of the same setting
(stretch_test --direction biaxial; data/jersey_biaxial/<setting key>/).

PHASES (K): UNFOLDING (folds open, loops move: little force, large traverse) then AFTER UNFOLDING (folds gone, loops locked: steep force to the break). K: after
unfolding every fabric of one setting is the same, whatever its pattern.
1. JERSEY BOUNDARY = the crossover from bending- to stretching-dominated deformation (Ding et al. 2023, arXiv:2307.12360: a knit's J-shaped tensile curve, bending
   energy dominant first, stretching energy dominant after): the first traverse at which more than HALF of the external work of a step goes into yarn STRETCHING energy
   (and stays so for the next two steps), interpolated inside the step. Cross-checks recorded: the knee of a two-segment fit of force vs traverse, and the geometric end
   (folds left below the fold test's noise floor). K suggested the geometric match; for jersey the fold test finds no folds by construction (curl is excluded), so the
   energy crossover is the primary rule.
2. LOCKED STATE, common to the setting: the jersey's interior band lengths at the boundary over the same bands in the FLAT BUILD (as-knit grid of the judge's CPI / WPI,
   shared by every pattern of the setting): lambda_x, lambda_y, lambda_A.
3. FABRIC UNFOLDING END: (1 + eps_k) = lambda_k x baseline_k / folded_k (fold test lengths of the fabric, per axis; area alike) -> NPR x / y / area at the end of
   unfolding (fold_poisson.ratios, same floor rule). These can be positive or negative (positive when a pattern is longer than the locked state along one axis).
4. FABRIC UNFOLDING WORK (K: same force, different distance): force per mm of clipped edge = the jersey's mean unfolding force (its work / traverse to the boundary) over
   its as-knit perimeter; x the fabric's as-knit perimeter x the fabric's unfolding traverse = max over the axes of (lambda_k baseline_k - folded_k) / 2 (both sides move).
5. FABRIC UNFOLDING CURVE (K: the jersey's shape, scaled from 0 to the fabric's end value): tau = work / unfolding work; NPR(tau) = end value x the jersey's NPR(tau) /
   its end value when that is well conditioned (|end| >= 0.05, normalised curve within [-0.5, 1.5]); else the jersey's area-gain progress; else linear in tau.
6. AFTER UNFOLDING: the jersey's curve from its boundary on, strains CHAINED (finite strains multiply): (1 + eps_total) = (1 + eps_unfolding_end) x L_jersey(s) / L_jersey(boundary),
   so the curve is continuous at the join; NPRs are secants from the fabric's relaxed state. Force scaled by the perimeter ratio, traverse by the size ratio, work by both.
    python scripts/tools/two_phase.py <relaxed fabric folder>            (needs fold_poisson.json; writes two_phase.csv / .json / .png)
    python scripts/tools/two_phase.py --cache <jersey biaxial run folder>  (stores a finished jersey biaxial run under its setting)"""
import csv, json, os, shutil, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); CACHE = os.path.join(ROOT, 'data', 'jersey_biaxial'); sys.path.insert(0, HERE)
import fold_poisson as FP
KGF = 9.80665
SHARE = 0.5          # 'dominant' = more than half of the step's external work stored as yarn stretching energy (Ding et al. 2023 name the regimes; the 0.5 split is the definition of dominant)


def setting_key(m):
    """Cache key of a run's yarn and density setting (meta.json): count, twist (0 = the default for the count), CPI, WPI."""
    st = m.get('structure') if isinstance(m.get('structure'), dict) else {}
    f = lambda v: ('%g' % float(v)) if v not in (None, '') else '0'
    return 'ne%s_tpi%s_cpi%s_wpi%s' % (f(m.get('ne')), f(m.get('tpi', st.get('tpi'))), f(m.get('cpi')), f(m.get('wpi')))


def _f(v):
    try: x = float(v); return x if np.isfinite(x) else None
    except (TypeError, ValueError): return None


def size(m):
    """(x, y) as-knit size in mm from meta.json: stitches x W, courses x C."""
    return float(m['stitches_per_course'])*float(m['W']), float(m['courses'])*float(m['C'])


def knee(s, F):
    """Traverse of the knee of a continuous two-segment linear fit of F(s) (least squares over every interior breakpoint)."""
    s, F = np.asarray(s, float), np.asarray(F, float); best = (np.inf, None)
    for j in range(2, len(s) - 2):
        b = s[j]; X = np.c_[np.ones_like(s), s, np.maximum(s - b, 0.0)]; c, *_ = np.linalg.lstsq(X, F, rcond=None); r = float(((X @ c - F)**2).sum())
        if r < best[0]: best = (r, b)
    return best[1]


def tare(rows, jsum=None):
    """GHOST G 2026-12-20: TARE the jersey run as a zeroed dynamometer does (Singal 2024 SI p. 17; the uniaxial report's force_tared_N). The flat clipped
    start (--biax-start built) is pre-stressed: it pushes OUT on the clips (local 12 x 12: step-0 force -1.05 / -1.27 N), so the logged work starts
    NEGATIVE and the 'unfolding force' read from it is negative. F_t = F - F0, W_t = W - F0 s (F0 = the step-0 force, constant). Returns (rows, jsum, F0)."""
    r0 = next((r for r in rows if str(r.get('step')) == '0'), None); F0 = _f(r0.get('force_N')) if r0 else None
    if not F0: return rows, jsum, 0.0
    # per axis when the run logs per-axis side moves (S8 c26713e equal-tension drive: s_x_mm, s_y_mm differ): W_t = W - F0x s_x - F0y s_y with F0x / F0y the
    # step-0 normal forces of the x sides (left + right) / y sides (bottom + top); the corner clips' cross components are left out (small; approximation)
    f0 = [_f(r0.get(k)) for k in ('force_left_N', 'force_right_N', 'force_bottom_N', 'force_top_N')]
    per_axis = None not in f0 and _f(r0.get('s_x_mm')) is not None
    F0x, F0y = (f0[0] + f0[1], f0[2] + f0[3]) if per_axis else (None, None)
    def w0(r):
        if per_axis and _f(r.get('s_x_mm')) is not None and _f(r.get('s_y_mm')) is not None: return F0x*_f(r['s_x_mm']) + F0y*_f(r['s_y_mm'])
        return F0*(_f(r.get('s_mm')) or 0.0)
    out = []
    for r in rows:
        q = dict(r)
        if _f(r.get('work_J')) is not None: q['work_J'] = _f(r['work_J']) - w0(r)/1000
        if _f(r.get('force_N')) is not None: q['force_N'] = _f(r['force_N']) - F0
        out.append(q)
    if jsum and jsum.get('first_break'):
        jsum = dict(jsum); fb = dict(jsum['first_break']); s_ = _f(fb.get('s_mm')) or 0.0
        rb = next((r for r in rows if r.get('step') not in (None, '', 'relaxed') and (_f(r.get('breaks')) or 0)), None)          # the break row carries s_x / s_y
        if _f(fb.get('work_J')) is not None: fb['work_J'] = _f(fb['work_J']) - (w0(rb) if (per_axis and rb is not None) else F0*s_)/1000
        if _f(fb.get('force_N')) is not None: fb['force_N'] = _f(fb['force_N']) - F0
        jsum['first_break'] = fb
    return out, jsum, F0


def boundary(rows):
    """Jersey unfolding end from its biaxial rows (steps >= 0, before the first break). Returns dict(s, frac, k, method, estimates)."""
    R = [r for r in rows if r.get('step') not in (None, '', 'relaxed') and not (_f(r.get('breaks')) or 0)]
    s = np.array([_f(r.get('s_mm')) or 0.0 for r in R]); W = np.array([(_f(r.get('work_J')) or 0.0)*1000 for r in R])          # N mm, as the energies
    S = np.array([_f(r.get('e_stretch')) if _f(r.get('e_stretch')) is not None else np.nan for r in R])
    est = {}
    if np.isfinite(S).all() and len(R) > 3:
        sh = np.r_[np.nan, np.diff(S)/np.where(np.diff(W) > 1e-12, np.diff(W), np.nan)]          # share of each step's work stored as stretching
        for k in range(1, len(R)):          # the step where the regime switches MIXES the two regimes: share_k = a (1 - phi) + b phi, a = the share of the step before,
            nxt = sh[k:k + 3]                 # b = the share of the step after (stretching-dominated); the switch sits phi of the step before its end
            if np.isfinite(sh[k]) and sh[k] > SHARE and (np.nan_to_num(nxt, nan=0.0) > SHARE).all():
                a = sh[k - 1] if (k > 1 and np.isfinite(sh[k - 1])) else 0.0; b = sh[k + 1] if (k + 1 < len(sh) and np.isfinite(sh[k + 1])) else sh[k]
                phi = float(np.clip((sh[k] - a)/(b - a), 0, 1)) if b != a else 1.0
                F0 = _f(R[k - 1].get('force_N')) or 0.0; dW = W[k] - W[k - 1]          # phi is a share of the step's WORK; before the switch the force is the unfolding force (K: constant
                sw = s[k - 1] + (1 - phi)*dW/F0 if (F0 > 0 and R[k].get('control') != 'tension') else s[k] - phi*(s[k] - s[k - 1])          # equal-tension runs: W is not force_N x s (per-axis moves)          # while unfolding), so the work before the switch = F0 x distance
                est['energy'] = dict(s=float(np.clip(sw, s[k - 1], s[k]))); break
    F = np.array([_f(r.get('force_N')) or 0.0 for r in R])
    if len(R) >= 6: kb = knee(s, F); est['force_knee'] = None if kb is None else dict(s=float(kb))
    g = next((k for k, r in enumerate(R) if r.get('phase') == 'after_unfolding'), None); est['geometric'] = None if g is None else dict(k=g, s=float(s[g]))
    for m in ('energy', 'force_knee'):
        e = est.get(m)
        if e:
            k = int(np.clip(np.searchsorted(s, e['s']), 1, len(s) - 1)); t = float(np.clip((e['s'] - s[k - 1])/max(s[k] - s[k - 1], 1e-12), 0, 1))
            return dict(k=k, frac=t, s=e['s'], method=m, estimates=est), R
    return None, R


def at(R, k, t, key):
    """Value of a row column at the boundary: linear inside step k-1 -> k."""
    a, b = _f(R[k - 1].get(key)), _f(R[k].get(key))
    return None if a is None or b is None else a + t*(b - a)


def axis_lock(R, Wb):
    """S8 20 Dec (K): does each axis of the JERSEY lock at the same point? Per axis, the knee of its edge force against its own side move (tension columns of an
    equal-tension run; else the mean side forces of a displacement run against the common traverse), reported as the work at the knee. A displacement-driven run
    keeps pulling an axis that has finished, so its knees can lie apart; the equal-tension drive (stretch_test --biax-control tension) makes them meet."""
    out = {}
    for a, sides, L in (('x', ('force_left_N', 'force_right_N'), 'Ly'), ('y', ('force_bottom_N', 'force_top_N'), 'Lx')):
        t_ = [_f(r.get('tension_%s_N_mm' % a)) for r in R]
        if None in t_: t_ = [None if None in (_f(r.get(sides[0])), _f(r.get(sides[1])), _f(r.get(L))) else 0.5*(_f(r[sides[0]]) + _f(r[sides[1]]))/_f(r[L]) for r in R]
        s_ = [_f(r.get('s_%s_mm' % a)) if _f(r.get('s_%s_mm' % a)) is not None else _f(r.get('s_mm')) for r in R]
        ok = [i for i in range(len(R)) if t_[i] is not None and s_[i] is not None]
        if len(ok) < 6: out[a] = None; continue
        kb = knee([s_[i] for i in ok], [t_[i] for i in ok]); W = [(_f(R[i].get('work_J')) or 0.0)*1000 for i in ok]
        out[a] = None if kb is None else dict(s_mm=float(kb), work_J=float(np.interp(kb, [s_[i] for i in ok], W))/1000)
    if out.get('x') and out.get('y') and Wb > 0: out['lag_work_share'] = abs(out['x']['work_J'] - out['y']['work_J'])*1000/Wb
    out['control'] = next((r.get('control') for r in R if r.get('control')), 'displacement')
    return out


def combine(fold, fmeta, jrows, jsum, jmeta):
    """Returns (rows, info). rows: phase, work_J, work_kgfm, nu_x, nu_y, nu_area, eps_x, eps_y, eps_A, force_N."""
    info = dict(notes=[]); B, R = boundary(jrows)
    if B is None: info['notes'].append('jersey run: no unfolding end found (no stretching-dominated step and too few steps for a knee)'); return [], info
    k, t = B['k'], B['frac']; info['boundary'] = B
    ref = jsum.get('reference_built') or {}
    if not ref: info['notes'].append('jersey run has no reference_built (made before S8 22:00): cannot place the locked state'); return [], info
    Lb = {ax: at(R, k, t, 'L' + ax) for ax in ('x', 'y')}; Ab = at(R, k, t, 'A'); Wb = at(R, k, t, 'work_J')*1000; sb = B['s']
    if not (Wb > 0 and sb > 0):          # GHOST G: a non-positive unfolding work (untared pre-stressed start, or a boundary at the first step) gives every pattern W_unf <= 0
        info['notes'].append('jersey unfolding work to the boundary %.4g N mm over %.4g mm is not positive: no unfolding force to scale (tare the run; see tare())' % (Wb, sb)); return [], info
    lam = dict(x=Lb['x']/ref['Lx'], y=Lb['y']/ref['Ly'], A=Ab/ref['A'])
    e_unf = dict(x=lam['x']*fold['x']['baseline_mm']/fold['x']['folded_mm'] - 1, y=lam['y']*fold['y']['baseline_mm']/fold['y']['folded_mm'] - 1,
                 A=lam['A']*fold['area']['baseline_mm2']/fold['area']['folded_mm2'] - 1)
    nu_end = FP.ratios(e_unf['x'], e_unf['y'], e_unf['A'])
    (jx, jy), (fx, fy) = size(jmeta), size(fmeta); Pj, Pf = 2*(jx + jy), 2*(fx + fy)
    # K S8 20 Dec 15:20: the axes do NOT unfold over the same distance. Work on the x sides = edge tension x their width (y size) x the x elongation, likewise y; the old
    # rule charged the whole perimeter with the LONGER axis's traverse (an axis that had finished was still counted as unfolding). Per axis now; elongation = 2 x side move.
    sxb, syb = (at(R, k, t, c_) for c_ in ('s_x_mm', 's_y_mm')); sxb, syb = (sb if v is None else v for v in (sxb, syb))
    den = 2*(jy*sxb + jx*syb); f_edge = Wb/den if den > 0 else 0.0              # N per mm of clipped edge during the jersey's unfolding (mean; equal on both axes)
    d_unf = {a: max(0.0, lam[a]*fold[a]['baseline_mm'] - fold[a]['folded_mm']) for a in ('x', 'y')}          # the fabric's unfolding elongation per axis (mm)
    W_unf = f_edge*(fy*d_unf['x'] + fx*d_unf['y'])                              # N mm
    s_unf = {a: d_unf[a]/2 for a in ('x', 'y')}                                 # side move per axis
    sF, sS = Pf/Pj, (fx + fy)/(jx + jy)                                         # force and traverse scales jersey -> fabric
    info.update(locked_stretch=lam, unfolding_end_strain=e_unf, nu_unfolding_end=nu_end, unfolding_force_per_mm_edge_N=f_edge, fabric_unfolding_traverse_mm=s_unf, axis_lock=axis_lock(R, Wb),
                fabric_unfolding_work_J=W_unf/1000, jersey_boundary=dict(s_mm=sb, work_J=Wb/1000, force_N=at(R, k, t, 'force_N')), scale_force=sF, scale_traverse=sS)
    # unfolding curve: the jersey's shape over tau = W / W_boundary, scaled to the fabric's end values
    U = [(min(((_f(r['work_J']) or 0)*1000)/Wb, 1.0), {n: _f(r.get(n)) for n in ('nu_x', 'nu_y', 'nu_area', 'eps_A')}) for r in R[:k]] + [(1.0, {n: at(R, k, t, n) for n in ('nu_x', 'nu_y', 'nu_area', 'eps_A')})]
    out = [dict(phase='unfolding', work_J=0.0, nu_x=0.0 if nu_end['nu_x'] is not None else None, nu_y=0.0 if nu_end['nu_y'] is not None else None, nu_area=0.0 if nu_end['nu_area'] is not None else None, eps_x=0.0, eps_y=0.0, eps_A=0.0, force_N=None)]
    shapes = {}
    for n in ('nu_x', 'nu_y', 'nu_area'):
        endj = U[-1][1][n]; norm = [(tau, v[n]/endj) for tau, v in U if v[n] is not None] if endj is not None and abs(endj) >= 0.05 else []
        if norm and all(-0.5 <= q <= 1.5 for _, q in norm): shapes[n] = ('jersey NPR', dict(norm))
        elif (U[-1][1]['eps_A'] or 0) > 1e-3: shapes[n] = ('jersey area progress', {tau: (v['eps_A'] or 0)/U[-1][1]['eps_A'] for tau, v in U if v['eps_A'] is not None})
        else: shapes[n] = ('linear', {tau: tau for tau, _ in U})
    info['unfolding_shape'] = {n: v[0] for n, v in shapes.items()}
    for tau in sorted({tau for _, d in shapes.values() for tau in d if tau > 0}):
        r = dict(phase='unfolding', work_J=tau*W_unf/1000, force_N=None)
        for n in ('nu_x', 'nu_y', 'nu_area'): q = shapes[n][1].get(tau); r[n] = None if (q is None or nu_end[n] is None) else nu_end[n]*q
        for a, ka in (('x', 'eps_x'), ('y', 'eps_y'), ('A', 'eps_A')): r[ka] = None
        out.append(r)
    out[-1].update(nu_x=nu_end['nu_x'], nu_y=nu_end['nu_y'], nu_area=nu_end['nu_area'], eps_x=e_unf['x'], eps_y=e_unf['y'], eps_A=e_unf['A'])          # exactly the end value at tau = 1
    # after unfolding: the jersey from its boundary on, strains chained onto the fabric's unfolding end (continuous at the join)
    # S8 20 Dec (K): under the four-side pull every fabric opens, so the jersey's strain ratios say nothing; the after-unfolding NPR is the FORCE-based tangent from the probes
    # (stretch_test.probe_constants: pnu_xy, pnu_yx, pnu_area). Secant curves stay continuous at the join: each jersey step stretches the pull axis by its own increment
    # (Lx or Ly ratio; area path: the mean) and the cross strain follows -nu_tangent x that increment, chained onto the fabric's unfolding end (x path, y path, area path).
    post = [r for r in jrows if r.get('step') not in (None, '', 'relaxed') and (_f(r.get('s_mm')) or 0) > sb]
    has_p = any(_f(r.get('pnu_xy')) is not None for r in post); info['after_unfolding_nu'] = 'force probes (tangent, chained)' if has_p else 'strain ratios of the biaxial pull (NO force probes in this jersey run: every fabric looks auxetic this way; rerun with --probe)'
    cx = dict(x=1 + e_unf['x'], y=1 + e_unf['y']); cy = dict(x=1 + e_unf['x'], y=1 + e_unf['y']); cA = dict(p=1 + max(e_unf['x'], e_unf['y']), A=1 + e_unf['A'])
    Lp = dict(x=Lb['x'], y=Lb['y']); last = dict(pnu_xy=None, pnu_yx=None, pnu_area=None)
    for r in post:
        dx, dy = _f(r['Lx'])/Lp['x'] - 1, _f(r['Ly'])/Lp['y'] - 1; Lp = dict(x=_f(r['Lx']), y=_f(r['Ly']))
        for k_ in last: last[k_] = _f(r.get(k_)) if _f(r.get(k_)) is not None else last[k_]
        w = dict(phase='after_unfolding', work_J=(W_unf + ((_f(r['work_J']) or 0)*1000 - Wb)*sF*sS)/1000, force_N=(_f(r.get('force_N')) or 0)*sF)
        if has_p and None not in last.values():
            cx['x'] *= 1 + dx; cx['y'] *= 1 - last['pnu_xy']*dx; cy['y'] *= 1 + dy; cy['x'] *= 1 - last['pnu_yx']*dy; dp = 0.5*(dx + dy); cA['p'] *= 1 + dp; cA['A'] *= 1 + (1 - last['pnu_area'])*dp
            ex, ey = cx['x'] - 1, cy['y'] - 1; d_ = lambda num, den: (-num/den if den >= FP.FLOOR else None); ep = cA['p'] - 1
            w.update(eps_x=ex, eps_y=ey, eps_A=cA['A'] - 1, nu_x=d_(cx['y'] - 1, ex), nu_y=d_(cy['x'] - 1, ey), nu_area=((1 - cA['A']/cA['p'])/ep if ep >= FP.FLOOR else None),
                     nu_x_tangent=last['pnu_xy'], nu_y_tangent=last['pnu_yx'], nu_area_tangent=last['pnu_area'])
        else:
            ex = (1 + e_unf['x'])*_f(r['Lx'])/Lb['x'] - 1; ey = (1 + e_unf['y'])*_f(r['Ly'])/Lb['y'] - 1; eA = (1 + e_unf['A'])*_f(r['A'])/Ab - 1
            w.update(eps_x=ex, eps_y=ey, eps_A=eA, **FP.ratios(ex, ey, eA))
        out.append(w)
    fb = jsum.get('first_break') or {}
    if fb.get('force_N') is not None:
        info['break'] = dict(force_N=fb['force_N']*sF, work_J=(W_unf + (fb['work_J']*1000 - Wb)*sF*sS)/1000)
        info['notes'].append('force at the first yarn break %.4g N (jersey %.4g N x perimeter ratio %.3f), work to it %.4g J' % (info['break']['force_N'], fb['force_N'], sF, info['break']['work_J']))
    for r in out: r['work_kgfm'] = r['work_J']/KGF
    info['notes'].append('jersey unfolding end by %s at traverse %.3f mm (estimates: %s)' % (B['method'], sb, json.dumps(B['estimates'], default=float)))
    al = info['axis_lock']
    if al.get('lag_work_share') is not None and al['lag_work_share'] > 0.1:          # 0.1 of the boundary work: UNSOURCED reporting threshold
        info['notes'].append('WARNING: the jersey axes lock apart (knees at %.4g J (x) and %.4g J (y), %.0f %% of the unfolding work)%s' % (al['x']['work_J'], al['y']['work_J'], 100*al['lag_work_share'],
            ': displacement-driven run, one axis was stretched locked while the other unfolded; rerun with --biax-control tension' if al['control'] != 'tension' else ''))
    Wend = info.get('break', {}).get('work_J'); upto = [r for r in out if Wend is None or r['work_J'] <= Wend + 1e-15]          # K S8 20 Dec: work-weighted mean NPR from 0 to the first yarn break
    # OVERALL AUXETICITY (K S8 20 Dec): work-weighted mean of the TANGENT NPR to the first break. Unfolding at constant force (K): work grows with strain, so the work mean of the
    # tangent over the unfolding equals its end secant value exactly, whatever the curve's shape -> a constant block nu_end over [0, W_unf]; then the jersey's probe tangents.
    # An axis that does not unfold (below the floor, nu_end None) contributes 0 over the unfolding (no measurable cross strain).
    aft = [r for r in upto if r['phase'] == 'after_unfolding']; info['overall_auxeticity'] = {}
    for n in ('nu_x', 'nu_y', 'nu_area'):
        ve = nu_end[n] if nu_end[n] is not None else 0.0; tk = n + '_tangent' if any(r.get(n + '_tangent') is not None for r in aft) else n
        Wp = [0.0, W_unf/1000] + ([W_unf/1000] if aft else []) + [r['work_J'] for r in aft]; Vp = [ve, ve] + ([aft[0].get(tk)] if aft else []) + [r.get(tk) for r in aft]
        info['overall_auxeticity'][n] = FP.auxeticity(Wp, Vp)
    info['nu_work_average'] = {n: v_['mean'] for n, v_ in info['overall_auxeticity'].items()}
    info['unfolding_work_share'] = (W_unf/1000)/upto[-1]['work_J'] if upto and upto[-1]['work_J'] > 0 else None
    info['notes'].append('OVERALL AUXETICITY (work-weighted mean of the tangent NPR, 0 -> first break): %s; auxetic share of the work %s; unfolding takes %s of the work' % (
        {k_: (None if v_ is None else round(v_, 3)) for k_, v_ in info['nu_work_average'].items()}, {k_: (None if v_['share'] is None else round(v_['share'], 3)) for k_, v_ in info['overall_auxeticity'].items()}, info['unfolding_work_share']))
    return out, info


def run(d):
    fold = json.load(open(os.path.join(d, 'fold_poisson.json'))); m = json.load(open(os.path.join(d, 'meta.json'))); key = setting_key(m); c = os.path.join(CACHE, key)
    if not os.path.exists(os.path.join(c, 'biaxial_summary.json')): sys.exit('no cached jersey biaxial run for %s (data/jersey_biaxial/%s): run the jersey reference first' % (key, key))
    jr, js, F0 = tare(list(csv.DictReader(open(os.path.join(c, 'biaxial_curve.csv')))), json.load(open(os.path.join(c, 'biaxial_summary.json'))))
    rows, info = combine(fold, m, jr, js, json.load(open(os.path.join(c, 'meta.json'))))
    if F0: info['notes'].append('jersey run TARED: step-0 clip force %.4g N subtracted (work W - F0 s), as a zeroed dynamometer' % F0)
    keys = ['phase', 'work_J', 'work_kgfm', 'nu_x', 'nu_y', 'nu_area', 'eps_x', 'eps_y', 'eps_A', 'force_N', 'nu_x_tangent', 'nu_y_tangent', 'nu_area_tangent']
    with open(os.path.join(d, 'two_phase.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys, restval='', extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    json.dump(dict(setting=key, source='scripts/tools/two_phase.py', **info), open(os.path.join(d, 'two_phase.json'), 'w'), indent=1, default=float)
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4))
        for k, lab in (('nu_x', 'NPR x (pull along the courses)'), ('nu_y', 'NPR y (pull along the wales)'), ('nu_area', 'NPR by area')):
            pts = [(r['work_J'], r[k]) for r in rows if r[k] is not None]
            if pts: ax.plot(*zip(*pts), marker='.', ms=3, label=lab)
        if info.get('fabric_unfolding_work_J') is not None: Wu = info['fabric_unfolding_work_J']; ax.axvline(Wu, color='grey', lw=0.8, ls='--'); ax.text(Wu, 0.02, ' unfolding ends', transform=ax.get_xaxis_transform(), fontsize=8, color='grey')
        ax.axhline(0, color='k', lw=0.5); ax.set_xlabel('mechanical work (J = N m)'); ax.set_ylabel("Poisson's ratio"); ax.legend(fontsize=8); ax.set_title(os.path.basename(os.path.normpath(d)) + ' | ' + key, fontsize=9)
        fig.tight_layout(); fig.savefig(os.path.join(d, 'two_phase.png'), dpi=120); plt.close(fig)
    except Exception as e: info['notes'].append('plot skipped: %s' % e)
    return rows, info


def cache(run_dir):
    m = json.load(open(os.path.join(run_dir, 'meta.json'))); c = os.path.join(CACHE, setting_key(m)); os.makedirs(c, exist_ok=True)
    for f in ('biaxial_curve.csv', 'biaxial_summary.json', 'meta.json'): shutil.copy2(os.path.join(run_dir, f), c)
    return c


if __name__ == '__main__':
    if sys.argv[1] == '--cache': print('cached in', cache(sys.argv[2]))
    else:
        rows, info = run(sys.argv[1]); print('\n'.join(info['notes'])); print('%d points written (two_phase.csv / .json / .png)' % len(rows))
