#!/usr/bin/env python3
"""relax_solver.py - quasi-static relaxation of the yarn polylines held in a relax_state.Sim.
GHOST H 21 Dec (AUDIT A04) - WHAT _energy ACTUALLY CONTAINS (the older description below lists only the first three terms):
  stretch (Hooke or a measured law) + strain-limit penalty (off in pulls) + loop-spacing wall (off by default) | bending (Bergou 2008 discrete
  curvature; rest curvature kb0, corotated INSIDE the energy when COROT_INSIDE; production kb0 = 0: ref_scale 0, no bending yield) + bend-radius
  limit + bending friction (opt-in) | contact: stiff core kc/2 max(0, 2 CORE R - d)^2 between VERTEX pairs (CORE = sqrt(packing / 0.8), Neckar) +
  soft outer phase (Sperl 2022 sec. 6.3; Neckar compression law, k_out = E_c / (2 r_out), El Messiry 2023) | lagged Coulomb friction (mu 0.5,
  smoothed over 0.01 R; Li et al. 2020 incremental potential) | knitted-edge ties (tension only) | shell hold (guide stages only) | gravity /
  table (off) | twist drive (off). Production solver: pn (pn_solver.py, projected Newton), not L-BFGS-B.
Energy (positions x, rest lengths l0 held fixed inside one solve; slip changes l0 between solves, see relax_state.migrate):
  E = E_stretch + E_bend + E_contact
  E_stretch = sum_i EA/2 (l_i - l0_i)^2 / l0_i                         Hookean axial law (unsourced assumption, EA user-supplied)
  E_bend    = sum_i EI/(2 lbar_i) |kb_i - kb0_i|^2, kb_i = 2 e_{i-1} x e_i / (|e_{i-1}||e_i| + e_{i-1}.e_i), lbar_i = (l0_{i-1}+l0_i)/2
              (discrete curvature binormal and energy of Bergou, Wardetzky, Robinson, Audoly, Grinspun 2008, Discrete Elastic Rods)
  E_contact = sum_pairs kc/2 max(0, 2R - |x_p - x_q|)^2                 penalty, vertex-vertex, no tangential friction. Form is a numerical
              device, not sourced; kc is user-supplied.
Stress-free (reference) curvature, taken once from the first state seen (before any perturbation):
  kb0 = ref_scale * (curvature of the baseline loops) + curl bias
  ref_scale = 0 (DEFAULT, the latent-energy model): the stress-free yarn is straight, so the tightly packed baseline loops start heavily pre-stressed and store
              high bending energy; releasing it drives buckling and folding. Measured side effect (R-unit test, 3x3 fabric): with no other drive the fabric
              rolls up strongly and keeps creeping (z-range 4.7 R -> 25..35 R, energy still falling after 3000+ L-BFGS iterations); it can also unravel loops.
  ref_scale = 1: the yarn is stress-free in its knitted loop shape; the baseline has zero bending energy and nothing moves unless a curl bias is added.
  0 < ref_scale < 1: partial memory of the loop shape; the response was smooth in the same test (z-range 4.6 R -> 6.6 R at 0.6 and -> 8.5 R at 0.3, 7200 iterations).
  All values are modelling choices, not sourced: calibrate against a known fabric.
Curl bias (curl > 0): a turning angle per vertex (rad) bending the yarn out of the fabric plane, toward +z for front (digit 1) loops and -z for back (digit 2) loops.
  curl_aniso: the sign also flips between wale-direction yarn and course-direction yarn (anticlastic, as single-jersey edge curl: Niu, Dion, Kamien, PNAS 2025).
  A same-sign bias asks the sheet to dome, which needs in-plane stretch; in tests it stalled at a local minimum with most of the stored energy left.
Creep: between solves, rest lengths l0 and reference curvatures kb0 drift toward the current state, x += a (x_now - x), a = 1 - exp(-dt/tau)
  (a single-time-constant Maxwell element). Cotton yarn creep is really a spread of times, so this is a simplification; tau is user-supplied.
Shell hold (optional, sim.shell set by relax_job.py --shell): E_shell = ks/2 sum_cells n_c |mean position of the vertices in the cell - shell target|^2, one cell per stitch (W x C).
  The target is the folded shape from shell_sim.py (Niu et al. 2025). Only the cell mean is held, so loop shape, contact and slip inside a cell stay free. ks is a numerical
  choice (relax_job --shell-w x EA/R). Use ref_scale = 1 with it: with the straight-yarn reference the loops open and fight the hold.
Twist is NOT in this energy: for an isotropic circular section with free ends and no torque source the twist angles can always be set to
minimise the twist energy to zero, so the term would add nothing. Gradients by JAX reverse-mode autodiff (exact), solver scipy L-BFGS-B.
Section properties of a solid circular rod of radius R and effective modulus E: EA = E pi R^2, EI = E pi R^4 / 4 (standard).
"""
import os, hashlib
import numpy as np
import jax, jax.numpy as jnp
from scipy.optimize import minimize, Bounds
from scipy.spatial import cKDTree
jax.config.update('jax_enable_x64', True)

STRETCH_SCALE = 1.0      # multiplies EA only (axial stiffness) so stretch and bending stiffness can be chosen independently, as Sperl et al. 2022 Sec 6.2 do. 1 = solid rod.
BEND_SCALE = 1.0         # multiplies EI only. A spun yarn bends far more easily than a solid rod of its tensile modulus: measured bending/tensile stiffness ratio 0.249/79 = 0.0032 for a 16/2 acrylic spun yarn (Ding et al., arXiv 2307.12360), and Sperl et al. 2022 fit k_b over 1e-3..10 x the solid-rod value. Not measured for cotton Ne 10.
EA_FIXED = None          # measured axial stiffness (N), set by relax_job --ea or from the first point of --stretch-law. None = solid rod of modulus E times STRETCH_SCALE.
EI_FIXED = None          # measured bending stiffness (N mm^2), set by relax_job --ei. None = solid rod of modulus E times BEND_SCALE.
LAW = None               # measured stretch law (dict from relax_state.build_law) or None for Hooke. Read when the energy is traced: call set_law() after changing it.
def section(E, R):
    EA = EA_FIXED if EA_FIXED is not None else STRETCH_SCALE*E*np.pi*R**2
    EI = EI_FIXED if EI_FIXED is not None else BEND_SCALE*E*np.pi*R**4/4.0
    return EA, EI                                                                                          # EA, EI

def bend_stiffness(sim, E):
    """EA and EI of the yarn. EI is also multiplied by sim.bend_scale (1 unless the straightening factor is on: see relax_job --straight)."""
    EA, EI = section(E, getattr(sim, 'R_section', sim.R)); return EA, EI*getattr(sim, 'bend_scale', 1.0)          # R_section: Peirce's R on a Neckar build

# ---------------------------------------------------------------- twist drive (2026-11-27, K: torque from the yarn twist TPI, for skewing / spirality)
# Twist itself is not a degree of freedom here (see the module note: a round yarn with free ends sheds its twist). What makes a twisted yarn skew a knit is twist LOCKED in by friction at
# the interlacings; its torque turns the plane of each loop. Modelled (our choice, UNSOURCED as a model) as a preferred TORSION tau0 of the yarn axis, acting where the axis is curved:
#   E_tor = 1/2 GJ sum_edges w (tau - tau0)^2 l,   tau = signed turn of the curvature binormal across the edge / edge length,   w = |kb_a|^2 |kb_b|^2 / (|kb_a|^2 |kb_b|^2 + TOR_EPS^4)
#   tau0 = live x 2 pi TPI / 25.4 (rad/mm) x (+1 Z twist, -1 S twist; WHICH sign gives which skew direction is NOT verified against a fabric yet)
#   GJ = TORSION_SCALE x G pi R^4 / 2 with G = E / 3 (incompressible isotropic solid; UNSOURCED for a spun yarn)
# live (0..1) is the share of the twist that still acts (steaming and relaxation history): a FOLD property, fitted, not measured. TPI = 0 or live = 0: the term is absent (results unchanged).
TORSION_SCALE = 1.0       # multiplies GJ only (as BEND_SCALE does for EI). UNSOURCED
TOR_EPS = 0.02            # curvature gate (turning angle per vertex, rad): below it the binormal, hence the torsion, is undefined and the term fades out. UNSOURCED numerical choice

def twist_args(sim, tri, E):
    """() when the twist drive is off, else (tq, GJ, tau0) for _energy: tq = pairs of consecutive bending triplets on the same yarn (one per interior edge)."""
    p = sim.params; tpi = float(getattr(p, 'tpi', 0.0) or 0.0); live = float(getattr(p, 'twist_live', 0.0) or 0.0)
    if tpi == 0.0 or live == 0.0: return ()
    tq = np.array([(j, j + 1) for j in range(len(tri) - 1) if tri[j + 1][1] == tri[j][1] + 1 and tri[j + 1][0] == tri[j][1]], int)
    if len(tq) == 0: return ()
    sign = -1.0 if str(getattr(p, 'twist_dir', 'Z')).upper() == 'S' else 1.0
    GJ = TORSION_SCALE*(E/3.0)*np.pi*getattr(sim, 'R_section', sim.R)**4/2.0
    return tq, GJ, sign*live*2.0*np.pi*tpi/25.4

def _torsion(X, tri, kb, tq, tau0):
    """(sum of w (tau - tau0)^2 l, per-edge tau, w): discrete torsion between consecutive curvature binormals (see the twist-drive note)."""
    ka = kb[tq[:, 0]]; kz = kb[tq[:, 1]]; t = X[tri[tq[:, 1], 1]] - X[tri[tq[:, 0], 1]]; lt = jnp.sqrt(jnp.sum(t*t, 1) + 1e-30); th = t/lt[:, None]
    na2 = jnp.sum(ka*ka, 1); nz2 = jnp.sum(kz*kz, 1); ok = na2*nz2 > 1e-24
    s = jnp.where(ok, jnp.sum(jnp.cross(ka, kz)*th, 1), 0.0); c = jnp.where(ok, jnp.sum(ka*kz, 1), 1.0)          # safe inputs: no NaN gradient where the binormal vanishes
    tau = jnp.arctan2(s, c)/lt; w = na2*nz2/(na2*nz2 + TOR_EPS**4)
    return jnp.sum(w*(tau - tau0)**2*lt), tau, w

STRAIN_LIMIT = None      # axial STRETCH beyond which the yarn is much stiffer (None = off); call set_limit(). The drivers pass yarn_defaults.BREAK_STRAIN
STRAIN_STIFF = 100.0     # extra axial stiffness beyond the limit, x EA (numerical penalty, UNSOURCED)
BEND_MIN = None          # smallest bend radius of the yarn axis (model length units; None = off); call set_bend_min(). Geometry, not a fitted value: an axis bent tighter than the yarn's
                         # own radius R would put the fibres on the inside of the bend through each other (and the drawn tube folds over itself, K 2026-12-07: 'crimped fold')
BEND_STIFF = 100.0       # extra bending stiffness beyond that curvature, x EI (numerical penalty like STRAIN_STIFF, UNSOURCED)
SPACING = None           # loop-shape limit: (cell of every vertex, vertices per cell, neighbour pairs, built distance, tolerance, stiffness); set_spacing()
COROT_INSIDE = True       # 2026-12-12 (K: "fix the mismatch and run fire"): the corotated rest curvature is part of the energy (option a of the 2026-12-10 FIRE parity diagnosis).
                          # Before, kb0 was turned between solves and frozen during one (lagged): FIRE, which converges inside a solve, then jumped up ~+0.02 per round at the
                          # re-turn while L-BFGS (stopped at its cap) did not, so the two solvers did not minimise the same function. False = the old lagged scheme (resumes of
                          # runs started before this change keep it).

COROT_BLEND = tuple(float(v) for v in os.environ['AUX_COROT_BLEND'].split(',')) if os.environ.get('AUX_COROT_BLEND') else None
# ghost 2026-12-16, opt-in (None = before): (d0, d1) of det(Hn + cof Hn). A corotation neighbourhood folded onto itself across a crease reaches the
# det <= 1e-9 switch, where the rest curvature JUMPS between the polar-rotated and the lagged value, and set_corot re-lags it every round: measured
# on the converged Anas accordion (mu 0) +0.1 % bend energy per round from ONE such row of 5906 (stall rule unreachable, line searches fail).
# With (d0, d1) the hand-over is a smoothstep across the band and only rows with det >= d1 are re-lagged. A healthy thin neighbourhood has
# det ~ 0.1; d1 = 1e-2 is an UNSOURCED numerical choice.

def _polar_fwd_iter(H):
    """Rotation factor R of the polar decomposition H = R S of each 3 x 3 matrix: Newton iteration with determinant scaling (Higham 1986, SIAM J. Sci. Stat. Comput. 7, 1160),
    R <- (g R + R^-T / g)/2, g = |det R|^(-1/3), R^-T = cofactor / det; run until no entry moves more than 1e-13 (at most 30 steps; quadratic convergence, ~6-8 steps here)."""
    def step(R):
        r0, r1, r2 = R[:, 0], R[:, 1], R[:, 2]
        c0 = jnp.cross(r1, r2); c1 = jnp.cross(r2, r0); c2 = jnp.cross(r0, r1)          # rows of the cofactor matrix
        det = jnp.sum(r0*c0, 1); g = jnp.abs(det)**(-1.0/3.0)
        return 0.5*(g[:, None, None]*R + jnp.stack([c0, c1, c2], 1)/(det*g)[:, None, None])
    def cond(c): return (c[2] < 30) & (c[1] > 1e-13)
    def body(c):
        R1 = step(c[0]); return R1, jnp.max(jnp.abs(R1 - c[0])), c[2] + 1
    R0 = H/(jnp.sqrt(jnp.sum(H*H, (1, 2)))[:, None, None] + 1e-300)
    return jax.lax.while_loop(cond, body, (R0, jnp.asarray(1.0, H.dtype), 0))[0]

@jax.custom_vjp
def _polar(H):
    """Polar rotation of each 3 x 3 H (equal to the Kabsch rotation, frame_rotations, whenever det H > 0). Used instead of an SVD inside the energy because the SVD's derivative
    divides by DIFFERENCES of singular values (infinite for a neighbourhood with two equal in-plane spreads) while the polar factor's divides by their SUMS."""
    return _polar_fwd_iter(H)

def _polar_f(H):
    R = _polar_fwd_iter(H); return R, (R, H)

def _polar_b(res, G):
    """Closed-form derivative of the polar factor (implicit differentiation of H = R S, S symmetric): with M = R^T G and w the axial vector of skew(M), the cotangent of H is
    2 R [z]x with (tr S I - S) z = w (from S [z]x + [z]x S = [(tr S I - S) z]x for symmetric S). One 3 x 3 solve per vertex instead of back-propagating the iteration."""
    R, H = res; S = jnp.einsum('nji,njk->nik', R, H); S = 0.5*(S + jnp.swapaxes(S, 1, 2))
    M = jnp.einsum('nji,njk->nik', R, G); K = 0.5*(M - jnp.swapaxes(M, 1, 2))
    w = jnp.stack([K[:, 2, 1], K[:, 0, 2], K[:, 1, 0]], 1)
    T = jnp.trace(S, axis1=1, axis2=2)[:, None, None]*jnp.eye(3) - S
    t0, t1, t2 = T[:, 0], T[:, 1], T[:, 2]; c0 = jnp.cross(t1, t2); c1 = jnp.cross(t2, t0); c2 = jnp.cross(t0, t1)          # T symmetric: T^-1 = cofactor / det (rows c0, c1, c2)
    z = (c0*w[:, :1] + c1*w[:, 1:2] + c2*w[:, 2:])/jnp.sum(t0*c0, 1)[:, None]
    Z = jnp.stack([jnp.stack([0*z[:, 0], -z[:, 2], z[:, 1]], 1), jnp.stack([z[:, 2], 0*z[:, 0], -z[:, 0]], 1), jnp.stack([-z[:, 1], z[:, 0], 0*z[:, 0]], 1)], 1)
    return (2.0*jnp.einsum('nij,njk->nik', R, Z),)

_polar.defvjp(_polar_f, _polar_b)

def _cof(H):
    """Cofactor matrix of each 3 x 3 H (rows h1 x h2, h2 x h0, h0 x h1) = det(H) H^-T; for H = U diag(s) V^T it is U diag(s2 s3, s1 s3, s1 s2) V^T."""
    return jnp.stack([jnp.cross(H[:, 1], H[:, 2]), jnp.cross(H[:, 2], H[:, 0]), jnp.cross(H[:, 0], H[:, 1])], 1)

def _corot_inside(X, A, nb, kbf, kb0_lag):
    """kb0 = Q(X) kbf with Q the PROPER best rotation (Kabsch, as corotate_kb0) of each vertex's baseline neighbourhood (A: centred baseline positions, nb: their indices)
    to the current positions, but differentiable so the bending forces include the turn of the frame. H = sum_k a_k b_k^T = A^T X[nb] (A is centred, so B's mean drops out).
    Q = polar(Hn + cof(Hn))^T with Hn = H / |H|_F (review 2026-12-12): with the signed SVD Hn = U diag(s1, s2, s3) V^T (U, V proper rotations, s3 < 0 when the
    neighbourhood is turned inside out) the sum is U diag(s1 + s2 s3, s2 + s1 s3, s3 + s1 s2) V^T, whose polar factor is U V^T = the Kabsch rotation whenever the
    three entries are positive: for every det H > 0 (identical to polar(H)) and for an inverted thin neighbourhood (|s3| small), where polar(H) alone would be a
    REFLECTION and jump at det H = 0. In a 4 % clamped test sheet 3 of 70 neighbourhoods inverted during the solve. Rows where even the sum has det <= 1e-9 (a
    strongly inverted 3-D neighbourhood) keep kb0_lag, the curvature turned by the Kabsch rotation at the start of the solve."""
    H = jnp.einsum('nki,nkj->nij', A, X[nb]); Hn = H/(jnp.sqrt(jnp.sum(H*H, (1, 2)))[:, None, None] + 1e-300); Ht = Hn + _cof(Hn)
    det = jnp.sum(Ht[:, 0]*jnp.cross(Ht[:, 1], Ht[:, 2]), 1); ok = det > (1e-9 if COROT_BLEND is None else COROT_BLEND[0])
    R = _polar(jnp.where(ok[:, None, None], Ht, jnp.eye(3)))          # the identity where not ok: no NaN enters the gradient through the unused branch
    if COROT_BLEND is not None:          # ghost 2026-12-16: continuous hand-over to the lagged curvature across det in [d0, d1] (smoothstep), so the energy has no jump at the switch
        w = jnp.clip((det - COROT_BLEND[0])/(COROT_BLEND[1] - COROT_BLEND[0]), 0.0, 1.0); s = (w*w*(3.0 - 2.0*w))[:, None]
        return s*jnp.where(ok[:, None], jnp.einsum('nji,nj->ni', R, kbf), kb0_lag) + (1.0 - s)*kb0_lag
    return jnp.where(ok[:, None], jnp.einsum('nji,nj->ni', R, kbf), kb0_lag)

def set_corot(sim, X, P0, kbf, nb):
    """The drivers' corotation step: sim.kb0 = the rest curvature turned with the fabric at positions X (as before), and the reference kept on sim so relax() passes it into the
    energy (corot_args) when COROT_INSIDE. kbf, nb: rows of the CURRENT interior vertices (interior_index order)."""
    key = tuple(_digest(t) for t in (X, P0, kbf, nb)); last = getattr(sim, '_corot_last', None)          # ghost 2026-12-18: the drivers call this at the end of a round and again at the
    if last is not None and last[0] == key and getattr(sim, 'kb0', None) is not None and _digest(sim.kb0) == last[1]:          # start of the next with the same positions; the step is
        sim.corot_in = (P0, np.asarray(nb), np.asarray(kbf, float)); return          # idempotent (same X -> same rotations, the blend keeps the same rows), so the repeat is skipped (exact)
    Q = frame_rotations_chunked(X, P0, nb); new = np.einsum('nij,nj->ni', Q, kbf) if len(Q) else np.zeros((0, 3))          # = corotate_chunked (rows do not depend on the batch); Q kept for friction_args
    if COROT_BLEND is not None and getattr(sim, 'kb0', None) is not None and np.shape(sim.kb0) == new.shape:          # ghost 2026-12-16: re-lag only fully healthy rows
        Xa = np.asarray(X); nba = np.asarray(nb); A = P0[nba] - P0[nba].mean(1, keepdims=True); H = np.einsum('nki,nkj->nij', A, Xa[nba]); Hn = H/(np.sqrt((H*H).sum((1, 2)))[:, None, None] + 1e-300)
        Ht = Hn + np.stack([np.cross(Hn[:, 1], Hn[:, 2]), np.cross(Hn[:, 2], Hn[:, 0]), np.cross(Hn[:, 0], Hn[:, 1])], 1); det = np.einsum('ni,ni->n', Ht[:, 0], np.cross(Ht[:, 1], Ht[:, 2]))
        new = np.where((det >= COROT_BLEND[1])[:, None], new, np.asarray(sim.kb0))          # rows in or below the blend band keep their last healthy lag (no jump between rounds)
    sim.kb0 = new; sim.corot_in = (P0, np.asarray(nb), np.asarray(kbf, float)); sim._corot_last = (key, _digest(sim.kb0)); sim._rot_last = (key[0], P0, sim.corot_in[1], Q)

def _dot3(a, b):
    """Row-wise dot product of (n, 3) arrays, summed in order x, y, z: bit-identical to numpy's 1-D a @ b and sqrt of it to np.linalg.norm
    for 3-vectors (einsum is not: it differs in the last bit for ~20 % of rows; checked on a relaxed garter, 2026-12-18)."""
    return a[:, 0]*b[:, 0] + a[:, 1]*b[:, 1] + a[:, 2]*b[:, 2]

def _digest(a):
    """Content hash of an array (dtype, shape, bytes): set_corot's repeat check."""
    a = np.ascontiguousarray(np.asarray(a)); return hashlib.blake2b(a.tobytes(), digest_size=16, person=(str(a.dtype) + str(a.shape))[:16].encode()).digest()

def corot_args(sim):
    """(A, nb, kbf) for _energy's cr, or None (no corotation, or COROT_INSIDE off). Rows must match sim.kb0 (checked)."""
    c = getattr(sim, 'corot_in', None)
    if c is None or not COROT_INSIDE: return None
    P0, nb, kbf = c
    if len(kbf) != len(sim.kb0): raise ValueError('corot_in rows (%d) do not match kb0 (%d): call set_corot after the yarns changed' % (len(kbf), len(sim.kb0)))
    if len(kbf) == 0: return None
    if not np.any(kbf): return None          # GHOST H 20 Dec (exact): a zero rest curvature turns to zero (R 0 = 0), so the in-energy corotation adds nothing to the
                                             # energy or its derivatives; production (ref_scale 0, no bending yield) has kbf = 0 for the whole run
    c = getattr(sim, '_corot_A', None)          # ghost 2026-12-18: A depends only on the baseline P0 and the neighbour rows nb (fixed for a run): built once, not every pass
    if c is None or c[0] is not P0 or c[1] is not nb: c = (P0, nb, P0[nb] - P0[nb].mean(1, keepdims=True)); sim._corot_A = c
    return (c[2], nb, kbf)

def _energy(x, l0, seg, tri, lbar, kb0, pairs, pmask, EA, EI, kc, R2, cell, tgt, cnt, ks, tq=None, GJ=0.0, tau0=0.0, fr=None, bfr=None, cr=None, wv=None):
    X = x.reshape(-1, 3)
    if cr is not None: kb0 = _corot_inside(X, *cr, kb0)          # 2026-12-12 (K: "fix the mismatch"): rest curvature turned with the fabric INSIDE the energy (see corot_args)
    e = X[seg[:, 1]] - X[seg[:, 0]]; l = jnp.sqrt(jnp.sum(e*e, 1) + 1e-30)
    if LAW is None: Es = 0.5*EA*jnp.sum((l - l0)**2/l0)
    else:       # measured piecewise-linear law: force = EA x tau(strain), energy = EA l0 W(strain), W the integral of tau. A linear law (tau = strain, W = strain^2/2) is exactly the line above.
        K, T, S, W = (jnp.asarray(LAW[k]) for k in ('K', 'T', 'S', 'W')); eps = (l - l0)/l0
        k = jnp.clip(jnp.searchsorted(K, eps, side='right') - 1, 0, K.shape[0] - 1); d = eps - K[k]
        Es = EA*jnp.sum(l0*(W[k] + T[k]*d + 0.5*S[k]*d*d))
    if STRAIN_LIMIT is not None: Es = Es + 0.5*EA*STRAIN_STIFF*jnp.sum(l0*jnp.maximum(0.0, (l - l0)/l0 - STRAIN_LIMIT)**2)
    if SPACING is not None:       # jnp.sign(kc): left out of the stretch / bend / shell splits of energy_parts (they pass kc = 0)
        sc, sn, pr, d0, tol, ksp = SPACING; m = jax.ops.segment_sum(X, sc, num_segments=len(sn))/sn[:, None]
        r = jnp.sqrt(jnp.sum((m[pr[:, 0]] - m[pr[:, 1]])**2, 1) + 1e-30)/d0 - 1.0
        Es = Es + jnp.sign(kc)*0.5*ksp*jnp.sum(d0*jnp.maximum(0.0, jnp.abs(r) - tol)**2)
    e1 = X[tri[:, 1]] - X[tri[:, 0]]; e2 = X[tri[:, 2]] - X[tri[:, 1]]
    n1 = jnp.sqrt(jnp.sum(e1*e1, 1) + 1e-30); n2 = jnp.sqrt(jnp.sum(e2*e2, 1) + 1e-30)
    kb = 2.0*jnp.cross(e1, e2)/(n1*n2 + jnp.sum(e1*e2, 1) + 1e-12)[:, None]
    kd = kb - kb0; Eb = 0.5*EI*jnp.sum(jnp.sum(kd*kd, 1)/lbar)
    if bfr is not None:          # bending friction (set_bend_friction): work of the fibres' frictional couple M_c against a change of the turning vector from its stick anchor
        KA, wM, beps = bfr; dk = kb - KA; Eb = Eb + jnp.sum(wM*(jnp.sqrt(jnp.sum(dk*dk, 1) + beps*beps) - beps))
    if BEND_MIN is not None: Eb = Eb + 0.5*EI*BEND_STIFF*jnp.sum(lbar*jnp.maximum(0.0, jnp.sqrt(jnp.sum(kb*kb, 1) + 1e-30)/lbar - 1.0/BEND_MIN)**2)          # curvature |kb|/lbar
    d = jnp.sqrt(jnp.sum((X[pairs[:, 0]] - X[pairs[:, 1]])**2, 1) + 1e-30)
    Ec = 0.5*kc*jnp.sum(pmask*jnp.maximum(0.0, CORE*R2 - d)**2)          # stiff core: axes 2 CORE R apart
    if OUTER is not None:          # soft outer contact phase (Sperl et al. 2022, Sec. 6.3): bulky yarn touches out to 2 r_out; jnp.sign(kc) keeps it out of the stretch / bend / shell splits
        if wv is None: wv = 0.5*(jax.ops.segment_sum(l0, seg[:, 0], num_segments=X.shape[0]) + jax.ops.segment_sum(l0, seg[:, 1], num_segments=X.shape[0]))          # (tile_sim gives wv: its segment list holds one image only, the other images weighed nothing) yarn length per vertex: the pair sum is Sperl's double integral over the two yarns, so the force no longer grows with the number of vertex pairs
        Ec = Ec + jnp.sign(kc)*OUTER[1]*jnp.sum(pmask*wv[pairs[:, 0]]*wv[pairs[:, 1]]*outer_law(d, jnp)[0])
    mean = jax.ops.segment_sum(X, cell, num_segments=tgt.shape[0])/cnt[:, None]          # mean position of the vertices in each stitch cell
    Esh = 0.5*ks*jnp.sum(cnt*jnp.sum((mean - tgt)**2, 1))                                  # hold on the shell fold (ks = 0 when no shell)
    if fr is not None:          # Coulomb friction, lagged (see friction_args): work against sliding away from each contact's stick anchor
        Af, nrm, muFn, eps = fr; u = (X[pairs[:, 0]] - X[pairs[:, 1]]) - Af; ut = u - jnp.sum(u*nrm, 1)[:, None]*nrm
        if FRICTION_LAW == 'ipc':          # ghost 2026-12-16: IPC's C1 smoothing (Li et al. 2020, eqs. 13-14): force mu Fn f1(m), f1 = 2m/eps - m^2/eps^2 below eps, 1 beyond
            m = jnp.sqrt(jnp.sum(ut*ut, 1) + 1e-30*eps*eps); y = jnp.minimum(m, eps)
            Es = Es + jnp.sum(muFn*jnp.where(m < eps, y*y/eps - y**3/(3.0*eps*eps), m - eps/3.0))
        else: Es = Es + jnp.sum(muFn*(jnp.sqrt(jnp.sum(ut*ut, 1) + eps*eps) - eps))
    if TIES is not None:          # knitted edges (set_ties): yarn joining two vertices, tension only (a yarn link can go slack but not push)
        dt = jnp.sqrt(jnp.sum((X[TIES[0]] - X[TIES[1]])**2, 1) + 1e-30); Es = Es + 0.5*EA*jnp.sum(jnp.maximum(0.0, dt - TIES[2])**2/TIES[2])
    if GRAVITY is not None:          # yarn weight over a table (set_gravity); jnp.sign(kc) as OUTER: in the total, out of the stretch / bend / shell splits
        wv = 0.5*(jax.ops.segment_sum(l0, seg[:, 0], num_segments=X.shape[0]) + jax.ops.segment_sum(l0, seg[:, 1], num_segments=X.shape[0]))          # yarn length per vertex
        w, z0, sg = GRAVITY; z = sg*X[:, 2]          # sg = +1: weight toward -z, table below; -1: weight toward +z, table above
        Esh = Esh + jnp.sign(kc)*(w*jnp.sum(wv*z) + 0.5*kc*jnp.sum(jnp.maximum(0.0, sg*z0 + 0.5*R2 - z)**2))
    if tq is None: return Es + Eb + Ec + Esh          # twist drive off: exactly the energy used before 2026-11-27
    return Es + Eb + Ec + Esh + 0.5*GJ*_torsion(X, tri, kb, tq, tau0)[0]
_vg = jax.jit(jax.value_and_grad(_energy))
BAR_FIXED = None   # session 2 (K's bar idea): coordinate mask held in EVERY relax call that passes no mask of its own (shell_fold --bar-ends: the end rows held flat by rigid bars)
MACRO = False   # relax_job --macro: give the optimiser the three soft large-scale bending modes as variables of their own (see _warp and relax)
def _warp(k3, X, c):
    """Smooth large-scale map of the fabric, parametrised by three numbers k3 = (kx, ky, t): bend into a cylinder along x (curvature kx, 1/length), then along y (ky), then add a twist z += t*(x-cx)*(y-cy).
    Identity for k3 = 0. Lengths along the mid-surface are kept; a vertex at height z above the centre plane moves with the factor (1 - z k). Written with sinc so that k = 0 is smooth for the gradient."""
    P = X
    for ax, k in ((0, k3[0]), (1, k3[1])):
        s = P[:, ax] - c[ax]; z = P[:, 2] - c[2]; a = k*s
        u = s*jnp.sinc(a/jnp.pi) - z*jnp.sin(a); w = 0.5*k*s*s*jnp.sinc(a/(2*jnp.pi))**2 + z*jnp.cos(a)
        P = jnp.stack([c[0] + u if ax == 0 else P[:, 0], c[1] + u if ax == 1 else P[:, 1], c[2] + w], axis=1)
    return jnp.stack([P[:, 0], P[:, 1], P[:, 2] + k3[2]*(P[:, 0] - c[0])*(P[:, 1] - c[1])], axis=1)
def _energy_macro(v, c, sc, *args):
    """Same energy, in the variables v = (q1, q2, q3, local positions): positions = _warp(q*sc, local). A change of variables (a bijection for every q), so the minimum is the same; it only lets the optimiser reach the soft bending modes directly."""
    return _energy(_warp(v[:3]*sc, v[3:].reshape(-1, 3), c).ravel(), *args)
_vgm = jax.jit(jax.value_and_grad(_energy_macro))
_ej = jax.jit(lambda *a, **k: _energy(*a, **k))          # S5 2026-12-17: energy_parts runs every round; eager _energy re-compiled _polar's while_loop each call and kept it (LLVM OOM after ~700 rounds)
def set_law(law):
    """Install a stretch law (None = Hooke) and rebuild the compiled energy: jax.jit reads module globals only when it first traces, so changing LAW without this has no effect."""
    global LAW, _vg
    global _vgm, _ej
    LAW = law; _vg = jax.jit(jax.value_and_grad(_energy)); _vgm = jax.jit(jax.value_and_grad(_energy_macro)); _ej = jax.jit(lambda *a, **k: _energy(*a, **k))
    _FIRE.clear()          # the FIRE functions trace _vg: rebuild them with the new law (review 2026-11-27)

CORE = 1.0               # stiff contact core radius, x R (axes never closer than 2 CORE R); call set_core(). 1.0 = the incompressible tube used before 2026-12-07. Measured cotton compresses:
                         # see yarn_defaults.CORE_R
def set_core(c):
    """Stiff core radius as a fraction of R (None or 0 = 1.0). Rebuilds the compiled energy."""
    global CORE
    CORE = float(c) if c else 1.0; set_law(LAW)

GRAVITY = None           # (yarn weight per length N/mm, table height z0, sign): set_gravity(); None = no weight, no table (all runs before 2026-12-09)
def set_gravity(w, z0=0.0, sign=1):
    """Yarn weight w (N per mm of yarn) pulling toward -z (sign +1) or +z (sign -1), and a frictionless table at z = z0 that the yarn axis may not pass
    closer than R (penalty kc, as contact). Curl is measured on a flat surface and the roll's own weight limits it (Ucar 2000, J. Text. Eng. 46: 118).
    w = 0 or None = off. Rebuilds the compiled energy."""
    global GRAVITY
    GRAVITY = (float(w), float(z0), float(sign)) if w else None; set_law(LAW)

TIES = None              # knitted edges: (i, j, L) global vertex pairs joined by yarn of rest length L, tension only; call set_ties(). None = free cut edges (before 2026-12-08)
def set_ties(t):
    """Install the edge ties (i, j, L arrays, or None) and rebuild the compiled energy. Indices are global vertex indices of pack(sim); cut_over keeps them (pieces keep vertices and order)."""
    global TIES
    TIES = None if t is None or not len(t[0]) else (jnp.asarray(t[0], dtype=jnp.int32), jnp.asarray(t[1], dtype=jnp.int32), jnp.asarray(t[2], dtype=float)); set_law(LAW)

def tie_strain_max(sim):
    """Largest strain of the edge ties (selvedge welds / ties, bind-off, cast-on): max(0, d/L - 1); 0.0 without ties. Ghost 2026-12-17: the ties are yarn,
    but the pull's break check (stretch_test.seg_strains) sees only yarn SEGMENTS, so a tie past the break strain would go unnoticed: logged per step."""
    if TIES is None: return 0.0
    X = np.vstack([y.X for y in sim.yarns]); i, j, L = (np.asarray(a) for a in TIES)
    if len(i) == 0 or max(int(i.max()), int(j.max())) >= len(X): return float('nan')          # ties no longer match the vertices (should not happen: cut_over keeps vertices)
    return float(max(0.0, (np.linalg.norm(X[i] - X[j], axis=1)/L - 1.0).max()))

def rss_mb():
    """Resident memory of this process in MB, or None where it cannot be read cheaply. Ghost 2026-12-17: S5's JIT leak crashed Kaggle runs after
    ~700 rounds with nothing in the log to warn; one number per outer round shows a leak hours before the crash. Linux (Kaggle): /proc/self/status
    VmRSS; elsewhere psutil if installed."""
    try:
        with open('/proc/self/status') as f:
            for line in f:
                if line.startswith('VmRSS:'): return int(line.split()[1])/1024.0
    except OSError: pass
    try:
        import psutil; return psutil.Process().memory_info().rss/2**20
    except Exception: return None

def knit_edges(sim, W):
    """The edges of a knitted sample, from the AS-BUILT positions (call before anything moves the yarn). Real samples do not end in free yarn: the yarn turns into the next course at the
    sides (selvedge), the last course is bound off and the first is cast on (Spencer, Knitting Technology; Cirio et al. 2015: 'the first and last row are stitched in a different way to avoid
    unraveling, while the beginning and end of a yarn are simply tied to the fabric'; Tajiri et al. 2024 bind the top and bottom loops with extra rods and find the boundary crucial for curl).
    Modelled as yarn links, tension only, stiffness EA (the same yarn):
      selvedge  course k and k+1 joined at alternating sides (k even: right ends, k odd: left ends), L = pi/2 x their distance (a half-circle turn; geometric assumption)
      bind-off  neighbouring loop heads of the top course (highest vertex in each x-bin of width W), L = their built distance
      cast-on   neighbouring sinker loops of the bottom course (lowest vertex in each x-bin centred on x = k W), L = their built distance
    With selvedge TURN yarns in the sim (selvedge_turns, --edges turns, S6 2026-12-17) the selvedge entries are instead two short welds per turn (course end -> turn start,
    turn end -> next course end; L = their built gap 2R), listed first in turn order (2 per course pair; bind-off and cast-on unchanged).
    Returns (i, j, L) as numpy arrays."""
    off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; I, J = [], []
    order = sorted((k for k in range(len(sim.yarns)) if sim.yarns[k].course >= 0), key=lambda k: sim.yarns[k].course)          # course yarns only (turn yarns have course < 0)
    turns = sorted((k for k in range(len(sim.yarns)) if -1000 < sim.yarns[k].course < 0), key=lambda k: -sim.yarns[k].course)
    X = np.vstack([y.X for y in sim.yarns])
    if turns:
        for t in turns:
            n = -sim.yarns[t].course - 1; a, b = order[n], order[n + 1]; ia, ib = (off[a + 1] - 1, off[b + 1] - 1) if n % 2 == 0 else (off[a], off[b])
            I += [ia, off[t + 1] - 1]; J += [off[t], ib]
        Ls = list(np.linalg.norm(X[I] - X[J], axis=1))
    else:
        for n, (a, b) in enumerate(zip(order, order[1:])):
            if n % 2 == 0: I.append(off[a + 1] - 1); J.append(off[b + 1] - 1)
            else: I.append(off[a]); J.append(off[b])
        Ls = list(np.pi/2*np.linalg.norm(X[I] - X[J], axis=1))
    if any(y.course <= -1000 for y in sim.yarns): i_, j_, L_ = edge_end_ties(sim, X); return np.array(I + list(i_)), np.array(J + list(j_)), np.array(Ls + list(L_))          # S10: bound with real yarn: no bind-off / cast-on ties
    for k, pick, shift in ((order[-1], np.argmax, 0.0), (order[0], np.argmin, 0.5)):
        P = sim.yarns[k].X; bins = np.maximum(np.floor(P[:, 0]/W + shift - 1e-6), 0).astype(int); pts = []          # the course end vertices at x = 0 and ncol W belong to the first / last loop, not to bins of their own
        for b in np.unique(bins):
            idx = np.flatnonzero(bins == b); pts.append(off[k] + idx[pick(P[idx, 1])])
        for u, v in zip(pts, pts[1:]): I.append(u); J.append(v); Ls.append(float(np.linalg.norm(X[u] - X[v])))
    return np.array(I), np.array(J), np.array(Ls)

def selvedge_turns(sim, core=1.0):
    """S6 (2026-12-17): the selvedge as REAL YARN. A flat-knitted (selvedged) fabric has no yarn ends at its sides: 'a selvedged edge is formed as the yarn rises up to the next
    course at either edge of the fabric' (Spencer 2001, Knitting Technology, sec. 5.17, p. 45); yarn-level models therefore use one continuous yarn (Kaldor et al. 2008, p. 3-4:
    the yarn 'doubles back and forms the next row'; Ding et al. 2023, arXiv:2307.12360, p. 11: 'we connect all loose ends of yarns ... to form a complete fabric solely composed of one continuous
    yarn', for jersey, garter, rib and seed). The knitted-edge TIE of knit_edges has no contact, so the joined pair of course ends could slip out of the edge loops through the other
    yarns: every relaxed S5 piece lost its edge stitches into straight tails (REPORT_NOTES 6.63, S6). Here each course pair (k, k+1) of knit_edges gets a TURN YARN: a half
    circle from the end of course k to the end of course k+1 (same alternating sides), bulging out of the fabric, total length pi/2 x their distance as the tie assumed (UNSOURCED
    geometric assumption, unchanged), with contact, bending and axial stiffness like any yarn. Its two ends stop 2R (the free yarn diameter: contact onset) short of the course
    ends and are welded to them by knit_edges (tension-only links of rest 2R, shorter than the stiff contact core can pass: no yarn slips through). Turn yarns are appended
    after the courses with course id -(k+1) and are NOT written to relaxed_axis.csv (relaxed_turns.csv instead), so every course-based tool is unchanged.
    core (S11 23 Dec 2026) = stiff contact core over R: in a dense fabric (course ends less than 4R apart) the yarn of a turn starts pressed, closer to the course ends than 2R but never inside the core.
    Call on the AS-BUILT courses (after relax_state.load, before anything moves). Returns the number of turns."""
    from relax_state import Yarn
    order = sorted((k for k in range(len(sim.yarns)) if sim.yarns[k].course >= 0), key=lambda k: sim.yarns[k].course); R = sim.R
    ds = float(np.median(np.concatenate([np.linalg.norm(np.diff(sim.yarns[k].X, axis=0), axis=1) for k in order])))
    ratio = float(np.median(np.concatenate([sim.yarns[k].l0/np.linalg.norm(np.diff(sim.yarns[k].X, axis=0), axis=1) for k in order])))          # the courses' rest / built length (load's rest_length_ratio)
    new = []
    for n, (a, b) in enumerate(zip(order, order[1:])):
        right = n % 2 == 0; A = sim.yarns[a].X[-1 if right else 0]; B = sim.yarns[b].X[-1 if right else 0]
        r = 0.5*np.linalg.norm(B - A); u = (B - A)/(2*r); o = np.array([1.0 if right else -1.0, 0.0, 0.0]); o = o - (o @ u)*u; o /= np.linalg.norm(o)
        q = min(R, 0.95*r*np.sin(np.pi/6)) if R/r >= np.sin(np.pi/6) else R          # half the gap to the course ends: R, less only where the turn has no room
        if q < core*R: raise ValueError('selvedge_turns: courses %d / %d end only %.2f R apart: no room for a turn' % (sim.yarns[a].course, sim.yarns[b].course, 2*r/R))
        th0 = 2*np.arcsin(q/r); m = max(2, int(round(r*(np.pi - 2*th0)/ds))); th = th0 + (np.pi - 2*th0)*np.arange(m + 1)/m          # chord A -> first point = 2R, last point -> B = 2R
        P = 0.5*(A + B) - r*np.cos(th)[:, None]*u + r*np.sin(th)[:, None]*o
        y0 = sim.yarns[a]; new.append(Yarn(-(n + 1), P, np.linalg.norm(np.diff(P, axis=0), axis=1)*ratio, np.zeros(m), np.full(m + 1, bool(y0.pinned.all())),
                                           None if y0.s is None else np.full(m + 1, float(y0.s[-1 if right else 0]))))
    sim.yarns += new; return len(new)

EDGE_CAST_ON, EDGE_BIND_OFF = -1001, -1002          # course ids of the two edge yarns (selvedge turns are -1, -2, ...)
EDGE_LEN = 1.0          # yarn of an edge stitch / loop length of the edge course: 1 = as one more course of the same stitch length. UNSOURCED (Ding et al. 2023 give only "tight spirals")
def _edge_arcs(T, W, side):
    """Middle of the free arc of every loop along an edge course T (n, 3) of the flat build: the needle-loop heads of the last course (side +1), the sinker loops of the first (side -1)."""
    x = T[:, 0]; ncol = int(round((x.max() - x.min())/W)); out = []
    for c in ((np.arange(ncol) + 0.5)*W if side > 0 else np.arange(1, ncol)*W):
        m = np.flatnonzero(np.abs(x - c) <= 0.5*W); k = m[np.argmax(side*T[m, 1])]; out.append(T[m[side*(T[k, 1] - T[m, 1]) < 0.02*W]].mean(0))
    return np.array(out)

def _edge_spiral(A, side, ry, rz, d, sh, ds, per=80):
    """Spiral round the loop arcs A: one turn per loop, inside the loop at its arc, over the edge between loops; half axes ry (in the plane) and rz (through the thickness, sign = hand),
    phase d (turns), sh = shift outwards. Returns (points every ds, yarn length per loop)."""
    from scipy.interpolate import PchipInterpolator
    n = len(A); u = np.linspace(-0.5, n - 0.5, n*per + 1); c = PchipInterpolator(np.arange(n), A)(np.clip(u, 0, n - 1))
    c[:, 0] += np.minimum(u, 0)*(A[1, 0] - A[0, 0]) + np.maximum(u - (n - 1), 0)*(A[-1, 0] - A[-2, 0]); t = 2*np.pi*(u - d)
    P = c + np.c_[0*u, side*(sh - ry*np.cos(t)), rz*np.sin(t)]; s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0.0, s[-1], max(8, int(round(s[-1]/ds))) + 1); return np.c_[[np.interp(q, s, P[:, k]) for k in range(3)]].T, s[-1]/n

def _edge_threads(T, A, P, W, side):
    """True for every edge loop the yarn P passes through exactly once (net): signed crossings of P with the surface spanned by the loop (fan of triangles, closed by a straight line)."""
    out = []; p, dr = P[:-1], np.diff(P, axis=0)
    for a in A:
        m = np.flatnonzero(np.abs(T[:, 0] - a[0]) <= 0.62*W); L = T[m[0]:m[-1] + 1]; i = int(np.argmax(side*L[:, 1])); L = L[int(np.argmin(side*L[:i + 1, 1])):i + int(np.argmin(side*L[i:, 1])) + 1]; g = L.mean(0); tot = 0
        for b, c in zip(L, np.roll(L, -1, 0)):          # Moeller-Trumbore, all yarn segments against one triangle
            e1, e2 = b - g, c - g; h = np.cross(dr, e2); det = h @ e1; ok = np.abs(det) > 1e-14; f = 1.0/np.where(ok, det, 1.0); s = p - g; q = np.cross(s, e1)
            u, v, w = f*np.sum(s*h, 1), f*np.sum(dr*q, 1), f*(q @ e2); hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (w >= 0) & (w < 1); tot += int(np.sign(det[hit]).sum())
        out.append(abs(tot) == 1)
    return np.array(out)

def edge_yarns(sim, W, folder=None):
    """S10 22 Dec: the first and last courses CLOSED WITH REAL YARN. 'Weft knitted structures will unrove from the course knitted last unless it is secured, for example, by binding-off' (Spencer 2001, sec. 3.3.1),
    and from the course knitted first through its sinker loops; every mu 0.5 course pull did (REPORT_NOTES S10 09:00: 0-56 % of the stitches still looped at the first break). As Ding et al. 2023 (arXiv:2307.12360,
    p. 11, eq. 22: 'smooth spiral curves ... equivalent to extra yarns used to cast on and bind off the fabric at the top and bottom boundaries ... to prevent fabric from unravelling', for jersey, garter, rib
    and seed) and Tajiri et al. 2024 (p. 5, helically bent rods): a spiral of the SAME yarn (contact, friction, bending, stretch, break) through every head of the last course (id EDGE_BIND_OFF) and every sinker loop
    of the first (EDGE_CAST_ON). A real bind-off is a chain of loops: the spiral is the papers' simplification. Yarn per stitch = EDGE_LEN x the edge course's loop length; the shape is the one with the largest
    clearance from the build (numerical choice); refused unless every edge loop is threaded. Ends welded to the edge course (edge_end_ties; Cirio et al. 2015 p. 3: 'simply tied to the fabric').
    Call on the AS-BUILT courses, after selvedge_turns. The built curves are saved in / read from <folder>/fab_edges.csv (a resume and the pull need the same ones). Returns the number of edge yarns."""
    from relax_state import Yarn
    f = os.path.join(folder, 'fab_edges.csv') if folder else None; built = {}; R = sim.R
    if f and os.path.exists(f): A_ = np.loadtxt(f, delimiter=',', skiprows=1); built = {int(c): A_[A_[:, 0] == c, 1:4] for c in np.unique(A_[:, 0])}
    cs = sorted((y for y in sim.yarns if y.course >= 0), key=lambda y: y.course); ds = float(np.median(np.concatenate([np.linalg.norm(np.diff(y.X, axis=0), axis=1) for y in cs])))
    ratio = float(np.median(np.concatenate([y.l0/np.linalg.norm(np.diff(y.X, axis=0), axis=1) for y in cs]))); tree = cKDTree(np.vstack([y.X for y in sim.yarns])); new = []
    for cid, y0, side in ((EDGE_CAST_ON, cs[0], -1), (EDGE_BIND_OFF, cs[-1], 1)):
        if cid not in built:
            T = y0.X; A = _edge_arcs(T, W, side); target = EDGE_LEN*float(np.linalg.norm(np.diff(T, axis=0), axis=1).sum())/int(round((T[:, 0].max() - T[:, 0].min())/W)); best = None
            for hand in (1, -1):
                for d in (0.0, -0.15, -0.075, 0.075, 0.15):
                    for ry in (2.0, 2.5, 3.0, 3.5, 4.0):
                        for sh in (0.0, 0.5, 1.0, 1.5):
                            lo, hi = 0.5*R, 30*R
                            for _ in range(24):          # rz so that a stitch takes the target yarn length
                                mid = 0.5*(lo + hi); lo, hi = (mid, hi) if _edge_spiral(A, side, ry*R, mid, d, sh*R, R, 24)[1] < target else (lo, mid)
                            P = _edge_spiral(A, side, ry*R, hand*hi, d, sh*R, 0.5*R)[0]; clear = round(float(tree.query(P)[0].min())/(2*R), 6)
                            if best is None or clear > best[0]: best = (clear, ry, hand*hi, d, sh)
            clear, ry, rz, d, sh = best; ok = _edge_threads(T, A, _edge_spiral(A, side, ry*R, rz, d, sh*R, 0.25*R)[0], W, side)
            if not ok.all(): raise ValueError('edge_yarns: %d of %d edge loops of course %d are not threaded by the %s yarn' % (int((~ok).sum()), len(ok), y0.course, 'bind-off' if side > 0 else 'cast-on'))
            built[cid] = _edge_spiral(A, side, ry*R, rz, d, sh*R, ds)[0]; print('edges: %s yarn through %d loops, %.2f mm per stitch, clearance %.2f x 2R' % ('bind-off' if side > 0 else 'cast-on', len(A), target, clear), flush=True)
        P = built[cid].copy(); n = len(P); new.append(Yarn(cid, P, np.linalg.norm(np.diff(P, axis=0), axis=1)*ratio, np.zeros(n - 1), np.full(n, bool(y0.pinned.all())), None if y0.s is None else np.full(n, float(np.median(y0.s)))))
    if f and not os.path.exists(f): np.savetxt(f, np.vstack([np.c_[np.full(len(P), c), P] for c, P in sorted(built.items(), reverse=True)]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    sim.yarns += new; return len(new)

def edge_end_ties(sim, P):
    """(i, j, L) welding both ends of every edge yarn to the nearest point of its edge course, L = their distance in the flat build; P = built position of every stacked vertex."""
    off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; cs = [k for k, y in enumerate(sim.yarns) if y.course >= 0]; I, J = [], []
    if not cs: return np.zeros(0, int), np.zeros(0, int), np.zeros(0)
    lo, hi = min(cs, key=lambda k: sim.yarns[k].course), max(cs, key=lambda k: sim.yarns[k].course)
    for k, y in enumerate(sim.yarns):
        if y.course > -1000: continue
        c = lo if y.course == EDGE_CAST_ON else hi
        for v in (off[k], off[k + 1] - 1): I.append(v); J.append(off[c] + int(np.argmin(np.linalg.norm(P[off[c]:off[c + 1]] - P[v], axis=1))))
    I, J = np.array(I, int), np.array(J, int); return I, J, np.linalg.norm(P[I] - P[J], axis=1)

def add_turns_from(sim, folder, edges_only=False):
    """The stretch test / any loader of a RELAXED piece: append the turn yarns (and the edge yarns, edge_yarns) saved in <folder>/relaxed_turns.csv (+ relaxed_turns_l0.csv) after the courses; edges_only: the edge yarns alone (a pull without selvedge turns). Returns the count (0 = no file)."""
    from relax_state import Yarn
    f = os.path.join(folder, 'relaxed_turns.csv')
    if not os.path.exists(f): return 0
    A = np.loadtxt(f, delimiter=',', skiprows=1, ndmin=2); L = np.loadtxt(os.path.join(folder, 'relaxed_turns_l0.csv'), delimiter=',', skiprows=1, ndmin=2); n = 0
    for c in sorted(np.unique(A[:, 0]).astype(int), reverse=True):          # -1, -2, ..., -1001, -1002: the order selvedge_turns and edge_yarns appended them
        if edges_only and c > -1000: continue
        X = A[A[:, 0] == c, 1:4].copy(); l0 = L[L[:, 0] == c, 2].copy()
        if len(l0) != len(X) - 1: raise ValueError('turn %d: %d points but %d rest lengths' % (c, len(X), len(l0)))
        sim.yarns.append(Yarn(int(c), X, l0, np.zeros(len(l0)), np.zeros(len(X), bool), None)); n += 1
    return n

def write_yarns(folder, sim, prefix='relaxed'):
    """<prefix>_axis.csv / <prefix>_l0.csv for the COURSE yarns (what every tool reads) and, when the sim has selvedge turn yarns, <prefix>_turns.csv / <prefix>_turns_l0.csv."""
    for fx, fl, turn in (('_axis.csv', '_l0.csv', False), ('_turns.csv', '_turns_l0.csv', True)):
        ys = [y for y in sim.yarns if (y.course < 0) == turn]
        if turn and not ys: continue
        np.savetxt(os.path.join(folder, prefix + fx), np.vstack([np.c_[np.full(len(y.X), y.course), y.X] for y in ys]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
        np.savetxt(os.path.join(folder, prefix + fl), np.vstack([np.c_[np.full(len(y.l0), y.course), np.arange(len(y.l0)), y.l0] for y in ys]), delimiter=',', header='course,seg,l0', comments='', fmt=['%d', '%d', '%.10g'])

def use_edges(sim, folder, W, mode):
    """mode 'knitted' / 'turns': load <folder>/edge_ties.csv (a resumed run, or the stretch test, keeps the ties of the start) or make them with knit_edges and save; 'cut': no ties.
    'cutsides' (S12 24 Dec): the edge yarns of 'bound' without the side turns, as the pulls: a specimen with cut sides. 'turns' expects the turn yarns already in the sim (selvedge_turns on a fresh or resumed build, add_turns_from on a relaxed piece)."""
    if mode not in ('knitted', 'turns', 'bound', 'cutsides'): set_ties(None); return 0
    if mode in ('turns', 'bound') and not any(-1000 < y.course < 0 for y in sim.yarns): raise ValueError('use_edges: mode %s but the sim has no turn yarns (call selvedge_turns first)' % mode)
    if mode in ('bound', 'cutsides') and not any(y.course <= -1000 for y in sim.yarns): raise ValueError('use_edges: mode %s but the sim has no edge yarns (call edge_yarns first)' % mode)
    f = os.path.join(folder, 'edge_ties.csv')
    if os.path.exists(f): T = np.loadtxt(f, delimiter=',', skiprows=1, ndmin=2); t = (T[:, 0].astype(int), T[:, 1].astype(int), T[:, 2])
    else: t = edge_end_ties(sim, np.vstack([y.X for y in sim.yarns])) if mode == 'cutsides' else knit_edges(sim, W); np.savetxt(f, np.c_[t[0], t[1], t[2]], delimiter=',', header='i,j,L', comments='', fmt=['%d', '%d', '%.6f'])
    set_ties(t); return len(t[0])

OUTER = None             # two-phase contact (Sperl et al. 2022, Sec. 6.3): (r_out, k_out, mu0) = soft contact out to axis distance 2 r_out, stiffness k_out; the stiff phase stays at 2R. None = off
def set_outer(r_out, k_out, mu0=None):
    """Soft outer contact phase (None or r_out <= R = off). mu0 = packing density of the free yarn at radius r_out: Neckar's nonlinear compression law (outer_law); None = the linear
    spring used before 2026-12-08. Rebuilds the compiled energy."""
    global OUTER
    OUTER = (float(r_out), float(k_out), (mu0 if isinstance(mu0, tuple) else float(mu0)) if mu0 else None) if r_out and k_out and r_out > 0 else None; set_law(LAW)

_GL = np.polynomial.legendre.leggauss(8)
def outer_law(d, xp=np, outer=None):
    """(Phi, h) of the soft contact phase at axis distance d: energy per unit length^2 of the pair (x k_out) and its force (-dPhi/dd).
    Linear (mu0 None): h = 2 r_out - d, Phi = h^2 / 2.
    Neckar (K 2026-12-08: the 1.28 R -> core compression is not linear): pressing two crossing yarns flattens each to thickness d (width kept, ASSUMPTION), so the packing density
    rises as mu = mu0 2 r_out / d and the pressure follows Neckar's law p ~ g(mu) = mu^3 / (1 - (mu/0.8)^3)^3 (yarn_defaults.neckar_g): h = (g(mu) - g(mu0)) / N, N chosen so that
    h = 2 r_out - d to first order (light touch exactly as the linear law; it stiffens toward mu_m = 0.8, at which g diverges). Phi = integral of h from d to 2 r_out
    (8-point Gauss-Legendre); below mu = 0.97 mu_m the force is held constant (numerical guard: the stiff core stops the yarns first in practice)."""
    r, k, mu0 = outer or OUTER; c = 2.0*r
    if isinstance(mu0, tuple):          # S11 23 Dec: measured yarn, ('power', p, core radius): h = (b / p) (x^-p - 1), x = (d - 2 rc) / b, b = 2 r_out - 2 rc (yarn_defaults.measured_compression);
        p, b = mu0[1], c - 2.0*mu0[2]; x = (d - 2.0*mu0[2])/b; xc = xp.clip(x, 0.05, 1.0)          # below x = 0.05 the force is held constant (numerical guard; the stiff core starts at x = 0)
        h = b/p*(xc**-p - 1.0); return b*b/p*((xc**(1.0 - p) - 1.0)/(p - 1.0) - (1.0 - xc)) + h*b*(xc - xp.minimum(x, xc)), h
    if not mu0:
        h = xp.maximum(0.0, c - d); return 0.5*h*h, h
    mm = 0.8
    g = lambda m: m**3/(1.0 - (m/mm)**3)**3
    u0 = 1.0 - (mu0/mm)**3; N = (3*mu0**2/u0**3 + 9*mu0**5/(mm**3*u0**4))*mu0/c          # g'(mu0) mu0 / c
    dlo = min(c, c*mu0/(0.97*mm)); hs = lambda s: (g(mu0*c/s) - g(mu0))/N
    dc = xp.clip(d, dlo, c); half = 0.5*(c - dc)
    Phi = half*sum(w*hs(dc + half*(x + 1.0)) for x, w in zip(*_GL)) + hs(dlo)*xp.maximum(0.0, dlo - d)
    return Phi, xp.where(d < c, hs(xp.clip(d, dlo, c)), 0.0)

def outer_stiffness(F, R, r_out, mu0=None):
    """k_out (force / length^3) such that two straight yarns crossing at right angles, pressed to axis distance D = 2 CORE R, push each other with force F. With the length-weighted soft
    energy k Phi(d) per unit length of each yarn: F = 2 pi k D Phi(D) (integral over the crossing, d^2 = D^2 + s^2 + t^2); linear law: F = k pi D (2 r_out - D)^2."""
    D = 2*CORE*R; return F/(2*np.pi*D*float(outer_law(np.array(D), np, (r_out, 1.0, mu0))[0]))          # pressed to the stiff core

def outer_stiffness_modulus(Ec, r_out):
    """k_out from a measured transverse compression modulus Ec (yarn_defaults.YARN_EC, El Messiry & Eltahan 2023): the soft energy is length-weighted on both yarns, so k_out h is
    the contact pressure per unit area of the crossing (ds dt); at a light touch h = 2 r_out - d = 2 r_out x strain, so k_out = Ec / (2 r_out)."""
    return Ec/(2.0*r_out)

def vertex_weights(sim):
    """Yarn rest length represented by each vertex (half of each adjacent segment), stacked over all yarns."""
    return np.concatenate([np.r_[0.5*y.l0, 0.0] + np.r_[0.0, 0.5*y.l0] for y in sim.yarns])

def effective_radius(yarns, R, pct=90.0, ds=0.25):
    """Sperl et al. 2022 (Sec. 7.3.2): r_est = the smallest radius at which the yarn segments of the given geometry are in contact. Here: half the distance from each axis point
    (resampled every ds x R) to the nearest point of ANOTHER course, at percentile pct; free edges and slack ends never touch, so not the maximum (pct UNSOURCED)."""
    P = []
    for X in yarns:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; u = np.arange(0, s[-1], ds*R)
        P.append(np.c_[[np.interp(u, s, X[:, k]) for k in range(3)]].T)
    d = np.concatenate([cKDTree(np.vstack(P[:i] + P[i+1:])).query(p)[0] for i, p in enumerate(P)]) if len(P) > 1 else np.array([2*R])
    return max(R, 0.5*float(np.percentile(d, pct)))

def set_bend_min(r):
    """Smallest axis bend radius (None or 0 = off). Rebuilds the compiled energy. Call before the first baseline_curvature, which caps the rest curvature at it."""
    global BEND_MIN
    BEND_MIN = float(r) if r else None; set_law(LAW)

def set_limit(lim):
    """Strain limit (None or 0 = off). Rebuilds the compiled energy (jax reads module globals only when it traces)."""
    global STRAIN_LIMIT
    STRAIN_LIMIT = lim or None; set_law(LAW)

def loop_spacing(P, W, C):
    """(cell of every vertex, vertices per cell, neighbour pairs, built centre distance) of the stitch loops of the FLAT build P (n x 3): loop = stitch cell W x C, neighbours along x and y."""
    return _spacing_layout(P, W, C)[:4]

def spacing_pair_direction(P, W, C):
    """Boolean per neighbour pair of loop_spacing (same order): True = neighbours along x (one course: wale spacing, Munden kw), False = along y (course spacing, kc)."""
    return _spacing_layout(P, W, C)[5]

def spacing_edge_pairs(P, W, C):
    """Boolean per neighbour pair of loop_spacing (same order): True when either loop is in an edge row or column of the piece (2026-12-10, review: the
    edge share of all pairs falls with the piece size, ~44 % of loops on 8 x 8, ~7 % on 60 x 48, so edges and interior are checked separately)."""
    return _spacing_layout(P, W, C)[4]

def _spacing_layout(P, W, C):
    ij = np.c_[np.floor(P[:, 0]/W), np.floor(P[:, 1]/C)].astype(int); uniq, cell = np.unique(ij, axis=0, return_inverse=True); cell = cell.ravel()
    cnt = np.bincount(cell).astype(float); m = np.c_[[np.bincount(cell, weights=P[:, k])/cnt for k in range(3)]].T; at = {tuple(c): n for n, c in enumerate(uniq)}
    pr3 = np.array([(n, at[(i + a, j + b)], a) for (i, j), n in at.items() for a, b in ((1, 0), (0, 1)) if (i + a, j + b) in at], int).reshape(-1, 3)
    if len(pr3): pr3 = pr3[(cnt[pr3[:, :2]] >= 0.25*np.median(cnt)).all(1)]          # slivers at the fabric edge are not loops
    pr = pr3[:, :2]; along_x = pr3[:, 2] == 1          # along x = neighbouring loops of one course: their distance is the WALE spacing (Munden kw); along y = neighbouring courses: COURSE spacing (kc)
    if len(pr):          # edge = the outermost row / column of the loops that take part in pairs
        used = np.unique(pr.ravel()); ui = uniq[used]; lo, hi = ui.min(0), ui.max(0)
        on_edge = np.zeros(len(uniq), bool); on_edge[used] = (ui[:, 0] == lo[0]) | (ui[:, 0] == hi[0]) | (ui[:, 1] == lo[1]) | (ui[:, 1] == hi[1]); edge = on_edge[pr].any(1)
    else: edge = np.zeros(0, bool)
    return cell, cnt, pr, np.linalg.norm(m[pr[:, 0]] - m[pr[:, 1]], axis=1), edge, along_x

def set_spacing(layout, tol=0.0, k=0.0):
    """Loop-shape limit on (loop_spacing result), or None = off. Rebuilds the compiled energy."""
    global SPACING
    SPACING = None if layout is None or not len(layout[2]) else (*layout, tol, k); set_law(LAW)

def spacing_state(sim):
    """(energy of the limit, largest |distance / built - 1|, share of neighbour pairs beyond the tolerance); zeros when off."""
    if SPACING is None: return 0.0, 0.0, 0.0
    sc, sn, pr, d0, tol, k = SPACING; X = np.vstack([y.X for y in sim.yarns]); m = np.c_[[np.bincount(sc, weights=X[:, a])/sn for a in range(3)]].T
    r = np.abs(np.linalg.norm(m[pr[:, 0]] - m[pr[:, 1]], axis=1)/d0 - 1.0)
    return float(0.5*k*np.sum(d0*np.maximum(0.0, r - tol)**2)), float(r.max()), float((r > tol + 0.005).mean())

def spacing_report(sim, layout, band, edge=None, along_x=None):
    """Loop-spacing change measured with NO force attached (2026-12-10: the wall is off by default, and spacing_state then returns zeros). layout = loop_spacing of
    the flat build. Returns dict(largest, median, share_beyond_band, band) of |distance / built - 1| over neighbouring loop centres; None when there is no layout."""
    if layout is None or not len(layout[2]): return None
    sc, sn, pr, d0 = layout; X = np.vstack([y.X for y in sim.yarns]); m = np.c_[[np.bincount(sc, weights=X[:, a])/sn for a in range(3)]].T
    r = np.abs(np.linalg.norm(m[pr[:, 0]] - m[pr[:, 1]], axis=1)/d0 - 1.0)
    out = dict(method='W x C cell grid of the flat build', largest=float(r.max()), median=float(np.median(r)), p95=float(np.percentile(r, 95)), share_beyond_band=float((r > band).mean()), band=float(band))
    if edge is not None and len(edge) == len(r):          # edge rows / columns vs interior (spacing_edge_pairs)
        out.update(edge_pairs=int(edge.sum()), interior_pairs=int((~edge).sum()), edge_p95=float(np.percentile(r[edge], 95)) if edge.any() else None, edge_median=float(np.median(r[edge])) if edge.any() else None,
                   interior_median=float(np.median(r[~edge])) if (~edge).any() else None, interior_p95=float(np.percentile(r[~edge], 95)) if (~edge).any() else None)
        if along_x is not None and len(along_x) == len(r):          # Munden's band holds for the two spacings separately (Spencer p. 281: kc 5.0 -> 5.5, kw 3.8 -> 4.2)
            iw, ic = ~edge & along_x, ~edge & ~along_x
            out.update(interior_wale_spacing_median=float(np.median(r[iw])) if iw.any() else None, interior_course_spacing_median=float(np.median(r[ic])) if ic.any() else None)
    return out

def _closest(p, u, q, v):
    """Closest points of the segments p + s u and q + t v (rows): (s, t, vector from the first to the second)."""
    w = p - q; a = np.sum(u*u, 1); b = np.sum(u*v, 1); c = np.sum(v*v, 1); d = np.sum(u*w, 1); e = np.sum(v*w, 1); D = a*c - b*b
    s = np.clip(np.where(D > 1e-12*a*c, (b*e - c*d)/np.maximum(D, 1e-300), 0.0), 0, 1); t = np.clip((b*s + e)/np.maximum(c, 1e-300), 0, 1); s = np.clip((b*t - d)/np.maximum(a, 1e-300), 0, 1)
    return s, t, (q + t[:, None]*v) - (p + s[:, None]*u)

def crossings(X0, X1, seg, yid, R, skip=6):
    """Segment pairs that CROSS while the vertices move in straight lines from X0 to X1 (continuous edge-edge collision test): the four end points become coplanar at a time in (0, 1]
    (a root of a cubic) and the segments touch there, ends included. Exact for that straight-line motion, whatever the size of the move; not a statement about the path inside a solver."""
    big = float(np.linalg.norm(X1 - X0, axis=1).max()); n = max(1, int(np.ceil(big/(0.5*R))))
    if n > 1: return sum(_crossings1(X0 + (X1 - X0)*(i/n), X0 + (X1 - X0)*((i + 1)/n), seg, yid, R, skip) for i in range(n))          # same straight path, cut up to keep the pair search small
    return _crossings1(X0, X1, seg, yid, R, skip)

def _crossings1(X0, X1, seg, yid, R, skip):
    mid = 0.5*(X0[seg[:, 0]] + X0[seg[:, 1]]); L = np.linalg.norm(X0[seg[:, 1]] - X0[seg[:, 0]], axis=1); mv = float(np.linalg.norm(X1 - X0, axis=1).max())
    if mv == 0.0: return 0
    pr = cKDTree(mid).query_pairs(float(L.max()) + 2*mv + 0.1*R, output_type='ndarray')
    if not len(pr): return 0
    a, b = seg[pr[:, 0]], seg[pr[:, 1]]; pr = pr[(yid[a[:, 0]] != yid[b[:, 0]]) | (np.abs(a[:, 0] - b[:, 0]) > skip)]; a, b = seg[pr[:, 0]], seg[pr[:, 1]]
    ix = np.c_[a, b]; P, D = X0[ix], X1[ix] - X0[ix]
    s0, t0, g0 = _closest(P[:, 0], P[:, 1] - P[:, 0], P[:, 2], P[:, 3] - P[:, 2]); near = np.linalg.norm(g0, axis=1) <= 2*mv + 0.01*R
    ix, P, D = ix[near], P[near], D[near]
    if not len(ix): return 0
    def vol(t):          # signed volume of the four end points at time t (one t per pair)
        Q = P + D*t[:, None, None]; return np.einsum('ij,ij->i', np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), Q[:, 3] - Q[:, 0])
    m = len(ix); f = np.stack([vol(np.full(m, t)) for t in (0.0, 1/3, 2/3, 1.0)])
    c = np.linalg.solve(np.vander([0.0, 1/3, 2/3, 1.0], 4), f)          # cubic coefficients, highest first
    A, B, C = 3*c[0], 2*c[1], c[2]; disc = np.sqrt(np.maximum(B*B - 4*A*C, 0.0))
    with np.errstate(divide='ignore', invalid='ignore'):
        r1 = np.where(np.abs(A) > 1e-300, (-B - disc)/(2*A), -C/B); r2 = np.where(np.abs(A) > 1e-300, (-B + disc)/(2*A), -C/B)
    cuts = np.sort(np.stack([np.zeros(m), np.clip(np.nan_to_num(r1), 0, 1), np.clip(np.nan_to_num(r2), 0, 1), np.ones(m)]), axis=0)
    hit = np.zeros(m, bool)
    for k in range(3):          # monotone pieces: at most one root each
        lo, hi = cuts[k].copy(), cuts[k + 1].copy(); flo, fhi = vol(lo), vol(hi); has = (flo*fhi < 0) | ((fhi == 0) & (flo != 0))
        if not has.any(): continue
        for _ in range(40):
            md = 0.5*(lo + hi); fm = vol(md); left = flo*fm <= 0; hi = np.where(left, md, hi); lo = np.where(left, lo, md); flo = np.where(left, flo, fm)
        Q = P + D*hi[:, None, None]; _, _, g = _closest(Q[:, 0], Q[:, 1] - Q[:, 0], Q[:, 2], Q[:, 3] - Q[:, 2])
        hit |= has & (np.linalg.norm(g, axis=1) < 1e-3*R)
    return int(hit.sum())

def watch(sim, X0, X1, seg, off):
    """Adds the pass-throughs of one move to sim.crossings (only when sim.crossings exists)."""
    if hasattr(sim, 'crossings'): sim.crossings += crossings(X0, X1, seg, np.repeat(np.arange(len(sim.yarns)), np.diff(off)), sim.R)

FRICTION = True          # tangential friction in the contact solve (coefficient: sim.params.mu)
FRICTION_LAW = os.environ.get('AUX_FRICTION_LAW', 'sqrt')          # ghost 2026-12-16: smoothing of the Coulomb term. 'sqrt' (default, before): mu Fn (sqrt(m^2 + eps^2) - eps),
        # whose force at the anchor-drag lag m = eps is only mu Fn / sqrt 2, so a sliding contact restarts every solve at 71 % of its limit and creeps again
        # (~eps per solve, forever, while its drive is above 0.71 mu Fn). 'ipc': Li et al. 2020 (IPC) f0 / f1 smoothing, force exactly mu Fn from m = eps on,
        # so the dragged anchor restarts a sliding contact AT its limit. Same Coulomb limit and eps; numerical regularisation only. Set before the first trace.
def friction_args(sim, x0, pairs, pmask, kc, w=None):          # w: vertex weights for the soft layer (default vertex_weights(sim); tile_sim passes its own)
    """() -> the fr argument of _energy, from the state at the START of a solve: contact normal and normal force kc x overlap of every listed pair. A contact slides only when the pull along it
    beats mu x normal force (incremental lagged friction, as in Li et al. 2020, Incremental Potential Contact). The smoothing length 0.01 R is numerical (UNSOURCED).
    Stick anchors persist across solves (2026-12-08): each pair (i, j) keeps the relative position X_i - X_j where it stuck; a pair that slid more than the smoothing length since
    then has its anchor dragged to that length behind it (it is sliding), a pair that did not keeps it. Before, every solve re-anchored at its start, so a contact below the friction
    limit still crept up to 0.01 R per round and results depended on the round count. New contacts anchor where they are; the memory resets when the vertex count changes (cuts)."""
    mu = float(getattr(sim.params, 'mu', 0.0) or 0.0)
    if not FRICTION or not mu: return None
    X = x0.reshape(-1, 3); v = X[pairs[:, 0]] - X[pairs[:, 1]]; d = np.linalg.norm(v, axis=1); eps = 0.01*sim.R; nrm = v/np.maximum(d, 1e-12)[:, None]
    fr = getattr(sim, 'fric_frame', None)          # 2026-12-10: anchors in the FABRIC FRAME (flat baseline P0, neighbours of every vertex), so two touching yarns that turn
    if fr is not None and len(fr[0]) != len(X): fr = None          # together rigidly do not "slide" (global anchors charged mu Fn |v| angle for a rigid turn); other vertex set: global
    if fr is not None:
        iu, inv = np.unique(pairs.ravel(), return_inverse=True); Qv = _rotations_reuse(sim, X, fr, iu); inv = inv.reshape(pairs.shape)
        M = Qv[inv[:, 0]] + Qv[inv[:, 1]]; U_, _, Vt_ = np.linalg.svd(M); dd = np.sign(np.linalg.det(U_ @ Vt_)); U_[:, :, 2] *= dd[:, None]; Q = U_ @ Vt_          # review 2026-12-10: mean rotation of BOTH vertices' frames (nearest rotation to their sum), so the result does not depend on the pair order (contacts between layers far apart in the build)
        vf = np.einsum('nji,nj->ni', Q, v); nf = vf/np.maximum(np.linalg.norm(vf, axis=1), 1e-12)[:, None]          # Q^T v: the pair in the flat frame
    else: vf, nf = v, nrm
    mem = getattr(sim, 'fric_anchor', None)
    if mem is None or mem[0] != len(X) or mem[2] != (fr is not None): mem = (len(X), {}, fr is not None); sim.fric_anchor = mem
    Af = vf.copy(); keys = list(zip(np.asarray(pairs)[:, 0].tolist(), np.asarray(pairs)[:, 1].tolist()))          # ghost 2026-12-18: vectorised (the per-pair python loop was
    got = [mem[1].get(k) for k in keys]; has = np.fromiter((a is not None for a in got), bool, len(keys))          # 27 % of a garter round); same rule, same dict format
    if has.any():
        a = np.array([a for a in got if a is not None], float).reshape(-1, 3); u = vf[has] - a; nh = nf[has]
        ut = u - _dot3(u, nh)[:, None]*nh; m = np.sqrt(_dot3(ut, ut))
        Af[has] = vf[has] - ut*np.where(m > 0, np.minimum(1.0, eps/np.where(m > 0, m, 1.0)), 1.0)[:, None]          # kept (stuck) or dragged to eps behind (sliding); the normal part follows v
    keep = np.asarray(pmask) != 0; mem[1].clear(); mem[1].update(zip((k for k, p in zip(keys, keep.tolist()) if p), Af[keep]))
    A = np.einsum('nij,nj->ni', Q, Af) if fr is not None else Af          # back to the current frame for this solve (lagged)
    if OUTER is None: Fn = kc*np.maximum(0.0, 2*CORE*sim.R - d)
    else: w = vertex_weights(sim) if w is None else w; Fn = kc*np.maximum(0.0, 2*CORE*sim.R - d) + OUTER[1]*w[pairs[:, 0]]*w[pairs[:, 1]]*outer_law(d, np)[1]          # both contact phases press (Cirio et al.: friction limited by the normal compression)
    return (A, nrm, mu*pmask*Fn, eps)

BEND_FRICTION = None          # (M_c in energy units x radian, i.e. N mm in an mm build; smoothing in radians) or None = off; set_bend_friction
def set_bend_friction(Mc, eps=1e-3):
    """Frictional restraint couple of the yarn's own fibres (Grosberg's model of yarn and fabric bending: moment = M_c sign(change) + B kappa; KES-FB2 2HB
    is its fabric-level trace). Off by default (None). M_c > 0: every interior vertex keeps its turning vector until the elastic moment imbalance beats M_c,
    then slips (Coulomb, lagged like the contact friction). eps: smoothing of the |change| in radians (numerical, UNSOURCED). 2026-12-10, opt-in."""
    global BEND_FRICTION
    BEND_FRICTION = (float(Mc), float(eps)) if Mc and Mc > 0 else None

def turning_vectors(X, tri):
    """Discrete curvature binormal kb (turning vector) of every triangle (i-1, i, i+1) of positions X (numpy); same formula as in _energy."""
    e1 = X[tri[:, 1]] - X[tri[:, 0]]; e2 = X[tri[:, 2]] - X[tri[:, 1]]; n1 = np.linalg.norm(e1, axis=1); n2 = np.linalg.norm(e2, axis=1)
    return 2.0*np.cross(e1, e2)/(n1*n2 + np.sum(e1*e2, 1) + 1e-12)[:, None]

def bend_friction_args(sim, x0, tri):
    """() -> the bfr argument of _energy at the START of a solve (lagged, as friction_args). Anchors persist across solves: a vertex whose turning vector moved
    less than eps since its anchor keeps it (stuck), one that moved more has its anchor dragged to eps behind (slipping). The anchors live in the FABRIC'S
    OWN FRAME when sim.bf_frame = (P0 flat baseline, nb neighbours of the interior vertices) is set (the corotation of the drivers): a curved yarn that turns
    rigidly with the fabric does no frictional work. Without a frame they are global vectors (then a rigid turn of curved yarn is resisted: use with corotation).
    The memory resets when the vertex count changes (cuts)."""
    if BEND_FRICTION is None: return None
    Mc, eps = BEND_FRICTION; X = x0.reshape(-1, 3); kb = turning_vectors(X, tri); fr = getattr(sim, 'bf_frame', None)
    if fr is not None and (len(fr[1]) != len(kb) or len(fr[0]) != len(X)): fr = None          # frame of another vertex set (a cut piece): global vectors
    kf = corotate_chunked(fr[0], X, kb, fr[1]) if fr is not None else kb          # current -> flat frame (Kabsch with the position sets swapped = the inverse turn)
    mem = getattr(sim, 'bf_anchor', None)
    if mem is None or mem.shape != kf.shape: A = kf.copy()
    else:
        u = kf - mem; m = np.linalg.norm(u, axis=1); A = np.where((m > eps)[:, None], kf - u*(eps/np.maximum(m, 1e-300))[:, None], mem)
    sim.bf_anchor = A
    KA = corotate_chunked(X, fr[0], A, fr[1]) if fr is not None else A          # flat -> current frame for this solve
    return (KA, np.full(len(kb), Mc), eps)

def pack(sim):
    off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]; seg, tri, l0, lbar = [], [], [], []
    for y, o in zip(sim.yarns, off):
        n = len(y.X); seg += [(o+i, o+i+1) for i in range(n-1)]; l0 += list(y.l0)
        tri += [(o+i-1, o+i, o+i+1) for i in range(1, n-1)]; lbar += [0.5*(y.l0[i-1] + y.l0[i]) for i in range(1, n-1)]
    return off, np.array(seg), np.array(tri), np.array(l0), np.array(lbar)

def _kb_np(sim, tri):
    X = np.vstack([y.X for y in sim.yarns]); e1 = X[tri[:, 1]] - X[tri[:, 0]]; e2 = X[tri[:, 2]] - X[tri[:, 1]]
    n1 = np.linalg.norm(e1, axis=1); n2 = np.linalg.norm(e2, axis=1)
    return 2.0*np.cross(e1, e2)/(n1*n2 + np.sum(e1*e2, 1) + 1e-12)[:, None], e1/n1[:, None] + e2/n2[:, None]

def baseline_curvature(sim, tri):
    """kb0 per interior vertex, computed once from the first positions seen and kept on the Sim: ref_scale * (baseline loop curvature) + curl bias.
    With ref_scale = 0 and curl = 0 this is exactly the all-zero (straight yarn) reference."""
    if not hasattr(sim, 'kb0'):
        kb, t = _kb_np(sim, tri); ri = getattr(sim.params, 'ref_inplane', None)
        if ri is None: kb = getattr(sim.params, 'ref_scale', 0.0)*kb
        else:          # split set (2026-12-09, T1): the build is flat in x-y, so the in-plane loop curvature (outline seen from the face, formed round needle and sinker) is the z
                       # component of the binormal and the out-of-plane part (yarn passing over / under the crossing yarn: the interlooping crimp) is its x-y part. Faulconnier et al. 2026
                       # (arXiv 2604.20580, pp. 3, 5, App. D): a free loop is pinned by B kappa_bar^2 of its natural curvature; which part is set more is an INFERENCE (R1 note), tested on Kaggle
            kz = np.zeros_like(kb); kz[:, 2] = kb[:, 2]; kb = float(ri)*kz + getattr(sim.params, 'ref_scale', 0.0)*(kb - kz)
        sm = getattr(sim.params, 'ref_smooth', 0.0)
        if sm:          # Gaussian along each yarn (sigma = sm x R in arc length), interior vertices only; the curvature VECTOR is averaged, so the loop arc stays and short dips cancel
            o = 0
            for y in sim.yarns:
                n = len(y.X) - 2
                if n > 2:
                    s = np.cumsum(np.r_[0.0, np.linalg.norm(np.diff(y.X, axis=0), axis=1)])[1:-1]; w = np.exp(-0.5*((s[:, None] - s[None, :])/(sm*sim.R))**2)
                    kb[o:o + n] = (w @ kb[o:o + n])/w.sum(1)[:, None]
                o += n
        if sim.params.curl:
            sg = np.concatenate([y.s[1:-1] for y in sim.yarns]); t = t/np.linalg.norm(t, axis=1)[:, None]
            b = np.cross(t, [0.0, 0.0, 1.0]); nb = np.linalg.norm(b, axis=1)[:, None]
            dsg = np.where(np.abs(t[:, 1]) >= np.abs(t[:, 0]), 1.0, -1.0) if getattr(sim.params, 'curl_aniso', False) else 1.0      # anticlastic: wale-direction yarn one way, course-direction yarn the other
            kb = kb + sim.params.curl*(sg*dsg)[:, None]*np.where(nb > 0.3, b/np.maximum(nb, 1e-9), 0.0)     # b x t = +z: bends toward +z
        if BEND_MIN is not None:          # the rest shape must itself respect the bend limit: the baseline has bends tighter than R (2.4 % of S000617's relaxed vertices), which the bend energy would otherwise keep
            lb = pack(sim)[4]; n = np.linalg.norm(kb, axis=1); kb = kb*np.minimum(1.0, lb/(BEND_MIN*np.maximum(n, 1e-30)))[:, None]
        sim.kb0 = kb
    return sim.kb0

def corotation_neighbours(P0, ix, k=64):
    """For corotate_kb0: the k nearest baseline vertices (all yarns) of every interior vertex ix, indices into P0 (vertices stacked by yarn)."""
    return cKDTree(P0).query(P0[ix], k=min(k, len(P0)))[1]

def corotate_kb0(X, P0, kb0_flat, nb):
    """Rest curvature that turns with the fabric (2026-12-09). kb0 is stored as global vectors, so a pre-curved yarn that turns over as a rigid body paid bending
    energy ~ EI |kb0|^2 (1 - cos angle) (rotate_kb0: 'only valid for small tilts'), which stopped cut edges from rolling. A rod's rest curvature belongs to its
    material frame (Bergou et al. 2008, Discrete Elastic Rods); here the frame is the best rotation (Kabsch) of each vertex's baseline neighbourhood nb from the
    flat baseline P0 to the current positions X, so a local rigid turn costs nothing while bending and loop distortion still do. Returns the rotated kb0."""
    return np.einsum('nij,nj->ni', frame_rotations(X, P0, nb), kb0_flat)

def frame_rotations(X, P0, nb):
    """Best rotation Q (Kabsch, reflection excluded) of each neighbourhood nb (rows of indices) from the flat baseline P0 to the current positions X: B ~ Q A."""
    A = P0[nb] - P0[nb].mean(1, keepdims=True); B = X[nb] - X[nb].mean(1, keepdims=True)
    U, _, Vt = np.linalg.svd(np.einsum('nki,nkj->nij', A, B)); V = np.swapaxes(Vt, 1, 2); Ut = np.swapaxes(U, 1, 2)
    d = np.sign(np.linalg.det(V @ Ut)); D = np.ones((len(d), 3)); D[:, 2] = d
    return (V*D[:, None, :]) @ Ut          # maps baseline directions to current ones


def frame_rotations_chunked(X, P0, nb, chunk=40000):
    """frame_rotations in blocks of `chunk` rows (as corotate_chunked; same rows)."""
    return np.concatenate([frame_rotations(X, P0, nb[i:i + chunk]) for i in range(0, len(nb), chunk)]) if len(nb) else np.zeros((0, 3, 3))

def _rotations_reuse(sim, X, fr, iu):
    """frame_rotations(X, fr[0], fr[1][iu]) for friction_args, taking the rows set_corot computed at the SAME positions (ghost 2026-12-18:
    the first pass of a round starts where the last round's set_corot ended; in the one-pass tail that is every pass). Exact: a row depends
    only on its neighbour indices and X (bit-identical in any batch, checked); reused only when X has the same content hash, the baseline is
    the same object and the corotation's neighbour rows equal the friction frame's rows of the interior vertices (checked once per run)."""
    last = getattr(sim, '_rot_last', None)
    if last is not None and last[1] is fr[0] and len(last[3]) and _digest(X) == last[0]:
        ix = interior_index(sim); ok = getattr(sim, '_rot_rows_ok', None); kx = _digest(ix)
        if ok is None or ok[0] is not last[2] or ok[1] is not fr[1] or ok[2] != kx:
            ok = (last[2], fr[1], kx, len(ix) == len(last[2]) and np.array_equal(np.asarray(fr[1])[ix], last[2])); sim._rot_rows_ok = ok
        if ok[3]:
            row = np.full(len(X), -1); row[ix] = np.arange(len(ix)); r = row[iu]; h = r >= 0; Qv = np.empty((len(iu), 3, 3)); Qv[h] = last[3][r[h]]
            if (~h).any(): Qv[~h] = frame_rotations(X, fr[0], np.asarray(fr[1])[iu[~h]])
            return Qv
    return frame_rotations(X, fr[0], np.asarray(fr[1])[iu])

def interior_index(sim):
    """Indices (into the stacked vertex array, yarn by yarn) of the interior vertices: the row order of sim.kb0. Shared by relax_job and stretch_test (2026-12-10 review)."""
    off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]
    parts = [np.arange(o + 1, o + len(y.X) - 1) for y, o in zip(sim.yarns, off)]
    return np.concatenate(parts).astype(int) if parts else np.zeros(0, int)

def corotate_chunked(X, P0, kb, nb, chunk=40000):
    """corotate_kb0 in blocks of `chunk` vertices (its neighbourhood arrays are n x 64 x 3 floats: about 1 GB at 660 000 vertices, so large builds go in pieces; same result)."""
    return np.concatenate([corotate_kb0(X, P0, kb[i:i + chunk], nb[i:i + chunk]) for i in range(0, len(kb), chunk)]) if len(kb) else np.zeros((0, 3))

def creep(sim, a):
    """One creep step, a = 1 - exp(-dt/tau): rest lengths and reference curvatures move a fraction a toward the current state."""
    off, seg, tri, l0, lbar = pack(sim); kb0 = baseline_curvature(sim, tri); kb, _ = _kb_np(sim, tri); sim.kb0 = kb0 + a*(kb - kb0)
    for y in sim.yarns: y.l0 = y.l0 + a*(np.linalg.norm(np.diff(y.X, axis=0), axis=1) - y.l0)

def plastic(sim, eps_y, bend=True):
    """Permanent set: elastic strain beyond eps_y (axial, and with bend=True also surface bending strain R x |kb - kb0| / lbar) moves into the stress-free state at once; what stays
    below eps_y stays stored (and creeps, see creep). One yield strain for both, no hardening: a modelling choice, UNSOURCED. bend=False: axial only (2026-12-09: the solid-rod surface
    strain is far above a spun yarn's fibre strains, so a 1 % yield set nearly every loop's curvature). Returns the largest strain that was set."""
    off, seg, tri, l0, lbar = pack(sim); mx = 0.0
    if bend:
        kd = _kb_np(sim, tri)[0] - baseline_curvature(sim, tri); eb = sim.R*np.linalg.norm(kd, axis=1)/lbar
        sim.kb0 = sim.kb0 + kd*np.maximum(0.0, 1.0 - eps_y/np.maximum(eb, 1e-30))[:, None]; mx = max(0.0, float((eb - eps_y).max())) if len(eb) else 0.0
    for y in sim.yarns:
        l = np.linalg.norm(np.diff(y.X, axis=0), axis=1); e = l/y.l0 - 1.0; ex = np.sign(e)*np.maximum(0.0, np.abs(e) - eps_y)
        y.l0 = l/(1.0 + e - ex); mx = max(mx, float(np.abs(ex).max()))
    return mx

def permanent(sim, eps_y=0.0, a_creep=0.0, cap=0.0, bend=True):
    """Plastic set (eps_y > 0) then creep (a_creep > 0), with the TOTAL they add to the stress-free state held within cap (axial and surface bending strain; 0 = no cap). Slip between
    segments is not counted. Returns the largest strain set by the plastic step."""
    off, seg, tri, l0, lbar = pack(sim); k_old = baseline_curvature(sim, tri).copy(); l_old = [y.l0.copy() for y in sim.yarns]
    if not hasattr(sim, 'set_kb'): sim.set_kb = np.zeros_like(k_old); sim.set_l = np.zeros(len(l0))
    mx = plastic(sim, eps_y, bend) if eps_y else 0.0
    if a_creep: creep(sim, a_creep)
    if cap:
        tot = sim.set_kb + (sim.kb0 - k_old); n = sim.R*np.linalg.norm(tot, axis=1)/lbar; tot = tot*np.minimum(1.0, cap/np.maximum(n, 1e-30))[:, None]
        sim.kb0 = k_old + (tot - sim.set_kb); sim.set_kb = tot
        old = np.concatenate(l_old); new = np.concatenate([y.l0 for y in sim.yarns]); tl = np.clip(sim.set_l + (new/old - 1.0), -cap, cap); fin = old*(1.0 + tl - sim.set_l); sim.set_l = tl
        o = 0
        for y in sim.yarns: y.l0 = fin[o:o + len(y.l0)].copy(); o += len(y.l0)
    # no yarn is made or lost: plastic flow and creep may only MOVE rest length along a course, so the knitting tension stays and pulls the loops into free space.
    # shortcut: the correction is one factor per course, so a segment can end a little past the cap; use a constrained redistribution if that ever matters
    for y, old in zip(sim.yarns, l_old): y.l0 = y.l0*(old.sum()/y.l0.sum())
    return mx

def near_pairs(sim, off, skin=None, skip=6, pad=8192):          # yarn id = y.origin when set (the pieces of a yarn cut by stretch_test stay one yarn: two broken ends are never a contact pair), else the list index
    if skin is None: skin = (1.5 if OUTER is None else max(1.5, OUTER[0]/sim.R + 0.5)) + (TR_SKIN_EXTRA if SOLVER == 'tr' else 0.0)          # 2026-12-16: tr lists further (TR_SKIN_EXTRA), so its passes may move further before a rebuild; more pairs never miss a contact          # listed out to 2 r_out + R: with moves bounded by CONTACT_STEP no outer contact is missed
    P = np.vstack([y.X for y in sim.yarns]); yid = np.concatenate([[getattr(y, 'origin', k)]*len(y.X) for k, y in enumerate(sim.yarns)])
    pr = cKDTree(P).query_pairs(skin*2*sim.R, output_type='ndarray')
    keep = (yid[pr[:, 0]] != yid[pr[:, 1]]) | (np.abs(pr[:, 0] - pr[:, 1]) > skip); pr = pr[keep]
    n = max(pad, int(np.ceil(len(pr)/pad))*pad); out = np.zeros((n, 2), int); m = np.zeros(n); out[:len(pr)] = pr; m[:len(pr)] = 1.0
    return out, m, len(pr)

def shell_args(sim, hold=True):
    """(cell, tgt, cnt, ks) for _energy. No shell set: one dummy cell and ks = 0, so the term is zero."""
    sh = getattr(sim, 'shell', None)
    if sh is None: return np.zeros(sum(len(y.X) for y in sim.yarns), int), np.zeros((1, 3)), np.ones(1), 0.0
    return sh['cell'], sh['tgt'], sh['cnt'], (sh['ks'] if hold else 0.0)

def shell_deviation(sim):
    """RMS and max distance between each stitch cell's mean position and its shell target (fabric units); None without a shell."""
    sh = getattr(sim, 'shell', None)
    if sh is None: return None
    X = np.vstack([y.X for y in sim.yarns]); n = len(sh['cnt'])
    mean = np.c_[[np.bincount(sh['cell'], weights=X[:, k], minlength=n) for k in range(3)]].T/sh['cnt'][:, None]
    d = np.linalg.norm(mean - sh['tgt'], axis=1)
    return dict(rms=float(np.sqrt((d**2).mean())), max=float(d.max()))

def energy_parts(sim, kc, E):
    EA, EI = bend_stiffness(sim, E); off, seg, tri, l0, lbar = pack(sim); pairs, pm, _ = near_pairs(sim, off)
    x = np.vstack([y.X for y in sim.yarns]).ravel(); kb0 = baseline_curvature(sim, tri); sa, s0 = shell_args(sim), shell_args(sim, False)
    ta = twist_args(sim, tri, E); cr = corot_args(sim); tot = float(_ej(x, l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, 2*sim.R, *sa, *ta, cr=cr))
    st = float(_ej(x, l0, seg, tri, lbar, kb0, pairs, pm, EA, 0.0, 0.0, 0.0, *s0, cr=cr)); bd = float(_ej(x, l0, seg, tri, lbar, kb0, pairs, pm, 0.0, EI, 0.0, 0.0, *s0, cr=cr))
    sh = float(_ej(x, l0, seg, tri, lbar, kb0, pairs, pm, 0.0, 0.0, 0.0, 0.0, *sa, cr=cr))
    tw = float(0.5*ta[1]*_torsion(jnp.asarray(x).reshape(-1, 3), tri, _kb_np(sim, tri)[0], ta[0], ta[2])[0]) if ta else 0.0
    lim = spacing_state(sim)[0] if kc else 0.0
    return dict(total=tot, stretch=st, bend=bd, shell=sh, torsion=tw, limits=lim, contact=tot - st - bd - sh - tw - lim)

def energy_function(sim, kc, E, friction=True):
    """(f, x): f(x) = total energy of sim at flat positions x INCLUDING the lagged contact friction (anchors as the next solve would see them), and the current x.
    For reaction forces by finite differences (stretch_test grip force, review 2026-12-11: energy_parts leaves friction out, so the load carried by stuck
    crossings at the grips was missing). The friction memory sim.fric_anchor is snapshotted and restored: calling this does not change the simulation."""
    import copy
    EA, EI = bend_stiffness(sim, E); off, seg, tri, l0, lbar = pack(sim); pairs, pm, _ = near_pairs(sim, off)
    x = np.vstack([y.X for y in sim.yarns]).ravel(); kb0 = baseline_curvature(sim, tri); sa = shell_args(sim); ta = twist_args(sim, tri, E)
    fr = None
    if friction:
        keep = copy.deepcopy(getattr(sim, 'fric_anchor', None))
        try: fr = friction_args(sim, x, pairs, pm, kc)
        finally: sim.fric_anchor = keep
    cr = corot_args(sim)
    def f(xx): return float(_ej(jnp.asarray(xx), l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, 2*sim.R, *sa, *ta, fr=fr, cr=cr))          # S6 18 Dec: jitted, as energy_parts (S5): eager _energy re-compiled _polar each call; stretch_test force() calls this 4 x per step -> LLVM OOM at pull step 112 (pa-t-anas-12-wale)
    return f, x

def energy_hvp(sim, kc, E, friction=True):
    """(hvp, x): hvp(w) = H(x) w, the Hessian of the same total energy as energy_function (lagged friction included when friction=True, i.e. every
    stuck crossing acts as a spring; friction=False drops it) at the current positions x, times a flat vector w. Forward-over-reverse
    (jax.jvp of jax.grad, Pearlmutter 1994): checked 2026-12-14 to equal a central difference of the gradient through the corotation polar; reverse-over-
    reverse fails there (lax.while_loop in _polar_f). The friction memory is snapshotted and restored. For stretch_test --probe (docs/research/FORCE_METHOD.md)."""
    import copy
    EA, EI = bend_stiffness(sim, E); off, seg, tri, l0, lbar = pack(sim); pairs, pm, _ = near_pairs(sim, off)
    x = np.vstack([y.X for y in sim.yarns]).ravel(); kb0 = baseline_curvature(sim, tri); sa = shell_args(sim); ta = twist_args(sim, tri, E)
    fr = None
    if friction:
        keep = copy.deepcopy(getattr(sim, 'fric_anchor', None))
        try: fr = friction_args(sim, x, pairs, pm, kc)
        finally: sim.fric_anchor = keep
    cr = corot_args(sim)
    g = jax.grad(lambda xx: _energy(xx, l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, 2*sim.R, *sa, *ta, fr=fr, cr=cr))
    hv = jax.jit(lambda xx, w: jax.jvp(g, (xx,), (w,))[1]); xj = jnp.asarray(x)
    return (lambda w: np.asarray(hv(xj, jnp.asarray(w, xj.dtype)))), x

# ---------------------------------------------------------------- FIRE (2026-11-27, K approved; Bitzek et al. 2006 PRL 97 170201 with the FIRE 2.0 corrections of Guenole et al. 2020 Comput. Mater. Sci. 175 109584)
# The same minimiser as shell_sim.make_fire, applied to the yarn energy _energy. The whole loop runs inside JAX (lax.scan, jitted once per array shape), so it runs on a GPU without a host
# round trip per iteration; SciPy L-BFGS-B runs on the CPU and needs one host call per iteration. Used when SOLVER == 'fire' (relax_job --solver fire); L-BFGS stays the default and is unchanged.
SOLVER = 'lbfgs'          # 'lbfgs' (default), 'fire', 'tr' (trust-region Newton-Krylov, 2026-12-16) or 'pn' (projected Newton, pn_solver.py, ghost 2026-12-16)
FIRE_CHUNK = 200          # steps per jitted call (UNSOURCED numerical choice)
FIRE_MAXIT = 20000         # step cap per relaxation round (UNSOURCED)
FIRE_REBUILD = 1000        # most FIRE steps between rebuilds of the contact pair list (UNSOURCED; review 2026-11-27: one list for a whole 20000-step solve let yarns pass through each other)
FIRE_GTOL_REL = 1e-6      # converged when max |grad| < FIRE_GTOL_REL x EA (dimensionless strain 1e-6; UNSOURCED)
_FIRE = {}

def _fire_chunk_impl(x, v, dt, a, npos, dtmax, lo, hi, *args):          # lo, hi: bounds on every coordinate
    def body(c, _):
        x, v, dt, a, npos, dtmax = c
        E, g = _vg(x, *args); F = -g; P = F @ v
        nv = jnp.sqrt(v @ v); nF = jnp.sqrt(F @ F) + 1e-300
        up = P > 0
        v = jnp.where(up, (1 - a)*v + a*nv*F/nF, 0.0); x = jnp.where(up, x, x - 0.5*dt*c[1])          # uphill: half step back and stop (FIRE)
        npos = jnp.where(up, npos + 1, 0); grow = up & (npos > 5)
        dt = jnp.where(grow, jnp.minimum(dt*1.1, dtmax), jnp.where(up, dt, dt*0.5)); a = jnp.where(grow, a*0.99, jnp.where(up, a, 0.1))
        v = v + dt*F; x = x + dt*v
        xc = jnp.clip(x, lo, hi); v = jnp.where(xc == x, v, 0.0); x = xc          # stopped at the bound: no speed into it
        return (x, v, dt, a, npos, dtmax), E
    (x, v, dt, a, npos, dtmax), Es = jax.lax.scan(body, (x, v, dt, a, npos, dtmax), None, length=FIRE_CHUNK)
    return x, v, dt, a, npos, Es[-1]

def _fire_fns():
    if 'run' not in _FIRE:
        _FIRE['run'] = jax.jit(lambda *a: _fire_chunk_impl(*a))          # a NEW function each time: jax.jit of the same function reuses its old trace (and the old limits)
        _FIRE['gfun'] = jax.jit(lambda x, *a: _vg(x, *a)[1])
        _FIRE['hvp'] = jax.jit(lambda x, w, *a: jax.jvp(lambda q: _FIRE['gfun'](q, *a), (x,), (w,))[1])
    return _FIRE

def fire_min(x0, args, maxit=20000, gtol=None, seed=1, box=None, fixed=None):
    """Minimise the yarn energy from x0 with FIRE. Returns (x, E, max|grad|, steps, converged). The time step limit dt_max = 1.5/sqrt(lambda_max), lambda_max of the Hessian by 30 power
    iterations at x0 (explicit stability needs dt < 2/sqrt(lambda_max); 1.5 is UNSOURCED). Steps are counted in multiples of FIRE_CHUNK.
    box: largest move of any coordinate from x0; returns early once one reaches it (the caller rebuilds the contact list). fixed: boolean mask of coordinates held at x0 (grips)."""
    F = _fire_fns(); args = jax.tree_util.tree_map(jnp.asarray, tuple(args)); x = jnp.asarray(x0, float)
    w = jnp.asarray(np.random.default_rng(seed).standard_normal(x.shape[0]))
    for _ in range(30):
        w = F['hvp'](x, w, *args); lmax = float(jnp.sqrt(w @ w)); w = w/lmax
    lim = np.inf if box is None else box; x_start = x; lo, hi = x - lim, x + lim
    if fixed is not None: fm = jnp.asarray(fixed, bool); lo = jnp.where(fm, x, lo); hi = jnp.where(fm, x, hi)
    dtmax = 1.5/np.sqrt(max(lmax, 1e-30)); EA = float(np.asarray(args[7])) if len(args) > 7 else 1.0
    if gtol is None: gtol = FIRE_GTOL_REL*max(EA, 1e-30)
    v = jnp.zeros_like(x); dt = jnp.asarray(0.1*dtmax); a = jnp.asarray(0.1); npos = jnp.asarray(0); dmax = jnp.asarray(dtmax); steps = 0; conv = False
    while steps < maxit:
        xb = x; x, v, dt, a, npos, E = F['run'](x, v, dt, a, npos, dmax, lo, hi, *args); steps += FIRE_CHUNK
        if not (np.isfinite(float(E)) and bool(jnp.isfinite(x).all())):          # blew up (a stiff wall beyond the step estimate): roll back, halve the step limit (as shell_sim.fire_min)
            x = xb; v = jnp.zeros_like(x); dmax = 0.5*dmax; dt = 0.1*dmax; a = jnp.asarray(0.1); npos = jnp.asarray(0)
            if float(dmax) < 1e-6*dtmax: break
            continue
        g = np.asarray(F['gfun'](x, *args), float)
        if fixed is not None: g = np.where(fixed, 0.0, g)          # a grip carries a reaction force: not part of convergence (as L-BFGS-B's projected gradient)
        if np.abs(g).max() < gtol: conv = True; break
        if box is not None and float(jnp.abs(x - x_start).max()) >= 0.999*box: break
    g = np.asarray(F['gfun'](x, *args), float)
    if fixed is not None: g = np.where(fixed, 0.0, g)
    return np.asarray(x, float), float(_vg(x, *args)[0]), float(np.abs(g).max()), steps, conv

# The contact list holds the pairs closer than 1.5 x 2R = 3R and is fixed during one solve. With every coordinate of a vertex moving at most R/(2 sqrt 3), a pair that is NOT listed
# stays farther than 3R - 2R/2 = 2R, so no contact is missed. Without the bound a large move takes yarns through each other (measured 2026-12-04: moves of 15 R per solve in the shell fold).
PASS_ALL = os.environ.get('AUX_PASS_ALL', '') == '1'          # ghost 2026-12-18: see relax(); default off
CONTACT_STEP = 0.5/np.sqrt(3.0)          # x R; from near_pairs' skin 1.5 (geometry)
TR_SKIN_EXTRA = 0.5          # tr only (2026-12-16, A/B 1: every tr pass stopped on the 0.29 R bound): list skin +0.5 (x 2R) -> step bound (0.5 + 0.5)/sqrt(3) R, 2 x (UNSOURCED numerical choice)

def relax(sim, E, kc, maxiter=300, rounds=4, verbose=False, step=None, fixed=None):
    """Minimise positions at fixed rest lengths. Contact pairs are rebuilt between rounds (positions move). fixed: boolean mask over the 3N coordinates held where they are (grips); both solvers."""
    if fixed is None and BAR_FIXED is not None: fixed = BAR_FIXED
    if fixed is not None and MACRO: raise ValueError('fixed coordinates are not supported with MACRO')
    if SOLVER == 'tr' and not MACRO: step = (step or CONTACT_STEP) + TR_SKIN_EXTRA/np.sqrt(3.0)          # matches near_pairs' wider tr skin (each extra 2R of skin = R per vertex)
    EA, EI = bend_stiffness(sim, E); sim.last_converged = False; sim.last_its = []          # 2026-12-15: per pass (iterations, hit maxiter, a vertex on the step bound), logged by shell_fold; no effect
    for r in range(rounds):
        off, seg, tri, l0, lbar = pack(sim); pairs, pm, npair = near_pairs(sim, off); kb0 = baseline_curvature(sim, tri); sa = shell_args(sim)
        ta = twist_args(sim, tri, E); x0 = np.vstack([y.X for y in sim.yarns]).ravel(); bfr = bend_friction_args(sim, x0, tri); args = (l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, 2*sim.R, *sa, *(ta or (None, 0.0, 0.0)), friction_args(sim, x0, pairs, pm, kc), bfr, corot_args(sim))
        if MACRO:       # variables: three scaled bending modes (unit = the edge of the sheet moves by about one yarn radius) + the positions, re-referenced to the current shape every round
            P = x0.reshape(-1, 3); c = 0.5*(P.max(0) + P.min(0)); L = np.maximum(P.max(0) - P.min(0), 10*sim.R); sc = np.array([8*sim.R/L[0]**2, 8*sim.R/L[1]**2, 4*sim.R/(L[0]*L[1])])
            f = lambda v: tuple(np.asarray(t, float) for t in _vgm(v, c, sc, *args)); res = minimize(f, np.r_[np.zeros(3), x0], jac=True, method='L-BFGS-B', options=dict(maxiter=maxiter, maxcor=30, ftol=1e-13, gtol=1e-9))
            k3 = res.x[:3]*sc; X = np.asarray(_warp(k3, res.x[3:].reshape(-1, 3), c), float); sim.macro_k = getattr(sim, 'macro_k', np.zeros(3)) + k3
        else:
            if SOLVER == 'fire':          # FIRE needs thousands of steps (the L-BFGS maxiter does not apply); the contact list is rebuilt every FIRE_REBUILD steps
                xf, done, conv, gtol = x0, 0, False, FIRE_GTOL_REL*max(EA, 1e-30)
                while done < FIRE_MAXIT:
                    xf, Ef, gmax, steps, conv = fire_min(xf, args, maxit=min(FIRE_REBUILD, FIRE_MAXIT - done), gtol=gtol, box=(step or CONTACT_STEP)*sim.R, fixed=fixed); done += steps          # always bounded: the list is only valid that far
                    watch(sim, np.vstack([y.X for y in sim.yarns]), xf.reshape(-1, 3), seg, off)
                    for y, o in zip(sim.yarns, off): y.X = xf.reshape(-1, 3)[o:o+len(y.X)].copy()
                    pairs, pm, npair = near_pairs(sim, off); args = (l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, 2*sim.R, *sa, *(ta or (None, 0.0, 0.0)), friction_args(sim, x0, pairs, pm, kc), bfr, corot_args(sim))          # friction anchored at the ROUND start, as in the L-BFGS branch (a re-anchor per rebuild let FIRE slide further)
                    gmax = float(np.abs(np.asarray(_fire_fns()['gfun'](jnp.asarray(xf), *jax.tree_util.tree_map(jnp.asarray, args))*(1.0 if fixed is None else ~np.asarray(fixed)))).max()); Ef = float(_vg(xf, *args)[0])
                    if gmax < gtol: conv = True; break          # converged WITH the rebuilt contact list
                    conv = False
                res = type('R', (), dict(x=xf, fun=Ef, nit=done, message=('FIRE converged' if conv else 'FIRE step cap'), gmax=gmax, conv=conv))(); X = xf.reshape(-1, 3)
            elif SOLVER == 'tr':          # 2026-12-16 (K: "build both, test them"): trust-region Newton-Krylov on exact JAX Hessian-vector products; same energy, same stop (max |grad| < 1e-6 EA)
                ja = jax.tree_util.tree_map(jnp.asarray, args); F = _fire_fns(); free = 1.0 if fixed is None else (~np.asarray(fixed)).astype(float)
                f = lambda x: tuple(np.asarray(v, float)*(1.0 if i == 0 else free) for i, v in enumerate(_vg(x, *ja)))          # grips: gradient and curvature rows zeroed, so they never move
                hp = lambda x, w: free*np.asarray(F['hvp'](jnp.asarray(x), jnp.asarray(free*w), *ja), float)
                lim = (step or CONTACT_STEP)*sim.R; drift = [False]          # one step <= lim (L2 >= any one vertex), and the pass stops once a vertex leaves the round's contact list (lim from x0), as the L-BFGS box
                def cb(intermediate_result):
                    if np.abs(intermediate_result.x - x0).max() >= 0.999*lim: drift[0] = True; raise StopIteration
                res = minimize(f, x0, jac=True, hessp=hp, method='trust-krylov', callback=cb, options=dict(maxiter=maxiter, gtol=FIRE_GTOL_REL*max(EA, 1e-30), initial_trust_radius=0.1*lim, max_trust_radius=lim))
                X = res.x.reshape(-1, 3); res.nit = int(res.nit) if (res.success or drift[0]) else max(int(res.nit), maxiter)          # failed without drifting = not converged (counted as the cap)
            elif SOLVER == 'pn':          # ghost 2026-12-16: projected Newton (pn_solver.py): PSD-projected sparse element Hessians + exact-Hessian PCG; same energy, box and stop
                import pn_solver
                res = pn_solver.minimize(x0, args, maxiter=maxiter, lim=None if step is None else step*sim.R, fixed=fixed); X = res.x.reshape(-1, 3)
            else:
                ja = jax.tree_util.tree_map(jnp.asarray, args)          # review 2026-12-12: once per solve, not per iteration (the corotation neighbourhoods are ~150 MB per 100k vertices)
                f = lambda x: tuple(np.asarray(v, float) for v in _vg(x, *ja))
                box = None if step is None else Bounds(x0 - step*sim.R, x0 + step*sim.R)          # step (x R, L-BFGS only): see CONTACT_STEP
                if fixed is not None:
                    lo = np.full_like(x0, -np.inf) if box is None else box.lb.copy(); hi = np.full_like(x0, np.inf) if box is None else box.ub.copy(); lo[fixed] = hi[fixed] = x0[fixed]; box = Bounds(lo, hi)
                res = minimize(f, x0, jac=True, method='L-BFGS-B', bounds=box, options=dict(maxiter=maxiter, maxcor=30, ftol=1e-13, gtol=FIRE_GTOL_REL*max(EA, 1e-30))); X = res.x.reshape(-1, 3)          # same stop as FIRE (max |grad| < 1e-6 EA); the old absolute 1e-9 was never reached, so every solve ran to its cap
        if SOLVER != 'fire' or MACRO: watch(sim, x0.reshape(-1, 3), X, seg, off)
        sim.last_its.append((int(res.nit), (not res.conv) if (SOLVER == 'fire' and not MACRO) else int(res.nit) >= maxiter, step is not None and bool(np.abs(X.ravel() - x0).max() >= 0.999*step*sim.R)))
        for y, o in zip(sim.yarns, off): y.X = X[o:o+len(y.X)].copy()
        if verbose: print('   relax round %d: %d pairs, E %.6g, %d its, %s' % (r+1, npair, res.fun, res.nit, res.message if isinstance(res.message, str) else res.message.decode()) + ('' if not MACRO else '   macro bend kx %+.4g ky %+.4g twist %+.4g (added this round)' % tuple(k3)), flush=True)
        if (getattr(res, 'conv', False) if (SOLVER in ('fire', 'pn') and not MACRO) else res.nit < maxiter and (step is None or np.abs(X.ravel() - x0).max() < 0.999*step*sim.R)):          # a vertex on the bound: not converged
            sim.last_converged = True
            if not PASS_ALL: break          # ghost 2026-12-18 opt-in (AUX_PASS_ALL=1): keep doing this round's passes after a converged one (each pass drags the friction anchors again; the round's own work - corotation lag, migration, energy, checkpoint - runs once per round)

def min_axis_distance(sim, skip=6):
    P = np.vstack([y.X for y in sim.yarns]); yid = np.concatenate([[getattr(y, 'origin', k)]*len(y.X) for k, y in enumerate(sim.yarns)]); ix = np.arange(len(P))          # global index: within one yarn the same differences as before; across the pieces of a cut yarn (origin, stretch_test) still the distance along it
    pr = cKDTree(P).query_pairs(2*sim.R*1.5, output_type='ndarray')
    pr = pr[(yid[pr[:, 0]] != yid[pr[:, 1]]) | (np.abs(ix[pr[:, 0]] - ix[pr[:, 1]]) > skip)]
    return float(np.linalg.norm(P[pr[:, 0]] - P[pr[:, 1]], axis=1).min()) if len(pr) else float('inf')