"""stretch_test --probe (session 2, 2026-12-14; docs/research/FORCE_METHOD.md): the tangent probe of a saved equilibrium. Three straight parallel yarns
pulled along their length: the probe's dF/du equals the force change of a real tiny pull step (secant) within 5 %, the near-jaw reaction balances it,
nu_t is ~0 (straight yarns do not narrow), stick >= free, and the probe leaves the saved state untouched.
Run: python tests/test_stretch_probe.py"""
import csv, hashlib, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model')
R = 0.13; n = 41; y = np.linspace(0, 10.0, n); xs = (0.0, 1.0, 2.0)
flat = [np.c_[np.full(n, x0), y, np.zeros(n)] for x0 in xs]
with tempfile.TemporaryDirectory() as d:
    A = np.vstack([np.c_[np.full(n, c), Xc] for c, Xc in enumerate(flat)])
    L = np.vstack([np.c_[np.full(n - 1, c), np.arange(n - 1), np.linalg.norm(np.diff(Xc, axis=0), axis=1)] for c, Xc in enumerate(flat)])
    for f in ('fab_axis.csv', 'relaxed_axis.csv'): np.savetxt(os.path.join(d, f), A, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), L, delimiter=',', header='course,seg,l0', comments='')
    json.dump(dict(R=R, W=1.0, C=1.0, structure=dict(W=1.0, C=1.0)), open(os.path.join(d, 'meta.json'), 'w'))
    base = [sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '4',
            '--direction', 'wale', '--no-corotate', '--yarn-tenacity', '0', '--break-strain', '0.5']
    run = lambda *a: subprocess.run(base + list(a), capture_output=True, text=True)
    sec = os.path.join(d, 'sec'); r = run('--out', sec, '--step', '0.001', '--max-strain', '0.001'); assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]
    rows = list(csv.DictReader(open(os.path.join(sec, 'stretch_curve.csv')))); rec = json.load(open(os.path.join(sec, 'stretch_summary.json')))
    k_sec = (float(rows[1]['force_N']) - float(rows[0]['force_N']))/(0.001*rec['gauge_jaws_mm'])          # secant: one real step of 0.001 grip strain
    pr = os.path.join(d, 'pr'); r = run('--out', pr, '--max-strain', '0'); assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]          # settle only
    h0 = {f: hashlib.sha1(open(os.path.join(pr, f), 'rb').read()).hexdigest() for f in os.listdir(pr)}
    r = run('--out', pr, '--max-strain', '0', '--resume', '--probe'); assert r.returncode == 0 and 'probe (stick)' in r.stdout, r.stdout[-1200:] + r.stderr[-1200:]
    P = {q['friction']: q for q in csv.DictReader(open(os.path.join(pr, 'stretch_probe.csv')))}
    st, fr = P['stick'], P['free']; kt = float(st['k_t_N_per_mm'])
    assert kt > 0 and abs(kt - k_sec) < 0.05*abs(k_sec), (kt, k_sec)
    assert abs(float(st['near_reaction_N_per_mm']) + kt) < 0.02*kt and st['valid'] == 'True', st
    assert float(st['deps_long_du']) > 0 and (st['nu_t'] == 'nan' or abs(float(st['nu_t'])) < 0.05), st          # 3 yarns: too narrow for transverse tape marks (nan), else ~0
    assert kt >= float(fr['k_t_N_per_mm'])*(1 - 1e-6), (st, fr)
    assert all(hashlib.sha1(open(os.path.join(pr, f), 'rb').read()).hexdigest() == h for f, h in h0.items()), 'the probe changed the saved state'
    ev = os.path.join(d, 'ev'); r = run('--out', ev, '--step', '0.001', '--max-strain', '0.002', '--probe-every', '1'); assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]
    Q = list(csv.DictReader(open(os.path.join(ev, 'stretch_probe.csv')))); assert [q['eps_grip'] for q in Q] == ['0.0000']*2 + ['0.0010']*2 + ['0.0020']*2, [q['eps_grip'] for q in Q]          # --probe-every: step 0 + each step, stick and free
    print('probe: k_t %.5g N/mm (secant %.5g), nu_t %s, %s products' % (kt, k_sec, st['nu_t'], st['minres_iters']))
print('ALL OK')
