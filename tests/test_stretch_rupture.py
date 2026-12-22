"""stretch_test to rupture (2026-12-08): two straight parallel yarns pulled along their length. Before the break the grip force is 2 EA eps (Hooke, no strain-limit penalty);
past the breaking strain every segment is cut, the force drops and the test stops as torn. Also: cut_over keeps kb0 aligned with pack(), and the pieces of a cut yarn make no contact
pair across the break. Run: python tests/test_stretch_rupture.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model'); sys.path.insert(0, YM)
import relax_solver as sv, relax_state as rs, stretch_test as stt

R = 0.13; n = 41; y = np.linspace(0, 10.0, n)
X = [np.c_[np.full(n, x0), y, np.zeros(n)] for x0 in (0.0, 3*R*2)]          # 6 R apart: no contact
sim = rs.Sim('.', R, [rs.Yarn(c, Xc.copy(), np.full(n - 1, y[1]), np.zeros(n - 1), np.zeros(n, bool), None) for c, Xc in enumerate(X)], rs.Params(ref_scale=0.0, curl=0.0))
for k, yy in enumerate(sim.yarns): yy.origin = k
sv.baseline_curvature(sim, sv.pack(sim)[2]); sim.kb0 = np.arange(sim.kb0.size, dtype=float).reshape(-1, 3)          # labelled rows, to follow them through the cut
sim.yarns[0].X[20:, 1] += 0.5                                                             # segment 19 of yarn 0 stretched far beyond 7 %
assert stt.cut_over(sim, 0.07) == 1 and len(sim.yarns) == 3 and [len(q.X) for q in sim.yarns] == [20, 21, n]
assert sim.kb0.shape[0] == len(sv.pack(sim)[2])                                           # one kb0 row per interior vertex of the new pieces
assert sim.kb0[17, 0] == 3*17 and sim.kb0[18, 0] == 3*20                                  # rows 18, 19 (vertices 19 and 20, the new ends) are gone, the rest kept in order
pairs, pm, npair = sv.near_pairs(sim, sv.pack(sim)[0]); P = pairs[:npair]
assert not any({a, b} == {19, 20} for a, b in P)                                          # the two broken ends are not a contact pair

with tempfile.TemporaryDirectory() as d:
    A = np.vstack([np.c_[np.full(n, c), Xc] for c, Xc in enumerate(X)]); L = np.vstack([np.c_[np.full(n - 1, c), np.arange(n - 1), np.full(n - 1, y[1])] for c in range(2)])
    for f, M in (('relaxed_axis.csv', A), ('fab_axis.csv', A)): np.savetxt(os.path.join(d, f), M, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), L, delimiter=',', header='course,seg,l0', comments='')
    json.dump(dict(R=R, W=1.0, C=1.0, structure=dict(W=1.0, C=1.0)), open(os.path.join(d, 'meta.json'), 'w'))
    out = os.path.join(d, 'st'); r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--contact-outer', 'off', '--settle', '2', '--rounds', '4'], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-1500:]
    rec = json.load(open(os.path.join(out, 'stretch_summary.json'))); rows = rec['rows']; EA = sv.section(rec['E'], R)[0]
    # yarn strain = clamp displacement / free yarn length between the clamps (y 1 .. 9 = 8); the grip strain is bookkept on the clamp-centroid distance (2026-12-11)
    ys = lambda eg: eg*rec['gauge_mm']/8.0
    assert abs(rec['gauge_mm'] - 9.0) < 1e-6, rec['gauge_mm']
    eb = rec['break_strain']; pre = [w for w in rows if 0 < ys(w['eps_grip']) < eb]          # the run's own breaking strain (6.25 % since S9 21 Dec; 7 % was typed here)
    assert pre and all(abs(w['force_N'] - 2*EA*ys(w['eps_grip'])) < 0.02*2*EA*ys(w['eps_grip']) for w in pre), [(w['eps_grip'], w['force_N'], 2*EA*ys(w['eps_grip'])) for w in pre]
    assert rec.get('torn_at_grip_strain') is not None and eb - 0.001 < ys(rec['torn_at_grip_strain']) <= eb + 0.01*9/8 + 1e-9 and rows[-1]['breaks'] > 0, (rec.get('torn_at_grip_strain'), rows[-1])
    assert all(w['balanced'] for w in pre) and 'balance' in rec, [(w['eps_grip'], w['force_N'], w['force_imbalance_N']) for w in pre]          # every pre-break step at rest: the grips pull equally (session 2)
    fb = rec.get('first_break') or {}
    assert fb.get('segments', 0) >= 1 and all(-0.2 <= q <= 1.2 for q in fb.get('gauge_frac', [])), fb          # the first break is located (material position along the gauge)
    out2 = os.path.join(d, 'st2'); r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out2, '--contact-outer', 'off', '--settle', '2', '--rounds', '4', '--stop-at-break'], capture_output=True, text=True)
    assert r.returncode == 0 and ('STOPPED after the first yarn break' in r.stdout or 'TORN' in r.stdout), r.stdout[-600:] + r.stderr[-800:]          # this fixture tears in its first break step
    rec2 = json.load(open(os.path.join(out2, 'stretch_summary.json'))); r2 = rec2['rows']; k = next(i for i, w in enumerate(r2) if w['breaks'] > 0)
    assert k == len(r2) - 1 and (rec2.get('stopped_at_first_break') or rec2.get('torn_at_grip_strain')) == r2[-1]['eps_grip'] and rec2.get('finished'), (k, len(r2), rec2.get('stopped_at_first_break'))          # nothing after the first break
    out3 = os.path.join(d, 'st3'); r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out3, '--contact-outer', 'off', '--settle', '2', '--rounds', '4', '--stop-at-break', '--predictor', 'secant'], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-600:] + r.stderr[-800:]
    r3 = json.load(open(os.path.join(out3, 'stretch_summary.json')))['rows']          # session 2: the secant predictor reaches the same equilibria as the material guess
    assert len(r3) == len(r2) and all(abs(a_['force_N'] - b_['force_N']) <= 1e-3*max(1.0, abs(b_['force_N'])) for a_, b_ in zip(r3, r2) if not a_['breaks']), [(a_['force_N'], b_['force_N']) for a_, b_ in zip(r3, r2)]
print('ALL OK')
