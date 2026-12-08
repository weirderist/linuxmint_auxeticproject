#!/usr/bin/env python3
"""stretch_test.py - uniaxial stretch test of a RELAXED yarn-level fabric (task 13, 2026-12-07): reports the Poisson's ratio curve nu(eps) = -eps_trans / eps_long.
Mirrors the physical strip test of data/pattern1_npr (ends gripped, sides free, width tracked at mid-gauge): a band of axis points at each end of the stretch axis is held
(relax_solver.relax fixed=, both solvers); the far grip moves in steps; every step is relaxed with the same energy as the fold (contact, friction, strain and bend limits).
Strains: eps_long from the distance between the mean axis positions of two marker bands (at 1/4 and 3/4 of the gauge), so grip end effects are left out, as tracked tape marks;
eps_trans from the transverse extent (2nd to 98th percentile) of the axis points in the middle band (between the markers). Engineering strains against step 0 (the source
state re-relaxed with the grips on and no pull). Rest lengths are fixed: no slip, plastic set or creep during the test (a quasi-static elastic test; UNSOURCED as a protocol).
Usage: python stretch_test.py --src <relaxed result folder> --out <new folder> [--direction wale|course] [--strains 0.02,0.05,0.1] [--solver lbfgs|fire]
The source folder is only read (relax_state.load is NOT used: it rewrites state.json)."""
import argparse, csv, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relax_solver as sv, relax_state as rs, yarn_defaults as YD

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
    """(marker a, marker b, transverse extent) of the axis points P between the grips lo..hi along axis ax."""
    g = hi - lo; s = P[:, ax]
    a = s[np.abs(s - (lo + 0.25*g)) < 0.05*g].mean(); b = s[np.abs(s - (lo + 0.75*g)) < 0.05*g].mean()
    mid = P[(s > lo + 0.25*g) & (s < lo + 0.75*g), tr]
    return a, b, float(np.percentile(mid, 98) - np.percentile(mid, 2))

def main():
    A = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    A.add_argument('--src', required=True); A.add_argument('--out', required=True)
    A.add_argument('--direction', choices=('wale', 'course'), default='wale', help='stretch axis: wale = y (along the wales), course = x')
    A.add_argument('--strains', default='0.02,0.05,0.1,0.15,0.2', help='grip strains to report, increasing (fraction of the grip distance)')
    A.add_argument('--step', type=float, default=0.01, help='largest grip strain per solve (smaller steps follow the path; numerical choice)')
    A.add_argument('--grip', type=float, default=1.0, help='grip band at each end, in stitch rows (course spacing C) or columns (W)')
    A.add_argument('--solver', choices=('lbfgs', 'fire'), default='lbfgs'); A.add_argument('--maxiter', type=int, default=YD.STANDARD['maxiter']); A.add_argument('--rounds', type=int, default=20)
    A.add_argument('--settle', type=int, default=200, help='rounds for step 0 (grips on, no pull): the start must be settled before the markers are read, or the test measures the settling')
    A.add_argument('--E', type=float, default=YD.STANDARD['E']); A.add_argument('--mu', type=float, default=YD.STANDARD['mu']); A.add_argument('--kc-ratio', type=float, default=YD.STANDARD['kc_ratio'])
    A.add_argument('--tension', type=float, default=YD.STANDARD['tension_cN'], help='knitting tension, cN: only calibrates the soft contact phase, as in shell_fold')
    A.add_argument('--contact-outer', default='auto', help='off | auto (r_est of the BUILT geometry, fab_axis.csv, as shell_fold) | <x R>')
    A.add_argument('--outer-pct', type=float, default=90.0); A.add_argument('--core', type=float, default=1.0, help='stiff core x R (see relax_job --core)'); A.add_argument('--strain-limit', type=float, default=YD.BREAK_STRAIN); A.add_argument('--bend-min', type=float, default=0.0, help='x R, 0 = off (see relax_job --bend-min)')
    A.add_argument('--ref-scale', type=float, default=YD.STANDARD['ref_scale'], help='only when the source has no checkpoint kb0: rest curvature = this x the relaxed curvature')
    g = A.parse_args()
    if os.path.exists(os.path.join(g.out, 'stretch_curve.csv')): sys.exit('%s already holds a stretch test; never overwritten' % g.out)
    os.makedirs(g.out, exist_ok=True); sv.SOLVER = g.solver
    strains = sorted(float(s) for s in g.strains.split(','))
    meta = json.load(open(os.path.join(g.src, 'meta.json'))); R = meta['R']
    EA, EI = sv.section(g.E, R); kc = YD.k_contact(g.E, R, g.kc_ratio, None)
    p = rs.Params(mu=g.mu, EA=EA, EI=EI, GJ=0.0, k_contact=kc, ref_scale=g.ref_scale)
    sv.set_limit(g.strain_limit)
    sim, meta, kb0 = load_relaxed(g.src, p); sv.set_bend_min(g.bend_min*R); sv.set_core(g.core)
    if kb0 is not None: sim.kb0 = kb0; kb_note = 'from the source checkpoint (plastic set kept)'
    else: kb_note = 'NO checkpoint: %g x the relaxed curvature (the relaxed shape is nearly stress-free; an approximation)' % g.ref_scale
    r_out = None
    if g.contact_outer != 'off':
        if g.contact_outer == 'auto':
            B = np.loadtxt(os.path.join(g.src, 'fab_axis.csv'), delimiter=',', skiprows=1); r_out = min(sv.effective_radius([B[B[:, 0] == c, 1:] for c in np.unique(B[:, 0])], R, g.outer_pct), YD.OUTER_MAX_R*R)          # a yarn property: never inflated for a loose fabric
        else: r_out = float(g.contact_outer)*R
        ten = rs.strain_at(0.01*g.tension/EA); sv.set_outer(r_out, sv.outer_stiffness(ten*EA, R, r_out))
    sim.crossings = 0
    st = meta.get('structure', {}); ax, tr = (1, 0) if g.direction == 'wale' else (0, 1)
    pitch = st.get('C' if ax == 1 else 'W') or meta.get('C' if ax == 1 else 'W')
    P = np.vstack([y.X for y in sim.yarns]); s0 = P[:, ax]; lo, hi = s0.min() + g.grip*pitch, s0.max() - g.grip*pitch
    near, far = s0 <= lo, s0 >= hi; fixed = np.repeat(near | far, 3)
    print('stretch test of %s, %s direction, %d axis points, grips %d + %d points (%.3g rows/columns), solver %s, kb0 %s, soft contact %s' % (
        g.src, g.direction, len(P), near.sum(), far.sum(), g.grip, g.solver, kb_note, ('off' if r_out is None else '2 x %.3f R' % (r_out/R))), flush=True)
    rec = dict(src=os.path.abspath(g.src), direction=g.direction, solver=g.solver, E=g.E, mu=g.mu, kc_ratio=g.kc_ratio, strain_limit=g.strain_limit, bend_min=g.bend_min,
               r_out_over_R=(None if r_out is None else r_out/R), grip_rows=g.grip, axis=ax, grip_lo=float(lo), grip_hi=float(hi), pitch_long=float(pitch), pitch_trans=float(st.get('W' if ax == 1 else 'C') or meta.get('W' if ax == 1 else 'C')), step=g.step, kb0=kb_note, started=time.strftime('%Y-%m-%dT%H:%M:%S'), rows=[])
    def solve(rounds=None):
        sv.relax(sim, g.E, kc, maxiter=g.maxiter, rounds=rounds or g.rounds, step=sv.CONTACT_STEP, fixed=fixed); return sv.energy_parts(sim, kc, g.E)['total'], bool(sim.last_converged)
    def save_axis(eg): np.savetxt(os.path.join(g.out, 'axis_grip%.3f.csv' % eg), np.vstack([np.c_[np.full(len(y.X), y.course), y.X] for y in sim.yarns]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    E0, c0 = solve(g.settle); P = np.vstack([y.X for y in sim.yarns]); a0, b0, w0 = marks(P, ax, tr, lo, hi); lo0, Lg = lo, hi - lo; save_axis(0.0)          # step 0 = the reference of stretch_report's strain maps
    rows = [dict(eps_grip=0.0, eps_long=0.0, eps_trans=0.0, nu=None, energy=E0, converged=c0, crossings=sim.crossings)]
    if not c0: print('WARNING: step 0 did not settle in %d rounds: the curve below includes settling' % g.settle, flush=True)
    print('step 0 (grips on, no pull): E %.6g, converged %s, marker gauge %.4f, mid width %.4f (model units)' % (E0, c0, b0 - a0, w0), flush=True)
    def save():
        with open(os.path.join(g.out, 'stretch_curve.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        rec['rows'] = rows; json.dump(rec, open(os.path.join(g.out, 'stretch_summary.json'), 'w'), indent=1)
    eg = 0.0; E, conv = E0, c0
    for target in strains:
        while eg < target - 1e-12:
            d = min(g.step, target - eg); P = np.vstack([y.X for y in sim.yarns])
            P[:, ax] += np.clip((P[:, ax] - lo0)/(hi - lo0), 0.0, 1.0)*d*Lg          # affine start guess: the far grip moves d x gauge, the near grip stays
            o = 0
            for y in sim.yarns: y.X = P[o:o + len(y.X)].copy(); o += len(y.X)
            hi += d*Lg; eg += d; E, conv = solve()
        P = np.vstack([y.X for y in sim.yarns]); a, b, w = marks(P, ax, tr, lo0, hi)
        el = (b - a)/(b0 - a0) - 1.0; et = w/w0 - 1.0
        rows.append(dict(eps_grip=eg, eps_long=el, eps_trans=et, nu=(-et/el if abs(el) > 1e-9 else None), energy=E, converged=conv, crossings=sim.crossings))
        print('grip %.3f: eps_long %.4f eps_trans %+.4f nu %s, E %.6g, converged %s, pass-throughs %d' % (eg, el, et, ('%+.3f' % rows[-1]['nu']) if rows[-1]['nu'] is not None else '-', E, conv, sim.crossings), flush=True)
        save_axis(eg)
        save()
    rec['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save()

if __name__ == '__main__':
    main()
