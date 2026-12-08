"""relax_solver knitted edges (2026-12-08): ties are yarn links with tension only (energy EA/2 (d - L)^2 / L when longer than L, zero when slack), knit_edges joins the courses at
alternating sides and chains the top heads / bottom sinker loops, and use_edges saves the ties once and reloads the same ones. Run: python tests/test_knit_edges.py"""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv, relax_state as rs

W, C, n = 1.0, 1.0, 31
def course(k):
    x = np.linspace(0, 3 * W, n); return np.c_[x, k * C - 0.3 * np.cos(2 * np.pi * x / W), np.zeros(n)]          # 3 loops as built: heads at x = (j + 1/2) W, sinker loops at x = j W
sim = rs.Sim('.', 0.1, [rs.Yarn(k, course(k), np.full(n - 1, 0.1), np.zeros(n - 1), np.zeros(n, bool), None) for k in range(3)], rs.Params(ref_scale=0.0, curl=0.0))
i, j, L = sv.knit_edges(sim, W)
assert (i[0], j[0]) == (n - 1, 2 * n - 1) and (i[1], j[1]) == (n, 2 * n), (i[:2], j[:2])          # course 0-1 joined at the right ends, 1-2 at the left
assert np.allclose(L[:2], np.pi / 2 * C)
top = [(a, b) for a, b in zip(i[2:], j[2:]) if a >= 2 * n]; bot = [(a, b) for a, b in zip(i[2:], j[2:]) if a < n]
assert len(top) >= 2 and len(bot) >= 2, (top, bot)
X = np.vstack([y.X for y in sim.yarns])
assert all(X[a, 1] > 2 * C + 0.25 for p in top for a in p) and all(X[a, 1] < -0.25 for p in bot for a in p)          # heads at the top of the last course, sinkers at the bottom of the first

EA = 7.0
def tie_only(d):
    """Energy of one tie (L = 2) between two vertices d apart, minus the same without ties (the one ordinary segment cancels)."""
    P = np.array([[0.0, 0, 0], [d, 0, 0]]).ravel()
    args = (np.array([1.0]), np.array([[0, 1]]), np.zeros((0, 3), int), np.zeros(0), np.zeros((0, 3)), np.zeros((0, 2), int), np.zeros(0), EA, 0.0, 0.0, 0.2, np.zeros(2, int), np.zeros((1, 3)), np.ones(1), 0.0)
    sv.set_ties((np.array([0]), np.array([1]), np.array([2.0]))); a = float(sv._energy(P, *args)); sv.set_ties(None); return a - float(sv._energy(P, *args))
assert abs(tie_only(1.5)) < 1e-12 and abs(tie_only(2.0)) < 1e-12                                     # slack or exactly L: no force
assert abs(tie_only(2.2) - 0.5 * EA * 0.2**2 / 2.0) < 1e-9                                           # stretched: EA/2 (d - L)^2 / L
with tempfile.TemporaryDirectory() as d:
    assert sv.use_edges(sim, d, W, 'knitted') == len(i) and os.path.exists(os.path.join(d, 'edge_ties.csv'))
    sim.yarns[0].X[:, 1] += 5.0                                                                       # moved: a reload must keep the ties of the start, not recompute them
    assert sv.use_edges(sim, d, W, 'knitted') == len(i) and np.allclose(np.asarray(sv.TIES[2]), L, atol=1e-6)
    assert sv.use_edges(sim, d, W, 'cut') == 0 and sv.TIES is None
print('ALL OK')
