#!/usr/bin/env python3
"""stretch_test.py - uniaxial tensile test of a RELAXED yarn-level fabric to rupture (task 13; 2026-12-07, to break 2026-12-08 at K's request): the Poisson's ratio curve
nu(eps) = -eps_trans / eps_long and the grip force, from the settled fabric until it tears.
Mirrors the physical strip test of data/pattern1_npr (ends gripped, sides free, width tracked at mid-gauge): a band of axis points at each end of the stretch axis is held
(relax_solver.relax fixed=, both solvers); the far grip moves in steps; every step is relaxed with the same energy as the fold (contact, friction, bend limit).
Start: the source fabric re-relaxed with the grips on and no pull, repeated until it is settled (--settle rounds, up to --settle-tries times).
Yarn rupture: the yarn is linear up to its breaking strain (yarn_defaults.BREAK_STRAIN, 7 %: Xiong et al. 2026, cotton linear up to the peak), so the strain-limit penalty is OFF here.
After each step every segment stretched beyond the breaking strain is cut (the yarn becomes two pieces; the bending at the two new ends is removed) and the same grip position is
relaxed again, so the load moves to the neighbours; repeated until no segment is over (at most --cut-rounds). The pieces of a cut yarn keep its id (Yarn.origin), so the broken
ends are not pushed apart as two different yarns. The test stops when the fabric has torn: after the first break the grip force has fallen below --tear-frac of its peak
(UNSOURCED threshold), or at --max-strain.
Grip force: the reaction of the moving grip along the pull, dE/du by central difference of the total energy for a rigid shift u of the far grip (N, with lengths in mm and E in MPa).
Strains: eps_long from the distance between two marker bands (1/4 and 3/4 of the gauge), so grip end effects are left out, as tracked tape marks; eps_trans from the transverse
extent (2nd to 98th percentile) of the axis points between the markers. Engineering strains against step 0. Rest lengths are fixed: no slip, plastic set or creep during the test
(a quasi-static elastic test; UNSOURCED as a protocol).
Corotation (--corotate, default on): the rest curvature kb0 turns with the fabric (relax_solver.corotate_kb0) from the loaded relaxed frame; see corot_reference / corot_apply. Every step is saved as it is reached (stretch_curve.csv, stretch_summary.json, axis_grip<strain>.csv): a stopped run keeps its curve.
Usage: python stretch_test.py --src <relaxed result folder> --out <folder> [--direction wale|course] [--solver lbfgs|fire]; then stretch_report.py <folder> for the graphs.
The source folder is only read (relax_state.load is NOT used: it rewrites state.json)."""
import argparse, csv, json, os, pickle, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relax_solver as sv, relax_state as rs, yarn_defaults as YD
from stretch_report import marker_sets, marks_at          # MATERIAL marker sets (review 2026-12-11)

def load_relaxed(src, p):
    """Sim from relaxed_axis.csv + relaxed_l0.csv (same vertices per course); kb0 from the fold / relax checkpoint when its size matches, else None."""
    meta = json.load(open(os.path.join(src, 'meta.json'))); R = meta['R']
    A = np.loadtxt(os.path.join(src, 'relaxed_axis.csv'), delimiter=',', skiprows=1); L = np.loadtxt(os.path.join(src, 'relaxed_l0.csv'), delimiter=',', skiprows=1)
    yarns = []
    for c in np.unique(A[:, 0]).astype(int):
        X = A[A[:, 0] == c, 1:].copy(); l0 = L[L[:, 0] == c, 2].copy()
        if len(l0) != len(X) - 1: sys.exit('course %d: %d points but %d rest lengths' % (c, len(X), len(l0)))
        yarns.append(rs.Yarn(c, X, l0, np.zeros(len(l0)), np.zeros(len(X), bool), None))
    sim = rs.Sim(os.path.abspath(src), R, yarns, p); kb0 = None
    for f in ('fold_checkpoint.npz', 'checkpoint.npz'):
        fp = os.path.join(src, f)
        if os.path.exists(fp):
            with np.load(fp) as z:
                if 'kb0' in z.files and z['kb0'].shape == (sum(len(y.X) - 2 for y in yarns), 3): kb0 = z['kb0'].copy(); break
    return sim, meta, kb0

def marks(P, ax, tr, lo, hi):
    """OLD spatial bands (kept for reference only; NOT used since 2026-12-11: fixed in space, so eps_long followed the grip). See stretch_report.marker_sets."""
    g = hi - lo; s = P[:, ax]
    a = s[np.abs(s - (lo + 0.25*g)) < 0.05*g].mean(); b = s[np.abs(s - (lo + 0.75*g)) < 0.05*g].mean()
    mid = P[(s > lo + 0.25*g) & (s < lo + 0.75*g), tr]
    return a, b, float(np.percentile(mid, 98) - np.percentile(mid, 2))

def seg_strains(sim): return [np.linalg.norm(np.diff(y.X, axis=0), axis=1)/y.l0 - 1.0 if len(y.l0) else np.zeros(0) for y in sim.yarns]

def cut_over(sim, limit):
    """Cut every segment stretched beyond limit: the yarn is split into pieces (same vertices, same order, so all per-vertex arrays stay valid); kb0 loses the two new end vertices.
    Returns the number of cuts."""
    kb0 = sim.kb0; ys, kb, base, n = [], [], 0, 0
    for y, e in zip(sim.yarns, seg_strains(sim)):
        m = len(y.X); ni = max(m - 2, 0); kby = kb0[base:base + ni]; base += ni; bad = np.where(e > limit)[0]
        if not len(bad): ys.append(y); kb.append(kby); continue
        n += len(bad)
        for a, b in zip([0] + [int(c) + 1 for c in bad], [int(c) for c in bad] + [m - 1]):          # piece = vertices a..b
            q = rs.Yarn(y.course, y.X[a:b + 1].copy(), y.l0[a:b].copy(), y.theta[a:b].copy(), y.pinned[a:b + 1].copy(), None if y.s is None else y.s[a:b + 1].copy())
            q.origin = y.origin; ys.append(q); kb.append(kby[a:b - 1] if b - 1 > a else kby[:0])          # interior vertices a+1..b-1 = kby rows a..b-2
    if n: sim.yarns = ys; sim.kb0 = np.concatenate(kb).reshape(-1, 3)
    return n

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
    sim.kb0 = sv.corotate_chunked(          # blocks of 40 000 vertices: same result, bounded memory
        X, ref['P0'], ref['kb_full'][ix], ref['nb'][ix])

def main():
    A = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    A.add_argument('--src', required=True); A.add_argument('--out', required=True)
    A.add_argument('--direction', choices=('wale', 'course'), default='wale', help='stretch axis: wale = y (along the wales), course = x')
    A.add_argument('--step', type=float, default=0.05, help='grip strain per solve while the yarn is far from breaking (numerical choice)')
    A.add_argument('--fine-step', type=float, default=0.01, help='grip strain per solve once a yarn passes half its breaking strain or has broken (numerical choice)')
    A.add_argument('--max-strain', type=float, default=5.0, help='safety stop (grip strain) if the fabric never tears')
    A.add_argument('--break-strain', type=float, default=YD.BREAK_STRAIN, help='a segment stretched beyond this breaks (yarn_defaults.BREAK_STRAIN, sourced there)')
    A.add_argument('--tear-frac', type=float, default=0.05, help='torn when, after the first break, the grip force falls below this share of its peak (UNSOURCED)')
    A.add_argument('--cut-rounds', type=int, default=20, help='most cut + re-relax rounds at one grip position')
    A.add_argument('--grip', type=float, default=1.0, help='grip band at each end, in stitch rows (course spacing C) or columns (W)')
    A.add_argument('--solver', choices=('lbfgs', 'fire'), default='lbfgs'); A.add_argument('--maxiter', type=int, default=YD.STANDARD['maxiter']); A.add_argument('--rounds', type=int, default=20)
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
    A.add_argument('--corotate', action=argparse.BooleanOptionalAction, default=True, help="the rest curvature turns with the fabric (relax_solver.corotate_kb0; Bergou et al. 2008), updated every 4 rounds as in shell_fold. Default ON (2026-12-09): the source piece was relaxed that way, and a curled or folded piece pulled in a fixed global frame would pay spurious bending energy when loops turn. --no-corotate = fixed global kb0 (old behaviour)")
    A.add_argument('--resume', action='store_true', help='continue from <out>/stretch_state.pkl (saved after every settle try and every strain step; 2026-12-10, Kaggle sessions end at 12 h)')
    g = A.parse_args()
    CK = os.path.join(g.out, 'stretch_state.pkl')
    if os.path.exists(os.path.join(g.out, 'stretch_curve.csv')) and not (g.resume and os.path.exists(CK)): sys.exit('%s already holds a stretch test; never overwritten (use --resume to continue it)' % g.out)
    os.makedirs(g.out, exist_ok=True); sv.SOLVER = g.solver
    meta = json.load(open(os.path.join(g.src, 'meta.json'))); R = meta['R']
    sv.BEND_SCALE = g.bend_scale; EA, EI = sv.section(g.E, YD.section_radius(meta)); kc = YD.k_contact(g.E, R, g.kc_ratio, None)
    p = rs.Params(mu=g.mu, EA=EA, EI=EI, GJ=0.0, k_contact=kc, ref_scale=g.ref_scale)
    sv.set_limit(None)          # linear to the break, then cut (cut_over): no stiffening penalty
    sim, meta, kb0 = load_relaxed(g.src, p); sv.set_bend_min(g.bend_min*R); sv.set_core(g.core or (YD.core_ratio(meta) if g.contact_outer != 'off' else None))
    if os.path.exists(os.path.join(g.src, 'edge_ties.csv')): print('edges: the knitted-sample ties of the relaxation (%d)' % sv.use_edges(sim, g.src, meta['W'], 'knitted'), flush=True)          # the sample keeps its selvedge, cast-on and bind-off
    for k, y in enumerate(sim.yarns): y.origin = k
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
        ten = rs.strain_at(0.01*g.tension/EA); sv.set_outer(r_out, sv.outer_stiffness_modulus(YD.YARN_EC, r_out) if rule == 'modulus' else sv.outer_stiffness(ten*EA, R, r_out, mu0), mu0)
        print('contact law: %s' % ('Neckar, free packing %.3f at %.3f R' % (mu0, r_out/R) if mu0 else 'linear soft layer'), flush=True)
    sim.crossings = 0
    st = meta.get('structure', {}); ax, tr = (1, 0) if g.direction == 'wale' else (0, 1)
    pitch = st.get('C' if ax == 1 else 'W') or meta.get('C' if ax == 1 else 'W')
    P = np.vstack([y.X for y in sim.yarns]); s0 = P[:, ax]; lo, hi = s0.min() + g.grip*pitch, s0.max() - g.grip*pitch
    near, far = s0 <= lo, s0 >= hi; fixed = np.repeat(near | far, 3); farv = np.where(far)[0]; nearv = np.where(near)[0]
    print('tensile test of %s to rupture, %s direction, %d axis points, grips %d + %d points (%.3g rows/columns), solver %s, kb0 %s, soft contact %s, yarn breaks at %.1f %%' % (
        g.src, g.direction, len(P), near.sum(), far.sum(), g.grip, g.solver, kb_note, ('off' if r_out is None else '2 x %.3f R' % (r_out/R)), 100*g.break_strain), flush=True)
    rec = dict(src=os.path.abspath(g.src), direction=g.direction, solver=g.solver, E=g.E, mu=g.mu, kc_ratio=g.kc_ratio, break_strain=g.break_strain, tear_frac=g.tear_frac, bend_min=g.bend_min,
               r_out_over_R=(None if r_out is None else r_out/R), grip_rows=g.grip, axis=ax, grip_lo=float(lo), grip_hi=float(hi), pitch_long=float(pitch),
               pitch_trans=float(st.get('W' if ax == 1 else 'C') or meta.get('W' if ax == 1 else 'C')), step=g.step, fine_step=g.fine_step, kb0=kb_note, corotate=bool(g.corotate), started=time.strftime('%Y-%m-%dT%H:%M:%S'), rows=[])
    getP = lambda: np.vstack([y.X for y in sim.yarns])
    def setP(Q):
        o = 0
        for y in sim.yarns: y.X = Q[o:o + len(y.X)].copy(); o += len(y.X)
    def solve(rounds=None):
        total = rounds or g.rounds
        if cref is None: sv.relax(sim, g.E, kc, maxiter=g.maxiter, rounds=total, step=sv.CONTACT_STEP, fixed=fixed)
        else:          # as shell_fold: kb0 re-turned before every relax() call of up to 4 rounds, once more at the end so the energies match the final positions
            done = 0
            while done < total:
                n = min(4, total - done); corot_apply(sim, cref); sv.relax(sim, g.E, kc, maxiter=g.maxiter, rounds=n, step=sv.CONTACT_STEP, fixed=fixed); done += n
                if sim.last_converged: break
            conv = bool(sim.last_converged); corot_apply(sim, cref); sim.last_converged = conv
        return sv.energy_parts(sim, kc, g.E)['total'], bool(sim.last_converged)
    def force():
        """(grip force N, imbalance N): reaction along the pull at each grip by central difference of the total energy INCLUDING contact friction (review 2026-12-11:
        friction was left out) for a rigid shift of that grip; force = mean of the far grip's pull and the near grip's (sign-flipped) pull, imbalance = their sum
        (0 at equilibrium: a measure of how unsettled the step is). Positions and the friction memory are left unchanged."""
        h = 1e-3*R; fE, x = sv.energy_function(sim, kc, g.E); X = x.reshape(-1, 3)
        def pull(idx):
            Ep = []
            for sgn in (1.0, -1.0): Q2 = X.copy(); Q2[idx, ax] += sgn*h; Ep.append(fE(Q2.ravel()))
            return (Ep[0] - Ep[1])/(2*h)
        Ff, Fn = pull(farv), pull(nearv); return 0.5*(Ff - Fn), Ff + Fn
    def save_axis(eg): np.savetxt(os.path.join(g.out, 'axis_grip%.3f.csv' % eg), np.vstack([np.c_[np.full(len(y.X), y.course), y.X] for y in sim.yarns]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    def save():
        with open(os.path.join(g.out, 'stretch_curve.csv'), 'w', newline='') as f:
            keys = list(dict.fromkeys(k for r in rows for k in r))          # every column of any row (the break row adds the *_precut ones)
            w = csv.DictWriter(f, fieldnames=keys, restval=''); w.writeheader(); w.writerows(rows)
        rec['rows'] = rows; json.dump(rec, open(os.path.join(g.out, 'stretch_summary.json'), 'w'), indent=1)
    emax = lambda: max((float(e.max()) for e in seg_strains(sim) if len(e)), default=0.0)
    def checkpoint(phase, **kv):          # the whole state (yarn pieces after cuts, kb0, friction memory, corotation reference) + the loop variables, atomically
        tmp = CK + '.tmp'
        with open(tmp, 'wb') as fh: pickle.dump(dict(phase=phase, sim=sim, cref=cref, **kv), fh)
        os.replace(tmp, CK)
    S = None
    if g.resume and os.path.exists(CK):
        with open(CK, 'rb') as fh: S = pickle.load(fh)
        sim, cref = S['sim'], S['cref']; print('RESUMED from %s: phase %s%s' % (CK, S['phase'], (', grip strain %.3f' % S['eg']) if S['phase'] == 'steps' else ', %d settle tries done' % S.get('tries', 0)), flush=True)
    elif g.resume: print('--resume: no %s, starting from the beginning' % CK, flush=True)
    if S is None or S['phase'] == 'settle':
        tries, c0, E0 = (S['tries'], S.get('c0', False), S.get('E0')) if S else (0, False, None)          # c0 / E0 kept (review 2026-12-11: a resume after a converged or the last
        while tries < g.settle_tries and not c0:                                                            # settle try re-settled, or crashed on E0 = None)
            E0, c0 = solve(g.settle); tries += 1; checkpoint('settle', tries=tries, c0=c0, E0=E0)
        if E0 is None: E0 = sv.energy_parts(sim, kc, g.E)['total']          # old checkpoints (no E0 stored): the energy of the restored state
        if not c0: print('WARNING: step 0 did not settle in %d x %d rounds: the curve includes settling' % (tries, g.settle), flush=True)
        rec['settle'] = dict(tries=tries, rounds_each=g.settle, converged=c0)
        P = getP(); M = marker_sets(P, ax, lo, hi); a0, b0, w0 = marks_at(P, ax, tr, M); lo0, Lg = lo, hi - lo; save_axis(0.0); rec['material_markers'] = True          # step 0 = the reference of stretch_report's strain maps
        F0, I0 = force(); rows = [dict(eps_grip=0.0, eps_long=0.0, eps_trans=0.0, nu=None, force_N=F0, force_imbalance_N=I0, max_yarn_strain=emax(), breaks=0, breaks_step=0, energy=E0, converged=c0, crossings=sim.crossings)]
        print('step 0 (grips on, no pull, %d settle tries): E %.6g, converged %s, force %.4g N, marker gauge %.4f, mid width %.4f (model units)' % (tries, E0, c0, rows[0]['force_N'], b0 - a0, w0), flush=True)
        save(); eg, nb, Fmax = 0.0, 0, 0.0
        checkpoint('steps', rows=rows, rec=rec, lo0=lo0, Lg=Lg, a0=a0, b0=b0, w0=w0, hi=hi, eg=eg, nb=nb, Fmax=Fmax, M=M)
    else:
        rows, lo0, Lg, a0, b0, w0, hi, eg, nb, Fmax = (S[k] for k in ('rows', 'lo0', 'Lg', 'a0', 'b0', 'w0', 'hi', 'eg', 'nb', 'Fmax'))
        rec = S['rec']; rec.setdefault('resumed', []).append(time.strftime('%Y-%m-%dT%H:%M:%S'))
        M = S.get('M')
        if M is None:          # a checkpoint from before the material markers: rebuild them from the saved step-0 positions; old rows keep their spatial-band strains
            P0_ = np.loadtxt(os.path.join(g.out, 'axis_grip0.000.csv'), delimiter=',', skiprows=1)[:, 1:4]; M = marker_sets(P0_, ax, lo0, lo0 + Lg); a0, b0, w0 = marks_at(P0_, ax, tr, M)
            rec['material_markers'] = False; rec['material_markers_from_step'] = float(eg)          # stretch_report recomputes all rows from the saved positions
        if rec.get('torn_at_grip_strain') is not None: print('already TORN at grip strain %.3f: nothing to continue' % rec['torn_at_grip_strain'], flush=True); return          # review 2026-12-11
    while eg < g.max_strain - 1e-12:
        d = min(g.fine_step if (nb or emax() > 0.5*g.break_strain) else g.step, g.max_strain - eg); P = getP()
        P[:, ax] += np.clip((P[:, ax] - lo0)/(hi - lo0), 0.0, 1.0)*d*Lg; setP(P)          # affine start guess: the far grip moves d x gauge, the near grip stays
        hi += d*Lg; eg = round(eg + d, 6); E, conv = solve(); nstep = 0; pre = None
        if emax() > g.break_strain:          # the state AT the break, before any cut (review 2026-12-11: the break row was recorded after cut + re-relax)
            Fp, _ = force(); ap, bp, wp = marks_at(getP(), ax, tr, M); pre = dict(force_N_precut=Fp, eps_long_precut=(bp - ap)/(b0 - a0) - 1.0, eps_trans_precut=wp/w0 - 1.0)
        for _ in range(g.cut_rounds):
            c = cut_over(sim, g.break_strain)
            if not c: break
            if getattr(sim, 'fric_frame', None) is not None and not getattr(sim, '_ff_note', False): print('note: a yarn was cut: the vertex set changed, so the friction anchors are GLOBAL from here on', flush=True); sim._ff_note = True
            nstep += c; E, conv = solve()
        nb += nstep; F, Fimb = force(); Fmax = max(Fmax, F, (pre or {}).get('force_N_precut', 0.0)); P = getP()
        try: a, b, w = marks_at(P, ax, tr, M); el = (b - a)/(b0 - a0) - 1.0; et = w/w0 - 1.0
        except (ValueError, IndexError): el = et = float('nan')          # an empty marker band after a tear
        rows.append(dict(eps_grip=eg, eps_long=el, eps_trans=et, nu=(-et/el if np.isfinite(el) and abs(el) > 1e-9 else None), force_N=F, force_imbalance_N=Fimb, max_yarn_strain=emax(), breaks=nb, breaks_step=nstep, energy=E, converged=conv, crossings=sim.crossings, **(pre or {})))
        print('grip %.3f: eps_long %.4f eps_trans %+.4f nu %s, force %.4g N, largest yarn strain %.2f %%, breaks %d (+%d), E %.6g, converged %s, pass-throughs %d' % (
            eg, el, et, ('%+.3f' % rows[-1]['nu']) if rows[-1]['nu'] is not None else '-', F, 100*rows[-1]['max_yarn_strain'], nb, nstep, E, conv, sim.crossings), flush=True)
        save_axis(eg); save()
        checkpoint('steps', rows=rows, rec=rec, lo0=lo0, Lg=Lg, a0=a0, b0=b0, w0=w0, hi=hi, eg=eg, nb=nb, Fmax=Fmax, M=M)
        if nb and F < g.tear_frac*Fmax: rec['torn_at_grip_strain'] = eg; checkpoint('steps', rows=rows, rec=rec, lo0=lo0, Lg=Lg, a0=a0, b0=b0, w0=w0, hi=hi, eg=eg, nb=nb, Fmax=Fmax, M=M); print('TORN at grip strain %.3f: force %.4g N < %.0f %% of the peak %.4g N, %d yarn breaks' % (eg, F, 100*g.tear_frac, Fmax, nb), flush=True); break
    rec['peak_force_N'] = Fmax; rec['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save()

if __name__ == '__main__':
    main()
