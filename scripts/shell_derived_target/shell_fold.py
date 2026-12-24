#!/usr/bin/env python3
"""shell_fold.py - the SHELL-DERIVED TARGET FABRIC by a PROGRESSIVE FOLD (K's plan of 23-24 Nov 2026, task 47: results first, replicating the results with parameters next).
This replaces the one-jump placement of shell_target.py + relax_job.py. Nothing outside --out is written; the shell run is only read. relax_job.py, relax_solver.py, relax_state.py, loop_grade.py,
shell_sim.py and the frozen copy of shell1 are NOT modified: this driver imports them (relax_job's numpy helpers shell_field, shell_targets, rotate_kb0, yarn_inputs; shell_target's strain rule).

Method
  1. start     the yarn mesh of the shell run's own pattern is built flat (shell_target.build, same CPI, WPI, tiles, Ne); rest lengths = the normal start state of relax_job (feeder-tension ratio, optional
               loop_grade.apply_start_grade); the stress-free curvature kb0 of the flat state is kept; the usual out-of-plane perturbation is added once.
  2. stages    N stages, fold fraction t = s/N, s = 1..N. At stage s every stitch cell has a TARGET fraction (t, or its frozen value). The shell at that fraction is the shell's OWN equilibrium at curvature fraction t
               (task 52, 2026-11-26: the growth steps of the same shell solve, recorded once and cached as shell_path.npz; between two steps the sheets and F are interpolated; --linear-path restores the
               old straight line X_t = flat + t (X - flat), which invented compression where the sheet turns). Per stage: (a) rest lengths are recomputed from the strain of the shell's OWN triangles at that fraction, F_t of the path with t of the cell (shell_target.segment_stretch, course_factors:
               tension sites give yarn away, compression sites collect it, sign -1 as in shell_target; the factors are applied to the START rest lengths, so every course keeps its total at every stage);
               (b) the per-cell targets of relax_job (cell mean of the yarn vertices held toward the sheet, yarn offset along the sheet normal) are rebuilt on X_t, and kb0 is rotated into the local frame of X_t;
               (c) the stage is split into sub-steps (--stage-move), each a short L-BFGS relaxation (contact ON, shell hold, every vertex move bounded between contact-list rebuilds, relax_solver.CONTACT_STEP); (d) blocked cells are frozen (below).
  3. freezing  After the relaxation of a stage, a cell is BLOCKED when the closest distance between yarn axes in the cell is below blocked_frac x 2R (the yarn diameter; UNSOURCED fraction). A blocked cell
               freezes its target at the last fraction at which it was clear (nothing is reverted; the next relaxations pull it back toward that target). Frozen cells stay frozen; the others continue to t = 1.
               Where a frozen cell shares a shell grid vertex with a free neighbour, the vertex takes the smaller fraction (UNSOURCED, conservative).
  4. final     the normal relaxation: outer rounds of L-BFGS-B (relax_job's loop: rs.run, capstan slip between rounds), up to 200 x 300 with the stall rule, the hold RELEASED (--shell-w 0: the shell is only
               the start; the fold is then kept by the yarn's own energy with kb0 in the sheet frame), rest lengths recomputed once for the final fractions. No creep (it would erase the redistribution; as in shell_target).
No shell is discarded; a self-intersecting shell (shell_sim has no contact term) is used exactly as it is. The yarn is folded as far as contact allows; the shell is a partial inspiration, not a constraint.

Outputs in --out (besides the relax_job-style files meta.json, fab_axis.csv, shell.npz, state.json, relaxed_axis.csv, relaxed_l0.csv, relaxed_tube.obj)
  fold_fraction.csv        per stitch cell: cell_x, cell_y, fraction (fold reached), frozen, frozen_at_stage, dmin_final_over_2R, blocked_at_end   <- the self-intersection detection result, per cell
  fold_summary.json        schema shell_fold_summary_v1: share of cells frozen, minimum / mean fraction, share blocked at the end, stage records, settings, UNSOURCED list. `--aggregate DIR...` prints one CSV
                           line per run folder (for the end-of-campaign pass over all runs).
  fold_cell_metrics.csv    per cell, before (flat start) versus after: rest length of the cell, course spacing, wale spacing, the shell target spacings, the shell strain along courses and wales, and the
                           per-relation sign flags (1 agree, 0 disagree, empty = below the threshold).   fold_check.json: correlations and sign-agreement shares of those relations.
  fold_stage_log.csv       per stage: fold fraction, cells frozen, energy, shell deviation, closest axis distance, seconds.   fold_checkpoint.npz: resume point (after every stage and every outer round).

Required physical behaviour, and what this driver can and cannot show (K, 24 Nov 2026)
  Yarn is one polyline per course, so yarn flows only ALONG a course: the redistribution can set the loop length (c) only. The course spacing (a) (distance between neighbouring courses) and the wale
  spacing (b) (between neighbouring wales) are not set by it; they follow from the shell hold on the cell means and from the loop geometry in the relaxation. They are MEASURED here per stitch cell
  from the cell-mean positions of the yarn vertices (course spacing = distance between the means of cells (j, i) and (j +- 1, i), wale spacing between (j, i) and (j, i +- 1)), and compared with
  R1 loop length change against the shell strain along the course minus the course mean (rule: sign x ...; sign -1 = tension sites smaller loops),
  R2 spacing change against loop length change (real knitting: more yarn in an area, looser area; expected + for both spacings),
  R3 spacing change against the shell strain (geometry: stretch along the wales lengthens the course spacing, stretch along the courses the wale spacing; expected +).
  CAUTION (not forced, not hidden): with sign -1, R1 expects tension sites to hold LESS yarn while R3 expects them to be farther apart; together they make R2 negative, i.e. R1, R2 and R3 cannot all
  agree. With sign +1 all three can. Also, the cell means are held toward the shell, so R3 is largely imposed by the hold and is not independent evidence. If R2 or R3 fail on a real run, the driver
  reports it (fold_check.json); a proposed change is to scale the target cell spacing by the local loop-length factor (target spacing x f^k) or to use sign +1. Neither is applied here.

UNSOURCED (every value below is a guess or a numerical choice, not from the literature; also recorded in fold_summary.json)
  stages N = 10; stage shell hold 0.005 x EA/R (weak); final shell hold 0 (released); stage relaxation 30 iterations x up to 3 rounds per sub-step; sub-steps so that no target moves more than 1 R;
  blocked_frac = 0.8 of the yarn diameter (axis distance, cells of one stitch); fold path = the shell's own growth equilibria, linear interpolation between two of them; smaller fraction at shared shell vertices; normals of the interpolated sheet;
  segment-to-cell assignment by the flat midpoint; spacing from cell means; sign agreement thresholds 1e-3; gain and sign of the strain rule (as in shell_target); ref-scale (the standard, yarn_defaults.py;
  0 = straight yarn unravels the loops); kb0 rotated into the frame of the sheet at every stage (an adaptation of Sperl, Narain, Wojtan 2021, as in relax_job); no revert on freezing.

Usage
  python3 shell_fold.py --run campaigns/shell_runs/shell1/runs/S000001 --out folds/S000001 [--stages 10] [--blocked-frac 0.8] [--sign -1] [--gain 1] [--ref-scale 0] [--stages-only]
  Resume after an interruption: the same command with --resume.  Aggregate: python3 shell_fold.py --aggregate folds/S000001 folds/S000002 ...
"""
import argparse, csv, json, math, os, shutil, sys, time, warnings
from dataclasses import dataclass
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_S = os.path.dirname(HERE)
if os.path.basename(_S) == 'scripts': sys.path.extend(os.path.join(_S, _d) for _d in sorted(os.listdir(_S)) if _d not in ('legacy', '__pycache__') and os.path.isdir(os.path.join(_S, _d)))          # the other folders of scripts/ (not in a flat frozen copy)
import shell_target as st

SCHEMA = 'shell_fold_summary_v1'
GIVEN = set()          # dests of the options given on the command line (set by parse)
EPS = 1e-3                                        # UNSOURCED: a change or strain below this is not counted in a sign-agreement share
DEFAULT_STAGES, STAGE_SHELL_W, FINAL_SHELL_W, STAGE_ITER, STAGE_ROUNDS, BLOCKED_FRAC = 10, 0.005, 0.0, 30, 3, 0.8          # holds 2026-12-04 (were 0.5, 0.05: largest yarn strain 235 %, 64 %); the shell is only a start
STAGE_MOVE = 1.0          # a stage is split so that no hold target moves more than this x R per sub-step (UNSOURCED)
import yarn_defaults as YD          # 2026-11-28: the standard settings (was k_contact 40 ABSOLUTE = 0.19 EA/R, ref-scale 0, curl 0.5, tension 17, perturb 0.2: the yarns passed through each other)
RELAX_DEFAULTS = dict(E=YD.STANDARD['E'], mu=YD.STANDARD['mu'], kc_ratio=YD.STANDARD['kc_ratio'], perturb=YD.STANDARD['perturb'], curl=YD.STANDARD['curl'], tension=YD.STANDARD['tension_cN'],
                      outer=YD.STANDARD['outer'], maxiter=YD.STANDARD['maxiter'], stall_tol=YD.STANDARD['stall_tol'])       # no creep; contact = kc_ratio x EA/R of the build
PRECLEAR_ROUNDS = 20          # task 52 option (b): at most this many contact-only flat relaxation rounds before stage 1 (UNSOURCED)
PRECLEAR_TARGET = 0.99        # ... until the closest axes are at least this x 2R (UNSOURCED)
UNSOURCED = ['stages N = 10', 'stage shell hold 0.005 x EA/R', 'final shell hold 0 (released)', 'stage relaxation 30 iterations x up to 3 rounds per sub-step', 'hold-target motion per sub-step 1 R', 'blocked fraction 0.8 of 2R (axis distance)',
             'fold path = shell growth equilibria (curvature fraction = fold fraction), interpolated linearly between neighbouring growth steps', 'smaller fraction at a shell vertex shared with a frozen cell', 'normals of the interpolated sheet', 'segment-to-cell by flat midpoint',
             'spacings from cell means', 'sign-agreement threshold 1e-3', 'gain and sign of the strain rule (shell_target)', 'ref-scale (yarn_defaults.py)', 'kb0 rotated into the sheet frame at every stage',
             'frozen cells are not reverted']


# ------------------------------------------------------------------ lazily imported solver-side modules (jax is imported only here; the numpy tests insert stand-ins)
def _jd(o):
    return o.item() if hasattr(o, 'item') else str(o)

def _rj():
    import relax_job as rj; return rj

def _sv():
    import relax_solver as sv; return sv


# ------------------------------------------------------------------ shell at a fraction, cells (numpy only)
def flat_grid(sh):
    gy, gx = np.asarray(sh['X']).shape[:2]; ii, jj = np.meshgrid(np.arange(gx), np.arange(gy))
    return np.stack([ii*sh['W']/sh['sub'], jj*sh['C']/sh['sub'], np.zeros((gy, gx))], -1)

def fold_path(sh):
    """(fractions, sheets) of the fold path. With sh['path'] (set by shell_path, task 52, 2026-11-26): the shell's OWN equilibria after every growth step, fraction k/N, from the flat sheet to the shell.
    Without it: the two-point path flat -> shell, i.e. the straight line X_t = flat + t (X - flat) used before 2026-11-26. That straight line keeps no length where the sheet turns: at t = 0.5 of a
    180-degree roll the course stretch was 0.02 (review of 2026-11-26), so the middle stages saw a false compression and froze the crests; it is kept only for the numpy tests and --linear-path."""
    p = sh.get('path')
    if p is not None: return np.asarray(p[0], float), np.asarray(p[1], float)
    return np.array([0.0, 1.0]), np.stack([flat_grid(sh), np.asarray(sh['X'], float)])

def _bracket(ts, t):
    """Index k and weight w with t = (1 - w) ts[k] + w ts[k+1] (clipped to the path)."""
    t = np.asarray(t, float); k = np.clip(np.searchsorted(ts, t, side='right') - 1, 0, len(ts) - 2); return k, np.clip((t - ts[k])/(ts[k + 1] - ts[k]), 0.0, 1.0)

def shell_at(sh, t_grid):
    """The sheet at fold fraction t (per shell grid vertex), interpolated between the two neighbouring sheets of the fold path (fold_path). Same keys as sh."""
    ts, G = fold_path(sh); t = np.asarray(t_grid, float); k, w = _bracket(ts, t); jj, ii = np.indices(t.shape)
    return dict(sh, X=(1 - w)[..., None]*G[k, jj, ii] + w[..., None]*G[k + 1, jj, ii])

def shell_path(run_dir, sh, out):
    """The shell's own fold path for task 52: the same shell solve as the run (its settings.json; shell_sim.fold with the expressions of shell_run.py), recording the sheet after every growth step.
    Cached in <out>/shell_path.npz (written atomically; never in the campaign's run folder). The last sheet must equal the run's shell.npz: with the same code and settings the solve is deterministic;
    a difference (another code version) is reported and the last sheet is replaced by the run's own, so the path always ends at the shell that was analysed. Needs JAX (one shell solve, minutes)."""
    cp = os.path.join(out, 'shell_path.npz')
    if os.path.exists(cp):
        z = np.load(cp); return dict(fractions=z['t'], sheets=z['X'], end_diff=float(z['end_diff']), cached=True)
    import shell_sim as ss
    rj = _rj(); s = json.load(open(os.path.join(run_dir, 'settings.json'))); W, C = 25.4/s['wpi'], 25.4/s['cpi']
    kappa, h = rj.SHELL_KAPPA_C/C, rj.SHELL_H_C*C*s.get('h_scale', 1.0); kx, ky = s.get('kappa_scale', 1.0)*(-rj.SHELL_KAPPA_C/C), s.get('kappa_scale', 1.0)*(rj.SHELL_KAPPA_C/C)
    if s.get('init_shell'): raise SystemExit('this shell run started from another sheet (init_shell: a stuck-fold diagnostic): its path cannot be recomputed from flat, so it cannot guide a yarn fold')
    if s.get('kappa_xy_scale'): kx, ky = kx*float(s['kappa_xy_scale'][0]), ky*float(s['kappa_xy_scale'][1])          # session 2 review of K's rework: the path must use the run's own curvatures (as shell_run.curvatures)
    snaps = []; t0 = time.time(); print('fold path: recomputing the shell growth (%d steps) to record its equilibria' % s['steps'], flush=True)
    X0, X, tri, (nx, ny), log = ss.fold(s['matrix'], W, C, kappa=kappa, h=h, nu=s.get('nu', 0.4), sub=s['sub'], ntile=(s['tiles'], s['tiles']), steps=s['steps'], maxiter=s['iter'], springs=s.get('springs', 0.0),
                                        seed=s.get('seed', 0), verbose=False, kx=kx, ky=ky, bending=s.get('bending', 'hinge'), snapshots=snaps,
                                        solver=s.get('solver', 'lbfgs'), orient=(dict(s['curvature_orient']) if s.get('curvature_orient') else None), aniso=(dict(s['bending_aniso']) if s.get('bending_aniso') else None), soft=(dict(s['boundary_soft']) if s.get('boundary_soft') else None))          # and its own bending law          # 2026-12-12: the run's OWN shell solver (as shell_run.py passes it); before, always L-BFGS: the path differed from a FIRE run by up to 0.016 mm (open since task 52) and a GPU session ran L-BFGS (K: never)
    gy, gx = np.asarray(sh['X']).shape[:2]; sheets = np.stack([flat_grid(sh)] + [np.asarray(x).reshape(gy, gx, 3) for x in snaps]); ts = np.r_[0.0, [r[0] for r in log]]
    end_diff = float(np.abs(sheets[-1] - np.asarray(sh['X'], float)).max())
    if end_diff > 1e-9: print("fold path: the recomputed shell differs from the run by up to %.3g mm (another code version?): the last sheet is replaced by the run's own" % end_diff, flush=True)
    sheets[-1] = np.asarray(sh['X'], float)
    with open(cp + '.tmp', 'wb') as fh: np.savez(fh, t=ts, X=sheets, end_diff=end_diff); fh.flush(); os.fsync(fh.fileno())
    os.replace(cp + '.tmp', cp); print('fold path: %d sheets in %.0f s, end difference %.3g mm' % (len(ts), time.time() - t0, end_diff), flush=True)
    return dict(fractions=ts, sheets=sheets, end_diff=end_diff, cached=False)

def cell_layout(P, sh):
    """(cell index per vertex, ids of the used stitch cells (cj nx + ci), their number): the same cells as relax_job.shell_cells, with the ids kept."""
    nx, ny = sh['nx'], sh['ny']; ci = np.clip((P[:, 0]//sh['W']).astype(int), 0, nx - 1); cj = np.clip((P[:, 1]//sh['C']).astype(int), 0, ny - 1)
    uniq, cell = np.unique(cj*nx + ci, return_inverse=True); return cell.ravel(), uniq.astype(int), len(uniq)

def to_grid(vals, uniq, nx, ny, fill=np.nan):
    g = np.full(ny*nx, fill, float); g[uniq] = vals; return g.reshape(ny, nx)

def grid_fraction(frac_cells, uniq, sh, t_default):
    """Fold fraction at every vertex of the shell grid from the per-cell fractions: a vertex shared by several stitch cells takes the smallest of them; cells without yarn vertices use t_default."""
    nx, ny, sub = sh['nx'], sh['ny'], sh['sub']; tc = to_grid(frac_cells, uniq, nx, ny, fill=t_default)
    i = np.arange(nx*sub + 1); j = np.arange(ny*sub + 1)
    ia, ib = np.clip(i//sub, 0, nx - 1), np.clip((i - 1)//sub, 0, nx - 1); ja, jb = np.clip(j//sub, 0, ny - 1), np.clip((j - 1)//sub, 0, ny - 1)
    stack = np.stack([tc[jb][:, ib], tc[jb][:, ia], tc[ja][:, ib], tc[ja][:, ia]]); return stack.min(0)


# ------------------------------------------------------------------ rest lengths at a fraction (numpy only, via shell_target)
def deformation_at(sh, tc):
    """Deformation gradient of the shell's OWN triangles at fold fraction t, with t constant on every stitch cell (tc, (ny, nx)): (Fx, Fy) as shell_target.deformation, interpolated per triangle between
    the two neighbouring sheets of the fold path (fold_path; with the two-point path this is F_t = I + t (F - I), the formula used before 2026-11-26). Taken from the path sheets, NOT from the
    interpolated sheet of the targets: where a frozen cell (small t) touches a free cell (large t) that sheet has a step of one grid spacing and a false strain of the order of 100 % (found by the
    synthetic test); this F has no such step, and is exactly the strain of the path wherever t is uniform."""
    ts, G = fold_path(sh); key = (id(sh.get('path')), G.shape)
    if sh.get('_Fpath_key') != key: sh['_Fpath'] = [st.deformation(dict(sh, X=g)) for g in G]; sh['_Fpath_key'] = key          # cached per path
    FP = sh['_Fpath']; sub = sh['sub']; tg = np.kron(np.asarray(tc, float), np.ones((sub, sub))); k, w = _bracket(ts, tg)
    Fx = np.stack([f[0] for f in FP]); Fy = np.stack([f[1] for f in FP]); jj, ii = np.indices(tg.shape); w = w[None, :, :, None]
    pick = lambda A, kk: np.moveaxis(A[kk, :, jj, ii], 2, 0)          # (2, gy-1, gx-1, 3) at path index kk of every cell
    return (1 - w)*pick(Fx, k) + w*pick(Fx, k + 1), (1 - w)*pick(Fy, k) + w*pick(Fy, k + 1)

def stage_factors(flatX, l0_start, sh, Fx, Fy, sign, gain):
    """Per course: lambda of every flat segment (shell_target.segment_stretch with the deformation Fx, Fy of the shell triangle holding the segment midpoint), factor f = 1 + sign gain (e - e_bar)
    (shell_target.course_factors, conserves sum(l0)). Raises ValueError below the floor."""
    fs, lams, ebar = [], [], []
    for X, l0 in zip(flatX, l0_start):
        lam = st.segment_stretch(X, sh, Fx, Fy); f, eb = st.course_factors(l0, lam, sign, gain); fs.append(f); lams.append(lam); ebar.append(eb)
    if min(float(f.min()) for f in fs) < st.FACTOR_FLOOR: raise ValueError('a rest-length factor of %.3f is below the floor %.2f: lower --gain' % (min(float(f.min()) for f in fs), st.FACTOR_FLOOR))
    return fs, lams, ebar


# ------------------------------------------------------------------ blocked test and freezing (numpy only)
def cell_min_distance(P, yid, idx, cell, nc, R, skip=6, reach=1.5):
    """Closest distance between vertices of different yarns (or more than `skip` vertices apart on one yarn) for every cell, over the pairs with at least one vertex in it; inf where none within reach x 2R.
    Same pair rule as relax_solver.min_axis_distance."""
    d = np.full(nc, np.inf); pr = cKDTree(P).query_pairs(reach*2*R, output_type='ndarray')
    if len(pr) == 0: return d
    pr = pr[(yid[pr[:, 0]] != yid[pr[:, 1]]) | (np.abs(idx[pr[:, 0]] - idx[pr[:, 1]]) > skip)]
    if len(pr) == 0: return d
    dist = np.linalg.norm(P[pr[:, 0]] - P[pr[:, 1]], axis=1); np.minimum.at(d, cell[pr[:, 0]], dist); np.minimum.at(d, cell[pr[:, 1]], dist); return d

@dataclass
class FoldState:
    frac: np.ndarray            # fraction the target of every cell currently asks for
    frozen: np.ndarray          # bool
    last_clear: np.ndarray      # last fold fraction at which the cell was clear (0 = flat)
    frozen_stage: np.ndarray    # stage at which the cell froze (0 = never)
    stage_done: int = 0

    @classmethod
    def new(cls, nc): return cls(np.zeros(nc), np.zeros(nc, bool), np.zeros(nc), np.zeros(nc, int), 0)
    def targets(self, t): return np.where(self.frozen, self.frac, t)

def update_fractions(state, stage, t, dmin, thresh):
    """After the relaxation of stage `stage` (fraction t): blocked free cells (closest axis distance < thresh) freeze at their last clear fraction; the free cells that are clear advance. Returns the new blocked mask."""
    blocked = (dmin < thresh) & ~state.frozen
    state.frac[blocked] = state.last_clear[blocked]; state.frozen |= blocked; state.frozen_stage[blocked] = stage
    free = ~state.frozen; state.last_clear[free] = t; state.frac[free] = t; state.stage_done = stage
    return blocked


# ------------------------------------------------------------------ the folding context
class Ctx:
    """Holds the flat start (positions, start rest lengths, flat kb0), the shell and the cell layout; applies one fold state (rest lengths, hold targets, kb0 frame) to the Sim."""
    def __init__(self, sim, sh, sign=-1.0, gain=1.0, frame=True, kb0_flat=None):
        self.sim, self.sh, self.sign, self.gain, self.frame = sim, sh, float(sign), float(gain), bool(frame)
        self.flatX = [y.X.copy() for y in sim.yarns]; self.l0_start = [y.l0.copy() for y in sim.yarns]; self.P0 = np.vstack(self.flatX)
        self.yid = np.concatenate([[k]*len(y.X) for k, y in enumerate(sim.yarns)]); self.idx = np.concatenate([np.arange(len(y.X)) for y in sim.yarns])
        self.cell, self.uniq, self.nc = cell_layout(self.P0, sh); self.cnt = np.bincount(self.cell, minlength=self.nc).astype(float)
        self.kb0_flat = None if kb0_flat is None else np.array(kb0_flat, float); self.sh_t = None; self.tgt = None; self.factors = None; self.Fx = self.Fy = None

    def fold_limit(self, shrink_xy, n=40):
        """(fold fraction whose own plan shrink (x, y) is closest to shrink_xy, that shrink, the shrink at full fold). The guide may only choose HOW FAR the sheet folds: scaling the targets in plan
        squeezed the loops themselves (2026-12-05: loop spacing 0.60 of built, while the shell keeps its surface length)."""
        rj = _rj(); gy, gx = np.asarray(self.sh['X']).shape[:2]; flat = np.ptp(self.P0[:, :2], axis=0); out = []
        for t in np.linspace(0, 1, n + 1)[1:]:
            sh_t = shell_at(self.sh, np.full((gy, gx), t)); U, N = rj.shell_field(sh_t); out.append(np.ptp(rj.shell_targets(sh_t, U, N, self.P0)[:, :2], axis=0)/flat - 1.0)
        i = int(np.argmin([np.sum((o - np.asarray(shrink_xy, float))**2) for o in out])); return (i + 1)/n, out[i], out[-1]

    def apply(self, frac_cells, t_default, ks, set_rest=True, set_kb0=True):
        rj = _rj(); sh_t = shell_at(self.sh, grid_fraction(frac_cells, self.uniq, self.sh, t_default))
        self.Fx, self.Fy = deformation_at(self.sh, to_grid(frac_cells, self.uniq, self.sh['nx'], self.sh['ny'], fill=t_default))
        if set_rest:
            fs, lams, ebar = stage_factors(self.flatX, self.l0_start, self.sh, self.Fx, self.Fy, self.sign, self.gain)
            for y, l0, f in zip(self.sim.yarns, self.l0_start, fs): y.l0 = l0*f
            self.factors = (fs, lams, ebar)
        U, N = rj.shell_field(sh_t); T = rj.shell_targets(sh_t, U, N, self.P0)
        tgt = np.c_[[np.bincount(self.cell, weights=T[:, k], minlength=self.nc) for k in range(3)]].T/self.cnt[:, None]
        self.sim.shell = dict(cell=self.cell, tgt=tgt, cnt=self.cnt, ks=ks)
        if set_kb0 and self.frame and self.kb0_flat is not None: self.sim.kb0 = self.kb0_flat.copy(); rj.rotate_kb0(self.sim, sh_t, self.P0)
        self.sh_t, self.tgt = sh_t, tgt

    def min_distance(self):
        return cell_min_distance(np.vstack([y.X for y in self.sim.yarns]), self.yid, self.idx, self.cell, self.nc, self.sim.R)

    def conservation_error(self):
        """Largest relative change of the total rest length of one course against the start (0 = every course keeps its yarn)."""
        return max(abs(float(y.l0.sum()) - float(l.sum()))/float(l.sum()) for y, l in zip(self.sim.yarns, self.l0_start))

def substeps(sh, t0, t1, move):
    """Number of sub-steps from fold fraction t0 to t1 so that no point of the sheet moves more than `move` (fabric units) in one (path length from 8 samples)."""
    gy, gx = np.asarray(sh['X']).shape[:2]; X = [shell_at(sh, np.full((gy, gx), t))['X'] for t in np.linspace(t0, t1, 9)]
    return max(1, int(math.ceil(sum(float(np.linalg.norm(b - a, axis=-1).max()) for a, b in zip(X, X[1:]))/move)))

def run_stages(ctx, state, n_stages, ks_stage, relax_fn, thresh, dmin_fn=None, on_stage=None, move=None, t_max=1.0, strain_max=None):
    """Stages state.stage_done + 1 .. n_stages (a resumed run continues). relax_fn(sim) relaxes; dmin_fn() (default ctx.min_distance) gives the closest axis distance per cell. Returns the stage records.
    strain_max (2026-12-08): a stage that stretches the yarn beyond this is undone and the fold stops at the stage before, every cell frozen at its fraction there: the shell has gone where the
    knit cannot follow (8 x 8 jersey: stages 1-9 <= 0.8 %, stage 10 5.9 %, loops pulled open). A real fabric stops folding instead of stretching its yarn toward breaking."""
    recs = []
    for s in range(state.stage_done + 1, n_stages + 1):
        snap = ([(y.X.copy(), y.l0.copy()) for y in ctx.sim.yarns], ctx.sim.kb0.copy() if hasattr(ctx.sim, 'kb0') else None, state.frac.copy(), state.frozen.copy())
        t = t_max*s/n_stages; t0 = time.time(); ta = t_max*(s - 1)/n_stages; n = substeps(ctx.sh, ta, t, move) if move else 1; new = 0; low = np.inf
        for k in range(1, n + 1):
            tk = ta + (t - ta)*k/n; state.frac[~state.frozen] = tk
            ctx.apply(state.targets(tk), tk, ks_stage)
            relax_fn(ctx.sim); d = (dmin_fn or ctx.min_distance)(); new += int(update_fractions(state, s, tk, d, thresh).sum()); low = min(low, float(d.min()) if len(d) else np.inf)
        rec = dict(stage=s, t=t, substeps=n, frozen=int(state.frozen.sum()), newly_frozen=new, dmin_min=low if np.isfinite(low) else None, yarn_strain=YD.max_strain(ctx.sim.yarns)[0], conservation_err=ctx.conservation_error(), seconds=round(time.time() - t0, 2))
        if strain_max and rec['yarn_strain'] > strain_max:          # S10b 22 Dec: stage 1 too (it was exempt: rib / garter / seed m4 kept a stage 1 at 6.5-8.4 %, over the breaking strain, and relaxed from it); undone at stage 1 = no guide at all, printed as 0.00 of the path
            for y, (X, l0) in zip(ctx.sim.yarns, snap[0]): y.X, y.l0 = X, l0
            if snap[1] is not None: ctx.sim.kb0 = snap[1]
            state.frac[:], state.frozen[:] = snap[2], True; state.stage_done = s - 1
            rec.update(reverted=True, stopped_at=ta); recs.append(rec)
            print('stage %d undone: largest yarn strain %.2f %% > %.2f %%; the fold stops at %.2f of the shell path' % (s, 100*rec['yarn_strain'], 100*strain_max, ta), flush=True)
            break
        recs.append(rec)
        if on_stage: on_stage(s, rec)
    return recs


# ------------------------------------------------------------------ measurement per stitch cell (numpy only)
def _nanmean(*a):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning); return np.nanmean(np.stack(a), axis=0)

def spacings(M):
    """Course spacing and wale spacing per cell from the grid of cell-mean positions M (ny, nx, 3): the mean distance to the existing neighbours along y (courses) and along x (wales)."""
    ny, nx = M.shape[:2]; dc = np.linalg.norm(M[1:] - M[:-1], axis=2); dw = np.linalg.norm(M[:, 1:] - M[:, :-1], axis=2); nan_r = np.full((1, nx), np.nan); nan_c = np.full((ny, 1), np.nan)
    return _nanmean(np.vstack([dc, nan_r]), np.vstack([nan_r, dc])), _nanmean(np.hstack([dw, nan_c]), np.hstack([nan_c, dw]))

def measure_state(flatX, X, l0, sh, cell, uniq):
    """Rest length per cell (sum of l0 of the segments whose FLAT midpoint lies in the cell), cell-mean positions, and the course and wale spacings from them."""
    nx, ny = sh['nx'], sh['ny']; rest = np.zeros(ny*nx)
    for fx, l in zip(flatX, l0):
        m = 0.5*(fx[:-1] + fx[1:]); ci = np.clip((m[:, 0]//sh['W']).astype(int), 0, nx - 1); cj = np.clip((m[:, 1]//sh['C']).astype(int), 0, ny - 1); np.add.at(rest, cj*nx + ci, l)
    rest = rest.reshape(ny, nx); rest[rest == 0] = np.nan
    P = np.vstack(X); cnt = np.bincount(cell, minlength=len(uniq)).astype(float); Mf = np.full((ny*nx, 3), np.nan)
    for k in range(3): Mf[uniq, k] = np.bincount(cell, weights=P[:, k], minlength=len(uniq))/cnt
    M = Mf.reshape(ny, nx, 3); cs, ws = spacings(M); return dict(rest=rest, M=M, course=cs, wale=ws)

def shell_strain_cells(sh, Fx=None, Fy=None):
    """Membrane strain of the shell along the courses (|dX/dx| - 1) and along the wales (|dX/dy| - 1), mean over the grid triangles of every stitch cell; (ny, nx) each. Fx, Fy: the deformation
    at the reached fold fractions (deformation_at); default the complete shell."""
    if Fx is None: Fx, Fy = st.deformation(sh)
    nx, ny, sub = sh['nx'], sh['ny'], sh['sub']
    f = lambda F: (np.linalg.norm(F, axis=-1).mean(0) - 1.0).reshape(ny, sub, nx, sub).mean((1, 3)); return f(Fx), f(Fy)

def agree(x, y, expected, eps=EPS):
    """Relation of y to x: Pearson correlation, the share of cells (|x|, |y| > eps) whose product of signs has the expected sign, their number, and a flag grid (1 agree, 0 disagree, nan below eps)."""
    x = np.asarray(x, float); y = np.asarray(y, float); ok = np.isfinite(x) & np.isfinite(y) & (np.abs(x) > eps) & (np.abs(y) > eps)
    flag = np.full(x.shape, np.nan); flag[ok] = (np.sign(x[ok])*np.sign(y[ok])*expected > 0).astype(float)
    both = np.isfinite(x) & np.isfinite(y)
    r = float(np.corrcoef(x[both], y[both])[0, 1]) if both.sum() > 2 and x[both].std() > 0 and y[both].std() > 0 else None
    return dict(corr=r, share_agree=(float(np.nanmean(flag)) if ok.any() else None), n=int(ok.sum()), expected_sign=float(expected)), flag

def direction_check(before, after, target, e_course, e_wale, sign=-1.0, eps=EPS):
    """R1, R2, R3 (module text) for a before / after pair of measure_state results and the shell target spacings; returns (summary, per-cell arrays)."""
    dl = after['rest']/before['rest'] - 1.0; dcs = after['course']/before['course'] - 1.0; dws = after['wale']/before['wale'] - 1.0
    w = np.where(np.isfinite(before['rest']), before['rest'], 0.0); ev = np.where(np.isfinite(e_course), e_course, 0.0); row = (w*ev).sum(1, keepdims=True)/np.maximum(w.sum(1, keepdims=True), 1e-30); ecc = e_course - row
    out, flags = {}, {}
    rel = (('R1_loop_vs_course_strain_minus_course_mean', 'agree_R1', ecc, dl, float(np.sign(sign) or -1.0)), ('R2_course_spacing_vs_loop_length', 'agree_R2_course', dl, dcs, 1.0),
           ('R2_wale_spacing_vs_loop_length', 'agree_R2_wale', dl, dws, 1.0), ('R3_course_spacing_vs_wale_strain', 'agree_R3_course', e_wale, dcs, 1.0), ('R3_wale_spacing_vs_course_strain', 'agree_R3_wale', e_course, dws, 1.0))
    for name, short, x, y, ex in rel: out[name], flags[short] = agree(x, y, ex, eps)
    f1, f2, f3 = flags['agree_R1'], flags['agree_R2_course'], flags['agree_R2_wale']; allok = np.isfinite(f1) & np.isfinite(f2) & np.isfinite(f3)
    out['R1_R2_all_agree_share'] = float(((f1 == 1) & (f2 == 1) & (f3 == 1))[allok].mean()) if allok.any() else None          # cells where the loop rule AND both spacings follow the loop length
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        out['spacing_vs_shell_target_rms'] = dict(course=float(np.sqrt(np.nanmean((after['course']/target['course'] - 1.0)**2))), wale=float(np.sqrt(np.nanmean((after['wale']/target['wale'] - 1.0)**2))))
        out['loop_length_change'] = dict(min=float(np.nanmin(dl)), max=float(np.nanmax(dl)), mean=float(np.nanmean(dl)))
    cells = dict(rest_before=before['rest'], rest_after=after['rest'], d_rest=dl, course_before=before['course'], course_after=after['course'], course_target=target['course'], d_course=dcs,
                 wale_before=before['wale'], wale_after=after['wale'], wale_target=target['wale'], d_wale=dws, e_course=e_course, e_wale=e_wale, e_course_minus_course_mean=ecc)
    cells.update(flags)
    return out, cells

def write_cells_csv(path, cells, nx, ny):
    keys = list(cells); rows = []
    for j in range(ny):
        for i in range(nx): rows.append([i, j] + [('' if not np.isfinite(cells[k][j, i]) else '%.8g' % cells[k][j, i]) for k in keys])
    with open(path, 'w', newline='') as fh: w = csv.writer(fh); w.writerow(['cell_x', 'cell_y'] + keys); w.writerows(rows)


# ------------------------------------------------------------------ writing the results (numpy only)
def write_fraction_csv(path, state, uniq, nx, dmin_final, thresh):
    with open(path, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['cell_x', 'cell_y', 'fraction', 'frozen', 'frozen_at_stage', 'dmin_final_over_2R', 'blocked_at_end'])
        for k, u in enumerate(uniq): w.writerow([int(u % nx), int(u//nx), '%.6f' % state.frac[k], int(state.frozen[k]), int(state.frozen_stage[k]), '' if not np.isfinite(dmin_final[k]) else '%.6f' % dmin_final[k], int(dmin_final[k] < thresh)])

def summary_dict(state, dmin_final, thresh, stages, R, extra):
    """dmin_final: closest axis distance per cell ALREADY divided by 2R (as passed by run_fold and compared with thresh = blocked_frac). R is kept in the signature only; until 2026-11-26 the minimum was divided by 2R a second time."""
    n = len(state.frac); fin = np.isfinite(dmin_final)
    return dict(schema=SCHEMA, n_cells=int(n), n_frozen=int(state.frozen.sum()), share_frozen=float(state.frozen.mean()) if n else None, min_fraction=float(state.frac.min()) if n else None, mean_fraction=float(state.frac.mean()) if n else None,
                share_blocked_at_end=float((dmin_final[fin] < thresh).mean()) if fin.any() else None, dmin_final_over_2R_min=float(dmin_final[fin].min()) if fin.any() else None, stages=stages, unsourced=UNSOURCED, **extra)

def aggregate(folders, out=sys.stdout):
    """One CSV line per run folder with a fold_summary.json (the end-of-campaign self-intersection pass)."""
    cols = ['run', 'n_cells', 'n_frozen', 'share_frozen', 'min_fraction', 'mean_fraction', 'share_blocked_at_end', 'dmin_final_over_2R_min', 'stages_run', 'state']; w = csv.writer(out); w.writerow(cols)
    for f in folders:
        p = os.path.join(f, 'fold_summary.json')
        if not os.path.isfile(p): w.writerow([os.path.basename(os.path.normpath(f))] + ['missing']*(len(cols) - 1)); continue
        d = json.load(open(p)); w.writerow([os.path.basename(os.path.normpath(f)), d.get('n_cells'), d.get('n_frozen'), d.get('share_frozen'), d.get('min_fraction'), d.get('mean_fraction'), d.get('share_blocked_at_end'), d.get('dmin_final_over_2R_min'), len(d.get('stages', [])), d.get('state')])


# ------------------------------------------------------------------ the driver (needs the solver: jax)
def parse(argv):
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0]); A = a.add_argument
    A('--run'); A('--out'); A('--ne', type=float, default=12.0); A('--sign', type=float, choices=(-1.0, 1.0), default=-1.0); A('--gain', type=float, default=1.0, help='UNSOURCED')
    A('--stages', type=int, default=DEFAULT_STAGES, help='UNSOURCED'); A('--blocked-frac', type=float, default=BLOCKED_FRAC, help='blocked when the closest axis distance in a cell < this x 2R (UNSOURCED)')
    A('--stage-iter', type=int, default=STAGE_ITER, help='UNSOURCED'); A('--stage-rounds', type=int, default=STAGE_ROUNDS); A('--stage-move', type=float, default=STAGE_MOVE, help='largest hold-target motion per sub-step, x R (UNSOURCED)'); A('--stage-shell-w', type=float, default=STAGE_SHELL_W, help='hold during the stages, x EA/R (UNSOURCED)')
    A('--shell-w', type=float, default=FINAL_SHELL_W, help='hold in the final relaxation, x EA/R'); A('--ref-scale', type=float, default=YD.STANDARD['ref_scale']); A('--no-shell-frame', action='store_true')
    A('--ref-inplane', type=float, default=None, help='yarn set of the IN-PLANE loop curvature (outline seen from the face); --ref-scale then sets only the out-of-plane part (interlooping crimp). '
      'Default: one set for both (as before 2026-12-09). relax_solver.baseline_curvature')
    A('--lock-wale-cN', type=float, default=None, help="locked-in knitting tension (Mahadevan et al. 2026, arXiv 2410.14810, p. 2: tension the interlocked loops keep) of the WALE-direction segments "
      "(loop legs, |t_y| > |t_x| in the flat build), cN; default = --tension. Spencer p. 279: take-down 15-25 gf per needle, ~7-12 cN per leg")
    A('--lock-course-cN', type=float, default=None, help='the same for the COURSE-direction segments (heads, sinker loops), cN; default = --tension (the feeder tension). Both at the default = one '
      'uniform prestrain, exactly the runs before 2026-12-09, which a free piece releases by an affine shrink')
    for k, v in RELAX_DEFAULTS.items(): A('--' + k.replace('_', '-'), type=type(v), default=v)
    A('--rules', help='rules_model.json of a shell campaign: its shrink_x / shrink_y prediction for this pattern is blended into the hold targets')
    A('--rules-weight', type=float, default=0.5, help='0 = the shell alone, 1 = the rules alone (UNSOURCED)')
    A('--yield-strain', type=float, default=YD.YIELD_STRAIN, help='final relaxation: elastic strain beyond this becomes plastic after every outer round (0 = off; default = the cotton elastic limit, yarn_defaults.YIELD_STRAIN, since 2026-12-09)')
    A('--creep-tau', type=float, default=0.0, help='final relaxation: creep time in hours (0 = off, UNSOURCED)'); A('--hours', type=float, default=0.0, help='simulated hours, spread over --outer rounds')
    A('--bend-min', type=float, default=0.0, help='smallest bend radius of the yarn axis, x R (0 = off, the default). The rest curvature is capped at it too. Measured 2026-12-07 at 1 R on S000617: the built loop heads bend tighter (0.64 R), so the fold could not follow the shell (stage 1 energy x7.5, shell rms 1.19 R vs 0.32 R); real yarn flattens there')
    A('--core', type=float, default=0.0, help='stiff contact core radius x R; 0 = auto: on a Neckar build with the soft layer on, the radius at maximum packing 0.8 (yarn_defaults.core_ratio), else 1 (incompressible tube)')
    A('--ref-smooth', type=float, default=0.0, help='smooth the remembered loop curvature along the yarn over this length x R (0 = off): removes build wiggles shorter than the yarn, keeps the loop arc')
    A('--strain-limit', type=float, default=YD.BREAK_STRAIN, help='stretch beyond which the yarn becomes much stiffer, all phases (default: the breaking strain; 0 = off)')
    A('--set-cap', type=float, default=YD.SET_CAP, help='largest strain plastic flow plus creep may add (0 = no cap)')
    A('--contact-outer', default='off', help="two-phase contact (Sperl et al. 2022, Sec. 6.3 / 7.3.2): soft contact out to the effective yarn radius r_est = the radius at which the BUILT yarns touch (percentile --outer-pct); 'auto' (capped at yarn_defaults.OUTER_MAX_R, a yarn property: a loose fabric is never inflated), 'off' or a radius in units of R. Tubes are always drawn at R")
    A('--outer-pct', type=float, default=90.0, help='percentile of the built axis spacing that defines r_est (UNSOURCED; Sperl uses all segments, free edges here never touch)')
    A('--contact-law', choices=('neckar', 'linear'), default='neckar', help="soft-phase force: 'neckar' = Neckar's fibre compression law from the free yarn's packing density (relax_solver.outer_law, 2026-12-08); 'linear' = the spring used before")
    A('--twist-dir', choices=('Z', 'S'), default=None, help=argparse.SUPPRESS)          # REMOVED 2026-12-11 (K: Z/S has no effect, remove the option); still accepted and IGNORED so commands of runs made 12-10/11 resume
    A('--tpi', type=float, default=0.0, help='yarn twist, turns per inch: sets the free yarn radius (soft-phase cap) from Neckar\'s packing density (yarn_defaults.outer_cap); 0 = unknown, cap OUTER_MAX_R')
    A('--outer-k', choices=('modulus', 'tension'), default='modulus', help='soft-phase stiffness: modulus = the measured transverse compression modulus of cotton ring yarn (yarn_defaults.YARN_EC, El Messiry & Eltahan 2023; mm builds); tension = a fully pressed crossing pushes with the knitting tension (UNSOURCED, folds before 2026-12-09)'); A('--outer-stiff', type=float, default=0.0, help='soft-phase contact stiffness, x EA/R^3 (length-weighted energy); 0 = from the knitting tension: a crossing fully pressed to 2R pushes with the tension T, so taut yarn squeezes the bulky layer and loops close (UNSOURCED rule; Sperl fits it)')
    A('--settle-rounds', type=int, default=0, help='final relaxation: the first N outer rounds are elastic only (no plastic set, no creep) so the knitting tension is kept while the yarn settles; the set and creep then act in the remaining rounds (UNSOURCED; 0 = from the first round, as before)')
    A('--outer-accel', type=int, default=0, help='ghost 2026-12-19, opt-in (0 = off, default): Anderson acceleration of the outer round map of the final relaxation with memory M (relax_state.Anderson; Walker & Ni 2011) with the safeguards adaptive cap and residual-growth restart (= env AUX_AA=M AUX_AA_ADAPT=1 AUX_AA_GROW=2)')
    A('--settle-at-stall', action='store_true', help='ghost 2026-12-19, opt-in: the elastic settling (--settle-rounds) also ends when the final relaxation stalls, so a run that settles before round N still gets the plastic set (= env AUX_SETTLE_STALL=1)')
    A('--pn-lazy', type=int, default=0, help='ghost 2026-12-19, opt-in (0 = off, default): pn reuses its factorised Hessian for up to K Newton steps across passes (lazy Hessian, Doikov, Chayti & Jaggi 2023); the exact-Hessian PCG corrects it (= env PN_LAZY=K)')
    A('--spacing-tol', type=float, default=YD.LOOP_SPACING_TOL, help='loop shape limit on the distance between neighbouring loop centres (0 = none)')
    A('--fold-to', type=float, default=1.0, help='stop the fold at this share of the shell path (with --rules the rules choose instead)'); A('--final-solver', choices=['lbfgs', 'fire', 'tr', 'pn'], default=None, help='solver for the final relaxation only (default: --solver). Ghost 2026-12-18: L-BFGS stages + pn final rounds in one job, instead of 20 capped L-BFGS rounds and a pn resume'); A('--solver', choices=['lbfgs', 'fire', 'tr', 'pn'], default='lbfgs', help='fire for a Kaggle GPU; pn = projected Newton (pn_solver.py, CPU)'); A('--fire-stage-steps', type=int, default=1000, help='FIRE step cap per solve during the stages (UNSOURCED)')
    A('--friction-law', choices=['sqrt', 'ipc'], default=None, help='Coulomb smoothing (relax_solver.FRICTION_LAW; ghost 2026-12-16; unset = env AUX_FRICTION_LAW or sqrt): sqrt = as before; ipc = Li et al. 2020 f1, full mu Fn from the drag lag eps on (no re-slide creep)')
    A('--corot-blend', default='', help='d0,d1: continuous corotation fallback across det(Hn + cof Hn) in [d0, d1] (relax_solver.COROT_BLEND; ghost 2026-12-16; e.g. 1e-9,1e-2); empty = env AUX_COROT_BLEND or off (as before)')
    A('--bar-ends', choices=('wale', 'course'), default=None, help="K 2026-12-14 (rigid bars): the end rows across the future pull direction (wale = first / last courses, course = first / last columns) are joined to a stiff straight bar for the whole fold and settle: held at their FLAT as-knit width (across) and height, free along the pull so the piece can still shorten; the waist forms while the fabric settles. The pull then grips the same rows (stretch_test --grip, no --clamp-flat). Default off")
    A('--bar-rows', type=float, default=1.0, help='rows (or columns) in each bar (Liu share 1.4, Anas 4 on a 24-row piece; stretch_test --grip)')
    A('--ds-over-r', type=float, default=1.0, help='yarn point spacing / R when the built axis is resampled (relax_state.load; 1.0 = every run so far). Session 2: resolution check (contact is point to point, so a coarse yarn is beaded); a resume must use the same value as the run')
    A('--seed', type=int, default=0); A('--sides', type=int, default=8); A('--length-ratio', type=float, default=1.0); A('--stretch-scale', type=float, default=1.0)
    A('--bend-scale', type=float, default=YD.STANDARD['bend_scale']); A('--ea', type=float, default=0.0); A('--ei', type=float, default=0.0); A('--stretch-law', default='')
    A('--loop-grade', type=float, default=0.0); A('--loop-grade-target', choices=['boundary', 'tm', 'both'], default='both'); A('--loop-grade-min-strength', type=float, default=0.2)
    A('--stages-only', action='store_true', help='stop after the stages (no final 40 x 200 relaxation)'); A('--build-only', action='store_true'); A('--resume', action='store_true')
    A('--stage-strain-max', type=float, default=YD.BREAK_STRAIN, help='undo a fold stage that stretches the yarn beyond this and stop the fold there (0 = off; default the breaking strain since 2026-12-09, K: relax until strain and strength allow; it was 1 %%)')
    A('--warp-kx', type=float, default=0.0, help='final relaxation starts from the sheet bent into a cylinder, curvature along the courses (1/mm, + toward +z); a start, not held (relax_job --warp-kx)')
    A('--warp-ky', type=float, default=0.0, help='same along the wales')
    A('--yield-bending', action=argparse.BooleanOptionalAction, default=False, help='also apply the yield strain to bending (surface strain of a solid rod). Default off since 2026-12-09: axial yield only, since a spun yarn bends with its fibres sliding and its bending set is the yarn set (--ref-scale)')
    A('--table', choices=('off', 'face', 'back'), default='off', help='final relaxation: the piece lies on a table with that side down, under the yarn weight (from the count; mm builds). Curl is measured on a flat surface and the roll weight limits it (Ucar 2000). off = no weight (before 2026-12-09)')
    A('--friction-frame', action=argparse.BooleanOptionalAction, default=True, help='contact friction anchors in the fabric frame (2026-12-10; needs --corotate): a rigid turn of touching yarns is not sliding. --no-friction-frame = the global anchors used before (a resumed older run keeps them)')
    A('--bend-friction', type=float, default=0.0, help='frictional restraint couple of the yarn fibres, N mm per radian of bending change (Grosberg; KES 2HB is its fabric trace); 0 = off (default). Needs --corotate (anchors turn with the fabric). Value to be calibrated on fabric 2HB (tile_sim --do kescycle)')
    A('--corot-inside', action=argparse.BooleanOptionalAction, default=True, help='2026-12-12 (K): the corotated rest curvature is part of the energy of the final relaxation (relax_solver.COROT_INSIDE), so FIRE and L-BFGS minimise the same function; a resume of an older fold keeps the lagged turn')
    A('--corotate', action=argparse.BooleanOptionalAction, default=True, help='final relaxation: the rest curvature turns with the fabric around each vertex (relax_solver.corotate_kb0), so a rigid turn (an edge rolling over) costs no bending energy. Default ON since 2026-12-09 (without it cut pieces could not roll); --no-corotate = the fixed global frame used before')
    A('--macro', action='store_true', help='final relaxation: the three large-scale bending modes as variables (L-BFGS, released hold only); lets edge curl develop in a feasible number of rounds'); A('--edges', choices=('cut', 'knitted', 'turns', 'bound', 'cutsides'), default='cut', help='knitted: selvedge, cast-on and bind-off ties (relax_solver.knit_edges); turns (S6 2026-12-17): the selvedge as real yarn, a contact-active half-circle turn yarn welded to the two course ends (relax_solver.selvedge_turns; the knitted tie let the edge stitches slip out), cast-on / bind-off as knitted; bound (S10 22 Dec): turns, and the first and last courses closed with real yarn (relax_solver.edge_yarns: Spencer 3.3.1, Ding 2023 eq. 22) instead of the ties; cut: free yarn ends (before 2026-12-08)')
    A('--in-model', action='store_true', help='--out is the simulator model folder itself (built from the same pattern, CPI, WPI, Ne): no rebuild, the fold is written next to the model (K 2026-12-08: no copy of the baseline per press)')
    A('--no-guide', action='store_true', help='REPORT_NOTES 6.63 (natural protocol, K 15 Dec: no per-pattern starting shape): no fold path, no fold stages; the free final relaxation starts from the flat build (the shell run is still read for the cell bookkeeping; nothing of it moves the yarn)')
    A('--linear-path', action='store_true', help='use the old straight-line fold path flat -> shell (before 2026-11-26) instead of the shell growth equilibria (task 52); only for comparison')
    A('--preclear-rounds', type=int, default=PRECLEAR_ROUNDS, help='most contact-only flat rounds before stage 1 (numerical; S9 21 Dec: a thick yarn at its densest buildable grid needs more than 20)')
    A('--no-preclear', action='store_true', help='skip the contact-only flat relaxation before stage 1 (task 52 option b)')
    A('--capstan-slip', action=argparse.BooleanOptionalAction, default=False, help='capstan rest-length transfer after every final round (relax_state.migrate, Shiryaev 2018). Default OFF since 2026-12-09: the Coulomb friction of the solver already lets the yarn slide through the crossings, so both would count the same slip twice (docs/research/R5_migration.md); --capstan-slip = the runs before')
    A('--aggregate', nargs='+', metavar='DIR'); g = a.parse_args(argv)
    global GIVEN          # caveat 22 (2026-12-10): the options written on the command line (a second pass with every default suppressed); --resume takes the rest from the run
    saved = [(act, act.default) for act in a._actions]          # review 2026-12-10: restore the defaults afterwards, so the parser is never left suppressed
    try:
        for act, _ in saved: act.default = argparse.SUPPRESS
        GIVEN = set(vars(a.parse_known_args(argv)[0]))
    finally:
        for act, d in saved: act.default = d
    return g

def save_checkpoint(path, sim, ctx, state, phase, k):
    d = {'X%d' % i: y.X for i, y in enumerate(sim.yarns)}; d.update({'l%d' % i: y.l0 for i, y in enumerate(sim.yarns)})
    if hasattr(sim, 'set_kb'): d.update(set_kb=sim.set_kb, set_l=sim.set_l)
    d.update(crossings=getattr(sim, 'crossings', 0)); m = getattr(sim, 'fric_anchor', None)
    if m is not None and m[1]: d.update(fa_n=m[0], fa_fr=m[2], fa_ij=np.array(list(m[1].keys()), int), fa_v=np.array(list(m[1].values()), float))          # S10 22 Dec: where each touching pair STUCK (relax_solver.friction_args). A resume forgot it, so every contact let go at once (seed m3-c: 180 rounds' worth of energy fell in the first resumed round)
    tmp = path + '.tmp.npz'; np.savez(tmp, phase=phase, k=k, kb0=sim.kb0, elog=json.dumps(sim.energy_log), frac=state.frac, frozen=state.frozen, last_clear=state.last_clear, frozen_stage=state.frozen_stage, stage_done=state.stage_done, **d)
    os.replace(tmp, path)

def run_fold(g, out, sh, meta):
    """Everything after the build: setup as relax_job.main, the stages, the final relaxation, the files."""
    import argparse as ap, relax_state as rs
    rj, sv = _rj(), _sv(); t_all = time.time(); folder = out; ck_path = os.path.join(out, 'fold_checkpoint.npz')
    ns = ap.Namespace(E=g.E, stretch_scale=g.stretch_scale, bend_scale=g.bend_scale, ea=g.ea, ei=g.ei, stretch_law=g.stretch_law)          # E: relax_job.yarn_inputs needs it since 2026-11-27 (crash found 2026-11-28 on the first real run)
    try: EA, EI = rj.yarn_inputs(ns, YD.section_radius(meta))          # Peirce's R on a Neckar build (stiffness unchanged by the diameter model)
    except ValueError as err: sys.exit(str(err))
    g.k_contact = YD.k_contact(g.E, meta['R'], g.kc_ratio, EA if (g.ea or g.stretch_law) else None)          # kc_ratio x EA/R (2026-11-28; never an absolute number)
    if g.ref_scale == 0: print('note: --ref-scale 0 (straight-yarn reference): the loops tend to unravel (measured 2026-11-27/28); the standard is in yarn_defaults.py', flush=True)
    ten_strain = rs.strain_at(0.01*g.tension/EA); ratio = g.length_ratio/(1.0 + ten_strain)
    p = rs.Params(mu=g.mu, EA=EA, EI=EI, GJ=0.0, k_contact=g.k_contact, outer_max=g.outer, rest_length_ratio=ratio, curl=g.curl, ref_smooth=g.ref_smooth, ref_scale=g.ref_scale, ref_inplane=g.ref_inplane, stall_tol=g.stall_tol, creep_tau=g.creep_tau, hours=g.hours, capstan_slip=g.capstan_slip)
    sv.set_limit(g.strain_limit); a_creep = 1.0 - math.exp(-(g.hours/max(1, g.outer - g.settle_rounds))/g.creep_tau) if g.creep_tau else 0.0          # the creep time is spread over the rounds after the settling
    sim = rs.load(folder, p, ds_over_R=g.ds_over_r)
    if g.edges in ('turns', 'bound'): print('edges: %d selvedge turn yarns (relax_solver.selvedge_turns: the yarn rises to the next course at the sides as real yarn)' % sv.selvedge_turns(sim, YD.core_ratio(meta) or 1.0), flush=True)          # before any per-vertex array is built (also on resume: deterministic from the build)
    if g.edges in ('bound', 'cutsides'): sv.edge_yarns(sim, meta['W'], folder)
    bar_flat = None
    if g.bar_ends:          # rigid bars at the two ends (K 2026-12-14): mask built on the FLAT build (rs.load = as knit), before any perturbation or resume
        if g.macro: sys.exit('--bar-ends does not work with --macro (fixed coordinates are not supported there)')
        Pf = np.vstack([y.X for y in sim.yarns]); bax = 1 if g.bar_ends == 'wale' else 0; pitch = (meta.get('structure') or {}).get('C' if bax == 1 else 'W') or meta.get('C' if bax == 1 else 'W')
        sb = Pf[:, bax]; sc = sb[np.concatenate([np.full(len(y.X), y.course >= 0) for y in sim.yarns])]; band = (sb <= sc.min() + g.bar_rows*pitch) | (sb >= sc.max() - g.bar_rows*pitch);          # extent of the courses (an edge yarn stands out beyond them)
        m = np.zeros(3*len(Pf), bool); m[3*np.where(band)[0] + (1 - bax)] = True; m[3*np.where(band)[0] + 2] = True
        sv.BAR_FIXED = m; bar_flat = (band, Pf.copy()); print('bars: %d + %d points of the end %s held flat at their as-knit width and height (free along the pull)' % (int((band & (sb < sb.mean())).sum()), int((band & (sb >= sb.mean())).sum()), 'courses' if bax == 1 else 'columns'), flush=True)
    wale_cls = [np.abs(np.diff(y.X, axis=0))[:, 1] > np.abs(np.diff(y.X, axis=0))[:, 0] for y in sim.yarns]          # per segment of the FLAT build: wale-direction (legs) vs course-direction (heads, sinker loops)
    lock = None
    if g.lock_wale_cN is not None or g.lock_course_cN is not None:          # T3 (K 2026-12-09: Mahadevan's locked-in tension): per-class prestrain instead of the one uniform ratio
        tw = g.tension if g.lock_wale_cN is None else g.lock_wale_cN; tc = g.tension if g.lock_course_cN is None else g.lock_course_cN
        ew, ec = rs.strain_at(0.01*tw/EA), rs.strain_at(0.01*tc/EA)
        for y, w in zip(sim.yarns, wale_cls): y.l0 = y.l0*(1.0 + ten_strain)/(1.0 + np.where(w, ew, ec))          # l0 = built length x length_ratio / (1 + eps of the class)
        lock = dict(wale_cN=tw, course_cN=tc, eps_wale=float(ew), eps_course=float(ec))
        print('locked-in tension (Mahadevan et al. 2026): wale segments %.3g cN (strain %.3f %%), course segments %.3g cN (%.3f %%); %d wale / %d course segments' % (tw, 100*ew, tc, 100*ec,
              sum(int(w.sum()) for w in wale_cls), sum(int((~w).sum()) for w in wale_cls)), flush=True)
    if g.ref_inplane is not None: print('yarn set split: in-plane loop curvature %.3g, out-of-plane (interlooping crimp) %.3g' % (g.ref_inplane, g.ref_scale), flush=True)
    sv.set_bend_min(g.bend_min*sim.R); sv.set_core(g.core or (YD.core_ratio(meta) if g.contact_outer != 'off' else None))          # 0: Neckar build with the soft layer -> sqrt(mu0/0.8), else 1
    nt = sv.use_edges(sim, folder, meta['W'], g.edges); nt and print('edges: knitted sample, %d yarn ties (selvedge, cast-on, bind-off; edge_ties.csv)' % nt, flush=True)
    if g.loop_grade:
        import loop_grade as lg
        try: lg.apply_start_grade(sim, folder, meta, g.loop_grade, g.loop_grade_target, g.loop_grade_min_strength, with_shell=True)
        except ValueError as e: sys.exit('--loop-grade: %s' % e)
    r_out = None
    if g.contact_outer != 'off':          # from the built geometry, before anything moves (Sperl et al. 2022: r_est of the registered geometry)
        r_out = sv.effective_radius([y.X for y in sim.yarns if y.course > -1000], meta['R'], g.outer_pct) if g.contact_outer == 'auto' else float(g.contact_outer)*meta['R']
        cap, cap_src = YD.outer_cap(meta, g.tpi)          # the free yarn radius: from the twist (Neckar) when given, else OUTER_MAX_R
        if g.contact_outer == 'auto' and r_out > cap: print('two-phase contact: the built yarns sit %.2f R apart (loose fabric): the soft layer is capped at the free yarn radius %.3f R (%s)' % (r_out/meta['R'], cap/meta['R'], cap_src), flush=True); r_out = cap
        mu0 = YD.free_packing(meta, r_out) if g.contact_law == 'neckar' else None
        if mu0 is not None and not 0.05 < mu0 < 0.7: print('two-phase contact: free packing %.3f outside the law\'s range: linear law' % mu0, flush=True); mu0 = None
        Rm = meta['R']; ea_r3 = g.k_contact/g.kc_ratio/Rm**2          # EA/R^3 of this build (the soft energy is length-weighted)
        mm = meta.get('structure', {}).get('units') == 'mm'
        if g.outer_k == 'modulus' and not mm: print('two-phase contact: --outer-k modulus needs a mm build: the tension rule is used', flush=True); g.outer_k = 'tension'
        k_out = g.outer_stiff*ea_r3 if g.outer_stiff else (sv.outer_stiffness_modulus(YD.YARN_EC, r_out) if g.outer_k == 'modulus' else sv.outer_stiffness(ten_strain*EA, Rm, r_out, mu0))          # modulus: El Messiry & Eltahan 2023 (2026-12-09); tension: a fully pressed crossing pushes with the knitting tension (UNSOURCED, before)
        comp = YD.measured_compression(meta, r_out)
        if comp: mu0, k_out = comp
        sv.set_outer(r_out, k_out, mu0); g.outer_stiff_used = k_out/ea_r3; g.outer_mu0 = mu0
        print('contact law: %s' % ('MEASURED compression curve, p %.2f, core %.4f mm' % mu0[1:] if comp else 'Neckar compression, free packing density %.3f at %.3f R (stiffens toward 0.8)' % (mu0, r_out/Rm) if mu0 else 'linear soft layer'), flush=True)
        print('two-phase contact: soft phase out to 2 x %.3f R (%.4f mm), stiffness %.3g x EA/R^3%s; the stiff core starts at 2 x %.2f R; tubes drawn at the yarn radius R' % (r_out/Rm, r_out, k_out/ea_r3, '' if g.outer_stiff else (' (measured compression curve of this yarn)' if comp else ' (measured compression modulus %.2f N/mm^2, El Messiry & Eltahan 2023)' % YD.YARN_EC if g.outer_k == 'modulus' else ' (a fully pressed crossing pushes with the knitting tension)'), sv.CORE), flush=True)
    rs.release(sim); e0 = sv.energy_parts(sim, g.k_contact, g.E)                                   # also fixes kb0 of the flat state (relax_solver.baseline_curvature)
    preclear = None
    sim.crossings = 0          # counted from the very first move, pre-clear included
    if not g.no_preclear:          # also on resume: it is deterministic and sets the flat reference (targets, loop spacing)          # task 52 option (b), K 2026-11-28: clear the build's own overlaps flat, with contact only, before any fold stage
        dmin = sv.min_axis_distance(sim)/(2*sim.R); preclear = dict(start=dmin, rounds=0)
        while dmin < PRECLEAR_TARGET*sv.CORE and preclear['rounds'] < g.preclear_rounds:
            sv.relax(sim, g.E, g.k_contact, maxiter=g.maxiter, rounds=1, verbose=False, step=sv.CONTACT_STEP); sim.contacts = rs.build_contacts(sim); dmin = sv.min_axis_distance(sim)/(2*sim.R); preclear['rounds'] += 1
        preclear.update(end=dmin, reached=bool(dmin >= PRECLEAR_TARGET*sv.CORE)); print('pre-clear (flat, contact only): closest axes %.3f -> %.3f x 2R in %d rounds' % (preclear['start'], dmin, preclear['rounds']), flush=True)
        e0 = sv.energy_parts(sim, g.k_contact, g.E)
    ctx = Ctx(sim, sh, g.sign, g.gain, not g.no_shell_frame, kb0_flat=sim.kb0); R = sim.R; thresh = g.blocked_frac*2*sv.CORE*R; ks_stage = g.stage_shell_w*(EA/g.stretch_scale)/R; ks_final = g.shell_w*(EA/g.stretch_scale)/R
    if g.corotate and g.friction_frame:          # 2026-12-10: contact friction anchors in the fabric frame (relax_solver.friction_args): a rigid turn of touching yarns is not sliding
        sim.fric_frame = (ctx.P0, sv.corotation_neighbours(ctx.P0, np.arange(len(ctx.P0)))); sim.fric_anchor = None
    if g.bend_friction:          # 2026-12-10, opt-in: fibre friction in bending, anchors in the fabric's own frame (flat build -> current, 64-neighbour Kabsch), all phases
        if not g.corotate: sys.exit('--bend-friction needs --corotate (its anchors turn with the fabric)')
        off_ = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; ix_ = np.concatenate([np.arange(o + 1, o + len(y.X) - 1) for y, o in zip(sim.yarns, off_)])
        sim.bf_frame = (ctx.P0, sv.corotation_neighbours(ctx.P0, ix_)); sv.set_bend_friction(g.bend_friction)
        print('bending friction: couple %.3g (N mm in an mm build) per radian of bending change at every yarn vertex, anchors in the fabric frame' % g.bend_friction, flush=True)
    guide = None; t_max = 0.0 if g.no_guide else g.fold_to          # 6.63: t 0 = the flat sheet: rest lengths as built (gain 0), kb0 = ref_scale x the flat build's curvature, no hold
    if g.rules:
        import shell_rules_model as srm
        s0 = json.load(open(os.path.join(g.run, 'settings.json'))); pred = srm.predict(srm.load(g.rules), s0['matrix'], s0['tiles'], s0['cpi'], s0['wpi'])
        own = ctx.fold_limit((0.0, 0.0))[2]; rule = np.array([pred.get('shrink_x', own[0]), pred.get('shrink_y', own[1])]); want = (1 - g.rules_weight)*own + g.rules_weight*rule
        t_max, got, _ = ctx.fold_limit(want)
        guide = dict(rules=os.path.abspath(g.rules), weight=g.rules_weight, shrink_shell=own.tolist(), shrink_rule=rule.tolist(), shrink_wanted=want.tolist(), fold_fraction=t_max, shrink_at_fraction=got.tolist())
        print('guide: plan shrink x / y: shell %+.1f / %+.1f %%, rules %+.1f / %+.1f %%; the shell is folded to %.2f of its path (%+.1f / %+.1f %%)%s' % (*(100*own), *(100*rule), t_max, *(100*got), ': the rules ask for more than the shell holds' if t_max >= 1 and want[0] < got[0] - 0.01 else ''), flush=True)
    sp_layout = sv.loop_spacing(ctx.P0, sh['W'], sh['C'])          # always measured (spacing_report); a force only with --spacing-tol > 0
    loop_id, ncol_ = None, None          # review 2026-12-10: loop spacing between ACTUAL loop centres (build loop identity, fabric_strain.loop_spacing_report); cell grid = fallback
    try:
        import fabric_strain as fstr
        A_ = np.loadtxt(os.path.join(out, 'fab_axis.csv'), delimiter=',', skiprows=1); fine_ = {int(c): A_[A_[:, 0] == c, 1:4] for c in np.unique(A_[:, 0])}
        st0_ = meta.get('structure') or {}; ncol_ = int(meta.get('stitches_per_course') or len(meta['matrix'][0])*int(meta.get('tiles', 1)))
        loop_id = fstr.loop_ids([fine_[int(y.course)] for y in sim.yarns if y.course >= 0], ctx.flatX, float(st0_.get('W', meta['W'])), ncol_)
    except Exception as e_: loop_id = None; print('note: loop identity not available (%s): loop spacing measured on the W x C cell grid' % e_, flush=True)
    sv.set_spacing(sp_layout if g.spacing_tol else None, g.spacing_tol, YD.SPACING_STIFF*EA)
    if sv.SPACING is None: print('note: the loop-spacing limit is OFF (default since 2026-12-10): spacing is measured and reported, not forced', flush=True)
    if g.outer_accel: rs.AA_M = int(g.outer_accel); rs.AA_ADAPT = True; rs.AA_GROW = rs.AA_GROW or 2.0; print('outer acceleration: Anderson, memory %d (adaptive cap %.2f R, restart when the own displacement grows > %.1f x)' % (rs.AA_M, rs.AA_CAP, rs.AA_GROW), flush=True)          # ghost 2026-12-19
    if g.settle_at_stall: os.environ['AUX_SETTLE_STALL'] = '1'
    if g.pn_lazy:          # ghost 2026-12-19
        import pn_solver; pn_solver.LAZY = int(g.pn_lazy); print('pn: lazy Hessian, factor reused for up to %d Newton steps' % pn_solver.LAZY, flush=True)
    sv.SOLVER = g.solver; sv.COROT_INSIDE = bool(g.corot_inside); sv.FIRE_MAXIT = g.fire_stage_steps          # FIRE ignores maxiter: the stages get their own step cap
    sv.FRICTION_LAW = g.friction_law or sv.FRICTION_LAW; sv.COROT_BLEND = tuple(float(v) for v in g.corot_blend.split(',')) if g.corot_blend else sv.COROT_BLEND; sv.set_law(sv.LAW)          # ghost 2026-12-16 opt-ins (re-trace the energy)
    d0 = ctx.min_distance()
    if np.isfinite(d0).any() and float(d0[np.isfinite(d0)].min()) < thresh: sys.exit('the flat start already has axes closer than the blocked threshold (%.3f x 2R < %.3f x 2R): lower --blocked-frac' % (d0[np.isfinite(d0)].min()/(2*R), g.blocked_frac))
    before = measure_state(ctx.flatX, ctx.flatX, ctx.l0_start, sh, ctx.cell, ctx.uniq)
    state = FoldState.new(ctx.nc); phase, k0 = 'stage', 0
    if g.resume:
        if not os.path.exists(ck_path): sys.exit('--resume: no fold_checkpoint.npz in %s' % out)
        ck = np.load(ck_path, allow_pickle=False); phase, k0 = str(ck['phase']), int(ck['k'])
        state = FoldState(ck['frac'].copy(), ck['frozen'].copy(), ck['last_clear'].copy(), ck['frozen_stage'].copy(), int(ck['stage_done']))
        if any(ck['X%d' % i].shape != y.X.shape for i, y in enumerate(sim.yarns)): sys.exit('--resume: the checkpoint has another yarn point count (made with another --ds-over-r?)')
        for i, y in enumerate(sim.yarns): y.X[:] = ck['X%d' % i]; y.l0[:] = ck['l%d' % i]
        sim.energy_log = json.loads(str(ck['elog']));
        if 'crossings' in ck.files: sim.crossings = int(ck['crossings'])
        if 'set_kb' in ck.files: sim.set_kb, sim.set_l = ck['set_kb'].copy(), ck['set_l'].copy()
        if 'fa_ij' in ck.files: sim.fric_anchor = (int(ck['fa_n']), dict(zip(map(tuple, ck['fa_ij'].tolist()), ck['fa_v'].copy())), bool(ck['fa_fr'])); print('resume: friction memory of %d contacts restored' % len(ck['fa_ij']), flush=True)
        else: print('resume: the checkpoint holds no friction memory (made before S10 22 Dec): the contacts stick anew where they are', flush=True)
        ck.close(); print('resume: phase %s, k %d, %d stages done' % (phase, k0, state.stage_done), flush=True)
        if phase == 'done': sys.exit('%s is already finished' % out)
    else:
        rng = np.random.default_rng(g.seed)
        for y in sim.yarns: y.X[:, 2] += g.perturb*R*rng.standard_normal(len(y.X))
        if bar_flat is not None:          # the bar rows stay exactly flat (no perturbation)
            Q = np.vstack([y.X for y in sim.yarns]); Q[bar_flat[0]] = bar_flat[1][bar_flat[0]]; o = 0
            for y in sim.yarns: y.X = Q[o:o + len(y.X)].copy(); o += len(y.X)
    stage_csv = os.path.join(out, 'fold_stage_log.csv'); 
    def relax_stage(s):
        sv.relax(s, g.E, g.k_contact, maxiter=g.stage_iter, rounds=g.stage_rounds, step=sv.CONTACT_STEP)
        if YD.max_strain(s.yarns)[0] > YD.BREAK_STRAIN:          # the pull of the shell forced yarn past its limit: let go for a moment (measured 2026-12-05: 31.6 % -> 2.8 %). Rounds UNSOURCED
            ks, s.shell['ks'] = s.shell['ks'], 0.0
            sv.relax(s, g.E, g.k_contact, maxiter=g.maxiter, rounds=2, step=sv.CONTACT_STEP); s.shell['ks'] = ks
    def on_stage(s, rec):
        e = sv.energy_parts(sim, g.k_contact, g.E); dv = sv.shell_deviation(sim); rec.update(E=e['total'], E_shell=e['shell'], shell_rms_over_R=(dv['rms']/R if dv else None))
        new = not os.path.exists(stage_csv)
        with open(stage_csv, 'a', newline='') as fh:
            w = csv.writer(fh); new and w.writerow(['stage', 't', 'frozen', 'newly_frozen', 'dmin_min_over_2R', 'conservation_err', 'E', 'E_shell', 'shell_rms_over_R', 'seconds'])
            w.writerow([s, rec['t'], rec['frozen'], rec['newly_frozen'], '' if rec['dmin_min'] is None else rec['dmin_min']/(2*R), rec['conservation_err'], rec['E'], rec['E_shell'], rec['shell_rms_over_R'], rec['seconds']])
        print('stage %d/%d (fold %.2f, %d sub-steps): %d cells frozen (+%d), closest axes %.3f x 2R, largest yarn strain %.2f %%, E %.6g, shell rms %.3f R, %.0f s' % (s, g.stages, rec['t'], rec['substeps'], rec['frozen'], rec['newly_frozen'], (rec['dmin_min'] or 0)/(2*R), 100*rec['yarn_strain'], rec['E'], rec['shell_rms_over_R'] or 0, rec['seconds']), flush=True)
        print('   loop spacing: largest change %.1f %%, %.2f %% of pairs beyond the limit; yarns through each other so far: %d' % (100*sv.spacing_state(sim)[1], 100*sv.spacing_state(sim)[2], sim.crossings), flush=True)
        save_checkpoint(ck_path, sim, ctx, state, 'stage', s)
    stages = []
    if phase == 'stage' and not g.no_guide: stages = run_stages(ctx, state, g.stages, ks_stage, relax_stage, thresh, on_stage=on_stage, move=g.stage_move*R, t_max=t_max, strain_max=g.stage_strain_max)
    # ---- final relaxation
    sv.FIRE_MAXIT = 20000
    if g.final_solver and g.final_solver != sv.SOLVER: print('final relaxation: solver %s (stages ran with %s; --final-solver)' % (g.final_solver, sv.SOLVER), flush=True); sv.SOLVER = g.final_solver          # ghost 2026-12-18: e.g. L-BFGS stages, pn final rounds in one job
    if g.macro and ks_final == 0: sv.MACRO = True; print('final relaxation: large-scale bending modes on (curl is a slow mode; relax_job --macro)', flush=True)          # the hold is released here (shell_w 0); L-BFGS only
    ctx.apply(state.targets(t_max), t_max, ks_final, set_rest=(phase == 'stage'), set_kb0=(phase == 'stage'))
    if phase == 'final':
        with np.load(ck_path) as z: sim.kb0 = z['kb0'].copy()
    if (g.warp_kx or g.warp_ky) and phase == 'stage':          # a START for the final relaxation (as relax_job --warp-kx), after the flat rest state is set above; nothing holds it
        from relax_job import warp_sheet
        warp_sheet(sim, g.warp_kx, g.warp_ky); sim.fric_anchor = None; print('warp: sheet bent to kx %g, ky %g 1/mm before the final relaxation (friction anchors reset)' % (g.warp_kx, g.warp_ky), flush=True)
    co = None
    if g.corotate:          # rest curvature in the fabric's own frame (Bergou et al. 2008), updated before every round from the flat-frame kb0
        off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; ix = np.concatenate([np.arange(o + 1, o + len(y.X) - 1) for y, o in zip(sim.yarns, off)])
        co = (sv.corotation_neighbours(ctx.P0, ix), ctx.kb0_flat.copy()); sv.set_corot(sim, np.vstack([y.X for y in sim.yarns]), ctx.P0, co[1], co[0])
        print('corotation: the rest curvature turns with the fabric (64 nearest baseline vertices per vertex, updated every round)', flush=True)
    if g.table != 'off':          # yarn weight over a table (relax_solver.set_gravity); the face is the -z side of the build
        if (meta.get('structure') or {}).get('units') != 'mm' or not meta.get('ne'): sys.exit('--table needs a mm build with a yarn count')
        wN = YD.tex_of(meta['ne'])*1e-9*9.81; Z = np.vstack([y.X for y in sim.yarns])[:, 2]; sg = 1 if g.table == 'face' else -1
        sv.set_gravity(wN, (Z.min() - sim.R) if sg > 0 else (Z.max() + sim.R), sg)
        print('table: %s down, yarn weight %.3g N/mm (%.1f tex)' % (g.table, wN, YD.tex_of(meta['ne'])), flush=True)
    status = 'stages only'
    if not g.stages_only:
        save_checkpoint(ck_path, sim, ctx, state, 'final', k0 if phase == 'final' else 0)
        def on_round(k, E, dmax):
            print('outer round %d: E %.6g, largest rest-length change %.3g, largest yarn strain %.2f %%' % (k + 1, E, dmax, 100*YD.max_strain(sim.yarns)[0]) + ('' if not getattr(sim, 'last_its', None) else ', solver passes %s (c = hit maxiter, b = on the step bound)' % ' '.join('%d%s%s' % (n, 'c' if cap else '', 'b' if bd else '') for n, cap, bd in sim.last_its)) + ('' if getattr(sim, 'last_move', None) is None else ', largest move %.3g R' % (sim.last_move/sim.R)) + ', t %.0f s' % (time.time() - t_all) + ('' if (mb_ := sv.rss_mb()) is None else ', RSS %d MB' % mb_), flush=True); save_checkpoint(ck_path, sim, ctx, state, 'final', k + 1)          # t = wall seconds since this job started (S6: solver / hardware benchmark)
        nround = [k0 if phase == 'final' else 0]
        def relax_final(s):
            if co is not None: sv.set_corot(s, np.vstack([y.X for y in s.yarns]), ctx.P0, co[1], co[0])
            sv.relax(s, g.E, g.k_contact, maxiter=g.maxiter, step=sv.CONTACT_STEP); nround[0] += 1
            if nround[0] > g.settle_rounds and (g.yield_strain or a_creep): print('   plastic: strain beyond yield %.3f %% (set is capped at %.1f %%)' % (100*sv.permanent(s, g.yield_strain, a_creep, g.set_cap, bend=g.yield_bending), 100*g.set_cap), flush=True)
            elif nround[0] <= g.settle_rounds: print('   settling: no plastic set, no creep yet', flush=True)
            if co is not None: sv.set_corot(s, np.vstack([y.X for y in s.yarns]), ctx.P0, co[1], co[0])          # review 2026-12-10: kb0 in the frame of the END positions, so the logged energy, the checkpoint and stretch_test's reference agree with X (the next round recomputes the same)
        energy = lambda s: sv.energy_parts(s, g.k_contact, g.E)['total']
        if os.environ.get('AUX_SETTLE_STALL') == '1' and g.settle_rounds and (g.yield_strain or a_creep):          # ghost 2026-12-19 opt-in: the elastic settling ends when it STALLS (or at
            def on_settle(k):          # --settle-rounds, as before), so a faster solver does not skip the plastic set by settling before round N
                if nround[0] > g.settle_rounds: return False
                print('   settled elastically at round %d (stall rule): the plastic set starts now (instead of after round %d)' % (k + 1, g.settle_rounds), flush=True); nround[0] = g.settle_rounds; return True
            sim.on_settle = on_settle
        if os.environ.get('AUX_SETTLE_E') and g.settle_rounds and (g.yield_strain or a_creep):          # ghost 2026-12-19 DIAGNOSTIC (equal-energy comparisons): the plastic set starts once E <= AUX_SETTLE_E
            _or = on_round; eS = float(os.environ['AUX_SETTLE_E'])
            def on_round(k, E, dmax):
                _or(k, E, dmax)
                if nround[0] <= g.settle_rounds and E <= eS: print('   ghost diagnostic: E %.8g <= AUX_SETTLE_E: the plastic set starts now (round %d)' % (E, k + 1), flush=True); nround[0] = g.settle_rounds
        rs.run(sim, relax_final, energy, on_round, k0=(k0 if phase == 'final' else 0)); status = sim.state.value
    dmin_f = ctx.min_distance(); e1 = sv.energy_parts(sim, g.k_contact, g.E); dv = sv.shell_deviation(sim)
    after = measure_state(ctx.flatX, [y.X for y in sim.yarns], [y.l0 for y in sim.yarns], sh, ctx.cell, ctx.uniq)
    nx, ny = sh['nx'], sh['ny']; tM = np.full((ny*nx, 3), np.nan); tM[ctx.uniq] = ctx.tgt; ts, tw = spacings(tM.reshape(ny, nx, 3)); ec, ew = shell_strain_cells(sh, ctx.Fx, ctx.Fy)
    chk, cells = direction_check(before, after, dict(course=ts, wale=tw), ec, ew, g.sign)
    write_cells_csv(os.path.join(out, 'fold_cell_metrics.csv'), cells, nx, ny); json.dump(dict(schema=SCHEMA, sign=g.sign, gain=g.gain, eps=EPS, relations=chk, state=status), open(os.path.join(out, 'fold_check.json'), 'w'), indent=1, default=_jd)
    write_fraction_csv(os.path.join(out, 'fold_fraction.csv'), state, ctx.uniq, nx, dmin_f/(2*R), g.blocked_frac)
    strain = YD.strain_report(sim.yarns, g.tension, EA, rs.strain_at, mm=meta.get('structure', {}).get('units') == 'mm'); print(YD.strain_text(strain), flush=True)
    sp_chk = sv.spacing_report(sim, sp_layout, YD.MUNDEN_SPACING_BAND, sv.spacing_edge_pairs(ctx.P0, sh['W'], sh['C']), sv.spacing_pair_direction(ctx.P0, sh['W'], sh['C'])) if len(sp_layout[2]) else None          # interior median / edge p95 (review 2026-12-10)
    sp_loop = fstr.loop_spacing_report(ctx.flatX, [y.X for y in sim.yarns], loop_id, ncol_, YD.MUNDEN_SPACING_BAND) if loop_id is not None else None
    sp_cells = sp_chk; sp_chk = sp_loop or sp_cells          # the checks use loop centres; the cell grid only when the build has no loop identity
    sp = sv.spacing_state(sim); failures = YD.run_checks(strain['max_stretch'], strain['max_compression'], sp[1], g.spacing_tol if sv.SPACING is not None else 0, sim.crossings, g.stages_only or getattr(sim, 'last_converged', True), spacing_edge_p95=(sp_chk or {}).get('edge_p95'), spacing_wale_median=(sp_chk or {}).get('interior_wale_spacing_median'), spacing_course_median=(sp_chk or {}).get('interior_course_spacing_median'))
    if failures: print('FAILED CHECKS: ' + '; '.join(failures), flush=True)
    print('end: loop spacing largest change %.1f %%, %.2f %% of pairs beyond; yarns through each other: %d%s' % (100*sp[1], 100*sp[2], sim.crossings, '  INTERLOOPING CHANGED' if sim.crossings else ''), flush=True)
    sp_rep = sp_chk
    if sp_rep: print('end: loop spacing (no force) largest change %.1f %%, median %.1f %%, 95th %.1f %%, %.1f %% of pairs beyond the Munden band %.0f %% (plain wool, dry -> fully relaxed; a yardstick)' % (100*sp_rep['largest'], 100*sp_rep['median'], 100*sp_rep['p95'], 100*sp_rep['share_beyond_band'], 100*sp_rep['band']), flush=True)
    if sp_rep and sp_rep.get('edge_p95') is not None: print('end: loop spacing (%s), interior median: wale spacing %.1f %%, course spacing %.1f %% (Munden band %.0f %% each), edge rows / columns p95 %.1f %% (reported only; the cut-side criterion is the unravelled length, scripts/tools/measure_unravel.py)' % (sp_rep.get('method'), 100*(sp_rep.get('interior_wale_spacing_median') or 0), 100*(sp_rep.get('interior_course_spacing_median') or 0), 100*sp_rep['band'], 100*sp_rep['edge_p95']), flush=True)
    es = [np.linalg.norm(np.diff(y.X, axis=0), axis=1)/y.l0 - 1.0 for y in sim.yarns]; ew_ = np.concatenate([e[w] for e, w in zip(es, wale_cls)]); ec_ = np.concatenate([e[~w] for e, w in zip(es, wale_cls)])
    class_strain = dict(wale_mean=float(ew_.mean()) if len(ew_) else None, course_mean=float(ec_.mean()) if len(ec_) else None, n_wale=int(len(ew_)), n_course=int(len(ec_)))          # T3: how much of a locked-in prestrain is left at the end
    if lock: lock.update(kept_wale=class_strain['wale_mean']/lock['eps_wale'] if lock['eps_wale'] and class_strain['wale_mean'] is not None else None, kept_course=class_strain['course_mean']/lock['eps_course'] if lock['eps_course'] and class_strain['course_mean'] is not None else None)          # None when a piece has no segment of that class (review 2026-12-10)
    print('end strain by segment class: wale (legs) mean %+.4f %%, course (heads, sinker loops) mean %+.4f %%%s' % (100*(class_strain['wale_mean'] or 0), 100*(class_strain['course_mean'] or 0),
          '' if not lock else '; locked-in share kept: wale %s, course %s' % tuple('%.3f' % v if v is not None else '-' for v in (lock['kept_wale'], lock['kept_course']))), flush=True)
    extra = dict(bars=(None if not g.bar_ends else dict(ends=g.bar_ends, rows=g.bar_rows, rule='end rows held at their flat as-knit width and height, free along the pull (K 2026-12-14)')), state=status, lock=lock, class_strain=class_strain, ref_inplane=g.ref_inplane, contact_outer=(None if r_out is None else dict(radius_over_R=r_out/R, stiff_over_EA_R=g.outer_stiff_used, from_tension=not g.outer_stiff, pct=g.outer_pct, law=g.contact_law if g.outer_mu0 else 'linear', free_packing=g.outer_mu0, tpi=g.tpi, stiffness_rule=g.outer_k if not g.outer_stiff else 'given')), guide=guide, solver=g.solver, loop_shape=dict(tol=g.spacing_tol, largest_change=sp[1], share_beyond=sp[2], measured=sp_rep, measured_cells=sp_cells), interlooping=dict(crossings=sim.crossings, ok=sim.crossings == 0), material=dict(friction_frame=bool(g.corotate and g.friction_frame), bend_friction=g.bend_friction, yield_strain=g.yield_strain, creep_tau_h=g.creep_tau, hours=g.hours, strain_limit=g.strain_limit, capstan_slip=g.capstan_slip), preclear=preclear, yarn_strain=strain, settings=dict(stage_move=g.stage_move, stages=g.stages, blocked_frac=g.blocked_frac, stage_iter=g.stage_iter, stage_rounds=g.stage_rounds, stage_shell_w=g.stage_shell_w, shell_w=g.shell_w, sign=g.sign, gain=g.gain, ref_scale=g.ref_scale,
                 shell_frame=not g.no_shell_frame, E=g.E, mu=g.mu, k_contact=g.k_contact, outer=g.outer, maxiter=g.maxiter, perturb=g.perturb, curl=g.curl, tension_cN=g.tension, loop_grade=g.loop_grade),
                 end=dict(e1, min_dist_over_2R=float(sv.min_axis_distance(sim)/(2*R))), shell_rms_over_R=(dv['rms']/R if dv else None), seconds=round(time.time() - t_all, 1), start=dict(e0))
    s = summary_dict(state, dmin_f/(2*R), g.blocked_frac, stages, R, extra); json.dump(s, open(os.path.join(out, 'fold_summary.json'), 'w'), indent=1, default=_jd)
    sv.write_yarns(out, sim)          # relaxed_axis.csv / relaxed_l0.csv = the courses (every tool reads these); selvedge turn yarns, if any, in relaxed_turns*.csv
    try:          # K's cut-side criterion (task 77, 2026-12-11): unravelled side length in loop lengths, REPORTED (K's ~1 loop is an estimate, not a pass/fail limit)
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); import measure_unravel as _mu
        _u = _mu.stats(out); s['unravel'] = {k: ({kk: vv for kk, vv in v.items() if kk != 'u'} if isinstance(v, dict) else v) for k, v in _u.items()}
        json.dump(s, open(os.path.join(out, 'fold_summary.json'), 'w'), indent=1, default=_jd)
        print('end: unravelled at the cut sides (loop lengths of %.2f mm): strict (persistent interlooping) median %.2f, mean %.2f, 90th %.2f, max %.2f; loose (touches any course) max %.2f'
              % (_u['loop_mm'], _u['strict']['median'], _u['strict']['mean'], _u['strict']['p90'], _u['strict']['max'], _u['loose']['max']), flush=True)
    except Exception as ex: print('end: unravel measure not computed: %r' % (ex,), flush=True)
    from build_knit import write_obj; write_obj(os.path.join(out, 'relaxed_tube.obj'), [y.X for y in sim.yarns], R, g.sides, 'progressive fold of %s' % os.path.basename(os.path.abspath(out)), flatten_core=(YD.core_ratio(meta) or 0.0)*R or None)          # 2026-12-13 (K): the soft layer shown pressed at contacts
    sd = json.load(open(os.path.join(out, 'state.json'))); sd['summary'] = dict(start=e0, end=e1, method='shell_fold', fold_summary='fold_summary.json', checks=dict(ok=not failures, failures=failures)); sd['state'] = 'failed' if failures or status not in ('settled', 'stages only') else 'settled'; json.dump(sd, open(os.path.join(out, 'state.json.tmp'), 'w'), indent=1); os.replace(os.path.join(out, 'state.json.tmp'), os.path.join(out, 'state.json'))
    if not g.stages_only: save_checkpoint(ck_path, sim, ctx, state, 'done', g.outer)
    print('fold done (%s): %d of %d cells frozen, minimum fraction %.2f, %d cells still blocked at the end; checks in fold_check.json' % (status, state.frozen.sum(), ctx.nc, state.frac.min(), int((dmin_f < thresh).sum())), flush=True)
    sys.exit(0 if status in ('settled', 'stages only') and not failures else 2)

def main():
    if '--aggregate' not in sys.argv: st.refuse_if_busy(sys.argv)          # one solver job at a time (the aggregate pass only reads files)
    g = parse(sys.argv[1:])
    if g.aggregate: return aggregate(g.aggregate)
    if not g.run or not g.out: sys.exit('--run and --out are required (or --aggregate DIR ...)')
    if not 0.0 < g.blocked_frac <= 1.0: sys.exit('--blocked-frac must be in (0, 1]')
    if g.stages < 1: sys.exit('--stages must be >= 1')
    if g.creep_tau and g.hours <= 0: sys.exit('creep needs --hours > 0')
    if not 0.0 < g.fold_to <= 1.0: sys.exit('--fold-to must be in (0, 1]')
    if g.no_guide and g.rules: sys.exit('--no-guide and --rules exclude each other (the rules choose a fold fraction)')
    s = json.load(open(os.path.join(g.run, 'settings.json'))); shp = os.path.join(g.run, 'shell.npz')
    if not os.path.isfile(os.path.join(g.run, 'metrics.json')) or not os.path.isfile(shp): sys.exit('%s is not a finished shell run (metrics.json and shell.npz needed)' % g.run)
    marker = os.path.join(g.out, 'fold_source.json')
    if g.resume and os.path.exists(marker):          # a resumed fold keeps its settings: silently different limits or rules would give a mixed run
        old = json.load(open(marker)).get('args', {})
        ci = bool(old.get('corot_inside', False))          # a resume keeps the fold's OWN scheme (folds started before 2026-12-12 have no key: lagged turn)
        if ci != bool(g.corot_inside): print('resume: the fold was made %s the in-energy corotation: kept that way' % ('with' if ci else 'without (lagged turn)'), flush=True)
        g.corot_inside = ci
        if 'corotate' not in old and g.corotate: print('resume: a run from before the corotating rest curvature (2026-12-09): kept on the fixed frame', flush=True); g.corotate = False
        if 'contact_law' not in old and g.contact_law != 'linear': print('resume: a run from before the Neckar contact law (2026-12-08): kept on the linear law', flush=True); g.contact_law = 'linear'
        if 'tpi' not in old: g.tpi = 0.0
        if 'outer_k' not in old: g.outer_k = 'tension'          # folds before 2026-12-09 used the tension rule
        if 'capstan_slip' not in old: g.capstan_slip = True          # runs before 2026-12-09 had the capstan transfer on
        if 'friction_frame' not in old: old['friction_frame'] = False          # runs before 2026-12-10 09:00 had global friction anchors: kept (never switched mid-run); an explicit --friction-frame then refuses
        keys = ('contact_law', 'tpi', 'outer_k', 'stages', 'blocked_frac', 'stage_iter', 'stage_rounds', 'stage_shell_w', 'shell_w', 'sign', 'gain', 'ref_scale', 'rules_weight', 'yield_strain', 'creep_tau', 'hours', 'strain_limit', 'set_cap', 'spacing_tol', 'solver', 'fire_stage_steps', 'fold_to', 'outer', 'maxiter', 'no_preclear', 'settle_rounds', 'contact_outer', 'outer_pct', 'outer_stiff', 'edges', 'stage_strain_max', 'warp_kx', 'warp_ky', 'corotate', 'table', 'bend_scale', 'yield_bending', 'capstan_slip', 'ref_inplane', 'lock_wale_cN', 'lock_course_cN', 'bend_friction', 'friction_frame', 'E', 'mu', 'no_guide')          # E: 2026-12-11 (default 500 -> 1122.5 MPa); mu: S10 (default 0.5 -> 0.2 -> 0.5: a resume mixed two frictions silently)
        took = [k for k in keys if k in old and k not in GIVEN and old[k] != getattr(g, k, None)]          # caveat 22: not on the command line -> the run's own value (no refusal)
        if old.get('rules') and 'rules' not in GIVEN and not g.rules:          # review 2026-12-10: rules_weight was adopted but the rules file was not
            if os.path.isfile(old['rules']): took.append('rules')
            else: sys.exit('--resume: the run used --rules %s, which is not found here; give --rules with that model' % old['rules'])
        for k in took: setattr(g, k, old[k])
        if took: print('resume: settings taken from the run (not given on the command line): %s' % ', '.join('%s=%r' % (k, old[k]) for k in took), flush=True)
        diff = [k for k in ('contact_law', 'tpi', 'outer_k','stages', 'blocked_frac', 'stage_iter', 'stage_rounds', 'stage_shell_w', 'shell_w', 'sign', 'gain', 'ref_scale', 'rules', 'rules_weight', 'yield_strain', 'creep_tau', 'hours', 'strain_limit', 'set_cap', 'spacing_tol', 'fold_to', 'outer', 'maxiter', 'no_preclear', 'settle_rounds', 'contact_outer', 'outer_pct', 'outer_stiff', 'edges', 'stage_strain_max', 'warp_kx', 'warp_ky', 'corotate', 'table', 'bend_scale', 'yield_bending', 'capstan_slip', 'E', 'no_guide') if k in old and old[k] != getattr(g, k) and k != 'rules']
        if 'bend_friction' not in old: old['bend_friction'] = 0.0          # runs before 2026-12-10 had none
        diff += [k for k in ('ref_inplane', 'lock_wale_cN', 'lock_course_cN', 'bend_friction', 'friction_frame') if old.get(k) != getattr(g, k)]          # 2026-12-09: absent in older runs = None = off
        if bool(old.get('rules')) != bool(g.rules): diff.append('rules')
        sw = [k for k in ('solver', 'fire_stage_steps') if k in old and old[k] != getattr(g, k)]          # 2026-12-16 (K: FIRE only): a solver switch on resume changes the minimiser, not the energy; logged
        if sw: print('resume: solver switched: %s' % ', '.join('%s %r -> %r' % (k, old[k], getattr(g, k)) for k in sw), flush=True)
        if 'mu' in old and old['mu'] != g.mu: print('resume: FRICTION SWITCHED by --mu: %r -> %r (friction sensitivity; fold_source.json keeps %r, so give --mu again on every later resume)' % (old['mu'], g.mu, old['mu']), flush=True)          # only an explicit --mu gets here: an omitted one was taken from the run above
        if diff: sys.exit('--resume with other settings than the run was started with: %s' % ', '.join(diff))
    if os.path.exists(marker):
        if not g.resume and not g.build_only and any(os.path.exists(os.path.join(g.out, f)) for f in ('fold_checkpoint.npz', 'relaxed_axis.csv')): sys.exit('%s already holds a fold; never overwritten (use --resume to continue it)' % g.out)
    else:
        if g.resume: sys.exit('--resume: %s holds no fold to resume' % g.out)
        if g.in_model:
            if not all(os.path.exists(os.path.join(g.out, f)) for f in ('meta.json', 'fab_axis.csv')): sys.exit('--in-model: %s holds no built model' % g.out)
            if any(os.path.exists(os.path.join(g.out, f)) for f in ('relaxed_axis.csv', 'fold_checkpoint.npz')): sys.exit('--in-model: %s already holds a relaxed fabric; never overwritten' % g.out)
        else:
            if os.path.exists(g.out) and set(os.listdir(g.out)) - {'job.log', 'job.json', 'relax.log', 'shell_settings.json', 'shellrun'}: sys.exit(          # 2026-12-10: + the Kaggle shellfold job's inputs (shell_settings.json, shellrun/) and its relax.log; never results
                '%s exists and is not empty; never overwritten' % g.out)          # job.log / job.json: written by the web page before the job starts (this exit was a bare name before 2026-12-08, so it never ran)
            st.build(g.run, g.out, s, g.ne, g.tpi)          # build_knit: Neckar free diameter at this twist (0 = placeholder TWIST_MULT)
    sh = st.load_shell(shp); meta = json.load(open(os.path.join(g.out, 'meta.json'))); st.check_match(meta, sh)
    if not g.build_only and not g.linear_path and not g.no_guide:          # task 52: the shell's own equilibria as the fold path (one extra shell solve, cached in the output folder)
        pth = shell_path(g.run, sh, g.out); sh['path'] = (pth['fractions'], pth['sheets'])
    if not os.path.exists(os.path.join(g.out, 'shell.npz')): shutil.copy2(shp, os.path.join(g.out, 'shell.npz'))
    if g.rules and not os.path.exists(os.path.join(g.out, 'rules_model.json')): shutil.copy2(g.rules, os.path.join(g.out, 'rules_model.json'))          # travels to Kaggle with the folder
    if not g.resume: json.dump(dict(source_run=os.path.abspath(g.run), settings=s, args={k: v for k, v in vars(g).items() if k not in ('aggregate',)}, t=time.strftime('%Y-%m-%dT%H:%M:%S')), open(marker, 'w'), indent=1, default=str)
    if g.build_only: print('build only: %s ready (mesh and shell match)' % g.out); return
    run_fold(g, g.out, sh, meta)

if __name__ == '__main__':
    main()
