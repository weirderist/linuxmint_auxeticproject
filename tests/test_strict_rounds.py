"""Ghost 2026-12-18: relax_state.run's strict convergence rule (|dE| < tol_energy x E and no rest-length change) now has to hold for
stall_rounds rounds in a row, like the stall rule. Before, ONE quiet round of a wobbling energy ended a run: the local garter GC1b
stopped at round 502 on relative dE -3.6e-6, +2.7e-7, -5.7e-6, -8.3e-9 while still moving 0.034 R per round.
Checks with scripted energies (contacts and migration stubbed): (1) the GC1b sequence does NOT stop at the single quiet round;
(2) a steady quiet energy stops after exactly stall_rounds quiet rounds; (3) the stall rule is unchanged. Run: python tests/test_strict_rounds.py"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import relax_state as rs


class FakeSim:
    def __init__(self, energies, move, stall_tol=0.0):
        self.params = rs.Params(); self.params.outer_max = len(energies); self.params.stall_tol = stall_tol; self.params.stall_rounds = 3
        self.params.creep_tau = 0.0; self.params.capstan_slip = False
        self.R = 1.0; self.state = rs.S.RELAXING if rs.S.RELAXING in rs.ALLOWED.get(rs.S.RELAXING, ()) else None; self.history = []; self.energy_log = []
        self.yarns = [type('Y', (), {})()]; self.yarns[0].X = np.zeros((4, 3)); self.E = list(energies); self.move = move; self.k = -1
    def to(self, new, note=''): self.state = new; self.history.append((new, note))


def drive(energies, move, stall_tol=0.0):
    sim = FakeSim(energies, move, stall_tol)
    def relax_fn(s): s.k += 1; s.yarns[0].X = s.yarns[0].X + s.move          # every vertex moves `move` per round
    def energy_fn(s): return s.E[s.k]
    rs.run(sim, relax_fn, energy_fn)
    return sim.k + 1, sim.history[-1]


def main():
    keep = rs.build_contacts, rs.migrate; rs.build_contacts = lambda sim, *a, **k: []; rs.migrate = lambda sim, *a, **k: 0.0; ok = True
    try:
        E0 = 7.936; rel = [-3.6e-6, 2.7e-7, -5.7e-6, -8.3e-9] + [-3e-6]*20          # (1) GC1b's last rounds, then the trend goes on
        E = [E0]; [E.append(E[-1]*(1 + r)) for r in rel]
        n, last = drive(E, 0.034)
        good = n == len(E) and 'outer_max' in last[1]; ok &= good
        print('%s (1) one quiet round in a wobbling energy: ran all %d rounds (%s)' % ('PASS' if good else 'FAIL', n, last[1][:40]))
        E = [E0*(1 - 1e-5*i) for i in range(5)] + [E0*(1 - 5e-5)]*10          # (2) steady quiet from round 6 on
        n, last = drive(E, 0.0)
        good = last[1].startswith("iter") and n == 5 + 4; ok &= good          # round 6 is the first quiet one (5 differs from 4)
        print('%s (2) steady quiet energy: settled after 3 quiet rounds (round %d: %s)' % ('PASS' if good else 'FAIL', n, last[1]))
        E = [E0*(1 - 1e-5*i) for i in range(5)] + [E0*(1 - 5e-5 - 5e-7*i) for i in range(10)]          # (3) stall rule: |dE| ~ 5e-7 E < 1e-6, small moves
        n, last = drive(E, 0.001, stall_tol=1e-6)
        good = "stalled" in last[1] and n == 5 + 4; ok &= good
        print('%s (3) stall rule unchanged: %s at round %d' % ('PASS' if good else 'FAIL', last[1][:30], n))
    finally:
        rs.build_contacts, rs.migrate = keep
    print('ALL OK' if ok else 'FAILURES'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
