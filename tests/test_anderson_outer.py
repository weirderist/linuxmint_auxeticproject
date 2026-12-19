"""Ghost 2026-12-19: Anderson acceleration of relax_state.run's outer round map (opt-in env AUX_AA=m) and the on_settle hook.
(1) relax_state.Anderson on a slowly contracting linear map (5 modes at 0.97-0.999): AA(10) converges where the plain iteration barely moves.
(2) rs.run on a fake sim whose round is a slow creep toward x* (contacts and migration stubbed): with AA (m = 5) it settles in far fewer
    rounds than plain, at the same fixed point; with AA off the run is unchanged (same round count as the plain loop).
(3) on_settle: a driver hook called when the stall rule would stop; returning True continues the run (next phase), False stops it.
Run: python tests/test_anderson_outer.py"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import relax_state as rs


class FakeSim:
    def __init__(self, n=40, outer=3000, rate=None, seed=0):
        rng = np.random.default_rng(seed)
        self.params = rs.Params(); self.params.outer_max = outer; self.params.stall_tol = 1e-9; self.params.stall_rounds = 3; self.params.stall_move = 1e-4
        self.params.creep_tau = 0.0; self.params.capstan_slip = False
        self.R = 1.0; self.state = None; self.history = []; self.energy_log = []; self.last_converged = True
        self.xs = rng.normal(size=(n, 3)); self.rate = rng.uniform(0.002, 0.05, size=(n, 1)) if rate is None else rate          # slow creep per round
        self.yarns = [type('Y', (), {})()]; self.yarns[0].X = np.zeros((n, 3)); self.rounds = 0
    def to(self, new, note=''): self.state = new; self.history.append((new, note))


def drive(m, hook=None):
    rs.AA_M = m; sim = FakeSim()
    if hook: sim.on_settle = hook
    def relax_fn(s): s.rounds += 1; X = s.yarns[0].X; s.yarns[0].X = X + s.rate*(s.xs - X)          # linear creep toward the fixed point xs
    def energy_fn(s): return 1.0 + float(np.sum((s.yarns[0].X - s.xs)**2))
    rs.run(sim, relax_fn, energy_fn)
    return sim


def main():
    keep = rs.build_contacts, rs.migrate, rs.AA_M; rs.build_contacts = lambda sim, *a, **k: []; rs.migrate = lambda sim, *a, **k: 0.0; ok = True
    try:
        rng = np.random.default_rng(0); n = 300; Q = np.linalg.qr(rng.normal(size=(n, n)))[0]          # (1)
        lam = np.r_[np.linspace(0.0, 0.5, n - 5), [0.97, 0.98, 0.99, 0.995, 0.999]]; M = Q @ np.diag(lam) @ Q.T; b = rng.normal(size=n)
        xs = np.linalg.solve(np.eye(n) - M, b); err = {}
        for m in (0, 10):
            x = np.zeros(n); A = rs.Anderson(m) if m else None
            for _ in range(200):
                y = M @ x + b
                if A: xa, _ = A.step(x, y); x = y if xa is None else xa
                else: x = y
            err[m] = np.linalg.norm(x - xs)/np.linalg.norm(xs)
        good = err[10] < 1e-5 and err[0] > 0.5; ok &= good
        print('%s (1) linear map, 200 its: relative error plain %.2e, AA(10) %.2e' % ('PASS' if good else 'FAIL', err[0], err[10]))
        p = drive(0); a = drive(5)          # (2)
        ep = float(np.abs(p.yarns[0].X - p.xs).max()); ea = float(np.abs(a.yarns[0].X - a.xs).max())
        good = a.rounds < 0.25*p.rounds and ea < 0.05 and a.history[-1][0] == rs.S.SETTLED and p.history[-1][0] == rs.S.SETTLED; ok &= good
        print('%s (2) creep to a fixed point: plain %d rounds (max error %.2e), AA(5) %d rounds (max error %.2e)' % ('PASS' if good else 'FAIL', p.rounds, ep, a.rounds, ea))
        calls = []          # (3)
        def hook(k): calls.append(k); return len(calls) == 1
        h = drive(0, hook)
        good = len(calls) == 2 and h.rounds > calls[0] + 1 and h.history[-1][0] == rs.S.SETTLED; ok &= good
        print('%s (3) on_settle: first stall continued (round %d), second stopped (round %d)' % ('PASS' if good else 'FAIL', calls[0] + 1, h.rounds))
    finally:
        rs.build_contacts, rs.migrate, rs.AA_M = keep
    print('ALL OK' if ok else 'FAILURES'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
