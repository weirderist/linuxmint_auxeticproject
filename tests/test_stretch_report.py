"""stretch_report (2026-12-08; tape rectangle, tare and break point 2026-12-11): the cell fit recovers a known in-plane stretch; the report runs end to end; the strains
are recomputed from the saved positions with the tape rectangle; the force is tared at step 0; the last point of graphs_vs_force is the state AT the first yarn break,
interpolated in the largest yarn strain to the breaking strain between the last unbroken step and the pre-cut state. Run: python tests/test_stretch_report.py"""
import csv, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'yarn_model'))
import stretch_report as sr

rng = np.random.default_rng(0); P0 = np.c_[rng.uniform(0, 20, 6000), rng.uniform(0, 30, 6000), rng.uniform(-1, 1, 6000)]
P = P0*[1.1, 1.3, 1.0] + [0.5, -2.0, 0.3]                                       # wale (y) +30 %, course (x) +10 %, shifted
cs = sr.cells(P0, P, 1, 0, 2.0, 28.0, 2.0, 2.0)
assert len(cs) > 50 and max(abs(c['el'] - 0.3) for c in cs) < 1e-9 and max(abs(c['et'] - 0.1) for c in cs) < 1e-9, len(cs)

def state(el, et): Q = P0.copy(); Q[:, 1] = P0[:, 1]*(1 + el); Q[:, 0] = 10 + (P0[:, 0] - 10)*(1 + et); return Q          # affine: tape strains exactly (el, et)
w_ = lambda path, Q: np.savetxt(path, np.c_[np.zeros(len(Q)), Q], delimiter=',', header='course,x,y,z', comments='')
steps = [(0.0, 0.0, 0.0, 0.20, 0.00, 0), (0.1, 0.05, 0.01, 1.20, 0.03, 0), (0.2, 0.10, 0.02, 2.20, 0.06, 0), (0.3, 0.12, 0.015, 0.50, 0.02, 2)]          # grip, el, et, force, largest yarn strain, breaks
with tempfile.TemporaryDirectory() as d:
    for eg, el, et, *_ in steps: w_(os.path.join(d, 'axis_grip%.3f.csv' % eg), state(el, et))
    w_(os.path.join(d, 'precut_grip0.300.csv'), state(0.16, 0.04))          # the state at grip 0.3 before the cut: largest yarn strain 0.08
    np.savetxt(os.path.join(d, 'material_coords.csv'), np.c_[np.zeros(len(P0)), P0], delimiter=',', header='course,bx,by,bz', comments='')
    rows = [dict(eps_grip=eg, eps_long=el, eps_trans=et, force_N=F, force_imbalance_N=0.0, max_yarn_strain=ys, breaks=b) for eg, el, et, F, ys, b in steps]
    rows[-1].update(force_N_precut=3.20, max_yarn_strain_precut=0.08, eps_long_precut=0.16, eps_trans_precut=0.04)
    json.dump(dict(axis=1, direction='wale', grip_lo=2.0, grip_hi=28.0, grip_rows=1.0, pitch_long=1.0, pitch_trans=1.0, break_strain=0.07, grips='material', material_markers=True, rows=rows,
                   first_break=dict(segments=1, gauge_frac=[0.5], course=[0])), open(os.path.join(d, 'stretch_summary.json'), 'w'))
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'yarn_model', 'stretch_report.py'), d], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-1500:]
    assert all(os.path.exists(os.path.join(d, f)) for f in ('nu_curve.png', 'graphs_vs_force.png', 'graphs_vs_force.csv', 'report_summary.json', 'map_grip0.300.png', 'stretch_cells.csv')), os.listdir(d)
    G = list(csv.DictReader(open(os.path.join(d, 'graphs_vs_force.csv'))))
    assert [g['kind'] for g in G] == ['step', 'step', 'step', 'first yarn break'], [g['kind'] for g in G]
    fl = lambda g, k: float(g[k])
    assert abs(fl(G[0], 'force_tared_N')) < 1e-12 and abs(fl(G[2], 'force_tared_N') - 2.0) < 1e-9, (G[0]['force_tared_N'], G[2]['force_tared_N'])          # tared at step 0 (0.20 N)
    # break: phi = (0.07 - 0.06) / (0.08 - 0.06) = 0.5 -> force 2.2 + 0.5 (3.2 - 2.2) = 2.7 (tared 2.5), eps_long 0.13, eps_trans 0.03, nu -0.2308
    b = G[-1]
    assert abs(fl(b, 'force_tared_N') - 2.5) < 1e-9 and abs(fl(b, 'eps_long') - 0.13) < 1e-9 and abs(fl(b, 'eps_trans') - 0.03) < 1e-9 and abs(fl(b, 'nu') + 0.03/0.13) < 1e-9, b
    assert abs(fl(G[1], 'eps_long') - 0.05) < 1e-9 and abs(fl(G[1], 'nu') + 0.2) < 1e-9, G[1]          # recomputed from positions: nu = -0.01 / 0.05
    S = json.load(open(os.path.join(d, 'report_summary.json'))); assert abs(S['unfold']['tape_width_change_plan'] - 0.03) < 1e-9, S
    assert 'WARNING' not in r.stdout, r.stdout[-800:]          # smooth rise to the breaking strain, no snag
    # snag check: pressed onto the core = note only; a jump of the largest yarn strain far past the breaking strain (w3: 0.02 % -> 128 %) = WARNING
    J = json.load(open(os.path.join(d, 'stretch_summary.json'))); J['core_over_R'] = 0.6917; J['rows'][-1]['closest_over_2R_precut'] = 0.691
    json.dump(J, open(os.path.join(d, 'stretch_summary.json'), 'w'))
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'yarn_model', 'stretch_report.py'), d], capture_output=True, text=True)
    assert r.returncode == 0 and 'WARNING' not in r.stdout and 'pressed onto the stiff core' in r.stdout, r.stdout[-800:]
    J['rows'][-1]['max_yarn_strain_precut'] = 1.28; json.dump(J, open(os.path.join(d, 'stretch_summary.json'), 'w'))
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'yarn_model', 'stretch_report.py'), d], capture_output=True, text=True)
    assert r.returncode == 0 and 'WARNING: the largest yarn strain jumped' in r.stdout, r.stdout[-800:]
    # 2026-12-12: --benchmark overlays a published curve (graph estimates, comment lines skipped); no measured overlay unless --measured is given
    bm = os.path.join(HERE, '..', 'data', 'benchmarks', 'hu2011_fig2d_course.csv')
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'yarn_model', 'stretch_report.py'), d, '--benchmark', bm], capture_output=True, text=True)
    assert r.returncode == 0 and os.path.getsize(os.path.join(d, 'nu_curve.png')) > 1000, (r.stdout[-400:], r.stderr[-800:])
    assert 'no yarn break: the force peaked' not in r.stdout          # with a break the peak-and-fall note is never given
    # 2026-12-12: no yarn break and the force falls below 0.8 x its (tared) peak by the last step -> the note says the fabric came apart without a break
    for q in J['rows']: q['breaks'] = 0
    json.dump(J, open(os.path.join(d, 'stretch_summary.json'), 'w'))
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'yarn_model', 'stretch_report.py'), d], capture_output=True, text=True)
    assert r.returncode == 0 and 'no yarn break: the force peaked at 2 N (tared) at grip strain 0.2 and fell to 0.3 N' in r.stdout, r.stdout[-800:]
    assert 'equilibrium: grip-force imbalance / force, median 0.00' in r.stdout and 'NOT equilibrated' not in r.stdout, r.stdout[-800:]          # imbalance 0 in the fixture
print('ALL OK')
