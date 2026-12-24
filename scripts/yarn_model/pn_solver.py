#!/usr/bin/env python3
"""pn_solver.py - projected Newton for the yarn energy relax_solver._energy (relax_solver.SOLVER = 'pn'; ghost session 2026-12-16).

WHY. Every L-BFGS-B pass of the long relaxations stops at its 300-iteration cap (REPORT_NOTES 6.63: n1 jersey / garter / rib / seed, 900 rounds,
'c' on every pass) and the unpreconditioned trust-region Newton-Krylov ('tr') pays many Hessian-vector products per step. The energy is stiff in
the axial direction (EA / l0 ~ 600 N/mm per segment) and soft in bending (EI / l^3 ~ 4 N/mm per segment, far less for fabric-scale modes), so
its Hessian is badly conditioned; quasi-Newton memory (30 pairs) cannot represent it. The standard remedy for stiff rod / contact systems is
Newton's method with a sparse factorised Hessian in which every element block is projected to positive semi-definite (Teran, Sifakis, Irving &
Fedkiw 2005, Proc. SCA 181-190, "projected Newton"; Li et al. 2020, ACM TOG 39(4) 49, Incremental Potential Contact, Alg. 1). Purely numerical:
the energy, its minimum, the stop rule and the contact-list box are the same as the L-BFGS-B branch of relax_solver.relax.

METHOD (one solver pass = one contact list, as the other solvers):
  H~ = sum of PSD-projected element Hessians of the LOCAL terms of _energy, assembled sparse (3N x 3N):
       axial springs (Hooke or the measured law, strain limit), knitted-edge ties, contact core and soft outer phase (Neckar law), lagged
       Coulomb friction, bending (+ bend-radius limit, bend friction), table, shell hold (cell means).
       Radial pair terms f(|v|): block f'' n n^T + (f'/|v|)(I - n n^T) with each eigenvalue clipped at 0 (closed form, no eigensolver);
       bending: 9 x 9 JAX Hessian per triplet, eigen-clipped. Left out of H~: the corotation coupling (rest curvature turned with each vertex's
       64-neighbour frame; kb0 is frozen at the current frame for H~), the loop-spacing limit and the twist drive: H~ is a preconditioner, the
       gradient and the line search use the EXACT energy, so leaving terms out costs speed, never correctness.
  Direction: solve (H~ + lam D) d = -g on the free coordinates (D = diag H~, Levenberg-Marquardt damping; sparse LU), then PN_PCG steps of
       preconditioned conjugate gradients on the EXACT Hessian-vector product (relax_solver._fire_fns hvp), stopped at negative curvature.
  Step: largest alpha <= 1 that keeps every coordinate in the pass box [x0 - lim, x0 + lim]; Armijo backtracking (c1 = 1e-4) on the exact
       energy; on failure lam x 10 and a new direction. Stop: max |grad| (free coordinates) < gtol (= 1e-6 EA, as L-BFGS / FIRE / tr), or a
       coordinate reached the box ('b': the caller rebuilds the contact list), or maxiter Newton steps ('c').
Numerical constants (lam start, PCG steps, Armijo c1) are UNSOURCED numerical choices, like the other solvers' caps.
"""
import os, time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import jax, jax.numpy as jnp
import relax_solver as sv

PN_PCG = 4            # PCG steps on the exact Hessian per Newton step (0 = pure projected Newton). UNSOURCED numerical choice
PN_LAM0 = 1e-8        # initial Levenberg-Marquardt damping (x diag H~). UNSOURCED
PN_BOX_ITS = 3        # projected mode: once a coordinate is held on the box, at most this many more Newton steps in the pass (the box minimum itself is
                      # not the goal: the caller rebuilds the contact list and goes on). UNSOURCED numerical choice
PN_PROJ = False       # False (default, measured best 2026-12-16): scale each Newton step to the contact-list box and end the pass there, so the list is
                      # rebuilt after every step that reaches the box. True: Bertsekas projected Newton inside the box (more progress per pass, but
                      # many more steps; garter 12 x 12 from round 900, 600 s laptop: scaled -2.38 %, projected+cap 3 -1.03 %, L-BFGS -0.24 %)
PN_LAM_MAX = 1e6      # give up the pass beyond this damping (the direction is then plain scaled gradient). UNSOURCED
VERBOSE = False       # print one line per pass (timings); set by the benchmark / --verbose drivers
for _k, _f in (('PN_PCG', int), ('PN_LAM0', float), ('PN_BOX_ITS', int), ('PN_PROJ', lambda v: v == '1'), ('VERBOSE', lambda v: v == '1')):          # benchmark overrides: env PN_PCG=.. etc.
    if os.environ.get(_k if _k != 'VERBOSE' else 'PN_VERBOSE') is not None: globals()[_k] = _f(os.environ[_k if _k != 'VERBOSE' else 'PN_VERBOSE'])
LAZY = int(os.environ.get('PN_LAZY', '0') or 0)          # ghost 2026-12-19 (opt-in, default 0 = off): reuse the factorised H~ for up to LAZY Newton steps, ACROSS passes (lazy Hessian,
                      # Doikov, Chayti & Jaggi 2023, ICML); the exact-Hessian PCG corrects the stale preconditioner; a failed line search refreshes it
LAZY_PCG = int(os.environ.get('PN_LAZY_PCG', '0') or 0)  # PCG steps with a reused factor (0 = PN_PCG)
_LZ = dict(lu=None, n=-1, age=0, lam=0.0)
STATS = []            # per pass: dict(its, conv, bound, t_asm, t_fac, t_pcg, t_ls, n_e) for benchmarks (cleared by the caller)

_I3 = np.eye(3)

def _blocks_pair(v, fp, fpp):
    """3 x 3 PSD blocks K of radial pair energies f(|v|) at difference vectors v (n x 3): f'' n n^T + (f'/d)(I - n n^T), each eigenvalue >= 0."""
    d = np.sqrt(np.sum(v*v, 1) + 1e-30); n = v/d[:, None]; nn = n[:, :, None]*n[:, None, :]
    a = np.maximum(fpp, 0.0); b = np.maximum(fp/d, 0.0)
    return a[:, None, None]*nn + b[:, None, None]*(_I3[None] - nn)

def _coo_pair(ia, ib, K, rows, cols, vals):
    """Scatter pair blocks: +K at (a,a), (b,b); -K at (a,b), (b,a)."""
    t = np.arange(3)
    for p, q, s in ((ia, ia, 1.0), (ib, ib, 1.0), (ia, ib, -1.0), (ib, ia, -1.0)):
        rows.append(np.broadcast_to(3*p[:, None, None] + t[None, :, None], K.shape).ravel())
        cols.append(np.broadcast_to(3*q[:, None, None] + t[None, None, :], K.shape).ravel()); vals.append((s*K).ravel())

def _psd(H):
    """Clip the eigenvalues of each symmetric block at 0."""
    w, V = np.linalg.eigh(0.5*(H + np.swapaxes(H, 1, 2)))
    return np.einsum('nij,nj,nkj->nik', V, np.maximum(w, 0.0), V)

_JIT = {}
def _seg_derivs():
    """(f'(l), f''(l)) of the per-segment axial energy (Hooke or relax_solver.LAW, + strain limit), vectorised; rebuilt when the law changes."""
    key = ('seg', id(sv.LAW), sv.STRAIN_LIMIT, sv.STRAIN_STIFF)
    if key not in _JIT:
        def f(l, l0, EA):
            if sv.LAW is None: e = 0.5*EA*(l - l0)**2/l0
            else:
                K, T, S, W = (jnp.asarray(sv.LAW[k]) for k in ('K', 'T', 'S', 'W')); eps = (l - l0)/l0
                k = jnp.clip(jnp.searchsorted(K, eps, side='right') - 1, 0, K.shape[0] - 1); dd = eps - K[k]
                e = EA*l0*(W[k] + T[k]*dd + 0.5*S[k]*dd*dd)
            if sv.STRAIN_LIMIT is not None: e = e + 0.5*EA*sv.STRAIN_STIFF*l0*jnp.maximum(0.0, (l - l0)/l0 - sv.STRAIN_LIMIT)**2
            return e
        g = jax.grad(f); h = jax.grad(g)
        _JIT[key] = jax.jit(jax.vmap(lambda l, l0, EA: (g(l, l0, EA), h(l, l0, EA)), in_axes=(0, 0, None)))
    return _JIT[key]

def _outer_derivs():
    """(f'(d), f''(d)) per unit weight of the soft outer contact phase Phi(d) (relax_solver.outer_law: h = -Phi')."""
    key = ('outer', sv.OUTER)
    if key not in _JIT:
        hf = lambda d: sv.outer_law(d, jnp)[1]; hp = jax.grad(hf)
        _JIT[key] = jax.jit(jax.vmap(lambda d: (-hf(d), -hp(d))))
    return _JIT[key]

def _bend_hess():
    """9 x 9 Hessian per triplet of the bending energy with a FIXED rest curvature (+ bend-radius limit, + bend friction)."""
    key = ('bend', sv.BEND_MIN, sv.BEND_STIFF)
    if key not in _JIT:
        def e(x9, kb0, lbar, EI, KA, wM, beps):
            e1 = x9[3:6] - x9[0:3]; e2 = x9[6:9] - x9[3:6]
            n1 = jnp.sqrt(e1 @ e1 + 1e-30); n2 = jnp.sqrt(e2 @ e2 + 1e-30)
            kb = 2.0*jnp.cross(e1, e2)/(n1*n2 + e1 @ e2 + 1e-12); kd = kb - kb0
            E = 0.5*EI*(kd @ kd)/lbar
            if sv.BEND_MIN is not None: E = E + 0.5*EI*sv.BEND_STIFF*lbar*jnp.maximum(0.0, jnp.sqrt(kb @ kb + 1e-30)/lbar - 1.0/sv.BEND_MIN)**2
            dk = kb - KA; E = E + wM*(jnp.sqrt(dk @ dk + beps*beps) - beps)
            return E
        _JIT[key] = jax.jit(jax.vmap(jax.hessian(e), in_axes=(0, 0, 0, None, 0, 0, None)))
    return _JIT[key]

def _corot_kb0():
    key = ('corot', sv.COROT_BLEND)          # the blend is read when traced; a new lambda per key, as jax.jit reuses the old trace of the same function
    if key not in _JIT: _JIT[key] = jax.jit(lambda *a: sv._corot_inside(*a))
    return _JIT[key]

def assemble(x, args, wv=None):
    """H~ (scipy CSR, 3N x 3N, symmetric PSD) at flat positions x for relax_solver.relax's args tuple (see module note)."""
    (l0, seg, tri, lbar, kb0, pairs, pm, EA, EI, kc, R2, cell, tgt, cnt, ks, tq, GJ, tau0, fr, bfr, cr) = args
    X = np.asarray(x, float).reshape(-1, 3); N = len(X); rows, cols, vals = [], [], []
    seg = np.asarray(seg); tri = np.asarray(tri); l0 = np.asarray(l0, float); lbar = np.asarray(lbar, float); EA = float(EA); EI = float(EI); kc = float(kc)
    # axial springs
    v = X[seg[:, 1]] - X[seg[:, 0]]; l = np.sqrt(np.sum(v*v, 1) + 1e-30)
    fp, fpp = (np.asarray(t) for t in _seg_derivs()(jnp.asarray(l), jnp.asarray(l0), EA))
    _coo_pair(seg[:, 1], seg[:, 0], _blocks_pair(v, fp, fpp), rows, cols, vals)
    # knitted-edge ties (tension only)
    if sv.TIES is not None:
        ti, tj, tL = (np.asarray(t) for t in sv.TIES); v = X[ti] - X[tj]; dt = np.sqrt(np.sum(v*v, 1) + 1e-30)
        _coo_pair(ti, tj, _blocks_pair(v, EA*np.maximum(0.0, dt - tL)/tL, EA*(dt > tL)/tL), rows, cols, vals)
    # contact: stiff core + soft outer phase (listed pairs only)
    pr = np.asarray(pairs); pmk = np.asarray(pm, float); on = pmk > 0; pr = pr[on]; pmk = pmk[on]
    if len(pr):
        v = X[pr[:, 0]] - X[pr[:, 1]]; d = np.sqrt(np.sum(v*v, 1) + 1e-30); c = sv.CORE*float(R2)
        fp = -kc*pmk*np.maximum(0.0, c - d); fpp = kc*pmk*(d < c)
        if sv.OUTER is not None:
            sl = np.asarray(seg); wv = 0.5*(np.bincount(sl[:, 0], l0, N) + np.bincount(sl[:, 1], l0, N)) if wv is None else wv; w2 = sv.OUTER[1]*pmk*wv[pr[:, 0]]*wv[pr[:, 1]]
            n = len(d); dp = np.full(-(-n//8192)*8192, float(d[0])); dp[:n] = d     # pad to a multiple of 8192 (as near_pairs): one compile per size, not per active-pair count (unpadded leaked JIT code -> LLVM OOM on Kaggle, S5)
            op, opp = (np.asarray(t)[:n] for t in _outer_derivs()(jnp.asarray(dp))); fp = fp + w2*op; fpp = fpp + w2*opp
        _coo_pair(pr[:, 0], pr[:, 1], _blocks_pair(v, fp, fpp), rows, cols, vals)
    # lagged Coulomb friction: muFn (sqrt(|u_t|^2 + eps^2) - eps), u = v - A, u_t = (I - n n^T) u  ->  PSD block muFn/s (P - u_t u_t^T / s^2)
    if fr is not None:
        A, nrm, muFn, eps = (np.asarray(t, float) if i < 3 else float(t) for i, t in enumerate(fr)); prf = np.asarray(pairs); k = muFn > 0
        if k.any():
            v = X[prf[k, 0]] - X[prf[k, 1]]; u = v - A[k]; n = nrm[k]; ut = u - np.sum(u*n, 1)[:, None]*n; P = _I3[None] - n[:, :, None]*n[:, None, :]
            if sv.FRICTION_LAW == 'ipc':          # f0(m): Hessian (f1/m)(P - t t^T) + f1' t t^T, t = u_t/m; both coefficients >= 0
                m = np.sqrt(np.sum(ut*ut, 1) + 1e-30*eps*eps); t = ut/m[:, None]; tt = t[:, :, None]*t[:, None, :]; inside = m < eps
                a = np.where(inside, 2.0/eps - m/eps**2, 1.0/m); b = np.where(inside, 2.0/eps - 2.0*m/eps**2, 0.0)
                K = muFn[k][:, None, None]*(a[:, None, None]*(P - tt) + b[:, None, None]*tt)
            else:
                s = np.sqrt(np.sum(ut*ut, 1) + eps*eps); K = (muFn[k]/s)[:, None, None]*(P - ut[:, :, None]*ut[:, None, :]/(s*s)[:, None, None])
            _coo_pair(prf[k, 0], prf[k, 1], K, rows, cols, vals)
    # bending (rest curvature frozen in the current corotated frame)
    if len(tri):
        kb0c = np.asarray(_corot_kb0()(jnp.asarray(X), *(jnp.asarray(t) for t in cr), jnp.asarray(kb0))) if cr is not None else np.asarray(kb0, float)
        if bfr is not None: KA, wM, beps = np.asarray(bfr[0], float), np.asarray(bfr[1], float), float(bfr[2])
        else: KA, wM, beps = np.zeros((len(tri), 3)), np.zeros(len(tri)), 1.0
        H = _psd(np.asarray(_bend_hess()(jnp.asarray(X[tri].reshape(-1, 9)), jnp.asarray(kb0c), jnp.asarray(lbar), EI, jnp.asarray(KA), jnp.asarray(wM), beps)))
        idx = (3*tri[:, :, None] + np.arange(3)[None, None, :]).reshape(-1, 9)
        rows.append(np.broadcast_to(idx[:, :, None], H.shape).ravel()); cols.append(np.broadcast_to(idx[:, None, :], H.shape).ravel()); vals.append(H.ravel())
    # table under the yarn (gravity option): 0.5 kc max(0, sg z0 + R - sg z)^2 on z
    if sv.GRAVITY is not None:
        w, z0, sg = sv.GRAVITY; act = (sg*z0 + 0.5*float(R2) - sg*X[:, 2]) > 0; iz = 3*np.flatnonzero(act) + 2
        rows.append(iz); cols.append(iz); vals.append(np.full(len(iz), kc))
    # shell hold: 0.5 ks sum_c cnt_c |mean_c - tgt_c|^2  ->  ks / cnt_c on every vertex pair of a cell (each coordinate)
    if float(ks) > 0:
        cl = np.asarray(cell); cn = np.asarray(cnt, float); order = np.argsort(cl, kind='stable'); starts = np.r_[0, np.cumsum(np.bincount(cl, minlength=len(cn)))]
        for c in range(len(cn)):
            vi = order[starts[c]:starts[c + 1]]
            if len(vi) == 0: continue
            for a in range(3):
                q = 3*vi + a; rows.append(np.repeat(q, len(q))); cols.append(np.tile(q, len(q))); vals.append(np.full(len(q)*len(q), float(ks)/cn[c]))
    r = np.concatenate(rows); c = np.concatenate(cols); val = np.concatenate(vals)
    return sp.csr_matrix((val, (r, c)), shape=(3*N, 3*N))

def minimize(x0, args, maxiter=300, gtol=None, lim=None, fixed=None, verbose=False, ops=None):
    """Projected-Newton minimisation of relax_solver._energy from x0 (flat) with relax_solver.relax's args. lim: largest move of any coordinate
    from x0 (the contact-list box; None = unbounded). fixed: boolean mask of coordinates held at x0. Returns an object with x, fun, nit,
    message, conv (gradient converged on every free coordinate), bound (a coordinate reached the box), gmax.
    PN_PROJ True: Bertsekas' projected Newton in the box (SIAM J. Control Optim. 20 (1982) 221): coordinates on the box whose gradient points
    out of it are held for the step, the Newton step is taken in the others and searched along the projected path; the pass ends at the
    box-constrained minimum (then 'b' if a coordinate sits on the box: the caller rebuilds the contact list) - what an L-BFGS-B pass seeks.
    PN_PROJ False: the whole step is scaled until the first coordinate touches the box, and the pass ends there.
    ops (tile_sim): (value and gradient at x, exact Hessian at x times w, sparse H~ at x) of another energy; of args only EA (args[7]) is then used."""
    if ops is None: ja = jax.tree_util.tree_map(jnp.asarray, tuple(args)); F = sv._fire_fns(); ops = (lambda x: sv._vg(jnp.asarray(x), *ja), lambda x, w: F['hvp'](jnp.asarray(x), jnp.asarray(w), *ja), lambda x: assemble(x, args))
    EA = float(np.asarray(args[7])); gtol = sv.FIRE_GTOL_REL*max(EA, 1e-30) if gtol is None else gtol
    free = np.ones(len(x0), bool) if fixed is None else ~np.asarray(fixed, bool)
    lo = np.full(len(x0), -np.inf) if lim is None else x0 - lim; hi = np.full(len(x0), np.inf) if lim is None else x0 + lim; tolb = 0.0 if lim is None else 1e-9*lim
    def vg(x):
        E, g = ops[0](x); g = np.asarray(g, float).copy(); g[~free] = 0.0; return float(E), g
    x = np.asarray(x0, float).copy(); E, g = vg(x); lam = PN_LAM0; st = dict(its=0, conv=False, bound=False, t_asm=0.0, t_fac=0.0, t_pcg=0.0, t_ls=0.0, n_e=1)
    msg = 'maxiter'; it = -1; held_at = None
    for it in range(maxiter):
        act = ((x <= lo + tolb) & (g > 0)) | ((x >= hi - tolb) & (g < 0)) if (PN_PROJ and lim is not None) else np.zeros(len(x), bool)
        fa = free & ~act; fi = np.flatnonzero(fa)
        if act.any() and held_at is None: held_at = it
        if held_at is not None and it - held_at >= PN_BOX_ITS: msg = 'box steps'; break
        if np.abs(g[fa]).max(initial=0.0) < gtol: msg = 'converged' if not act.any() else 'box minimum'; break
        def hv(w):
            ww = np.zeros(len(x)); ww[fi] = w; return np.asarray(ops[1](x, ww), float)[fi]
        stale = bool(LAZY and _LZ['lu'] is not None and _LZ['n'] == len(fi) and _LZ['age'] < LAZY)          # ghost 2026-12-19 lazy Hessian
        if not stale:
            t0 = time.time(); H = ops[2](x)[fi][:, fi].tocsc(); D = np.maximum(H.diagonal(), 1e-12*max(H.diagonal().max(), 1e-30)); st['t_asm'] += time.time() - t0
        gf = g[fi]; ok = False; npcg = (LAZY_PCG or PN_PCG) if stale else PN_PCG
        while lam <= PN_LAM_MAX:
            t0 = time.time()
            if stale: lu = _LZ['lu']; _LZ['age'] += 1; st['reuse'] = st.get('reuse', 0) + 1
            else:
                try: lu = spla.splu((H + sp.diags(lam*D)).tocsc(), permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0.0, options=dict(SymmetricMode=True))
                except RuntimeError: lam *= 10.0; st['t_fac'] += time.time() - t0; continue
                if LAZY: _LZ.update(lu=lu, n=len(fi), age=0, lam=lam)
            st['t_fac'] += time.time() - t0; t0 = time.time()
            # preconditioned CG on the exact Hessian (Steihaug-type: stop at negative curvature, keep the last descent iterate)
            r = -gf; z = lu.solve(r); p = z.copy(); d = z; rz = r @ z
            if npcg > 0:
                d = np.zeros_like(gf)
                for k in range(npcg):
                    Hp = hv(p); pHp = p @ Hp
                    if pHp <= 0:
                        if k == 0: d = z
                        break
                    a = rz/pHp; d = d + a*p; r = r - a*Hp
                    if np.sqrt(r @ r) < 1e-3*np.sqrt(gf @ gf): break
                    z = lu.solve(r); rz1 = r @ z; p = z + (rz1/rz)*p; rz = rz1
            st['t_pcg'] += time.time() - t0
            dg = d @ gf
            if not np.isfinite(dg) or dg >= 0: d = lu.solve(-gf); dg = d @ gf          # the preconditioned gradient is always a descent direction (H~ + lam D is PD)
            full = np.zeros(len(x)); full[fi] = d
            if PN_PROJ or lim is None: amax = 1.0
            else:
                with np.errstate(divide='ignore', invalid='ignore'):          # largest step inside the box
                    amax = float(np.min(np.where(full > 0, (hi - x)/full, np.where(full < 0, (lo - x)/full, np.inf))))
                amax = min(1.0, max(amax, 0.0))
            a = amax; t0 = time.time()
            while a > 1e-10*max(amax, 1e-300):
                xn = np.minimum(np.maximum(x + a*full, lo), hi); s = xn - x; gs = g @ s; En, gn = vg(xn); st['n_e'] += 1
                if gs < 0 and np.isfinite(En) and En <= E + 1e-4*gs: ok = True; break          # Armijo along the projected path (Bertsekas 1982, eq. 13)
                a *= 0.5
            st['t_ls'] += time.time() - t0
            if ok: break
            if stale:          # the reused factor gave no descent step: refresh it (assemble + factor at x) and retry before damping
                stale = False; _LZ['lu'] = None; t0 = time.time(); H = ops[2](x)[fi][:, fi].tocsc(); D = np.maximum(H.diagonal(), 1e-12*max(H.diagonal().max(), 1e-30)); st['t_asm'] += time.time() - t0; npcg = PN_PCG; continue
            lam *= 10.0
        st['its'] = it + 1
        if not ok: msg = 'line search failed (lam %.1e)' % lam; break
        x, E, g = xn, En, gn; lam = max(lam/3.0, PN_LAM0)
        if verbose: print('   pn %3d: E %.10g  max|g| %.3e  alpha %.3g  lam %.1e  held %d' % (it + 1, E, np.abs(g).max(), a, lam, int(act.sum())), flush=True)
        if not PN_PROJ and lim is not None and amax < 1.0 and a >= 0.999*amax: msg = 'step bound'; break
    else:
        st['its'] = maxiter
    st['bound'] = bool(lim is not None and np.abs(x - x0).max() >= 0.999*lim)
    st['conv'] = bool(np.abs(g).max() < gtol)
    if st['conv']: msg = 'converged'
    st['msg'] = msg; STATS.append(st)
    if VERBOSE: print('   pn pass: %d steps (%s), E %.8g, max|g| %.2e, asm %.1f s, fac %.1f s, pcg %.1f s, ls %.1f s (%d energies)' % (st['its'], msg, E, np.abs(g).max(), st['t_asm'], st['t_fac'], st['t_pcg'], st['t_ls'], st['n_e']), flush=True)
    return type('R', (), dict(x=x, fun=E, nit=st['its'], message='PN ' + msg, conv=st['conv'], bound=st['bound'], gmax=float(np.abs(g).max())))()
