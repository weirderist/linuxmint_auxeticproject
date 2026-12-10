"""Corotation in the drivers (2026-12-09): stretch_test.py (corot_reference / corot_apply, cut keeps the reference consistent) and relax_job.py (corot_setup / corot_apply / corot_back,
the --corotate default, the resume rule). numpy level, seconds. Run: python tests/test_corotate_drivers.py"""
import os, re, sys, inspect, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_state as rs, relax_solver as sv, stretch_test as stt, relax_job as rj

rng = np.random.default_rng(3)
def make_sim():
    yarns = []
    for c, n in enumerate((30, 24)):
        t = np.linspace(0, 4, n); X = np.c_[2*np.cos(t) + 0.1*rng.standard_normal(n), t*1.0 + 0.3*c, np.sin(2*t) + 0.5*c + 0.1*rng.standard_normal(n)]
        yarns.append(rs.Yarn(c, X, np.linalg.norm(np.diff(X, axis=0), axis=1), np.zeros(n - 1), np.zeros(n, bool), None))
    p = rs.Params(mu=0.5, EA=1.0, EI=1.0, GJ=0.0, k_contact=1.0, ref_scale=1.0)
    sim = rs.Sim(tempfile.mkdtemp(), 0.1, yarns, p); sim.kb0 = rng.standard_normal((sum(len(y.X) - 2 for y in yarns), 3)); return sim
def rot(a, b):
    c, s = np.cos(a), np.sin(a); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); return Rz @ Rx
def turn(sim, Q, shift=(1.0, -2.0, 0.5)):
    for y in sim.yarns: y.X = y.X @ Q.T + np.array(shift)

# (a) a rigid rotation of the whole piece rotates kb0 exactly, through both drivers' helpers
sim = make_sim(); kb_ref = sim.kb0.copy(); ref = stt.corot_reference(sim); co = rj.corot_setup(sim, kb_ref)
Q = rot(1.1, 0.7); turn(sim, Q)
stt.corot_apply(sim, ref); assert np.allclose(sim.kb0, kb_ref @ Q.T, atol=1e-9), np.abs(sim.kb0 - kb_ref @ Q.T).max()
sim.kb0 = None; rj.corot_apply(sim, co); assert np.allclose(sim.kb0, kb_ref @ Q.T, atol=1e-9)
assert np.allclose(rj.corot_back(sim, co, sim.kb0), kb_ref, atol=1e-9)                          # inverse turn recovers the flat-build vectors
assert np.allclose(rj.corot_chunked(np.vstack([y.X for y in sim.yarns]), co['P0'], co['kb_flat'], co['nb'], chunk=7), kb_ref @ Q.T, atol=1e-9)          # chunks: same result
# grips: corotation changes kb0 only, never positions
sim2 = make_sim(); X_before = [y.X.copy() for y in sim2.yarns]; stt.corot_apply(sim2, stt.corot_reference(sim2))
assert all(np.array_equal(a, y.X) for a, y in zip(X_before, sim2.yarns))

# (b) a cut keeps the reference arrays consistent with the interior vertex count
sim = make_sim(); kb_ref = sim.kb0.copy(); ref = stt.corot_reference(sim)
for k, y in enumerate(sim.yarns): y.origin = k
sim.yarns[0].l0[10] *= 0.5; sim.yarns[1].l0[5] *= 0.5; sim.yarns[1].l0[6] *= 0.5          # segments 10 of yarn 0, 5 and 6 of yarn 1 stretched by +100 %
n = stt.cut_over(sim, 0.5); assert n == 3 and len(sim.yarns) == 2 + 3
assert sim.kb0.shape == (len(stt.interior_index(sim)), 3) and sim.kb0.shape[0] == sum(max(len(y.X) - 2, 0) for y in sim.yarns)
stt.corot_apply(sim, ref); assert sim.kb0.shape == (len(stt.interior_index(sim)), 3)
ix = stt.interior_index(sim); orig = np.r_[1:29, 31:53]; rows = np.searchsorted(orig, ix); assert np.array_equal(orig[rows], ix)          # interior now = a subset of the original interior
assert np.allclose(sim.kb0, ref['kb_full'][ix], atol=1e-9) and np.allclose(sim.kb0, kb_ref[rows], atol=1e-9)          # unmoved: the original rows of those vertices
Q = rot(0.4, -0.9); turn(sim, Q); stt.corot_apply(sim, ref); assert np.allclose(sim.kb0, ref['kb_full'][stt.interior_index(sim)] @ Q.T, atol=1e-9)          # still exact after the cut
assert not len(set(ix) - set(np.flatnonzero(np.any(ref['nb'] != 0, axis=1))))          # every interior vertex of the cut yarns has neighbours in the reference

# (c) relax_job: flag parsing, default, resume rule
src = inspect.getsource(rj.main); m = re.search(r"'--corotate'[^\n]*default=(\w+)", src); assert m and m.group(1) == 'True' and 'BooleanOptionalAction' in src.split("'--corotate'")[1].split('\n')[0]
sm = inspect.getsource(stt.main); assert re.search(r"'--corotate'[^\n]*default=True", sm)
sim = make_sim(); co = rj.corot_setup(sim, sim.kb0)
assert rj.corot_resume(co, {'kb0': 0}) is None                                                       # an older checkpoint (no flag): old behaviour
assert rj.corot_resume(co, {'corotate': np.array(0), 'kb0_flat': co['kb_flat']}) is None
assert rj.corot_resume(co, {'corotate': np.array(1), 'kb0_flat': co['kb_flat'][:5]}) is None          # wrong shape
new = rj.corot_resume(co, {'corotate': np.array(1), 'kb0_flat': 2*co['kb_flat']}); assert new is not None and np.allclose(new['kb_flat'], 2*co['kb_flat']) and np.allclose(co['kb_flat'], sim.kb0)
print('ALL OK')
