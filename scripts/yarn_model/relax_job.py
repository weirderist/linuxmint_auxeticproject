#!/usr/bin/env python3
"""relax_job.py - run the baseline -> relaxation transition for one result folder. This is what the UI's Simulate button launches (as a subprocess).
Usage: python3 relax_job.py --folder webui/results/<id> --E <modulus> --mu <friction> --k-contact <kc> [--perturb 0.15] [--outer 40] [--maxiter 300]
Units follow the folder: mm if built with --ne --cpi --wpi (E in N/mm^2 = MPa, kc in N/mm), otherwise R-units (dimensionless).
Writes into the folder: state.json (progress, atomic, every outer iteration), relaxed_axis.csv (course,x,y,z), relaxed_tube.obj. With --shell also shell.npz. Appends one entry per run (with every round) to the 'simulations' list in meta.json.
Shell option (--shell): first the thin-shell model (shell_sim.py, Niu et al. 2025) is run on the stitch matrix to get the folded shape. The yarn is then moved onto that shape
(each vertex keeps its offset from the sheet along the sheet normal) and the loops are relaxed with the mean position of every stitch-sized cell held toward the shell shape,
with stiffness shell-w x EA/R per vertex (0 = start from the fold but do not hold it). Use --ref-scale 1 with it. By default the stress-free curvature kb0 is also rotated into the local frame of the shell (--no-shell-frame restores the fixed global-frame kb0).
Without the shell (loops that fold on their own): --ramp K grows the stress-free state from the built loop shape to the target in K quasi-static stages (--ramp-iter L-BFGS iterations each),
--loop-grade a (opt-in, default off) starts from a sectioned rest-length field, short inside each section of one loop type and longer towards its boundary, and longer along TM axes (loop_grade.py;
--loop-grade-target boundary|tm|both, --loop-grade-min-strength; every constant UNSOURCED); the total rest length of every section is conserved; it works with and without the shell; creep can partly erase it.
--slip-friction-load mu_n, --slip-drive e, --slip-drive-decay N (opt-in extensions of the slip rule, slip_ext.py, UNSOURCED), --diagnostics (per-round diagnostics.csv, round_diag.py); the tightness factor is recorded in meta.json (no effect).
--seed-stitch a tilts front loops by +a R and back loops by -a R out of the plane before the random perturbation, --stall-tol t ends the outer loop when energy, rest lengths and positions have stopped changing
(reported as 'settled', with the reason in the state history; not strict convergence). The end summary now also gives the size change of the relaxed fabric and the rest length per stitch.
"""
import argparse, json, math, os, shutil, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_S = os.path.dirname(HERE)
if os.path.basename(_S) == 'scripts': sys.path.extend(os.path.join(_S, _d) for _d in sorted(os.listdir(_S)) if _d not in ('legacy', '__pycache__') and os.path.isdir(os.path.join(_S, _d)))          # the other folders of scripts/ (not in a flat frozen copy)
import relax_state as rs, relax_solver as sv
import yarn_defaults as YD          # the one set of standard settings (2026-11-28)
from build_knit import write_obj

SHELL_KAPPA_C, SHELL_H_C = 1.2, 0.5/1.2     # Niu et al.: kappa = 1 and h = 0.5 for a stitch 1.4 x 1.2. Written per course spacing C so they scale with the fabric.

def run_shell(g, meta, kxy=None):
    """Fold the stitch matrix with shell_sim. Returns the shell vertex grid (gy, gx, 3) and its layout; also saved as shell.npz in the result folder."""
    import shell_sim as ss
    M, tiles, W, C = meta['matrix'], meta['tiles'], meta['W'], meta['C']; kappa, h = SHELL_KAPPA_C/C, SHELL_H_C*C
    print('shell stage: %d x %d stitches, sub %d, %d growth steps, h %.4g, digit-1 curvature kx %.4g ky %.4g (1/mm, > 0 toward +z)' % (len(M[0])*tiles, len(M)*tiles, g.shell_sub, g.shell_steps, h, *(kxy if kxy else (-kappa, kappa))), flush=True)
    t = time.time()
    X0, X, tri, (nx, ny), log = ss.fold(M, W, C, kappa=kappa, h=h, sub=g.shell_sub, ntile=(tiles, tiles), steps=g.shell_steps, maxiter=g.shell_iter, verbose=True, kx=None if kxy is None else kxy[0], ky=None if kxy is None else kxy[1])
    Xg = X.reshape(ny*g.shell_sub + 1, nx*g.shell_sub + 1, 3)
    print('shell stage done in %.0f s: z-range %.4g, last step used %d iterations' % (time.time() - t, np.ptp(Xg[..., 2]), log[-1][2]), flush=True)
    np.savez(os.path.join(g.folder, 'shell.npz'), X=Xg, W=W, C=C, sub=g.shell_sub, nx=nx, ny=ny, kappa=kappa, h=h)
    return dict(X=Xg, W=W, C=C, sub=g.shell_sub, nx=nx, ny=ny)

# The shell's digit 1 curls its top/bottom edges to +z (shell_sim: kx = -k, ky = +k), but the built yarn of digit 1 has its loop legs, the technical face, at -z, and a free jersey
# swatch of straight yarn curls top/bottom to -z (task 75, 2026-12-08; Niu PNAS Fig 2: knit curls toward the face at top/bottom). Mirroring the sheet in z is exactly the shell with
# the curvature signs flipped, so the shell drives the yarn the way the yarn itself bends.
YARN_SIDE = np.array([1.0, 1.0, -1.0])

def shell_field(sh):
    """Displacement U (shell position minus flat position) and unit normal N at every shell grid vertex, on the yarn's side (YARN_SIDE: the sheet mirrored in z)."""
    Xg, W, C, sub = np.asarray(sh['X'], float)*YARN_SIDE, sh['W'], sh['C'], sh['sub']; gy, gx, _ = Xg.shape
    ii, jj = np.meshgrid(np.arange(gx), np.arange(gy)); flat = np.stack([ii*W/sub, jj*C/sub, np.zeros((gy, gx))], -1)
    N = np.cross(np.gradient(Xg, axis=1), np.gradient(Xg, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-30
    if N[..., 2].mean() < 0: N = -N                                            # orientation follows the grid (x-derivative cross y-derivative), so it stays continuous even where the sheet rolls past vertical; only the global sign is fixed
    return Xg - flat, N

def shell_targets(sh, U, N, P):
    """Where each baseline vertex P goes on the folded sheet: its flat (x, y) plus the sheet displacement there, plus its out-of-plane offset z along the sheet normal.
    Outside the shell grid the nearest grid value is used."""
    W, C, sub = sh['W'], sh['C'], sh['sub']; gy, gx, _ = U.shape
    u = np.clip(P[:, 0]/(W/sub), 0, gx - 1); v = np.clip(P[:, 1]/(C/sub), 0, gy - 1)
    i0 = np.minimum(u.astype(int), gx - 2); j0 = np.minimum(v.astype(int), gy - 2); a = (u - i0)[:, None]; b = (v - j0)[:, None]
    bil = lambda F: F[j0, i0]*(1-a)*(1-b) + F[j0, i0+1]*a*(1-b) + F[j0+1, i0]*(1-a)*b + F[j0+1, i0+1]*a*b
    n = bil(N); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-30
    return np.c_[P[:, :2], np.zeros(len(P))] + bil(U) + P[:, 2:3]*n

def shell_frames(sh):
    """Orthonormal frame of the folded sheet at every shell grid vertex: (t1, t2, N) with t1 along the sheet x direction (course direction), N the +z-side normal, t2 = N x t1.
    Flat sheet gives the identity frame. Same normal construction and mirror (YARN_SIDE) as shell_field."""
    Xg = np.asarray(sh['X'], float)*YARN_SIDE; t1 = np.gradient(Xg, axis=1); N = np.cross(np.gradient(Xg, axis=1), np.gradient(Xg, axis=0))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-30
    if N[..., 2].mean() < 0: N = -N                                            # continuous orientation, as in shell_field
    t1 = t1 - np.sum(t1*N, -1, keepdims=True)*N; t1 /= np.linalg.norm(t1, axis=-1, keepdims=True) + 1e-30
    return t1, np.cross(N, t1), N

def rotate_kb0(sim, sh, P):
    """Rotate the stress-free curvature vectors kb0 from the flat-sheet frame into the local frame of the folded sheet, as a normal is carried by the surface
    transform (Sperl, Narain, Wojtan 2021 supplement, S2.1: directors move with the surface deformation J = [F, n]; here the frame is the rotation part of J,
    which is an adaptation of that rendering step to curvature vectors, not their result). Without it kb0 stays a fixed vector in the global frame, which is only
    valid for small tilts. P: baseline (flat) positions of all vertices, stacked by yarn. Returns the largest surface tilt in degrees."""
    t1, t2, N = shell_frames(sh); W, C, sub = sh['W'], sh['C'], sh['sub']; gy, gx, _ = t1.shape
    u = np.clip(P[:, 0]/(W/sub), 0, gx - 1); v = np.clip(P[:, 1]/(C/sub), 0, gy - 1)
    i0 = np.minimum(u.astype(int), gx - 2); j0 = np.minimum(v.astype(int), gy - 2); a = (u - i0)[:, None]; b = (v - j0)[:, None]
    bil = lambda F: F[j0, i0]*(1-a)*(1-b) + F[j0, i0+1]*a*(1-b) + F[j0+1, i0]*(1-a)*b + F[j0+1, i0+1]*a*b
    e1 = bil(t1); e3 = bil(N); e3 /= np.linalg.norm(e3, axis=1, keepdims=True) + 1e-30
    e1 -= np.sum(e1*e3, 1, keepdims=True)*e3; e1 /= np.linalg.norm(e1, axis=1, keepdims=True) + 1e-30; e2 = np.cross(e3, e1)
    off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; ix = np.concatenate([np.arange(o + 1, o + len(y.X) - 1) for y, o in zip(sim.yarns, off)])    # interior vertices, same order as kb0
    k = sim.kb0; sim.kb0 = k[:, 0:1]*e1[ix] + k[:, 1:2]*e2[ix] + k[:, 2:3]*e3[ix]
    return float(np.degrees(np.arccos(np.clip(e3[:, 2], -1, 1))).max())

def interior_index(sim): return sv.interior_index(sim)          # shared with stretch_test (relax_solver, 2026-12-10 review); a function, not an alias, so a stubbed relax_solver in tests still imports

LEGACY_SPACING_TOL = 0.10          # the loop-spacing default until 2026-12-10: a checkpoint without the key 'spacing_tol' was made with it unless --spacing-tol was given (then the resume command gives it too)
def resume_friction_frame(ck_file, given, current):
    """Friction anchors of a resumed run are never switched mid-run (2026-12-10 09:00: fabric frame by default). Checkpoint key fric_frame; without it the run
    was made with GLOBAL anchors -> kept (printed); an explicit --friction-frame / --no-friction-frame that differs refuses. Unreadable: unchanged."""
    try: z = np.load(ck_file); old = bool(int(z['fric_frame'])) if 'fric_frame' in z.files else False
    except Exception: return current
    if old == current: return current
    if given: sys.exit('--resume: the run was made with%s fabric-frame friction anchors; drop the option or start a new run' % ('' if old else 'out'))
    print('resume: friction anchors %s, as the run was started' % ('in the fabric frame' if old else 'GLOBAL (checkpoint from before 2026-12-10 09:00)'), flush=True); return old

def resume_bend_scale(ck_file, given, current):
    """bend_scale for a resumed run (2026-12-10: default 0.11 -> 0.06). A checkpoint written since then stores it: an omitted --bend-scale takes it,
    a different explicit value refuses. A checkpoint without the key: unknown (0.006 before 2026-12-09 14:10, 0.11 until 2026-12-10 07:40) -> a warning, unchanged."""
    try: z = np.load(ck_file); keyed = 'bend_scale' in z.files; old = float(z['bend_scale']) if keyed else None
    except Exception: return current
    if old is None:
        if not given: print('WARNING resume: the checkpoint does not record the bending scale; continuing with %g (the default was 0.006 before 2026-12-09 14:10 and 0.11 until 2026-12-10 07:40): give --bend-scale with the value of the run if it differs' % current, flush=True)
        return current
    if abs(old - current) <= 1e-12: return current
    if given: sys.exit('--resume: the run was made with --bend-scale %g; give that value or start a new run' % old)
    print('resume: bending scale taken from the run: %g' % old, flush=True); return old

LEGACY_E = 500.0          # the standard yarn modulus from 2026-11-26 until 2026-12-11 (then yarn_defaults.axial_modulus(), 1122.5 MPa)

def resume_E(ck_file, given, current):
    """Yarn modulus for a resumed run (2026-12-11: standard E 500 -> 1122.5 MPa, bend share 0.06 -> 0.0267, same EI). A checkpoint written since then stores E: an
    omitted --E takes it, a different explicit value refuses. --E is required on the command line, so a checkpoint without the key is resumed with the value given
    (the web page appends --resume to the original command, which carries the run's own E). Unreadable: unchanged."""
    try: z = np.load(ck_file); old = float(z['E']) if 'E' in z.files else None
    except Exception: return current
    if old is None or abs(old - current) <= 1e-9*max(1.0, abs(old)): return current
    if given: sys.exit('--resume: the run was made with --E %g; give that value or start a new run' % old)
    print('resume: yarn modulus taken from the run: %g MPa' % old, flush=True); return old

def resume_spacing_tol(ck_file, given, current):
    """Loop-spacing tolerance for a resumed run. A checkpoint written since 2026-12-10 stores it: an omitted --spacing-tol takes it, a different explicit
    value refuses (SystemExit). A checkpoint without the key was made with the then-default LEGACY_SPACING_TOL unless the run gave --spacing-tol, in which
    case the resume command repeats it (the web page appends --resume to the original command), so an explicit value is trusted. Unreadable: unchanged."""
    try: z = np.load(ck_file); keyed = 'spacing_tol' in z.files; old = float(z['spacing_tol']) if keyed else (None if given else LEGACY_SPACING_TOL)
    except Exception: return current          # the checkpoint loader reports an unusable file
    if old is None or abs(old - current) <= 1e-12: return current
    if given: sys.exit('--resume: the run was made with --spacing-tol %g; give that value or start a new run' % old)
    print('resume: loop-spacing tolerance taken from the run: %g (%s)' % (old, 'checkpoint' if keyed else 'checkpoint without the key: made before 2026-12-10, when the default was 0.10'), flush=True)
    return old

def corot_chunked(X, P0, kb, nb, chunk=40000): return sv.corotate_chunked(X, P0, kb, nb, chunk)          # shared with stretch_test (relax_solver, 2026-12-10 review)
def corot_setup(sim, kb0_flat):
    """Corotation (2026-12-09, as shell_fold's final relaxation; relax_solver.corotate_kb0, Bergou et al. 2008): the reference is the FLAT BUILD (positions P0 now, before any shell seed,
    warp or perturbation) and kb0_flat = the stress-free curvature of that flat build. Every round the rest curvature is turned with the fabric: kb0 = Q(X) kb0_flat, Q the best
    rotation of each vertex's 64 nearest build neighbours from P0 to the current positions. At the flat start Q = identity; with a shell seed Q is the local turn of the sheet, which is
    what rotate_kb0 does once with the shell's own frame, so rotate_kb0 is SKIPPED when this is on (superseded, never applied on top)."""
    P0 = np.vstack([y.X for y in sim.yarns]); ix = interior_index(sim)
    return dict(P0=P0, kb_flat=np.array(kb0_flat, float), nb=sv.corotation_neighbours(P0, ix))

def corot_resume(co, ck):
    """Resume rule: only a checkpoint made WITH corotation (flag corotate = 1 and its kb0_flat of the right shape) continues with it, kb0_flat taken from it; an older checkpoint has no flag and
    keeps the fixed-frame kb0 stored in it (old behaviour): returns None then."""
    if 'kb0_flat' in ck and int(ck.get('corotate', 0)) == 1 and np.shape(ck['kb0_flat']) == co['kb_flat'].shape: co = dict(co, kb_flat=np.array(ck['kb0_flat'], float)); return co
    return None

def corot_apply(sim, co):
    """sim.kb0 = the flat-build curvature turned to the current positions."""
    sv.set_corot(sim, np.vstack([y.X for y in sim.yarns]), co['P0'], co['kb_flat'], co['nb'])          # 2026-12-12: also hands the reference to the energy (relax_solver.COROT_INSIDE)

def corot_back(sim, co, d):
    """Inverse turn of per-vertex vectors d (current frame) into the flat-build frame: corotate_kb0 with the two position sets swapped (the Kabsch rotation of the transposed problem is the inverse rotation)."""
    return corot_chunked(co['P0'], np.vstack([y.X for y in sim.yarns]), d, co['nb'])

def shell_cells(P, sh):
    """Stitch-sized cell (W x C, from the baseline x, y) of every vertex: (cell index per vertex, number of cells)."""
    ci = np.clip((P[:, 0]//sh['W']).astype(int), 0, sh['nx'] - 1); cj = np.clip((P[:, 1]//sh['C']).astype(int), 0, sh['ny'] - 1)
    uniq, cell = np.unique(cj*sh['nx'] + ci, return_inverse=True)
    return cell, len(uniq)

def warp_sheet(sim, kx, ky):
    """Bend the whole flat fabric onto a cylinder (kx: curvature along x, the course direction) and/or (ky: along y, the wale direction) before relaxing, positive = toward +z, about the
    centre of the sheet. Lengths along the mid-surface are kept; yarn at height z gets the factor (1 - z k). This is a START, not a model: nothing holds the shape afterwards, so the relaxation
    shows whether the yarn energy keeps the curvature, lets it grow, or flattens it. Units: 1/(fabric unit)."""
    P = np.vstack([y.X for y in sim.yarns]); c = 0.5*(P.max(0) + P.min(0))
    for y in sim.yarns:
        for ax, k in ((0, kx), (1, ky)):
            if not k: continue
            s = y.X[:, ax] - c[ax]; z = y.X[:, 2]; rho = 1.0/k; th = k*s
            y.X[:, ax] = c[ax] + (rho - z)*np.sin(th); y.X[:, 2] = rho - (rho - z)*np.cos(th)

def extent(sim):
    """Size of the yarn axes' bounding box (x, y, z) in fabric units."""
    P = np.vstack([y.X for y in sim.yarns]); return P.max(0) - P.min(0)

def fit_curvature(sim):
    """Least-squares quadratic fit z(x, y) of all yarn vertices: (kx, ky) = 2 x the x^2 and y^2 coefficients, 1/(fabric unit). Same as fold_metric.py."""
    P = np.vstack([y.X for y in sim.yarns]); x = P[:, 0] - P[:, 0].mean(); y = P[:, 1] - P[:, 1].mean()
    c = np.linalg.lstsq(np.c_[x*x, y*y, x*y, x, y, np.ones_like(x)], P[:, 2], rcond=None)[0]; return 2*c[0], 2*c[1]

def fold_search(sim, g):
    """No shell: look for a folded state of the yarn energy by trying large-scale bends. The flat fabric is not a minimum of the yarn energy for every input (measured: with straight stress-free yarn on
    plain stockinette the relaxed energy falls steadily as the sheet is bent, courses toward +z and wales toward -z), but the slope is far too weak for the optimiser to find from flat. Each trial
    bends the current relaxed fabric by a step in one of four directions (kx +/-, ky +/-), relaxes it for fold_iter iterations and keeps it only if its energy is lower than that of a CONTROL: the same
    fabric relaxed for the same number of iterations without bending (otherwise any trial would win just by getting more relaxation). The last successful
    direction is tried first and the step grows by 1.5 after a success; after a round with no success it halves; the search ends at fold_search accepted steps or when the step is below 1/16 of the
    first. What it keeps is chosen by the yarn energy alone; nothing is prescribed. Energies of trials are compared after the same short relaxation, so tiny gains are within noise (accepted only if
    more than 1e-4 relative). The result is a lower-energy state reachable by large-scale bending, not a proof that it is the global minimum."""
    ext = extent(sim); delta = g.fold_delta or 0.25/max(ext[0], ext[1]); step = delta; energy = lambda: sv.energy_parts(sim, g.k_contact, g.E)['total']
    snap = lambda: [y.X.copy() for y in sim.yarns]
    def put(X):
        for y, x in zip(sim.yarns, X): y.X = x.copy()
    sv.relax(sim, g.E, g.k_contact, maxiter=g.fold_iter, rounds=1); base = snap(); E0 = energy(); k0 = fit_curvature(sim); last = None; steps = []; dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    print('fold search: start E %.6g, curvature kx %+.4g ky %+.4g, first step %.3g' % (E0, k0[0], k0[1], delta), flush=True)
    for it in range(g.fold_search):
        done = False; put(base); sv.relax(sim, g.E, g.k_contact, maxiter=g.fold_iter, rounds=1); E0 = energy(); ctrl = snap()      # control: no bend, same iterations
        for d in ([last] if last else []) + [q for q in dirs if q != last]:
            put(base); warp_sheet(sim, d[0]*step, d[1]*step); sv.relax(sim, g.E, g.k_contact, maxiter=g.fold_iter, rounds=1); E = energy()
            if E < E0 - 1e-4*abs(E0):
                base = snap(); kc = fit_curvature(sim); steps.append(dict(step=it + 1, dir=list(d), size=step, E_before=E0, E=E, kx=float(kc[0]), ky=float(kc[1]))); E0 = E; last = d; done = True
                print('  fold step %d: bend (%+d, %+d) x %.3g -> E %.6g, curvature kx %+.4g ky %+.4g' % (it + 1, d[0], d[1], steps[-1]['size'], E, kc[0], kc[1]), flush=True); step *= 1.5; break
        if not done:
            base = ctrl; step *= 0.5; last = None; print('  no bend beats the control (E %.6g): step halved to %.3g' % (E0, step), flush=True)
            if step < delta/16: break
    put(base); kc = fit_curvature(sim); print('fold search: %d accepted steps, E %.6g, curvature kx %+.4g ky %+.4g /unit' % (len(steps), E0, kc[0], kc[1]), flush=True)
    return dict(delta=delta, fold_iter=g.fold_iter, steps=steps, E_start=steps[0]['E_before'] if steps else E0, E_end=E0, kx=float(kc[0]), ky=float(kc[1]))

def run_ramp(sim, g, kb_base, ratio):
    """Quasi-static growth of the stress-free state, for runs WITHOUT the shell. Stage k of K moves the reference curvature from the built loop shape (zero bending energy,
    nothing moves) toward its target and the rest lengths from the built lengths toward the target ratio, f = k/K of the way, and relaxes the positions after each stage.
    The idea is the growth method of Niu, Dion, Kamien (PNAS 2025), which ramps the preferred curvature in steps from the previous solution, and the bounded stepwise
    rest-shape updates of Sperl et al. (2022, Sec. 7.2); applying it to the yarn loops is this project's choice, not a published yarn-level result. Rest lengths are not
    transferred between segments during the ramp (slip starts in the outer loop). Returns one record per stage."""
    kb_T = sim.kb0.copy(); l0_T = [y.l0.copy() for y in sim.yarns]; rec = []
    if np.abs(kb_T - kb_base).max() < 1e-12 and abs(ratio - 1.0) < 1e-12:
        print('ramp skipped: the target stress-free state equals the built one (reference scale 1, no curl, rest length ratio 1), so there is nothing to grow', flush=True); return rec
    t = time.time()
    for k in range(1, g.ramp + 1):
        f = k/g.ramp
        sim.kb0 = (1.0 - f)*kb_base + f*kb_T
        for y, l in zip(sim.yarns, l0_T): y.l0[:] = l if k == g.ramp else l/ratio*(1.0 - f*(1.0 - ratio))
        sv.relax(sim, g.E, g.k_contact, maxiter=g.ramp_iter)
        e = sv.energy_parts(sim, g.k_contact, g.E); z = float(np.ptp(np.vstack([y.X for y in sim.yarns])[:, 2])/sim.R)
        rec.append(dict(stage=k, f=f, E=e['total'], stretch=e['stretch'], bend=e['bend'], contact=e['contact'], z_range_over_R=z, seconds=round(time.time() - t, 1)))
        print('ramp %d/%d (f %.2f): E %.6g (stretch %.4g bend %.4g contact %.4g; not comparable between stages), z-range %.2f R, %.0f s' % (k, g.ramp, f, e['total'], e['stretch'], e['bend'], e['contact'], z, time.time() - t), flush=True)
    return rec

def fsync_dir(d):
    try: fd = os.open(d, os.O_RDONLY); os.fsync(fd); os.close(fd)
    except OSError: pass          # directories cannot be opened on Windows

def savetxt_atomic(path, A, **kw):
    """np.savetxt through a temporary file, fsync and rename: a power cut leaves the old file or the complete new one, never a truncated result (2026-11-26)."""
    tmp = path + '.tmp'
    with open(tmp, 'w') as fh: np.savetxt(fh, A, **kw); fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, path)

def load_checkpoint(path, sim):
    """Load and check a checkpoint (task 12): every array present, the shapes of this fabric, all values finite. Raises on anything else."""
    with np.load(path, allow_pickle=False) as z: ck = {k: z[k] for k in z.files}
    if int(ck['k']) < 0: raise ValueError('negative round')
    for i, y in enumerate(sim.yarns):
        if ck['X%d' % i].shape != y.X.shape or ck['l%d' % i].shape != y.l0.shape: raise ValueError('yarn %d has another shape (not this fabric)' % i)
        if not (np.isfinite(ck['X%d' % i]).all() and np.isfinite(ck['l%d' % i]).all()): raise ValueError('yarn %d holds non-finite values' % i)
    if not np.isfinite(ck['kb0']).all(): raise ValueError('kb0 holds non-finite values')
    json.loads(str(ck['elog'])); return ck

def parse_law(s):
    """'strain:cN,strain:cN,...' (strain as a fraction, force in cN as a tensile tester reports it) -> [(strain, force in N)]."""
    try: return [(float(a), 0.01*float(b)) for a, b in (t.split(':') for t in s.split(','))]
    except ValueError: raise ValueError("stretch law must look like 'strain:cN,strain:cN', e.g. 0.01:80,0.03:200,0.06:330")

def yarn_inputs(g, R):
    """Install the yarn properties named on the command line into the solver and the state module, and return (EA, EI). --ea / --ei replace the solid-rod values; --stretch-law replaces the
    Hookean stretch term by a measured curve whose first-point slope is EA. Without them this is the same call as before. mm results only (the inputs are N and N mm^2)."""
    sv.STRETCH_SCALE = g.stretch_scale; sv.BEND_SCALE = g.bend_scale; sv.EA_FIXED = g.ea or None; sv.EI_FIXED = g.ei or None; law = None
    if g.ea and g.stretch_law: raise ValueError('give either --ea or --stretch-law (the law already fixes EA from its first point)')
    if (g.ea or g.stretch_law) and g.stretch_scale != 1.0: raise ValueError('--stretch-scale does not apply together with --ea or --stretch-law')
    if g.ei and g.bend_scale not in (1.0, YD.STANDARD['bend_scale']): raise ValueError('--bend-scale does not apply together with --ei')
    if g.stretch_law:
        pr = parse_law(g.stretch_law); law = rs.build_law([p[0] for p in pr], [p[1] for p in pr]); sv.EA_FIXED = law['EA']
    rs.LAW = law; sv.set_law(law)
    return sv.section(g.E, R)

def main():
    a = argparse.ArgumentParser()
    a.add_argument('--folder', required=True); a.add_argument('--E', type=float, required=True, help='effective yarn modulus')
    a.add_argument('--mu', type=float, required=True, help='yarn-yarn friction coefficient'); a.add_argument('--k-contact', type=float, required=True)
    a.add_argument('--perturb', type=float, default=YD.STANDARD['perturb'], help='out-of-plane symmetry-breaking amplitude, fraction of R (numerical device; standard in yarn_defaults.py)')
    a.add_argument('--outer', type=int, default=YD.STANDARD['outer']); a.add_argument('--maxiter', type=int, default=YD.STANDARD['maxiter']); a.add_argument('--seed', type=int, default=0)
    a.add_argument('--solver', choices=['lbfgs', 'fire', 'tr', 'pn'], default='lbfgs', help='yarn minimiser: lbfgs (CPU, default), fire (FIRE, GPU-friendly, 2026-11-27), tr, pn (projected Newton, pn_solver.py)')
    a.add_argument('--tpi', type=float, default=0.0, help='yarn twist, turns per inch (2026-11-27); acts only with --twist-live > 0 (relax_solver twist drive)')
    a.add_argument('--twist-dir', choices=['Z', 'S'], default='Z', help='twist direction (sign of the drive; which sign skews which way is not verified against a fabric yet)')
    a.add_argument('--twist-live', type=float, default=0.0, help='share of the twist that still acts, 0..1: a fold property to be fitted (UNSOURCED); 0 = off')
    a.add_argument('--sides', type=int, default=8)
    a.add_argument('--curl', type=float, default=0.0, help='stored curl, turning angle (rad) per vertex, front loops +, back loops -')
    a.add_argument('--curl-aniso', action='store_true', help='anticlastic curl: course-direction yarn opposite to wale-direction yarn')
    a.add_argument('--ref-smooth', type=float, default=0.0, help='smooth the remembered loop curvature along the yarn over this length x R (0 = off): removes build wiggles shorter than the yarn, keeps the loop arc')
    a.add_argument('--edges', choices=('cut', 'knitted'), default='cut', help='knitted: the yarn turns into the next course at the sides, the first course is cast on and the last bound off (relax_solver.knit_edges); cut: free yarn ends (before 2026-12-08)')
    a.add_argument('--ref-scale', type=float, default=YD.STANDARD['ref_scale'], help='stress-free curvature = ref_scale x baseline loop curvature: 1 knitted loop shape, 0 straight yarn (the loops unravel); default in yarn_defaults.py')
    a.add_argument('--tension', type=float, default=0.0, help='feeder tension in cN (mm results only); the yarn is knitted stretched by this force')
    a.add_argument('--creep-tau', type=float, default=0.0, help='creep relaxation time in hours (0 = no creep). NOTE: creep moves every rest length toward its current length each round and does NOT conserve the total, so it can partly erase a starting --loop-grade'); a.add_argument('--hours', type=float, default=0.0, help='simulated duration in hours (with creep)')
    a.add_argument('--yield-strain', type=float, default=0.0, help='permanent set: elastic strain (axial or bending) beyond this becomes plastic after every outer round (0 = off). UNSOURCED')
    a.add_argument('--bend-min', type=float, default=0.0, help='smallest bend radius of the yarn axis, x R (0 = off, the default). The rest curvature is capped at it too. Measured 2026-12-07 at 1 R on S000617: the built loop heads bend tighter (0.64 R), so the fold could not follow the shell (stage 1 energy x7.5, shell rms 1.19 R vs 0.32 R); real yarn flattens there')
    a.add_argument('--core', type=float, default=1.0, help='stiff contact core radius x R (yarn compression at crossings; yarn_defaults.CORE_R is the sourced value; 1 = incompressible tube)')
    a.add_argument('--strain-limit', type=float, default=YD.BREAK_STRAIN, help='stretch beyond which the yarn becomes much stiffer (default: the breaking strain, yarn_defaults.py; 0 = off)')
    a.add_argument('--set-cap', type=float, default=YD.SET_CAP, help='largest strain that plastic flow plus creep may add to the stress-free state (0 = no cap)')
    a.add_argument('--friction-frame', action=argparse.BooleanOptionalAction, default=True, help='contact friction anchors in the fabric frame (2026-12-10; with the corotation): a rigid turn of touching yarns is not sliding. A resumed older run keeps the global anchors it was made with')
    a.add_argument('--bend-friction', type=float, default=0.0, help='frictional restraint couple of the yarn fibres, N mm per radian of bending change (Grosberg; KES 2HB is its fabric trace); 0 = off (default); needs corotation (anchors turn with the fabric)')
    a.add_argument('--capstan-slip', action='store_true', help='capstan rest-length transfer between segments after every outer round (relax_state.migrate). OFF by default since 2026-12-10, as in shell_fold: the Coulomb friction of the solve already lets yarn slide through crossings, and both together count the slip twice. On automatically with --slip-friction-load / --slip-drive (they extend that rule); a resumed older run keeps it on')
    a.add_argument('--spacing-tol', type=float, default=YD.LOOP_SPACING_TOL, help='loop shape limit: allowed change of the distance between neighbouring loop centres (0 = no limit)')
    a.add_argument('--shell', action='store_true', help='run the shell model first and relax the loops toward its folded shape')
    a.add_argument('--shell-w', type=float, default=1.0, help='hold strength on each stitch cell, x EA/R per vertex (0 = start from the fold only)')
    a.add_argument('--shell-kappa', choices=('guess', 'tile'), default='guess', help='shell curvature: the fixed guess of Niu et al. (kx = -k, ky = +k, k = 1.2/C) or the natural curvature computed by tile_sim.py from the yarn energy')
    a.add_argument('--kappa-scale', type=float, default=1.0, help='calibration factor on the shell curvature (negative flips the fold direction); fit it to a measured fold height'); a.add_argument('--tile-ref', type=float, default=0.5, help='rest-curvature scale used inside the tile analysis (unsourced)')
    a.add_argument('--seed-only', action='store_true', help='quick mode (needs --shell): place the yarn on the shell fold, then 3 short relaxation rounds (150 iterations each) to clear local overlaps; not an equilibrium');
    a.add_argument('--bend-scale', type=float, default=YD.STANDARD['bend_scale'], help='multiplies the bending stiffness EI only (1 = solid rod; spun yarns are far softer: yarn_defaults bend_scale)'); a.add_argument('--length-ratio', type=float, default=1.0, help='extra rest-length ratio eta (<1: yarn knitted tighter than the built geometry; Ding et al. 2023, A.7), on top of the feeder-tension ratio')
    a.add_argument('--straight', type=float, default=0.0, help='straightening factor s >= 0: extra bending energy pulling the yarn straight, s x EI/2 |k|^2 on top of the loop-holding term (0 = off). Yarn length is not changed.')
    a.add_argument('--stretch-scale', type=float, default=1.0, help='multiplies the axial stiffness EA only (1 = solid rod); lower values let rest length migrate more')
    a.add_argument('--no-shell-frame', action='store_true', help='keep kb0 as fixed vectors in the global frame (previous behaviour) instead of rotating it into the local frame of the shell')
    a.add_argument('--ramp', type=int, default=0, help='no shell: grow the stress-free state (reference curvature and rest length ratio) from the built loop shape to the target in this many quasi-static stages (0 = off)')
    a.add_argument('--loop-grade', type=float, default=0.0, help='opt-in STARTING loop-length field (0 = off: the uniform start, bit-identical to a run without the option). Rest length grows toward the boundary of every section '
                  '(4-connected region of one loop type; the fabric edge is a boundary) and along TM axes (wales/courses that are mostly one type); a = the length difference between the target loops and the farthest loops as a fraction '
                  'of the section mean loop length; the total rest length of every section is conserved. a and every constant of the rule are UNSOURCED (no measured loop-length field yet). Range -0.4..1')
    a.add_argument('--loop-grade-target', choices=['boundary', 'tm', 'both'], default='both', help='which term the grade uses (default both; UNSOURCED weights 1 and 1). Only with --loop-grade')
    a.add_argument('--loop-grade-min-strength', type=float, default=0.2, help='smallest TM-axis strength s = 2 (f - 0.5) that counts as an axis (default 0.2, UNSOURCED). Only with --loop-grade')
    a.add_argument('--slip-friction-load', type=float, default=0.0, help='opt-in (0 = off): load-dependent slip limit, T_hi <= max(T_lo,0) exp(mu phi) + mu_n F_n with F_n = k_contact x overlap of the contact; this is mu_n. A tightly packed fabric slips less. UNSOURCED. Range 0..10')
    a.add_argument('--slip-drive', type=float, default=0.0, help='opt-in (0 = off): persistent drive on the slip rule from the sectioned loop field of --loop-grade-target / --loop-grade-min-strength (needs no --loop-grade): effective tension offset +-0.5 e EA (G_b - G_a) at every contact node, so rest length keeps flowing toward the section boundary / TM axes. This is e (dimensionless, signed, -0.1..0.1; negative pushes the other way). UNSOURCED. Yarn and loop-field details: slip_ext.py')
    a.add_argument('--slip-drive-decay', type=float, default=0.0, help='the persistent drive falls as exp(-round/N); this is N in outer rounds (0 = no decay, the default). UNSOURCED')
    a.add_argument('--diagnostics', action='store_true', help='write diagnostics.csv in the run folder, one row per outer round: loop rest length and geometric length (mean/min/max for all / outer / inner loops), share of the length change stored in l0, number and size of slips, a fold descriptor (round_diag.py). No effect on the result')
    a.add_argument('--ramp-iter', type=int, default=200, help='L-BFGS iterations per ramp stage'); a.add_argument('--seed-stitch', type=float, default=0.0, help='no shell: out-of-plane seed, front loops +a R and back loops -a R (0 = off; negative flips)')
    a.add_argument('--ea', type=float, default=0.0, help='measured axial stiffness EA in N (0 = solid rod from --E). mm results only')
    a.add_argument('--ei', type=float, default=0.0, help='measured bending stiffness EI in N mm^2 (numerically equal to cN cm^2; 0 = solid rod from --E). mm results only')
    a.add_argument('--stretch-law', default='', help="measured stretch curve 'strain:cN,strain:cN,...' (e.g. 0.01:80,0.03:200,0.06:330); replaces Hooke, EA = first-point slope. mm results only")
    a.add_argument('--macro', action='store_true', help='no shell: let the optimiser move the three soft large-scale bending modes (course curvature, wale curvature, twist) as variables of their own, besides the vertices; same energy, same minimum, only reachable')
    a.add_argument('--fold-search', type=int, default=0, help='no shell: up to this many accepted large-scale bending steps searched by the yarn energy (0 = off). See fold_search in this file')
    a.add_argument('--fold-iter', type=int, default=200, help='iterations of the relaxation after each trial bend')
    a.add_argument('--fold-delta', type=float, default=0.0, help='first bend step in 1/mm (0 = 0.25 / sheet size)')
    a.add_argument('--warp-kx', type=float, default=0.0, help='no shell: start from the sheet bent into a cylinder, curvature along the courses (1/mm, + toward +z); a start, not held')
    a.add_argument('--warp-ky', type=float, default=0.0, help='no shell: same along the wales')
    a.add_argument('--stall-tol', type=float, default=YD.STANDARD['stall_tol'], help='stop: relative energy change per outer round below this (with no rest-length change and little movement) for --stall-rounds rounds ends the run as settled (0 = off; on by default since 2026-11-28)')
    a.add_argument('--stall-rounds', type=int, default=YD.STANDARD['stall_rounds']); a.add_argument('--stall-move', type=float, default=YD.STANDARD['stall_move'], help='largest vertex move per outer round allowed for the early stop, x R')
    a.add_argument('--shell-sub', type=int, default=2, help='shell mesh cells per stitch side'); a.add_argument('--shell-steps', type=int, default=15); a.add_argument('--shell-iter', type=int, default=400)
    a.add_argument('--corot-inside', action=argparse.BooleanOptionalAction, default=True, help='2026-12-12 (K): the corotated rest curvature is part of the energy, so FIRE and L-BFGS minimise the same function (relax_solver.COROT_INSIDE); --no-corot-inside = the old lagged turn between solves. A resume of a checkpoint made before keeps the lagged turn.')
    a.add_argument('--corotate', action=argparse.BooleanOptionalAction, default=True, help="the rest curvature turns with the fabric (relax_solver.corotate_kb0; Bergou et al. 2008), updated before every relax round, as in shell_fold. Default ON (2026-12-09): a pre-curved yarn that turns over as a rigid body (a rolling edge, a folded loop) otherwise pays bending energy ~ EI |kb0|^2 (1 - cos angle) in the fixed global frame. With --shell it supersedes the one-off rotate_kb0 (--no-shell-frame has no extra effect). Off automatically with --ramp / --fold-search (they set kb0 themselves) and on resuming a checkpoint made without it. --no-corotate = the fixed global kb0 used before")
    a.add_argument('--resume', action='store_true', help='continue from checkpoint.npz in the folder (written after every outer iteration; survives a power cut)')
    g = a.parse_args()
    sv.SOLVER = g.solver          # yarn minimiser (relax_solver.SOLVER)
    sv.COROT_INSIDE = bool(g.corot_inside)
    def set_stage(name):
        """job_stage.json tells the UI which part of the job is running (prepare, tile, shell, ramp, fold, relax). Atomic; removed at the end."""
        try:
            sp = os.path.join(g.folder, 'job_stage.json'); json.dump(dict(stage=name, t=time.time()), open(sp + '.tmp', 'w')); os.replace(sp + '.tmp', sp)
        except OSError: pass
    set_stage('prepare')
    meta = json.load(open(os.path.join(g.folder, 'meta.json')))
    if (g.ea or g.ei or g.stretch_law) and meta.get('structure', {}).get('units') != 'mm': sys.exit('--ea, --ei and --stretch-law are in N and mm: they need a result built in mm (--ne --cpi --wpi)')
    if (g.macro or g.fold_search) and g.shell: sys.exit('--macro and --fold-search are for runs without the shell')
    sv.MACRO = bool(g.macro)
    if g.resume:          # before EI is computed: a resumed run keeps its bending scale (resume_bend_scale)
        for ck_ in (os.path.join(g.folder, 'checkpoint.npz'), os.path.join(g.folder, 'checkpoint.prev.npz')):
            if os.path.exists(ck_): g.E = resume_E(ck_, any(x == '--E' or x.startswith('--E=') for x in sys.argv[1:]), g.E); g.bend_scale = resume_bend_scale(ck_, any(x == '--bend-scale' or x.startswith('--bend-scale=') for x in sys.argv[1:]), g.bend_scale); break
    try: EA, EI = yarn_inputs(g, YD.section_radius(meta))          # Peirce's R on a Neckar build
    except ValueError as err: sys.exit(str(err))
    sv.set_limit(g.strain_limit)
    print('yarn: EA %.4g N, EI %.4g N mm^2 (%.3g x the solid rod of modulus E; EA %.3g x), stretch law %s' % (EA, EI, EI/(g.E*math.pi*YD.section_radius(meta)**4/4.0), EA/(g.E*math.pi*YD.section_radius(meta)**2), ('measured, %d points' % (len(rs.LAW['K']) - 1)) if rs.LAW else 'Hooke'), flush=True)
    if g.tension and meta.get('structure', {}).get('units') != 'mm': sys.exit('feeder tension needs a result built in mm (--ne --cpi --wpi)')
    if g.curl and 'matrix' not in meta: sys.exit('curl needs the stitch matrix in meta.json (result built by an older pipeline)')
    if g.creep_tau and g.hours <= 0: sys.exit('creep needs --hours > 0')
    if g.shell and 'matrix' not in meta: sys.exit('the shell option needs the stitch matrix in meta.json (result built by an older pipeline)')
    if g.shell and g.ref_scale == 0: print('warning: --shell with --ref-scale 0 (straight-yarn reference): the loops will open against the shell hold; use --ref-scale 1', flush=True)
    if g.ramp and g.shell: sys.exit('--ramp is for runs without the shell')
    if not 0.0 <= g.slip_friction_load <= 10.0: sys.exit('--slip-friction-load must be between 0 and 10 (0 = off)')
    if not -0.1 <= g.slip_drive <= 0.1: sys.exit('--slip-drive must be between -0.1 and 0.1 (0 = off)')
    if g.slip_drive_decay < 0: sys.exit('--slip-drive-decay must be >= 0 (0 = no decay)')
    if g.slip_drive_decay and not g.slip_drive: sys.exit('--slip-drive-decay needs --slip-drive')
    if not 0.0 <= g.loop_grade_min_strength <= 1.0: sys.exit('--loop-grade-min-strength must be between 0 and 1')
    if not -0.4 <= g.loop_grade <= 1.0: sys.exit('--loop-grade must be between -0.4 and 1.0 (edge loops longer than centre loops by this fraction; 0 = off)')
    if g.seed_stitch and g.shell: sys.exit('--seed-stitch is for runs without the shell')
    if g.seed_stitch and 'matrix' not in meta: sys.exit('the stitch seed needs the stitch matrix in meta.json (result built by an older pipeline)')
    kxy = None
    ck_path = os.path.join(g.folder, 'checkpoint.npz'); ck_prev = os.path.join(g.folder, 'checkpoint.prev.npz')
    resuming = bool(g.resume and (os.path.exists(ck_path) or os.path.exists(ck_prev)) and not g.seed_only)
    if g.resume and not resuming: sys.exit('--resume: no checkpoint.npz in %s' % g.folder)
    if resuming:          # 2026-12-10: the wall default went 0.10 -> 0; a resumed run keeps the tolerance it was started with (resume_spacing_tol)
        g.spacing_tol = resume_spacing_tol(ck_path if os.path.exists(ck_path) else ck_prev, any(x == '--spacing-tol' or x.startswith('--spacing-tol=') for x in sys.argv[1:]), g.spacing_tol)
    capstan = bool(g.capstan_slip or g.slip_friction_load or g.slip_drive)          # the slip extensions act through the capstan transfer
    if (g.slip_friction_load or g.slip_drive) and not g.capstan_slip: print('note: --slip-friction-load / --slip-drive extend the capstan transfer: it is ON for this run', flush=True)
    if resuming:
        try: z = np.load(ck_path if os.path.exists(ck_path) else ck_prev); old_cap = bool(int(z['capstan_slip'])) if 'capstan_slip' in z.files else True          # no key: made before 2026-12-10, capstan always on
        except Exception: old_cap = capstan
        if old_cap != capstan:
            if g.capstan_slip: sys.exit('--resume: the run was made without the capstan transfer; drop --capstan-slip or start a new run')
            print('resume: capstan transfer %s, as the run was started%s' % ('ON' if old_cap else 'OFF', '' if old_cap is False else ' (checkpoint from before 2026-12-10, when it was always on)'), flush=True); capstan = old_cap
    if not capstan: print('capstan rest-length transfer OFF (default since 2026-12-10: the Coulomb friction of the solve already lets yarn slide; --capstan-slip turns it on)', flush=True)
    shp = os.path.join(g.folder, 'shell.npz'); reuse_shell = bool(g.shell and resuming and os.path.exists(shp))
    if g.shell and not reuse_shell:
        if g.shell_kappa == 'tile':
            set_stage('tile'); import tile_sim as ts; sv.STRETCH_SCALE = 1.0; kxy = ts.stitch_kappas(meta['W'], meta['C'], meta['R'], g.E, g.k_contact/(g.E*math.pi*meta['R']), g.tile_ref); sv.STRETCH_SCALE = g.stretch_scale
        else: kxy = (-SHELL_KAPPA_C/meta['C'], SHELL_KAPPA_C/meta['C'])
        kxy = (g.kappa_scale*kxy[0], g.kappa_scale*kxy[1])
    if reuse_shell:
        z = np.load(shp); shell = dict(X=z['X'], W=float(z['W']), C=float(z['C']), sub=int(z['sub']), nx=int(z['nx']), ny=int(z['ny'])); print('resume: shell fold reloaded from shell.npz', flush=True)
    else:
        if g.shell: set_stage('shell')
        shell = run_shell(g, meta, kxy) if g.shell else None
    set_stage('prepare')
    ten_strain = rs.strain_at(0.01*g.tension/EA)                              # strain under the feeder tension: T/EA for Hooke, from the measured curve with --stretch-law
    ratio = g.length_ratio/(1.0 + ten_strain)                                 # rest length = baseline length / (1 + strain), T in N (cN x 0.01)
    p = rs.Params(mu=g.mu, EA=EA, EI=EI, GJ=0.0, k_contact=g.k_contact, outer_max=g.outer, rest_length_ratio=ratio, curl=g.curl, curl_aniso=g.curl_aniso, ref_smooth=g.ref_smooth, ref_scale=g.ref_scale, creep_tau=g.creep_tau, hours=g.hours, stall_tol=g.stall_tol, stall_rounds=g.stall_rounds, stall_move=g.stall_move, tpi=g.tpi, twist_dir=g.twist_dir, twist_live=g.twist_live)       # GJ unused (twist is not a variable); the twist drive uses tpi / twist_live (relax_solver.twist_args)
    p.capstan_slip = capstan
    # creep: each outer round moves every rest length (and reference curvature) a fraction a_creep toward the current state; the total rest length is NOT conserved, so a starting --loop-grade can be partly erased
    a_creep = 1.0 - math.exp(-(g.hours/g.outer)/g.creep_tau) if g.creep_tau else 0.0
    sim = rs.load(g.folder, p)
    sv.set_bend_min(g.bend_min*sim.R); sv.set_core(g.core)
    st_ = meta.get('structure', {})
    nt = sv.use_edges(sim, g.folder, st_.get('W') or meta['W'], g.edges); nt and print('edges: knitted sample, %d yarn ties (selvedge, cast-on, bind-off; edge_ties.csv)' % nt, flush=True)
    sp_dir = sv.spacing_pair_direction(np.vstack([y.X for y in sim.yarns]), st_['W'], st_['C']) if 'W' in st_ and 'C' in st_ else None          # wale vs course spacing pairs (review 2026-12-10)
    loop_id, ncol_, flat_ = None, None, [y.X.copy() for y in sim.yarns]          # review 2026-12-10: loop spacing between ACTUAL loop centres (build loop identity); the cell grid is the fallback
    try:
        import fabric_strain as fstr
        A_ = np.loadtxt(os.path.join(g.folder, 'fab_axis.csv'), delimiter=',', skiprows=1); fine_ = {int(c): A_[A_[:, 0] == c, 1:4] for c in np.unique(A_[:, 0])}
        ncol_ = int(meta.get('stitches_per_course') or len(meta['matrix'][0])*int(meta.get('tiles', 1))); loop_id = fstr.loop_ids([fine_[int(y.course)] for y in sim.yarns], flat_, float(st_.get('W', meta['W'])), ncol_)
    except Exception as e_: loop_id = None; print('note: loop identity not available (%s): loop spacing measured on the W x C cell grid' % e_, flush=True)
    sp_edge = sv.spacing_edge_pairs(np.vstack([y.X for y in sim.yarns]), st_['W'], st_['C']) if 'W' in st_ and 'C' in st_ else None          # edge rows / columns (review 2026-12-10)
    sp_layout = sv.loop_spacing(np.vstack([y.X for y in sim.yarns]), st_['W'], st_['C']) if 'W' in st_ and 'C' in st_ else None          # always measured (spacing_report); a force only with --spacing-tol > 0
    sv.set_spacing(sp_layout if g.spacing_tol else None, g.spacing_tol, YD.SPACING_STIFF*EA)          # from the FLAT build
    sim.crossings = 0          # interlooping watch (relax_solver.crossings)
    if sv.SPACING is None: print('note: the loop-spacing limit is OFF (tolerance 0, or no stitch size in meta.json)', flush=True)
    grade_rec = None
    if g.loop_grade:        # opt-in starting loop-length field (scripts/yarn_model/loop_grade.py, numpy only). With 0 this block does not run: l0 is exactly the uniform ratio of load(). It also works together with --shell:
        import loop_grade as lg      # the grade only changes l0, from the AS-BUILT loop geometry read here, before the shell moves the vertices; the shell hold acts on positions, not on rest lengths
        try: grade_rec = lg.apply_start_grade(sim, g.folder, meta, g.loop_grade, g.loop_grade_target, g.loop_grade_min_strength, with_shell=bool(g.shell))
        except ValueError as e: sys.exit('--loop-grade: %s' % e)
        print('loop grade %g, target %s, minimum axis strength %g (all UNSOURCED): %d sections, rest-length factor %.4f to %.4f, total rest length of each section conserved (%.6g -> %.6g)%s' % (
            g.loop_grade, g.loop_grade_target, g.loop_grade_min_strength, grade_rec['sections_count'], grade_rec['factor_min'], grade_rec['factor_max'], grade_rec['total_l0_before'], grade_rec['total_l0_after'],
            '; together with the shell' if g.shell else ''), flush=True)
        if g.creep_tau: print('note: creep (tau %g h) moves rest lengths without conserving the total and can partly erase this grade' % g.creep_tau, flush=True)
    ext_rec = None; diag = None; ext_k = []
    if g.slip_friction_load or g.slip_drive or g.diagnostics:         # opt-in extensions and diagnostics (numpy-only modules); with none of the options this block does nothing
        import loop_grade as lg
        try:
            if g.slip_friction_load or g.slip_drive:
                import slip_ext as se
                Gseg = lg.drive_field(lg.segment_field(sim, g.folder, meta, g.loop_grade_target, g.loop_grade_min_strength)) if g.slip_drive else None
                sim.slip_ext = se.SlipExt(mu_n=g.slip_friction_load, drive=g.slip_drive, decay_rounds=g.slip_drive_decay, Gseg=Gseg, kc=g.k_contact, R=sim.R)
                ext_rec = sim.slip_ext.record(field=dict(target=g.loop_grade_target, min_strength=g.loop_grade_min_strength) if g.slip_drive else None)
                print('slip extensions (UNSOURCED): load-dependent limit mu_n %g, persistent drive e %g%s (field target %s, minimum strength %g)' % (g.slip_friction_load, g.slip_drive, (', decay %g rounds' % g.slip_drive_decay) if g.slip_drive_decay else ', no decay', g.loop_grade_target, g.loop_grade_min_strength), flush=True)
            if g.diagnostics:
                import round_diag as rd; diag = rd.RoundDiag(sim, g.folder, meta, g.loop_grade_min_strength); print('diagnostics: one row per outer round in %s' % os.path.join(g.folder, 'diagnostics.csv'), flush=True)
        except ValueError as e: sys.exit('slip extensions / diagnostics: %s' % e)
    if (g.curl or g.seed_stitch) and sim.yarns[0].s is None: sys.exit('curl and the stitch seed need the stitch types: meta.json must hold the matrix, tiles and structure W and C')
    rs.release(sim)
    stc = meta.get('structure', {}); ncol = len(meta['matrix'][0])*meta['tiles'] if 'matrix' in meta and 'tiles' in meta else 0
    colf = (lambda y: np.clip(((y.X[:-1, 0] + y.X[1:, 0])/2//stc['W']).astype(int), 0, ncol-1)) if ncol and 'W' in stc else None
    l0_start = [(colf(y), y.l0.copy()) for y in sim.yarns] if colf else None          # stitch column of each segment at the start, and its rest length
    e0 = sv.energy_parts(sim, g.k_contact, g.E); d0 = sv.min_axis_distance(sim)
    kb_base = sv._kb_np(sim, sv.pack(sim)[2])[0].copy() if g.ramp else None; ext0 = extent(sim); ramp_rec = []          # built loop curvature (the ramp starts here) and built size (for the size change at the end)
    if g.straight > 0:      # EI/2 |k - k0|^2 + s EI/2 |k|^2 = (1+s) EI/2 |k - k0/(1+s)|^2 + const: the same minimiser as a yarn that is (1+s) times stiffer and has 1/(1+s) of the loop curvature
        sim.kb0 = sv.baseline_curvature(sim, sv.pack(sim)[2])/(1.0 + g.straight); sim.bend_scale = 1.0 + g.straight
        print('straightening factor %g: stress-free curvature x %.4g, bending stiffness x %.4g (energies below are not comparable with runs at 0)' % (g.straight, 1/(1+g.straight), 1+g.straight), flush=True)
    co = None; co_note = None          # corotation state (see corot_setup); None = fixed global-frame kb0
    if g.corotate and (g.ramp or g.fold_search): co_note = 'off: --ramp / --fold-search set the rest curvature themselves'
    elif g.corotate and not g.seed_only: co = corot_setup(sim, sv.baseline_curvature(sim, sv.pack(sim)[2]))          # the flat build, before the shell seed, warp and perturbation
    if resuming: g.friction_frame = resume_friction_frame(ck_path if os.path.exists(ck_path) else ck_prev, any(x in ('--friction-frame', '--no-friction-frame') for x in sys.argv[1:]), g.friction_frame)
    if co is not None and g.friction_frame: sim.fric_frame = (co['P0'], sv.corotation_neighbours(co['P0'], np.arange(len(co['P0'])))); sim.fric_anchor = None          # 2026-12-10: contact friction anchors in the fabric frame
    if g.bend_friction:          # 2026-12-10, opt-in (relax_solver.set_bend_friction): anchors in the fabric frame of the corotation
        if co is None: sys.exit('--bend-friction needs the corotation (default on; not with --no-corotate, --ramp, --fold-search or --seed-only)')
        sim.bf_frame = (co['P0'], co['nb']); sv.set_bend_friction(g.bend_friction); print('bending friction: couple %.3g per radian of bending change, anchors in the fabric frame' % g.bend_friction, flush=True)
    if shell:
        U, N = shell_field(shell); P0 = np.vstack([y.X for y in sim.yarns]); T = shell_targets(shell, U, N, P0)
        cell, nc = shell_cells(P0, shell); cnt = np.bincount(cell, minlength=nc).astype(float)
        tgt = np.c_[[np.bincount(cell, weights=T[:, k], minlength=nc) for k in range(3)]].T/cnt[:, None]
        sim.shell = dict(cell=cell, tgt=tgt, cnt=cnt, ks=g.shell_w*(EA/g.stretch_scale)/sim.R)
        if not g.no_shell_frame and co is None:          # with corotation the same turn is done by corot_apply (never both)
            kn0 = float(np.linalg.norm(sim.kb0)); ang = rotate_kb0(sim, shell, P0)
            print('shell frame: kb0 rotated into the local frame of the shell (largest surface tilt %.1f deg, |kb0| %.6g -> %.6g)' % (ang, kn0, float(np.linalg.norm(sim.kb0))), flush=True)
        o = 0
        for y in sim.yarns: y.X[:] = T[o:o+len(y.X)]; o += len(y.X)                      # start the loops on the folded shape
        es = sv.energy_parts(sim, g.k_contact, g.E)
        print('shell seed: %d stitch cells, hold %g x EA/R; energy on the folded shape %.6g (stretch %.4g bend %.4g contact %.4g shell %.4g)' % (nc, g.shell_w, es['total'], es['stretch'], es['bend'], es['contact'], es['shell']), flush=True)
    if g.seed_stitch:
        for y in sim.yarns: y.X[:, 2] += g.seed_stitch*sim.R*y.s                  # front (digit 1) loops toward +z, back (digit 2) toward -z: the sign of the knit/purl imbalance, instead of random noise alone
    if (g.warp_kx or g.warp_ky):
        if g.shell: sys.exit('--warp-kx/--warp-ky are for runs without the shell')
        warp_sheet(sim, g.warp_kx, g.warp_ky); print('warp: sheet bent to kx %g, ky %g 1/mm before the relaxation' % (g.warp_kx, g.warp_ky), flush=True)
    rng = np.random.default_rng(g.seed)
    for y in sim.yarns: y.X[:, 2] += g.perturb*sim.R*rng.standard_normal(len(y.X))
    k0 = 0
    if co is not None: corot_apply(sim, co); print('corotation: the rest curvature turns with the fabric (64 nearest build vertices per vertex, updated every round)' + ('; replaces the one-off shell-frame rotation' if shell and not g.no_shell_frame else ''), flush=True)
    elif co_note: print('corotation ' + co_note, flush=True)
    if resuming:
        ck, used, why = None, None, []
        for path in (ck_path, ck_prev):          # task 12 (2026-11-26): a checkpoint cut short by a power cut is detected, and the previous one (one outer round older) is used instead
            try: ck = load_checkpoint(path, sim); used = path; break
            except Exception as e: why.append('%s: %s' % (os.path.basename(path), e))
        if ck is None: sys.exit('--resume: no usable checkpoint (%s)' % '; '.join(why))
        k0 = int(ck['k'])
        for i, y in enumerate(sim.yarns): y.X[:] = ck['X%d' % i]; y.l0[:] = ck['l%d' % i]
        if 'crossings' in ck: sim.crossings = int(ck['crossings'])
        if 'set_kb' in ck: sim.set_kb, sim.set_l = ck['set_kb'].copy(), ck['set_l'].copy()
        sim.kb0 = ck['kb0'].copy(); sim.energy_log = json.loads(str(ck['elog']))
        if co is not None:
            co = corot_resume(co, ck)
            if co is not None:          # a resume keeps the run's OWN scheme (checkpoints made before 2026-12-12 have no key: lagged turn)
                ci = bool(int(ck['corot_inside'])) if 'corot_inside' in ck else False
                if ci != sv.COROT_INSIDE: print('resume: checkpoint made %s the in-energy corotation: kept that way' % ('with' if ci else 'without (lagged turn)'), flush=True)
                sv.COROT_INSIDE = ci; g.corot_inside = ci
            if co is None: sim.corot_in = None; print('resume: checkpoint made without corotation: kept on the fixed global frame', flush=True)          # review 2026-12-12: corot_apply above had set the in-energy reference
            else: corot_apply(sim, co)
        print('resume: %s loaded%s, continuing at outer iteration %d of %d' % (os.path.basename(used), (' (newer one unusable: %s)' % why[0]) if why else '', k0 + 1, g.outer), flush=True)
    print('curl %g, feeder tension %g cN (strain %.3g), creep tau %g h over %g h' % (g.curl, g.tension, ten_strain, g.creep_tau, g.hours), flush=True)
    print('start: E %.6g (stretch %.4g bend %.4g contact %.4g), min axis distance %.4f = %.1f%% of 2R' % (e0['total'], e0['stretch'], e0['bend'], e0['contact'], d0, 100*d0/(2*sim.R)), flush=True)
    mp = os.path.join(g.folder, 'meta.json')
    try: t_start = json.load(open(os.path.join(g.folder, 'job.json')))['started']          # wall clock since Simulate was pressed, same clock as the UI timer
    except Exception: t_start = time.time()
    def meta_update(fn):
        m = json.load(open(mp)); fn(m); json.dump(m, open(mp + '.tmp', 'w'), indent=1); os.replace(mp + '.tmp', mp)
    run_entry = dict(started=time.strftime('%Y-%m-%dT%H:%M:%S'), status='running', finished=None, seconds=None,
                     params=dict(friction_frame=bool(co is not None and g.friction_frame), bend_friction=g.bend_friction, capstan_slip=capstan, spacing_tol=g.spacing_tol, E=g.E, mu=g.mu, k_contact=g.k_contact, solver=g.solver, tpi=g.tpi, twist_dir=g.twist_dir, twist_live=g.twist_live, curl=g.curl, curl_aniso=bool(g.curl_aniso), ref_scale=g.ref_scale, shell=bool(g.shell), shell_w=g.shell_w, shell_frame=bool(g.shell and not g.no_shell_frame and co is None), corotate=co is not None, shell_kappa=g.shell_kappa, kappa_scale=g.kappa_scale, kappa_xy=kxy, stretch_scale=g.stretch_scale, bend_scale=g.bend_scale, straight=g.straight, length_ratio=g.length_ratio, seed_only=bool(g.seed_only), ramp=g.ramp, ramp_iter=g.ramp_iter, seed_stitch=g.seed_stitch, ea=g.ea, ei=g.ei, stretch_law=g.stretch_law, macro=bool(g.macro), fold_search=g.fold_search, fold_iter=g.fold_iter, fold_delta=g.fold_delta, stall_tol=g.stall_tol, stall_rounds=g.stall_rounds, stall_move=g.stall_move, tension_cN=g.tension, creep_tau_h=g.creep_tau, hours=g.hours, outer=g.outer, maxiter=g.maxiter, perturb=g.perturb, seed=g.seed),
                     start=dict(e0, min_dist_over_2R=d0/(2*sim.R)), rounds=[], resumed_at_outer=(k0 if resuming else None))
    try:
        import loop_grade as _lg; run_entry['tightness'] = _lg.tightness_record(meta, g.folder)          # TF = sqrt(tex) / loop length, recorded only, used nowhere
    except Exception: run_entry['tightness'] = None
    if ext_rec: run_entry['params'].update(slip_friction_load=g.slip_friction_load, slip_drive=g.slip_drive, slip_drive_decay=g.slip_drive_decay); run_entry['slip_ext'] = ext_rec          # only when an extension is on
    if diag: run_entry['params']['diagnostics'] = True
    if g.yield_strain or g.strain_limit != YD.BREAK_STRAIN: run_entry['params'].update(yield_strain=g.yield_strain, strain_limit=g.strain_limit)
    if grade_rec: run_entry['params'].update(loop_grade=g.loop_grade, loop_grade_target=g.loop_grade_target, loop_grade_min_strength=g.loop_grade_min_strength); run_entry['loop_grade'] = grade_rec          # recorded only when the option is on, so a run without it writes exactly what it wrote before
    meta_update(lambda m: m.__setitem__('simulations', (m.get('simulations') or []) + [run_entry]))
    def save_checkpoint(knext):
        """Atomic: positions, rest lengths, reference curvature and energy log after outer iteration knext-1. A power cut loses at most one outer iteration."""
        d = {'X%d' % i: y.X for i, y in enumerate(sim.yarns)}; d.update({'l%d' % i: y.l0 for i, y in enumerate(sim.yarns)})
        tmp = os.path.join(g.folder, 'checkpoint.tmp.npz')
        if hasattr(sim, 'set_kb'): d.update(set_kb=sim.set_kb, set_l=sim.set_l)
        d.update(crossings=sim.crossings, spacing_tol=g.spacing_tol, capstan_slip=int(capstan), bend_scale=g.bend_scale, E=g.E, bend_friction=g.bend_friction, fric_frame=int(co is not None and g.friction_frame))          # resume keeps the run's own tolerance (default changed 2026-12-10)
        if co is not None: d.update(corotate=1, kb0_flat=co['kb_flat'], corot_inside=int(sv.COROT_INSIDE))          # without the flag a resume keeps the fixed frame
        with open(tmp, 'wb') as fh: np.savez(fh, k=knext, kb0=sim.kb0, elog=json.dumps(sim.energy_log), **d); fh.flush(); os.fsync(fh.fileno())          # durable before the rename (task 12)
        if os.path.exists(ck_path):          # keep the previous checkpoint as the fallback; a hard link keeps checkpoint.npz present all the time (campaign.py and the web UI look for that name)
            try:
                lt = ck_prev + '.tmp'
                if os.path.exists(lt): os.replace(lt, ck_prev)
                os.link(ck_path, lt); os.replace(lt, ck_prev)
            except OSError: shutil.copyfile(ck_path, ck_prev)
        os.replace(tmp, ck_path); fsync_dir(g.folder)
        json.dump(dict(next_outer_iteration=knext, outer=g.outer, saved=time.strftime('%Y-%m-%dT%H:%M:%S')), open(os.path.join(g.folder, 'checkpoint.json.tmp'), 'w')); os.replace(os.path.join(g.folder, 'checkpoint.json.tmp'), os.path.join(g.folder, 'checkpoint.json'))
    def on_round(k, E, dmax):
        pr = sv.energy_parts(sim, g.k_contact, g.E)
        rec = dict(round=k+1, t=round(time.time()-t_start, 2), E=pr['total'], stretch=pr['stretch'], bend=pr['bend'], contact=pr['contact'], shell=pr['shell'], max_dl0=dmax, min_dist_over_2R=sv.min_axis_distance(sim)/(2*sim.R),
                   max_strain=YD.max_strain(sim.yarns)[0], passes=getattr(sim, 'last_its', None))          # largest |l/l0 - 1| of any segment (K 2026-11-28: stretch must stay invisible); passes: (iterations, hit maxiter, on the step bound) per solver pass (2026-12-15)
        meta_update(lambda m: m['simulations'][-1]['rounds'].append(rec))
        if diag: rd.RoundDiag.append(os.path.join(g.folder, 'diagnostics.csv'), diag.row(sim, k, E, dmax, getattr(sim, 'slip_stats', None), sim.slip_ext.strength(k) if getattr(sim, 'slip_ext', None) else 0.0))
        if not g.seed_only: save_checkpoint(k + 1)
    if g.ramp and not resuming:
        set_stage('ramp'); ramp_rec = run_ramp(sim, g, kb_base, ratio)
        if ramp_rec: meta_update(lambda m: m['simulations'][-1].update(ramp=ramp_rec)); save_checkpoint(0)          # a power cut after the ramp resumes at the first outer round with the grown state
    fold_rec = None
    if g.fold_search and not resuming:
        set_stage('fold'); fold_rec = fold_search(sim, g); meta_update(lambda m: m['simulations'][-1].update(fold_search=fold_rec)); save_checkpoint(0)
    t0 = time.time()
    def relax(s):
        if diag: s.slip_stats = dict(n=0, total=0.0, max=0.0)          # filled by relax_state.migrate this round
        if co is not None: corot_apply(s, co)          # rest curvature at the positions the round starts from
        sv.relax(s, g.E, g.k_contact, maxiter=g.maxiter, verbose=True, step=sv.CONTACT_STEP)          # bounded: yarns must not jump through each other
        if g.yield_strain or a_creep:
            if co is None: sv.permanent(s, g.yield_strain, a_creep, g.set_cap)
            else:          # the set / creep change of kb0 is made in the current frame; carried back into the flat-build reference so the next corot_apply keeps it
                corot_apply(s, co); k_rot = s.kb0.copy(); sv.permanent(s, g.yield_strain, a_creep, g.set_cap); co['kb_flat'] = co['kb_flat'] + corot_back(s, co, s.kb0 - k_rot); corot_apply(s, co)          # 2026-12-12: refresh the in-energy reference with the new kb_flat (the logged energy and the next solve use it)
        elif co is not None: corot_apply(s, co)          # review 2026-12-10: also at the END of the round, so the logged energy and the checkpoint have kb0 in the frame of the end positions (the next round recomputes the same)
    energy = lambda s: sv.energy_parts(s, g.k_contact, g.E)['total']
    if g.seed_only:
        if not g.shell: sys.exit('--seed-only needs --shell')
        g.maxiter = min(g.maxiter, 150); sim.to(rs.S.RELAXING, 'quick mode')
        for k in range(3):
            relax(sim); sim.contacts = rs.build_contacts(sim); e_k = energy(sim); sim.energy_log.append(dict(iter=k, E=e_k, max_dl0=0.0)); on_round(k, e_k, 0.0)
        sim.to(rs.S.SETTLED, 'quick mode: 3 short rounds, not an equilibrium')
    else: set_stage('relax'); rs.run(sim, relax, energy, on_round, k0=k0)
    e1 = sv.energy_parts(sim, g.k_contact, g.E); d1 = sv.min_axis_distance(sim)
    tot_l0 = sum(float(y.l0.sum()) for y in sim.yarns)
    print('end (%s, %.0f s): E %.6g (stretch %.4g bend %.4g contact %.4g), min axis distance %.4f = %.1f%% of 2R, total rest length %.6g' % (sim.state.value, time.time()-t0, e1['total'], e1['stretch'], e1['bend'], e1['contact'], d1, 100*d1/(2*sim.R), tot_l0))
    strain = YD.strain_report(sim.yarns, g.tension, EA, rs.strain_at, mm=stc.get('units') == 'mm'); print(YD.strain_text(strain), flush=True)
    ext1 = extent(sim); nst = len(meta['matrix'])*len(meta['matrix'][0])*meta['tiles']**2 if meta.get('matrix') and meta.get('tiles') else None
    dims = dict(shrink_x=float(ext1[0]/ext0[0] - 1), shrink_y=float(ext1[1]/ext0[1] - 1), z_range_over_R_start=float(ext0[2]/sim.R), z_range_over_R_end=float(ext1[2]/sim.R), rest_length_per_stitch=(tot_l0/nst if nst else None))
    print('relaxed size against the built size: x %+.1f%%, y %+.1f%% (folding also shrinks these); thickness (z range) %.2f R -> %.2f R; rest length per stitch %s' % (100*dims['shrink_x'], 100*dims['shrink_y'], dims['z_range_over_R_start'], dims['z_range_over_R_end'], '%.5g' % dims['rest_length_per_stitch'] if nst else 'n/a'), flush=True)
    dv = sv.shell_deviation(sim)
    if dv: print('shell hold: shell energy %.4g; cell means are %.3g (rms) and %.3g (max) from the shell shape = %.2f and %.2f yarn radii' % (e1['shell'], dv['rms'], dv['max'], dv['rms']/sim.R, dv['max']/sim.R))
    meta_update(lambda m: m['simulations'][-1].update(status=sim.state.value, finished=time.strftime('%Y-%m-%dT%H:%M:%S'), seconds=round(time.time()-t_start, 1), end=dict(e1, min_dist_over_2R=d1/(2*sim.R))))
    wale = None
    if l0_start:
        base = np.zeros(ncol); dl = np.zeros(ncol)
        for y, (c, l) in zip(sim.yarns, l0_start): np.add.at(base, c, l); np.add.at(dl, c, y.l0 - l)
        wale = (dl/np.maximum(base, 1e-12)).tolist(); w = np.array(wale)
        print('rest-length change per wale: min %.3e (wale %d), max %.3e (wale %d), total %.3e' % (w.min(), w.argmin(), w.max(), w.argmax(), dl.sum()/base.sum()))
    savetxt_atomic(os.path.join(g.folder, 'relaxed_axis.csv'), np.vstack([np.c_[np.full(len(y.X), y.course), y.X] for y in sim.yarns]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    savetxt_atomic(os.path.join(g.folder, 'relaxed_l0.csv'), np.vstack([np.c_[np.full(len(y.l0), y.course), np.arange(len(y.l0)), y.l0] for y in sim.yarns]), delimiter=',', header='course,seg,l0', comments='', fmt=['%d', '%d', '%.10g'])     # rest length of every segment after the relaxation (segment i joins rows i and i+1 of relaxed_axis.csv of that course); read by the run viewer for the axial strain
    write_obj(os.path.join(g.folder, 'relaxed_tube.obj'), [y.X for y in sim.yarns], sim.R, g.sides, 'relaxed state of %s' % os.path.basename(os.path.abspath(g.folder)), flatten_core=(YD.core_ratio(meta) or 0.0)*sim.R or None)          # 2026-12-13 (K): soft layer shown pressed at contacts
    d = json.load(open(os.path.join(g.folder, 'state.json'))); d['summary'] = dict(start=e0, end=e1, min_dist_over_2R_start=d0/(2*sim.R), min_dist_over_2R_end=d1/(2*sim.R), wale_length_change=wale)
    if dv: d['summary']['shell'] = dict(w=g.shell_w, rms_dev_over_R=dv['rms']/sim.R, max_dev_over_R=dv['max']/sim.R)
    d['summary']['dims'] = dims; d['summary']['settled_by'] = (sim.history[-1].get('note', '') if sim.state == rs.S.SETTLED else '')
    d['summary']['yarn_strain'] = strain
    _, sp_max, sp_over = sv.spacing_state(sim); sp_rep = sv.spacing_report(sim, sp_layout, YD.MUNDEN_SPACING_BAND, sp_edge, sp_dir); sp_cells = sp_rep; sp_rep = (fstr.loop_spacing_report(flat_, [y.X for y in sim.yarns], loop_id, ncol_, YD.MUNDEN_SPACING_BAND) if loop_id is not None else None) or sp_cells; d['summary']['loop_shape'] = dict(tol=g.spacing_tol, largest_change=sp_max, share_beyond=sp_over, measured=sp_rep, measured_cells=sp_cells)
    if sp_rep: print('loop spacing (no force): largest change %.1f %%, median %.1f %%, %.1f %% of pairs beyond the Munden band %.0f %% (a yardstick)' % (100*sp_rep['largest'], 100*sp_rep['median'], 100*sp_rep['share_beyond_band'], 100*sp_rep['band']), flush=True)
    d['summary']['interlooping'] = dict(crossings=sim.crossings, ok=sim.crossings == 0)          # always (the 2026-12-10 05:55 edit had put it inside the if above)
    print('loop spacing: largest change %.1f %%, %.2f %% of neighbour pairs beyond %.0f %%; yarns through each other: %d' % (100*sp_max, 100*sp_over, 100*g.spacing_tol, sim.crossings), flush=True)
    if sv.SPACING is None: d['summary']['loop_shape'] = dict(off=True, measured=sp_rep, measured_cells=sp_cells)          # the wall is off: keep the force-free measurement
    failures = [] if g.seed_only else YD.run_checks(strain['max_stretch'], strain['max_compression'], sp_max, g.spacing_tol if sv.SPACING is not None else 0, sim.crossings, getattr(sim, 'last_converged', True), spacing_edge_p95=(sp_rep or {}).get('edge_p95'), spacing_wale_median=(sp_rep or {}).get('interior_wale_spacing_median'), spacing_course_median=(sp_rep or {}).get('interior_course_spacing_median'))
    d['summary']['checks'] = dict(ok=not failures, failures=failures)
    if failures: d['state'] = 'failed'; print('FAILED CHECKS: ' + '; '.join(failures), flush=True)
    if ramp_rec: d['summary']['ramp'] = ramp_rec
    if fold_rec: d['summary']['fold_search'] = fold_rec
    json.dump(d, open(os.path.join(g.folder, 'state.json.tmp'), 'w'), indent=1); os.replace(os.path.join(g.folder, 'state.json.tmp'), os.path.join(g.folder, 'state.json'))
    for f in ('checkpoint.npz', 'checkpoint.prev.npz', 'checkpoint.json', 'job_stage.json'):
        try: os.remove(os.path.join(g.folder, f))
        except OSError: pass
    sys.exit(0 if sim.state == rs.S.SETTLED and not failures else 2)

if __name__ == '__main__':
    main()