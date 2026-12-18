"""Ghost 2026-12-18: relax_solver.friction_args' anchor update was vectorised (the per-pair python loop was 27 % of a 12 x 12 garter
round). This test runs the OLD loop (kept here verbatim) and the new code on the same pairs over several chained solves - stuck pairs,
sliding pairs, a pair exactly at its anchor (m = 0), new pairs, pairs dropped from the mask - and checks the anchors (A) and the stored
memory agree. Run: python tests/test_friction_anchor_vec.py"""
import os, sys, copy
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv


def old_update(mem, pairs, pmask, vf, nf, eps):          # the pre-2026-12-18 loop, verbatim
    Af = vf.copy()
    for k, (i, j) in enumerate(pairs):
        a = mem[1].get((int(i), int(j)))
        if a is not None:
            u = vf[k] - a; ut = u - np.dot(u, nf[k])*nf[k]; m = np.linalg.norm(ut)
            Af[k] = vf[k] - ut*min(1.0, eps/m) if m > 0 else vf[k] - ut
    mem[1].clear(); mem[1].update({(int(i), int(j)): Af[k] for k, (i, j) in enumerate(pairs) if pmask[k]})
    return Af


def main():
    rng = np.random.default_rng(7); N, R = 400, 1.0
    sim = type('S', (), {})(); sim.R = R; sim.params = type('P', (), dict(mu=0.5))(); sim.fric_anchor = None
    keep_f, keep_o = sv.FRICTION, sv.OUTER; sv.FRICTION = True; sv.OUTER = None
    try:
        X = rng.normal(size=(N, 3))*3.0; ref = None; worst = 0.0
        for solve in range(6):
            pairs = np.array(sorted({(int(a), int(b)) for a, b in rng.integers(0, N, size=(900, 2)) if a != b}))
            if solve and ref is not None:          # half the pairs carried over from the last solve (they have anchors)
                old_keys = np.array(list(ref[1].keys())); pairs = np.unique(np.vstack([pairs[:450], old_keys[:len(old_keys)//2]]), axis=0)
            pm = (rng.random(len(pairs)) > 0.2).astype(float)
            if solve == 3 and ref is not None and len(ref[1]):          # one pair exactly at its anchor (m = 0) on the old side
                k0 = next(iter(ref[1].keys())); hit = np.flatnonzero((pairs[:, 0] == k0[0]) & (pairs[:, 1] == k0[1]))
                if len(hit): X[k0[0]] = X[k0[1]] + ref[1][k0]
            x0 = X.ravel().copy()
            # reference: old loop on the same inputs as friction_args sees
            v = X[pairs[:, 0]] - X[pairs[:, 1]]; d = np.linalg.norm(v, axis=1); nrm = v/np.maximum(d, 1e-12)[:, None]
            if ref is None: ref = (N, {}, False)
            Aold = old_update(ref, pairs, pm, v, nrm, 0.01*R)
            A, nrm_new, muFn, eps = sv.friction_args(sim, x0, pairs, pm, 1.0)
            worst = max(worst, float(np.abs(A - Aold).max()))
            assert np.array_equal(nrm_new, nrm), 'normals changed'
            assert sim.fric_anchor[1].keys() == ref[1].keys(), 'memory keys differ at solve %d' % solve
            dm = max((float(np.abs(sim.fric_anchor[1][k] - ref[1][k]).max()) for k in ref[1]), default=0.0); worst = max(worst, dm)
            X = X + rng.normal(size=X.shape)*0.006*R + (rng.random((N, 1)) < 0.3)*rng.normal(size=(N, 3))*0.05*R          # some stick, some slide
        snap = copy.deepcopy(sim.fric_anchor); assert snap[1].keys() == sim.fric_anchor[1].keys()          # deepcopy (energy_parts' snapshot) still works
        print('largest difference old loop vs vectorised (anchors and memory): %.3g (must be 0: bit-identical)' % worst)
        assert worst == 0.0, worst
        print('ALL OK')
    finally:
        sv.FRICTION, sv.OUTER = keep_f, keep_o


if __name__ == '__main__':
    main()
