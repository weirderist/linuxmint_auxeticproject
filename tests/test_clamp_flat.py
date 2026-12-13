"""stretch_test --clamp-flat (2026-12-13, K: "you have to clamp flat the two ends"): three straight parallel yarns along y whose relaxed ends are curled up in z (a folded
end); with --clamp-flat the clamped points at step 0 lie in the FLAT built shape, rigidly moved to the clamp's centroid; without it they keep the curled shape.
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
    for name, extra in (('flat', ['--clamp-flat', '2']), ('held', [])):
        out = os.path.join(d, name)
        r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '2',
                            '--step', '0.01', '--max-strain', '0.01', '--direction', 'wale', '--no-corotate'] + extra, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout[-800:] + r.stderr[-1500:]
        P = np.loadtxt(os.path.join(out, 'axis_grip0.000.csv'), delimiter=',', skiprows=1)[:, 1:]; Pb = np.loadtxt(os.path.join(out, 'material_coords.csv'), delimiter=',', skiprows=1)[:, 1:]
        near = Pb[:, 1] <= Pb[:, 1].min() + 1.0 + 1e-9; res[name] = (P[near], Pb[near], json.load(open(os.path.join(out, 'stretch_summary.json'))), r.stdout)
    P, Pb, rec, log = res['flat']
    dev = np.abs((P - P.mean(0)) - (Pb - Pb.mean(0))).max()
    assert dev < 1e-6 and '-> 1.000:' in log and 'UNDONE' in log and rec.get('clamp_flat', {}).get('stages') == 2, (dev, rec.get('clamp_flat'))          # the clamped row IS the flat built shape
    Ph = res['held'][0]; assert np.ptp(Ph[:, 2]) > 0.5 and 'clamp_flat' not in res['held'][2], np.ptp(Ph[:, 2])          # default: held as relaxed (curled)
    r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', os.path.join(d, 'held'), '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '2',
                        '--step', '0.01', '--max-strain', '0.02', '--direction', 'wale', '--no-corotate', '--clamp-flat', '2', '--resume'], capture_output=True, text=True)
    assert r.returncode == 0 and 'made with clamp-flat 0: kept that way' in r.stdout, r.stdout[-800:] + r.stderr[-800:]          # a resume keeps the run's own clamping
print('ALL OK')
