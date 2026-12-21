"""stretch_test --clamp-flat (2026-12-13, K: "you have to clamp flat the two ends"): three straight parallel yarns along y whose relaxed ends are curled up in z (a folded
end); with --clamp-flat the jaw PLATES close (2026-12-14: points beyond a plate held on it in z, all else free, stop at resistance, then locked): at step 0 the gripped
points are FLAT (z range of the built shape) and the curl has opened; without it they keep the curled shape.
Run: python tests/test_clamp_flat.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model')
R = 0.13; n = 41; y = np.linspace(0, 10.0, n); xs = (0.0, 1.0, 2.0)
flat = [np.c_[np.full(n, x0), y, np.zeros(n)] for x0 in xs]
curl = lambda Xc: np.c_[Xc[:, 0] * (1 - 0.3*(Xc[:, 1] < 1.0)), Xc[:, 1], np.where(Xc[:, 1] < 1.0, 0.8*(1.0 - Xc[:, 1]), 0.0)]          # near end curled up and drawn in
with tempfile.TemporaryDirectory() as d:
    A = np.vstack([np.c_[np.full(n, c), Xc] for c, Xc in enumerate(flat)]); Ar = np.vstack([np.c_[np.full(n, c), curl(Xc)] for c, Xc in enumerate(flat)])
    L = np.vstack([np.c_[np.full(n - 1, c), np.arange(n - 1), np.linalg.norm(np.diff(curl(Xc), axis=0), axis=1)] for c, Xc in enumerate(flat)])
    np.savetxt(os.path.join(d, 'fab_axis.csv'), A, delimiter=',', header='course,x,y,z', comments=''); np.savetxt(os.path.join(d, 'relaxed_axis.csv'), Ar, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), L, delimiter=',', header='course,seg,l0', comments='')
    json.dump(dict(R=R, W=1.0, C=1.0, structure=dict(W=1.0, C=1.0)), open(os.path.join(d, 'meta.json'), 'w'))
    res = {}
    for name, extra in (('flat', ['--clamp-flat', '2']), ('held', ['--level-stages', '0']), ('level', [])):          # ghost H 21 Dec: since S8 the DEFAULT levels the jaw clips (--level-stages 5); 'held' = levelling off
        out = os.path.join(d, name)
        r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '2',
                            '--step', '0.01', '--max-strain', '0.01', '--direction', 'wale', '--no-corotate'] + extra, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout[-800:] + r.stderr[-1500:]
        P = np.loadtxt(os.path.join(out, 'axis_grip0.000.csv'), delimiter=',', skiprows=1)[:, 1:]; Pb = np.loadtxt(os.path.join(out, 'material_coords.csv'), delimiter=',', skiprows=1)[:, 1:]
        near = Pb[:, 1] <= Pb[:, 1].min() + 1.0 + 1e-9; res[name] = (P[near], Pb[near], json.load(open(os.path.join(out, 'stretch_summary.json'))), r.stdout)
    P, Pb, rec, log = res['flat']
    dev = np.abs((P[:, 2] - P[:, 2].mean()) - (Pb[:, 2] - Pb[:, 2].mean())).max()
    cf = rec.get('clamp_flat', {})
    assert dev < 1e-6 and 'jaw closing' in log and '-> 1.000 (gaps' in log and cf.get('stages') == 2 and 'jaw_width_closed_mm' in cf and cf.get('closed_fraction') == 1.0 and 'gap_final_mm' in cf, (dev, cf, log[-600:])          # pressed flat by the jaw faces
    Ph = res['held'][0]; assert np.ptp(Ph[:, 2]) > 0.5 and 'clamp_flat' not in res['held'][2], np.ptp(Ph[:, 2])          # --level-stages 0: held as relaxed (curled)
    Pl = res['level'][0]; assert np.ptp(Pl[:, 2]) < 1e-6 and 'level' in res['level'][2] and 'clamp_flat' not in res['level'][2], np.ptp(Pl[:, 2])          # default (S8): jaw clips levelled to the mean clip height
    r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', os.path.join(d, 'held'), '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '2',
                        '--step', '0.01', '--max-strain', '0.02', '--direction', 'wale', '--no-corotate', '--clamp-flat', '2', '--level-stages', '0', '--resume'], capture_output=True, text=True)
    assert r.returncode == 0 and 'made with clamp-flat 0: kept that way' in r.stdout, r.stdout[-800:] + r.stderr[-800:]          # a resume keeps the run's own clamping
    # session 2 review: a run stopped inside the jaw closing resumes from its last good stage (not from the folded start)
    env = dict(os.environ, STRETCH_TEST_STOP_JAW='1'); out = os.path.join(d, 'jr')
    base = [sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '2',
            '--step', '0.01', '--max-strain', '0.01', '--direction', 'wale', '--no-corotate', '--clamp-flat', '4']
    r = subprocess.run(base, capture_output=True, text=True, env=env); assert r.returncode != 0 and 'test hook' in (r.stdout + r.stderr), r.stdout[-600:] + r.stderr[-600:]
    r = subprocess.run(base + ['--resume'], capture_output=True, text=True); assert r.returncode == 0 and 'phase jaw' in r.stdout and 'jaw closing 0.000' not in r.stdout and 'jaws closed' in r.stdout, r.stdout[-1200:] + r.stderr[-800:]
    # session 2: the plate jaw STOPS at the fabric's resistance (here forced by a tiny break strain: no closing stage passes) and the run goes on
    out = os.path.join(d, 'resist')
    r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '2',
                        '--step', '0.01', '--max-strain', '0.01', '--direction', 'wale', '--no-corotate', '--clamp-flat', '2', '--break-strain', '0.00002', '--yarn-tenacity', '0'], capture_output=True, text=True)
    cf = (json.load(open(os.path.join(out, 'stretch_summary.json'))).get('clamp_flat') or {}) if r.returncode == 0 else {}
    assert r.returncode == 0 and 'jaws stop at' in r.stdout and cf.get('stopped_at_resistance') is True and cf.get('closed_fraction', 1.0) < 1.0, r.stdout[-900:] + r.stderr[-600:]
print('ALL OK')
