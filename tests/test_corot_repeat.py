"""Ghost 2026-12-18: relax_solver.set_corot skips a repeat call at the same positions (the drivers call it at the end of a round and again
at the start of the next). Checks: the repeat gives bit-identical kb0 to a fresh computation (with and without the corotation blend),
moved positions or an externally changed kb0 recompute. Run: python tests/test_corot_repeat.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv


def fresh(X, P0, kbf, nb, kb_prev):          # what set_corot computes without any skip
    s = type('S', (), {})(); s.kb0 = None if kb_prev is None else kb_prev.copy(); s._corot_last = None
    sv.set_corot(s, X, P0, kbf, nb); return s.kb0


def main():
    rng = np.random.default_rng(3); N = 600
    P0 = np.c_[rng.random((N, 2))*20.0, rng.normal(size=N)*0.1]; ix = np.arange(N)
    nb = sv.corotation_neighbours(P0, ix, k=16); kbf = rng.normal(size=(N, 3))*0.1
    keep = sv.COROT_BLEND
    try:
        for blend in (None, (1e-9, 1e-2)):
            sv.COROT_BLEND = blend; sim = type('S', (), {})(); sim.kb0 = None
            th = 0.3; Rz = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]])
            X1 = P0 @ Rz.T + rng.normal(size=P0.shape)*0.05
            X1[:20] = X1[:20]*np.array([1, 1, -1])          # a few mirrored (unhealthy) neighbourhoods for the blend
            sv.set_corot(sim, X1, P0, kbf, nb); a = sim.kb0.copy(); ref = fresh(X1, P0, kbf, nb, a)
            calls = [0]; real = sv.frame_rotations_chunked
            def counting(*args, **kw): calls[0] += 1; return real(*args, **kw)
            sv.frame_rotations_chunked = counting
            try:
                sv.set_corot(sim, X1.copy(), P0, kbf, nb)          # repeat, same positions (new array object)
                assert calls[0] == 0, 'repeat was not skipped'
                assert np.array_equal(sim.kb0, a) and np.array_equal(sim.kb0, ref), 'repeat differs from a fresh call'
                X2 = X1.copy(); X2[5] += 1e-9          # moved by 1e-9: must recompute
                sv.set_corot(sim, X2, P0, kbf, nb); assert calls[0] == 1, 'moved positions were not recomputed'
                b = sim.kb0.copy(); sim.kb0 = b*1.0000001          # kb0 changed by someone else: must recompute
                sv.set_corot(sim, X2, P0, kbf, nb); assert calls[0] == 2, 'changed kb0 was not recomputed'
            finally:
                sv.frame_rotations_chunked = real
            print('blend %s: repeat skipped and identical; changes recompute' % (blend,))
        print('ALL OK')
    finally:
        sv.COROT_BLEND = keep


if __name__ == '__main__':
    main()
