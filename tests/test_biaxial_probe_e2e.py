"""End-to-end biaxial clip test with force probes on a tiny synthetic piece (GHOST H 21 Dec, AUDIT A38 / A39: the probe loop of stretch_test
--direction biaxial had no end-to-end test). A 6 x 6 grid of straight yarns (courses along x, a second family of straight yarns along y lying
on top, no interlooping) is pulled two steps with probes; checks: the run ends, biaxial_curve.csv carries finite probe constants AND the new
forward / backward asymmetry fields probe_asym_x / _y in [0, 1]. Physics of the fixture is irrelevant; the code path is the point.
Run: python tests/test_biaxial_probe_e2e.py"""
import csv, json, math, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model')
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:1500]), flush=True)
    if not ok: fails.append(name)
R = 0.13; W = C = 1.0; n = 6; m = 25
with tempfile.TemporaryDirectory() as d:
    rows, L = [], []
    for c in range(n):          # courses along x at y = c, z = 0
        X = np.c_[np.linspace(0, (n - 1)*W, m), np.full(m, c*C), np.zeros(m)]; rows += [[c, *p] for p in X]; L += [[c, i, np.linalg.norm(X[i + 1] - X[i])] for i in range(m - 1)]
    for k in range(n):          # yarns along y at x = k, lying on the courses (z = 2R): a cross-laid net so both axes carry load
        c = n + k; X = np.c_[np.full(m, k*W), np.linspace(0, (n - 1)*C, m), np.full(m, 2*R)]; rows += [[c, *p] for p in X]; L += [[c, i, np.linalg.norm(X[i + 1] - X[i])] for i in range(m - 1)]
    A = np.array(rows); np.savetxt(os.path.join(d, 'fab_axis.csv'), A, delimiter=',', header='course,x,y,z', comments=''); np.savetxt(os.path.join(d, 'relaxed_axis.csv'), A, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), np.array(L), delimiter=',', header='course,seg,l0', comments='')
    json.dump(dict(R=R, W=W, C=C, structure=dict(W=W, C=C)), open(os.path.join(d, 'meta.json'), 'w'))
    out = os.path.join(d, 'bx')
    r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--direction', 'biaxial', '--align', '--contact-outer', 'off', '--no-corotate',
                        '--settle', '2', '--settle-tries', '1', '--rounds', '3', '--step', '0.02', '--fine-step', '0.02', '--max-strain', '0.04', '--biax-probe', '0.005',
                        '--biax-control', 'displacement', '--level-stages', '1', '--biax-probe-reset', '--biax-probe-diag'], capture_output=True, text=True, timeout=900)
    check('biaxial run ends', r.returncode == 0, r.stdout[-1200:] + r.stderr[-1500:])
    p = os.path.join(out, 'biaxial_curve.csv')
    if os.path.exists(p):
        rr = [x for x in csv.DictReader(open(p)) if x.get('step') not in ('relaxed',)]
        fl = lambda v: float(v) if v not in (None, '') else float('nan')
        has = [x for x in rr if x.get('pnu_xy') not in (None, '')]
        check('probe rows present', len(has) >= 1, [x.get('step') for x in rr])
        ok = all(all(math.isfinite(fl(x.get(k))) for k in ('pnu_xy', 'pnu_yx', 'pnu_area')) for x in has)
        check('probe constants finite', ok, [{k: x.get(k) for k in ('step', 'pnu_xy', 'pnu_yx')} for x in has])
        check('probe variants (h / 2, forward, mu 0) finite; no duplicate of the main probe', all(math.isfinite(fl(x.get('pnu_xy_' + k))) for x in has for k in ('c_h2', 'fr', 'm0')) and not any(x.get('pnu_xy_cr') for x in has), [{k: x.get(k) for k in x if k.startswith('pnu_xy')} for x in has])
        asy = [fl(x.get(k)) for x in has for k in ('probe_asym_x', 'probe_asym_y')]
        check('probe asymmetry fields present and in [0, 1]', len(asy) >= 2 and all(0.0 <= a <= 1.0 for a in asy), asy)
    else: check('biaxial_curve.csv written', False, r.stdout[-800:])
    out2 = os.path.join(d, 'bx2')          # S10 22 Dec: --stop-at-break ends the biaxial run with the step of the first yarn break
    r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out2, '--direction', 'biaxial', '--align', '--contact-outer', 'off', '--no-corotate', '--settle', '2', '--settle-tries', '1', '--rounds', '3',
                        '--step', '0.02', '--fine-step', '0.02', '--max-strain', '0.3', '--break-strain', '0.03', '--biax-probe', '0', '--biax-control', 'displacement', '--level-stages', '1', '--stop-at-break'], capture_output=True, text=True, timeout=900)
    q = list(csv.DictReader(open(os.path.join(out2, 'biaxial_curve.csv')))) if os.path.exists(os.path.join(out2, 'biaxial_curve.csv')) else [{}]; s = json.load(open(os.path.join(out2, 'biaxial_summary.json'))) if q[0] else {}
    b = [int(x.get('breaks') or 0) for x in q]
    check('--stop-at-break: the last row is the first with a break, before --max-strain; summary finished', r.returncode == 0 and b[-1] > 0 and not any(b[:-1]) and float(q[-1]['eg']) < 0.29 and bool(s.get('finished')), (b, q[-1].get('eg'), r.stdout[-500:], r.stderr[-500:]))
print('ALL OK' if not fails else 'FAILURES: %s' % fails)
sys.exit(1 if fails else 0)
