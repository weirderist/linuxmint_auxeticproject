"""relax_solver selvedge turns (S6 2026-12-17, shell_fold --edges turns): each course pair of knit_edges gets a half-circle TURN YARN at the alternating side, stopping 2R short of
both course ends; knit_edges then lists two welds per turn (rest = the built gap 2R) before the bind-off / cast-on ties; write_yarns / add_turns_from round-trip the turns
outside relaxed_axis.csv. Run: python tests/test_selvedge_turns.py"""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_solver as sv, relax_state as rs

W, C, R, n = 1.0, 1.0, 0.1, 31
def course(k):
    x = np.linspace(0, 3 * W, n); return np.c_[x, k * C - 0.3 * np.cos(2 * np.pi * x / W), np.zeros(n)]          # as test_knit_edges: 3 loops, sinker loops at x = j W
def make(): return rs.Sim('.', R, [rs.Yarn(k, course(k), np.full(n - 1, 0.1), np.zeros(n - 1), np.zeros(n, bool), np.ones(n)) for k in range(3)], rs.Params(ref_scale=0.0, curl=0.0))

sim = make(); old = sv.knit_edges(sim, W)
assert sv.selvedge_turns(sim) == 2 and [y.course for y in sim.yarns] == [0, 1, 2, -1, -2]
t1, t2 = sim.yarns[3].X, sim.yarns[4].X
assert t1[:, 0].min() > 3 * W - 1e-9 and t2[:, 0].max() < 1e-9                                       # course 0-1 turn bulges out at the right, 1-2 at the left
A, B = course(0)[-1], course(1)[-1]
assert abs(np.linalg.norm(t1[0] - A) - 2 * R) < 1e-9 and abs(np.linalg.norm(t1[-1] - B) - 2 * R) < 1e-9     # 2R gaps to both course ends
arc = np.linalg.norm(np.diff(t1, axis=0), axis=1).sum()
assert abs(arc + 4 * R - np.pi / 2 * C) < 0.01 * np.pi / 2 * C, arc                                 # turn + two welds = pi/2 x the end distance (as the old tie) within 1 % (chords of the arc)
others = np.vstack([y.X for y in sim.yarns[:3]])
assert min(np.linalg.norm(others - p, axis=1).min() for p in t1) > 2 * R - 1e-9                     # no turn vertex inside the contact distance of a course at build
assert sim.yarns[3].s is not None and len(sim.yarns[3].s) == len(t1)                                  # loop-type array present (relax_solver concatenates y.s over yarns)

i, j, L = sv.knit_edges(sim, W); off = np.r_[0, np.cumsum([len(y.X) for y in sim.yarns])]
assert (i[0], j[0]) == (n - 1, off[3]) and (i[1], j[1]) == (off[4] - 1, 2 * n - 1), (i[:2], j[:2])     # course 0 end -> turn 1 start, turn 1 end -> course 1 end
assert (i[2], j[2]) == (n, off[4]) and (i[3], j[3]) == (off[5] - 1, 2 * n), (i[2:4], j[2:4])          # course 1 start -> turn 2 start, turn 2 end -> course 2 start
assert np.allclose(L[:4], 2 * R)
assert len(i) == 4 + (len(old[0]) - 2) and np.allclose(L[4:], old[2][2:])                             # bind-off / cast-on unchanged

with tempfile.TemporaryDirectory() as d:
    sv.write_yarns(d, sim)
    A_ = np.loadtxt(os.path.join(d, 'relaxed_axis.csv'), delimiter=',', skiprows=1)
    assert set(A_[:, 0].astype(int)) == {0, 1, 2}                                                    # the course file holds courses only
    s2 = rs.Sim('.', R, [rs.Yarn(k, A_[A_[:, 0] == k, 1:4], np.full(n - 1, 0.1), np.zeros(n - 1), np.zeros(n, bool), None) for k in range(3)], rs.Params(ref_scale=0.0, curl=0.0))
    assert sv.add_turns_from(s2, d) == 2 and [y.course for y in s2.yarns] == [0, 1, 2, -1, -2]
    assert all(np.allclose(a.X, b.X, atol=1e-6) and np.allclose(a.l0, b.l0) for a, b in zip(sim.yarns, s2.yarns))
    try: sv.use_edges(make(), d, W, 'turns'); raise SystemExit('use_edges turns without turn yarns must refuse')
    except ValueError: pass
print('ALL OK')

def dense(): return rs.Sim('.', R, [rs.Yarn(k, course(k)*[1, 0.35, 1], np.full(n - 1, 0.1), np.zeros(n - 1), np.zeros(n, bool), np.ones(n)) for k in range(3)], rs.Params(ref_scale=0.0, curl=0.0))          # S11 23 Dec: courses 3.5 R apart (Singal's jersey)
try: sv.selvedge_turns(dense()); raise SystemExit('a hard yarn has no room for this turn: it must be refused')
except ValueError: pass
s = dense(); assert sv.selvedge_turns(s, 0.5) == 2; t = s.yarns[3].X; g = np.linalg.norm(t[0] - s.yarns[0].X[-1])
assert 2 * 0.5 * R < g < 2 * R and abs(np.linalg.norm(t[-1] - s.yarns[1].X[-1]) - g) < 1e-9, g          # pressed, but outside the stiff core
print('dense edge ok')
