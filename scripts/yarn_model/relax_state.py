#!/usr/bin/env python3
"""relax_state.py - data structures and state machine for the baseline -> dynamic relaxation transition.
Reads a build_knit.py result folder (fab_axis.csv, meta.json). Writes state.json (atomic) beside it. Solvers are injected, not built in.

Sourced models this layout is meant for:
  * rod bending + twist energy: Bergou, Wardetzky, Robinson, Audoly, Grinspun (2008) "Discrete Elastic Rods", ACM Trans. Graphics 27(3).
  * frictional slip over a curved contact: capstan (Euler-Eytelwein) relation, T_high / T_low <= exp(mu * phi); standard mechanics. The same stick test and length-conserving
    redistribution between adjacent elements, sliding toward the greater force, is Shiryaev et al. 2018, Lubricants 6, 33, Eqs. 20-23 (p. 5) and p. 8 (found in the literature review of 2026-11-25).
    Known limit (same review): the elastic solve has no tangential contact force, so at equilibrium a contact carries nearly equal tension on both sides and this test rarely fires; Shiryaev ties the
    contact nodes during the elastic step (Eq. 53), Cirio et al. use persistent sliding contacts.
  UNSOURCED numerical choices: wrap-angle window k = 3 vertices (wrap_angle), contact reach 1.15 x 2R and the coarse 4-vertex crossing cell (build_contacts), slip cap 20 % of a segment per pass
UNSOURCED, supplied by the user, no defaults: mu, EA, EI, GJ, contact stiffness. release() refuses to start while any is None.
Slip is carried by REST LENGTH transfer between adjacent segments at a contact node, not by renumbering vertices; vertex count and
connectivity never change, so the solver mesh stays valid.
"""
import enum, json, os, time
from dataclasses import dataclass, field
import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree

class S(enum.Enum):
    LOADED = 'loaded'            # baseline read and discretised, constraints still on
    ARMED = 'armed'              # reference configuration and material parameters set, waiting for the trigger
    RELEASED = 'released'        # trigger received, rigid locks dropped, contact set built
    RELAXING = 'relaxing'        # outer loop: positions at fixed rest lengths, then slip, repeat
    SETTLED = 'settled'
    FAILED = 'failed'
    CANCELLED = 'cancelled'
ALLOWED = {S.LOADED: {S.ARMED, S.CANCELLED}, S.ARMED: {S.RELEASED, S.CANCELLED}, S.RELEASED: {S.RELAXING, S.FAILED, S.CANCELLED},
           S.RELAXING: {S.RELAXING, S.SETTLED, S.FAILED, S.CANCELLED}, S.SETTLED: set(), S.FAILED: {S.ARMED}, S.CANCELLED: set()}

@dataclass
class Params:
    """All physical inputs. None = not supplied; nothing is assumed."""
    mu: float = None; EA: float = None; EI: float = None; GJ: float = None; k_contact: float = None
    rest_length_ratio: float = 1.0     # rest length = ratio * baseline length. 1.0 = baseline is length-relaxed. Modelling choice, not sourced.
    rest_curvature: float = 0.0        # unused: the stress-free curvature is the baseline curvature plus the curl bias (see relax_solver)
    curl: float = 0.0                  # stored out-of-plane curl, turning angle (rad) per vertex; front loops +, back loops -. NOT sourced: fit to a known fabric.
    curl_aniso: bool = False           # True: course-direction yarn curls opposite to wale-direction yarn (anticlastic, as in single-jersey edge curl)
    ref_smooth: float = 0.0            # smoothing length of the remembered (baseline) curvature along the yarn, x R; 0 = off. A loop is set around round needles and sinkers, so wiggles
                                       # shorter than the yarn (the unit-cell build's loop-head dips) are not part of the set shape (2026-12-07)
    ref_scale: float = 0.0             # stress-free curvature = ref_scale * baseline loop curvature (+ curl bias). 0 = straight yarn (latent-energy model), 1 = knitted shape
    ref_inplane: float = None          # 2026-12-09: set of the IN-PLANE part of the loop curvature (binormal along the flat build's normal z: the loop outline seen from the face);
                                       # ref_scale then acts on the out-of-plane part only (the interlooping crimp). None = one set for both (all runs before). relax_solver.baseline_curvature
    creep_tau: float = 0.0             # creep relaxation time (hours); 0 = no creep. NOT sourced: no single certified value exists for cotton yarn.
    hours: float = 0.0                 # simulated duration (hours); only used with creep
    tpi: float = 0.0                   # yarn twist, turns per inch (2026-11-27): a measurable yarn property; drives skew only together with twist_live (relax_solver twist drive)
    twist_dir: str = 'Z'               # Z or S twist (sign of the drive; which sign skews which way is NOT verified against a fabric yet)
    twist_live: float = 0.0            # share of the twist that still acts (0..1): a FOLD property, fitted; 0 = off. UNSOURCED
    slip_step_max: float = 0.2         # max fraction of a segment's rest length moved per outer iteration (numerical control)
    capstan_slip: bool = False          # the capstan rest-length transfer of migrate() after every outer round (Shiryaev 2018). It stands in for sliding at FIXED contact
                                       # nodes (Shiryaev pp. 5-6); with the solver's own Coulomb friction the vertices already slide through the crossings (as Cirio 2015 p. 3,
                                       # Crassous 2024 p. 1), so both together count the same slip twice (docs/research/R5_migration.md); the transfer moved ~1e-5 mm per round.
                                       # 2026-12-10: default False, as shell_fold and relax_job (each passes its own flag; relax_job turns it on for the slip extensions). Was True.
    outer_max: int = 200; tol_len: float = 1e-6; tol_energy: float = 1e-8
    stall_tol: float = 0.0; stall_rounds: int = 3; stall_move: float = 0.01   # early stop, 0 = off: relative energy change < stall_tol, rest-length change < tol_len and largest vertex move < stall_move x R, for stall_rounds rounds in a row. Numerical choice, not sourced.
    def missing(self): return [k for k in ('mu', 'EA', 'EI', 'GJ', 'k_contact') if getattr(self, k) is None]

@dataclass
class Yarn:
    course: int
    X: np.ndarray                      # (n,3) vertex positions
    l0: np.ndarray                     # (n-1,) rest length per segment (the migrating quantity)
    theta: np.ndarray                  # (n-1,) material-frame twist angle per segment (DER degree of freedom), 0 at start
    pinned: np.ndarray                 # (n,) bool, True while rigid locks are on
    s: np.ndarray = None               # (n,) +1 front (knit) / -1 back (purl) loop type of each vertex, from the matrix in meta.json

@dataclass
class Contact:
    ya: int; ia: int; yb: int; ib: int; dist: float      # vertex ia of yarn ya touches vertex ib of yarn yb
    phi_a: float = 0.0; phi_b: float = 0.0               # wrap angle (rad) of each yarn at the contact

@dataclass
class Sim:
    folder: str; R: float; yarns: list; params: Params
    state: S = S.LOADED; contacts: list = field(default_factory=list); history: list = field(default_factory=list)
    energy_log: list = field(default_factory=list)

    def __post_init__(self):          # radius for EA, EI (yarn_defaults.section_radius): Peirce's R on a Neckar free-diameter build, else R
        try: self.R_section = json.load(open(os.path.join(self.folder, 'meta.json'))).get('structure', {}).get('R_section') or self.R
        except (OSError, ValueError): self.R_section = self.R

    # ---- state machine
    def to(self, new, note=''):
        if new not in ALLOWED[self.state]: raise RuntimeError('illegal transition %s -> %s' % (self.state.value, new.value))
        self.state = new; self.history.append(dict(state=new.value, t=time.strftime('%Y-%m-%dT%H:%M:%S'), note=note)); self.save()
    def save(self):
        d = dict(state=self.state.value, history=self.history, params=self.params.__dict__, R=self.R, n_yarns=len(self.yarns),
                 n_vertices=int(sum(len(y.X) for y in self.yarns)), n_contacts=len(self.contacts), energy_log=self.energy_log[-50:])
        tmp = os.path.join(self.folder, 'state.json.tmp'); json.dump(d, open(tmp, 'w'), indent=1); os.replace(tmp, os.path.join(self.folder, 'state.json'))

def resample(P, ds):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0, s[-1], max(3, int(round(s[-1]/ds)) + 1))
    return np.c_[[np.interp(u, s, P[:, k]) for k in range(3)]].T

def load(folder, params, ds_over_R=1.0):
    meta = json.load(open(os.path.join(folder, 'meta.json'))); R = meta['R']
    A = np.loadtxt(os.path.join(folder, 'fab_axis.csv'), delimiter=',', skiprows=1)
    yarns = []; st = meta.get('structure', {}); M = meta.get('matrix')
    T = np.tile(np.array(M), (meta['tiles'], meta['tiles'])) if M and 'tiles' in meta and 'W' in st and 'C' in st else None
    for c in np.unique(A[:, 0]).astype(int):
        X = resample(A[A[:, 0] == c][:, 1:], ds_over_R*R)
        s = None
        if T is not None:       # legs (y up to the next course line) belong to stitch row c, heads above it to row c+1; column = x // W
            r = np.clip(c + (X[:, 1] > (c+1)*st['C']).astype(int), 0, len(T)-1); j = np.clip((X[:, 0]//st['W']).astype(int), 0, T.shape[1]-1)
            s = np.where(T[r, j] == 1, 1.0, -1.0)
        yarns.append(Yarn(c, X, np.linalg.norm(np.diff(X, axis=0), axis=1)*params.rest_length_ratio, np.zeros(len(X)-1), np.ones(len(X), bool), s))
    sim = Sim(folder, R, yarns, params); sim.history.append(dict(state='loaded', t=time.strftime('%Y-%m-%dT%H:%M:%S'), note=meta.get('id', ''))); sim.save()
    return sim

# ---- contacts and wrap angle
def wrap_angle(X, i, k=3):
    a, b = max(0, i-k), min(len(X)-1, i+k)
    t1, t2 = X[i]-X[a], X[b]-X[i]
    n1, n2 = np.linalg.norm(t1), np.linalg.norm(t2)
    return 0.0 if n1 < 1e-12 or n2 < 1e-12 else float(np.arccos(np.clip(t1 @ t2/(n1*n2), -1, 1)))

def build_contacts(sim, reach=1.15, skip_arc=3.0):
    """Vertex pairs of different yarns, or far apart on one yarn, closer than reach*2R. Local minima of distance only (one contact per crossing)."""
    P = np.vstack([y.X for y in sim.yarns]); yid = np.concatenate([[k]*len(y.X) for k, y in enumerate(sim.yarns)])
    idx = np.concatenate([np.arange(len(y.X)) for y in sim.yarns]); arc = np.concatenate([np.r_[0, np.cumsum(y.l0)] for y in sim.yarns])
    pairs = cKDTree(P).query_pairs(reach*2*sim.R, output_type='ndarray')
    p, q = pairs[:, 0], pairs[:, 1]; ok = ~((yid[p] == yid[q]) & (np.abs(arc[p] - arc[q]) < skip_arc*2*sim.R)); p, q = p[ok], q[ok]          # ghost 2026-12-18: vectorised (was a
    if not len(p): return []          # per-pair python loop); same rule: per coarse cell (key) the closest pair, the first one on ties, cells in order of first appearance
    v = P[p] - P[q]; d = np.sqrt(v[:, 0]*v[:, 0] + v[:, 1]*v[:, 1] + v[:, 2]*v[:, 2])          # summed x, y, z in order: bit-identical to np.linalg.norm of each row
    _, first, inv = np.unique(np.stack([yid[p], yid[q], idx[p]//4, idx[q]//4], 1), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)     # coarse cell: keep the closest pair per crossing
    o = np.lexsort((np.arange(len(d)), d, inv)); win = o[np.r_[True, inv[o][1:] != inv[o][:-1]]]; win = win[np.argsort(first[inv[win]], kind='stable')]
    a, b = p[win], q[win]; off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; n = np.diff(off)
    pa, pb = wrap_angles(P, off, n, yid[a], idx[a]), wrap_angles(P, off, n, yid[b], idx[b])
    return [Contact(int(ya), int(ia), int(yb), int(ib), float(dd), float(fa), float(fb)) for ya, ia, yb, ib, dd, fa, fb in zip(yid[a], idx[a], yid[b], idx[b], d[win], pa, pb)]

def wrap_angles(P, off, n, yy, ii, k=3):
    """wrap_angle for many vertices at once (stacked positions P, yarn offsets off and lengths n; yarn yy, vertex ii): same formula, summed
    x, y, z in order, so bit-identical to wrap_angle (ghost 2026-12-18)."""
    g = off[yy] + ii; ga = off[yy] + np.maximum(0, ii - k); gb = off[yy] + np.minimum(n[yy] - 1, ii + k)
    t1 = P[g] - P[ga]; t2 = P[gb] - P[g]; n1 = np.sqrt(t1[:, 0]*t1[:, 0] + t1[:, 1]*t1[:, 1] + t1[:, 2]*t1[:, 2]); n2 = np.sqrt(t2[:, 0]*t2[:, 0] + t2[:, 1]*t2[:, 1] + t2[:, 2]*t2[:, 2])
    dot = t1[:, 0]*t2[:, 0] + t1[:, 1]*t2[:, 1] + t1[:, 2]*t2[:, 2]; bad = (n1 < 1e-12) | (n2 < 1e-12)
    with np.errstate(divide='ignore', invalid='ignore'): ang = np.arccos(np.clip(dot/(n1*n2), -1, 1))
    return np.where(bad, 0.0, ang)

# ---- slip (capstan criterion, rest-length transfer)
LAW = None     # measured stretch law (build_law) or None = Hooke. Set by relax_job together with relax_solver.set_law.

def build_law(strain, force_N):
    """Piecewise-linear yarn stretch law from measured points (tensile test: strain as a fraction, force in N), through the origin and linear beyond the last point.
    Stored as the normalised tension tau = F/s0, s0 = first-point slope = EA, so that tension = EA x tau(strain) and a straight-line test gives Hooke exactly.
    Returns dict(K strain nodes, T tau at the nodes, S slopes, W integral of tau, EA). Raises ValueError for points that are not increasing in both strain and force."""
    e = [float(v) for v in strain]; f = [float(v) for v in force_N]
    if len(e) < 1 or len(e) != len(f): raise ValueError('stretch law needs at least one strain:force pair')
    if e[0] <= 0 or f[0] <= 0 or any(b <= a for a, b in zip(e, e[1:])) or any(b <= a for a, b in zip(f, f[1:])): raise ValueError('stretch law: strain and force must both be positive and strictly increasing')
    s0 = f[0]/e[0]; K = np.array([0.0] + e); T = np.array([0.0] + [v/s0 for v in f]); S = np.diff(T)/np.diff(K); S = np.r_[S, S[-1]]
    W = np.r_[0.0, np.cumsum(0.5*(T[1:] + T[:-1])*np.diff(K))]
    return dict(K=K, T=T, S=S, W=W, EA=s0)

def tau(eps):
    k = np.clip(np.searchsorted(LAW['K'], eps, side='right') - 1, 0, len(LAW['K']) - 1); return LAW['T'][k] + LAW['S'][k]*(eps - LAW['K'][k])

def strain_at(t):
    """Inverse of tau: the strain at normalised tension t (the feeder tension in N divided by EA)."""
    if LAW is None: return t
    k = np.clip(np.searchsorted(LAW['T'], t, side='right') - 1, 0, len(LAW['T']) - 1); return float(LAW['K'][k] + (t - LAW['T'][k])/LAW['S'][k])

def tension(l, l0, EA):
    """Yarn tension from the stretched length l and rest length l0. Hooke (EA x strain) unless a measured law is installed; the user supplies EA (or the law)."""
    eps = l/l0 - 1.0; return EA*(eps if LAW is None else tau(eps))

def slip_at_node(la, l0a, lb, l0b, EA, mu, phi, step_max):
    """Segments a|b meet at a contact node. Returns delta moved from b's rest length to a's (negative = other way); 0 if the contact holds."""
    Ta, Tb = tension(la, l0a, EA), tension(lb, l0b, EA)
    hi_is_a = Ta >= Tb; Thi, Tlo = (Ta, Tb) if hi_is_a else (Tb, Ta)
    ratio = np.exp(mu*phi)
    if Thi <= max(Tlo, 0.0)*ratio + 1e-12 or Thi <= 0: return 0.0            # holds: T_hi <= T_lo * exp(mu phi)
    src_l0, dst_l0 = (l0b, l0a) if hi_is_a else (l0a, l0b)                    # material flows toward the HIGH-tension side
    cap = step_max*src_l0
    def gap(dl):                                                              # T_hi(dl) - ratio*max(T_lo(dl),0)
        a0, b0 = (l0a + dl, l0b - dl) if hi_is_a else (l0a - dl, l0b + dl)
        Ta2, Tb2 = tension(la, a0, EA), tension(lb, b0, EA); Thi2, Tlo2 = (Ta2, Tb2) if hi_is_a else (Tb2, Ta2)
        return Thi2 - ratio*max(Tlo2, 0.0)
    dl = cap if gap(cap) > 0 else brentq(gap, 0.0, cap)
    return dl if hi_is_a else -dl

def migrate(sim, stats=None):
    """One slip pass over all contacts. Returns max |rest-length change|. Contacts are interior vertices of a yarn: segment ia-1 | ia.
    Optional, both off unless set by relax_job: sim.slip_ext (slip_ext.SlipExt: load-dependent slip limit and persistent drive) replaces slip_at_node; `stats` (dict n, total, max) collects the number of slips,
    the sum and the largest |transfer| for the diagnostics. With neither set this is exactly the old function."""
    mx = 0.0; p = sim.params; ext = getattr(sim, 'slip_ext', None); k = getattr(sim, 'round_index', 0)
    for c in sim.contacts:
        Fn = ext.normal_force(c.dist) if ext is not None else 0.0
        for yi, i, phi in ((c.ya, c.ia, c.phi_a), (c.yb, c.ib, c.phi_b)):
            y = sim.yarns[yi]
            if i < 1 or i > len(y.l0)-1: continue
            la, lb = np.linalg.norm(y.X[i]-y.X[i-1]), np.linalg.norm(y.X[i+1]-y.X[i])
            d = slip_at_node(la, y.l0[i-1], lb, y.l0[i], p.EA, p.mu, phi, p.slip_step_max) if ext is None else ext.slip(yi, i, la, y.l0[i-1], lb, y.l0[i], p.EA, p.mu, phi, p.slip_step_max, tension, Fn, k)
            if d:
                y.l0[i-1] += d; y.l0[i] -= d; mx = max(mx, abs(d))
                if stats is not None: stats['n'] += 1; stats['total'] += abs(d); stats['max'] = max(stats['max'], abs(d))
    return mx

# ---- the trigger
def release(sim):
    sim.to(S.ARMED) if sim.state == S.LOADED else None
    miss = sim.params.missing()
    if miss: raise ValueError('parameters not supplied (no defaults are assumed): %s' % ', '.join(miss))
    for y in sim.yarns: y.pinned[:] = False                                   # rigid locks dropped
    sim.contacts = build_contacts(sim); sim.to(S.RELEASED, '%d contacts' % len(sim.contacts))

AA_M = int(os.environ.get('AUX_AA', '0') or 0)          # ghost 2026-12-19 (opt-in, default 0 = off): Anderson acceleration of the outer round map, memory m
AA_CAP = float(os.environ.get('AUX_AA_CAP', '0.25'))    # largest extrapolation of any coordinate beyond the round's own result, x R (contact skin 0.29 R)
AA_START = int(os.environ.get('AUX_AA_START', '0'))     # first round (k) at which the acceleration may act
AA_ADAPT = os.environ.get('AUX_AA_ADAPT', '') == '1'          # ghost 2026-12-19: adaptive cap (trust radius): x0.5 after an energy rise, x1.5 (up to AA_CAP) after an accepted accelerated round
AA_BEAT = int(os.environ.get('AUX_AA_BEAT', '0') or 0)          # ghost 2026-12-19: > 0 = an accelerated round must lower E at least as much as the last plain round, else restart and run this many plain rounds (near an instability the plain creep accelerates; AA, a root finder, would hover at the unstable equilibrium)
AA_GMAX = float(os.environ.get('AUX_AA_GMAX', '0') or 0)          # ghost 2026-12-19: > 0 = skip the jump (history kept) when sum|gamma| exceeds it (an ill-conditioned extrapolation; a crude form of Scieur, d'Aspremont & Bach 2016's regularisation)
AA_GROW = float(os.environ.get('AUX_AA_GROW', '0') or 0)          # ghost 2026-12-19: > 0 = restart when the round's own displacement |g(x) - x| grew by more than this factor over the last round's (the map turned expansive, e.g. a snap: plain rounds carry it through)
AA_TOL = float(os.environ.get('AUX_AA_TOL', '0'))       # relative energy rise tolerated after an accelerated round before the history restarts (lagged friction / corotation wobble ~1e-7)
class Anderson:
    """Anderson acceleration (Walker & Ni 2011, SIAM J. Numer. Anal. 49(4) 1715, type II, no damping) of the fixed-point map x -> g(x) = one outer round
    (friction anchors dragged from x, corotation, converged solve). The tail of a relaxation is this map creeping ~eps per round; AA extrapolates over the
    last m rounds. Fixed points are those of the plain map. Safeguards (ghost choices, UNSOURCED numerics): the extrapolation beyond g(x) is capped per
    coordinate (AA_CAP x R, inside the contact skin, no pass-through possible); an energy rise after an accelerated round restarts the history
    (Peng et al. 2018, ACM TOG 37(4) 42: fall back to the plain step when the merit rises)."""
    def __init__(self, m): self.m = m; self.G = []; self.F = []
    def reset(self): self.G.clear(); self.F.clear()
    def step(self, x_in, x_out):
        g = np.asarray(x_out, float).ravel(); f = g - np.asarray(x_in, float).ravel(); self.G.append(g.copy()); self.F.append(f)
        if len(self.F) > self.m + 1: self.G.pop(0); self.F.pop(0)
        if len(self.F) < 2: return None, 0.0
        dF = np.stack([b - a for a, b in zip(self.F[:-1], self.F[1:])], 1); dG = np.stack([b - a for a, b in zip(self.G[:-1], self.G[1:])], 1)
        gam = np.linalg.lstsq(dF, f, rcond=1e-10)[0]; return g - dG @ gam, float(np.abs(gam).sum())

def own_move(X_now, X_prev):
    """Largest move of any vertex between two rounds once the best rigid motion (Kabsch 1976) is taken out. S10 22 Dec: a free piece can drift and spin without changing shape (seed m3: 109 deg over 4400 rounds, 0.028 R
    per round at its rim), and the stall rule asks for less than 0.01 R, so such a piece never counted as settled. Shape changes are measured as before; only the stop test uses this."""
    a, b = X_prev - X_prev.mean(0), X_now - X_now.mean(0); U, _, Vt = np.linalg.svd(a.T @ b); d = np.sign(np.linalg.det(U @ Vt)); Q = (U*[1.0, 1.0, d]) @ Vt
    return float(np.abs(b - a @ Q).max())

def run(sim, relax_fn, energy_fn, on_round=None, k0=0):
    """relax_fn(sim) -> None minimises positions at fixed l0 (e.g. L-BFGS-B on the DER + contact energy); energy_fn(sim) -> float."""
    p = sim.params; sim.to(S.RELAXING, 'outer loop start'); E_prev = None; X_prev = None; calm = 0; strict = 0
    aa = Anderson(AA_M) if AA_M > 0 else None; jumped = False; n_rej = 0; capf = 1.0; dE_pl = None; cool = 0; f_last = None          # ghost 2026-12-19 opt-in AUX_AA (capf: adaptive cap factor; dE_pl: last plain round's energy drop)
    for k in range(k0, p.outer_max):
        X_in = np.vstack([y.X for y in sim.yarns]) if aa is not None else None
        relax_fn(sim); X_now = np.vstack([y.X for y in sim.yarns])            # positions only change inside relax_fn
        dx = min(float(np.abs(X_now - X_prev).max()), own_move(X_now, X_prev)) if X_prev is not None and X_prev.shape == X_now.shape else None; X_prev = X_now; sim.last_move = dx = (float(np.abs(X_now - X_in).max()) if aa is not None and X_in.shape == X_now.shape else dx)          # ghost 2026-12-19: with AUX_AA the move test uses the solve's own displacement (the extrapolation is not creep); ghost 2026-12-18: logged by the drivers (the stall rule's move test)
        sim.round_index = k; sim.contacts = build_contacts(sim); dmax = migrate(sim, getattr(sim, 'slip_stats', None)) if getattr(p, 'capstan_slip', True) else 0.0; E = energy_fn(sim); sim.energy_log.append(dict(iter=k, E=E, max_dl0=dmax, max_dx=dx)); on_round and on_round(k, E, dmax)
        if not np.isfinite(E): return sim.to(S.FAILED, 'non-finite energy')
        if os.environ.get('AUX_STOP_E') and E <= float(os.environ['AUX_STOP_E']): return sim.to(S.SETTLED, 'ghost diagnostic stop: E %.8g <= AUX_STOP_E' % E)          # ghost 2026-12-18: equal-energy comparisons only (default off)
        strict = strict + 1 if (dmax < p.tol_len and E_prev is not None and abs(E - E_prev) < p.tol_energy*max(1.0, abs(E))) else 0          # ghost 2026-12-18: for stall_rounds
        if not p.creep_tau and strict >= max(1, p.stall_rounds) and getattr(sim, 'on_settle', None) and sim.on_settle(k): strict = calm = 0; aa and aa.reset(); E_prev = E; continue          # ghost 2026-12-19 opt-in: the driver starts its next phase instead of stopping
        if not p.creep_tau and strict >= max(1, p.stall_rounds): return sim.to(S.SETTLED, 'iter %d' % k)          # rounds in a row (one quiet round of a wobbling energy stopped a garter moving 0.034 R / round)
        calm = calm + 1 if (p.stall_tol > 0 and E_prev is not None and dx is not None and abs(E - E_prev) < p.stall_tol*max(abs(E), 1e-30) and dmax < p.tol_len and dx < p.stall_move*sim.R) else 0
        if not p.creep_tau and calm >= p.stall_rounds and getattr(sim, 'on_settle', None) and sim.on_settle(k): strict = calm = 0; aa and aa.reset(); E_prev = E; continue
        if not p.creep_tau and calm >= p.stall_rounds: return sim.to(S.SETTLED, 'stalled at iter %d (not strict convergence): energy change < %g, rest-length change < %g, movement < %g R, for %d rounds' % (k, p.stall_tol, p.tol_len, p.stall_move, calm))
        if aa is not None and k >= AA_START:          # ghost 2026-12-19: the next round starts from the Anderson point instead of X_now
            f_now = float(np.abs(X_now - X_in).max()) if X_in.shape == X_now.shape else None
            if X_in.shape != X_now.shape or dmax > 0 or not getattr(sim, 'last_converged', True): aa.reset(); jumped = False          # other vertex set, rest lengths changed, or a box-limited (unconverged) round: not the creep map
            elif jumped and AA_BEAT and E_prev is not None and dE_pl is not None and (E_prev - E) < dE_pl and E <= E_prev + AA_TOL*abs(E_prev):
                aa.reset(); jumped = False; n_rej += 1; cool = AA_BEAT; capf = max(capf*0.5, 0.01) if AA_ADAPT else capf
                print('   aa: accelerated round lowered E by %.3g < last plain round %.3g: history restarted, %d plain rounds (%d)' % (E_prev - E, dE_pl, cool, n_rej), flush=True)
            elif AA_GROW and f_last is not None and float(np.abs(X_now - X_in).max()) > AA_GROW*f_last:
                f_last = float(np.abs(X_now - X_in).max()); aa.reset(); jumped = False; cool = max(cool, 3); print('   aa: own displacement grew to %.3g R (> %.2f x the last): history restarted, 3 plain rounds' % (f_last/sim.R, AA_GROW), flush=True)
            elif cool > 0: cool -= 1; aa.reset(); jumped = False; dE_pl = (E_prev - E) if E_prev is not None else None
            elif jumped and E_prev is not None and E > E_prev + AA_TOL*abs(E_prev): aa.reset(); jumped = False; n_rej += 1; cool = AA_BEAT; capf = max(capf*0.5, 0.01) if AA_ADAPT else capf; print('   aa: energy rose after an accelerated round (%.8g -> %.8g): history restarted (%d)' % (E_prev, E, n_rej), flush=True)
            else:
                if jumped and AA_ADAPT: capf = min(1.0, capf*1.5)          # the last accelerated round lowered the energy
                if not jumped and E_prev is not None: dE_pl = E_prev - E          # this round was a plain one
                xa, gs = aa.step(X_in, X_now); jumped = False
                if xa is not None and AA_GMAX and gs > AA_GMAX: xa = None          # ill-conditioned: no jump this round, history kept
                if xa is not None:
                    c = xa.reshape(X_now.shape) - X_now; cm = float(np.abs(c).max()); cap = AA_CAP*capf*sim.R
                    if cm > cap: c *= cap/cm
                    if cm > 0:
                        Xa = X_now + c; o = 0
                        for y in sim.yarns: y.X = Xa[o:o+len(y.X)].copy(); o += len(y.X)
                        jumped = True; print('   aa: m %d, extrapolation %.4g R%s, sum|gamma| %.3g' % (len(aa.F) - 1, min(cm, cap)/sim.R, ' (capped from %.3g R)' % (cm/sim.R) if cm > cap else '', gs), flush=True)
            f_last = f_now
        E_prev = E; sim.to(S.RELAXING, 'iter %d E %.6g dl0 %.3g' % (k, E, dmax))
    if p.creep_tau: return sim.to(S.SETTLED, 'time horizon %g h reached' % p.hours)      # with creep the run is a fixed time, not a convergence test
    sim.to(S.FAILED, 'outer_max reached without settling')