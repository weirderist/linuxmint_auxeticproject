"""stretch_test --roller / --no-pull (S15 26 Dec): loose slanted yarns under a pull: with roller jaws the ends slide across but hold along the pull and in height, with locked jaws they do not move,
and an unpulled twin (--no-pull) keeps the jaw distance. Run: python tests/test_roller_jaws.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
YM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'); n, m, L = 4, 25, 6.0; t = np.linspace(0, 1, m)
with tempfile.TemporaryDirectory() as d:
    A = np.array([[c, 3*c + (-1)**c*(x - .5), L*x, 0.] for c in range(n) for x in t]); l0 = float(np.hypot(1, L)/(m - 1))
    for f in ('fab_axis.csv', 'relaxed_axis.csv'): np.savetxt(os.path.join(d, f), A, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), [[c, i, l0] for c in range(n) for i in range(m - 1)], delimiter=',', header='course,seg,l0', comments='')
    json.dump(dict(R=.13, W=1., C=1., structure=dict(W=1., C=1.)), open(os.path.join(d, 'meta.json'), 'w'))
    base = lambda o: [sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', o, '--contact-outer', 'off', '--no-corotate', '--settle', '2', '--settle-tries', '1', '--rounds', '20', '--step', '0.01', '--max-strain', '0.02']
    P = [(k, subprocess.Popen(base(os.path.join(d, k)) + ['--level-stages', '0'] + x, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for k, x in (('roller', ['--roller']), ('locked', []), ('twin', ['--roller', '--no-pull']))]
    slid = {}
    for k, p in P:
        log = p.communicate(timeout=600)[0]; assert p.returncode == 0, log[-2500:]
        a, b = (np.loadtxt(os.path.join(d, k, 'axis_grip%s.csv' % e), delimiter=',', skiprows=1)[:, 1:] for e in ('0.000', '0.020')); lo, hi = A[:, 2] <= 1, A[:, 2] >= L - 1; g = a[hi, 1].mean() - a[lo, 1].mean()
        assert np.allclose(b[lo, 1:], a[lo, 1:], atol=2e-6) and np.allclose(b[hi, 1] - a[hi, 1], 0 if k == 'twin' else .02*g, atol=2e-6) and np.allclose(b[hi, 2], a[hi, 2], atol=2e-6), k
        slid[k] = float(np.abs(b[lo | hi, 0] - a[lo | hi, 0]).max())
    assert slid['locked'] < 2e-6 < 1e-3 < slid['roller'], slid
    r = subprocess.run(base(os.path.join(d, 'locked')) + ['--level-stages', '0', '--roller', '--resume'], capture_output=True, text=True); assert r.returncode and 'other settings (roller' in r.stdout + r.stderr, r.stdout[-500:]          # never mixed on a resume
    r = subprocess.run(base(os.path.join(d, 'x')) + ['--roller'], capture_output=True, text=True); assert r.returncode and '--roller needs' in r.stdout + r.stderr
print('ALL OK', slid)
