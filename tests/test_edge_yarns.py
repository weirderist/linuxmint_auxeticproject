"""relax_solver.edge_yarns (S10 22 Dec, shell_fold --edges bound): the first and last courses closed with real yarn (Spencer 3.3.1; Ding et al. 2023 eq. 22). On real 6 x 6 builds of jersey, rib, garter,
seed and an irregular pattern: every edge loop is threaded once, nothing overlaps more than the build itself, one loop length of yarn per stitch, the ends tied and no bind-off / cast-on ties left, the files
round-trip, and stretch_test keeps the edge yarns in the jaws and in the energy when it drops the selvedge turns (code path only, two tiny steps). Run: python tests/test_edge_yarns.py"""
import csv, json, os, subprocess, sys, tempfile
import numpy as np
from scipy.spatial import cKDTree
YM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'); sys.path.insert(0, YM)
import relax_solver as sv, relax_state as rs
PAT = dict(jersey='1 1/1 1', rib='1 2/1 2', garter='1 1/2 2', seed='1 2/2 1', irregular='1 2 2/2 1 1/1 1 2')
P0 = rs.Params(ref_scale=0.0, curl=0.0)
with tempfile.TemporaryDirectory() as base:
    for name, m in PAT.items():
        d = os.path.join(base, name); tiles = 2 if name == 'irregular' else 3
        r = subprocess.run([sys.executable, os.path.join(YM, 'build_knit.py'), '--matrix', m, '--tiles', str(tiles), '--ne', '10', '--cpi', '22', '--wpi', '16', '--out', d, '--no-tube'], capture_output=True, text=True)
        assert r.returncode == 0, r.stdout[-400:] + r.stderr[-800:]
        meta = json.load(open(os.path.join(d, 'meta.json'))); W, R = meta['W'], meta['R']; sim = rs.load(d, P0, ds_over_R=1.0); sv.selvedge_turns(sim); nt = len(sim.yarns)
        assert sv.edge_yarns(sim, W, d) == 2 and [y.course for y in sim.yarns[nt:]] == [-1001, -1002] and os.path.exists(os.path.join(d, 'fab_edges.csv'))
        rest = np.vstack([y.X for y in sim.yarns[:nt]]); cs = [y for y in sim.yarns if y.course >= 0]
        for y, c, side in ((sim.yarns[nt], cs[0], -1), (sim.yarns[nt + 1], cs[-1], 1)):
            fine = np.vstack([a + np.linspace(0, 1, 8)[:, None]*(b - a) for a, b in zip(y.X, y.X[1:])]); arcs = sv._edge_arcs(c.X, W, side)
            assert sv._edge_threads(c.X, arcs, y.X, W, side).all(), (name, y.course)
            assert not sv._edge_threads(c.X, arcs, y.X + [0, side*3.0, 0], W, side).any(), 'a yarn beside the edge must not count as threaded'
            assert cKDTree(rest).query(fine)[0].min() > 0.9*2*R, (name, y.course, cKDTree(rest).query(fine)[0].min()/(2*R))
            ell = np.linalg.norm(np.diff(c.X, axis=0), axis=1).sum()/6; assert abs(np.linalg.norm(np.diff(y.X, axis=0), axis=1).sum()/len(arcs) - ell) < 0.03*ell, name
        i, j, L = sv.knit_edges(sim, W); assert len(i) == 2*5 + 4 and np.allclose(L[:10], 2*R, atol=1e-6)          # 2 welds per selvedge turn + the 4 ends of the edge yarns; no bind-off / cast-on ties
        s2 = rs.load(d, P0, ds_over_R=1.0); sv.selvedge_turns(s2); sv.edge_yarns(s2, W, d); assert all(np.allclose(a.X, b.X, atol=2e-6) for a, b in zip(sim.yarns, s2.yarns))          # a resume reads the saved curves
        sv.write_yarns(d, sim); s3 = rs.load(d, P0, ds_over_R=1.0); assert sv.add_turns_from(s3, d, edges_only=True) == 2 and [y.course for y in s3.yarns[-2:]] == [-1001, -1002]
        s4 = rs.load(d, P0, ds_over_R=1.0); sv.edge_yarns(s4, W, d); q = os.path.join(base, 'cs_' + name); os.makedirs(q); assert sv.use_edges(s4, q, W, 'cutsides') == 4 and not any(-1000 < y.course < 0 for y in s4.yarns)          # cut sides: closed first and last course, no side turns, only the 4 ends tied
        V = np.vstack([y.X for y in s4.yarns]); assert np.allclose(np.linalg.norm(V[sv.TIES[0]] - V[sv.TIES[1]], axis=1), sv.TIES[2]) and np.allclose(np.sort(sv.TIES[2]), np.sort(L[-4:])), name; sv.set_ties(None)
        print('PASS', name, flush=True)
    d = os.path.join(base, 'jersey'); np.savetxt(os.path.join(d, 'edge_ties.csv'), np.zeros((1, 3)), delimiter=',', header='i,j,L', comments='')
    for dr in ('course', 'wale', 'biaxial'):
        out = os.path.join(base, 'pull_' + dr); r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--direction', dr, '--align', '--ref-scale', '0', '--contact-law', 'neckar', '--grip', '1.2', '--settle', '1',
            '--settle-tries', '1', '--rounds', '1', '--maxiter', '10', '--step', '0.01', '--fine-step', '0.01', '--max-strain', '0.02', '--balance-max', '0', '--biax-probe', '0', '--biax-control', 'displacement', '--biax-start', 'built'], capture_output=True, text=True)
        assert r.returncode == 0 and '2 edge yarns, their ends tied' in r.stdout and 'closed by real yarn' in r.stdout, (dr, r.stdout[-1500:], r.stderr[-1500:])
        if dr != 'biaxial':
            q = list(csv.DictReader(open(os.path.join(out, 'stretch_curve.csv')))); assert len(q) == 3 and all(np.isfinite(float(q[-1][k])) for k in ('force_N', 'edge_force_N', 'edge_max_strain')) and json.load(open(os.path.join(out, 'stretch_summary.json')))['edge_yarns'] == 2, q[-1]
        print('PASS pull', dr, flush=True)
print('ALL OK')
