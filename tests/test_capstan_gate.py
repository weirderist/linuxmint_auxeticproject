"""Capstan rest-length transfer gate (2026-12-09, caveat 16; relax_state.Params.capstan_slip): relax_state.run calls migrate() after every outer round only when
capstan_slip is True (the default of Params, i.e. relax_job's old behaviour); shell_fold passes False by default because the solver's Coulomb friction already lets
the yarn slide (both together count the same slip twice). Run: python tests/test_capstan_gate.py"""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_state as rs

calls = []
real = rs.migrate
rs.migrate = lambda sim, stats=None: calls.append(1) or 0.0          # stand-in: count the passes
def run(flag):
    calls.clear()
    with tempfile.TemporaryDirectory() as d:
        X = np.c_[np.linspace(0, 1, 5), np.zeros(5), np.zeros(5)]
        y = rs.Yarn(0, X, np.full(4, 0.25), np.zeros(4), np.zeros(5, bool), None)
        p = rs.Params(mu=0.5, EA=1.0, EI=1.0, GJ=0.0, k_contact=1.0, outer_max=3, capstan_slip=flag)
        sim = rs.Sim(d, 0.01, [y], p); sim.to(rs.S.ARMED); sim.to(rs.S.RELEASED)
        rs.run(sim, lambda s: None, lambda s: 1.0)
    return len(calls)
n_on, n_off = run(True), run(False)
rs.migrate = real
assert n_on >= 1, n_on
assert n_off == 0, n_off
assert rs.Params().capstan_slip is False          # 2026-12-10: the Params default matches shell_fold and relax_job (no other caller runs migrate: stretch_test does not)
import ast          # relax_job: --capstan-slip is a store_true option (default OFF since 2026-12-10, review item 5) and the flag reaches Params
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'scripts', 'yarn_model', 'relax_job.py'), encoding='utf-8').read(); ast.parse(src)
assert "a.add_argument('--capstan-slip', action='store_true'" in src and 'p.capstan_slip = capstan' in src and 'capstan_slip=int(capstan)' in src
print('ALL OK (migrate passes: %d with capstan_slip, %d without)' % (n_on, n_off))
