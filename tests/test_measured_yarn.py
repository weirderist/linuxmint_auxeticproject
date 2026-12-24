"""Inputs of a MEASURED yarn (S11 23 Dec 2026; the validation with the yarn of Singal et al. 2024): build_knit --yarn-diameter / --yarn-compression (also from shell_settings.json), the measured
compression curve in the contact law (their Supp. Eq. 5), and stretch_test --max-force. Without these inputs nothing changes. Run: python tests/test_measured_yarn.py"""
import csv, json, math, os, subprocess, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import relax_solver as sv, yarn_defaults as YD, shell_target as st, pn_solver as pn
import jax.numpy as jnp
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:1500]), flush=True)
    if not ok: fails.append(name)
with tempfile.TemporaryDirectory() as d:
    b, o = os.path.join(d, 'build'), os.path.join(d, 'pull'); s = dict(matrix=[[1, 1], [2, 2]], tiles=2, cpi=11.28, wpi=5.64)
    J = [subprocess.Popen([sys.executable, '-c', 'import sys; sys.path.insert(0, %r); import scriptdirs, shell_target as st; st.build("x", %r, %r, 1.5)' % (os.path.join(ROOT, 'tests'), f, k)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
         for f, k in ((b, dict(s, yarn_diameter_mm=1.59, yarn_compression=[0.01149, 2.94])), (b + '0', dict(s, cpi=8, wpi=5)))]
    log = [p.communicate(timeout=300)[0] for p in J]; m, m0 = (json.load(open(os.path.join(f, 'meta.json'))) if os.path.exists(os.path.join(f, 'meta.json')) else {} for f in (b, b + '0')); q = m.get('structure', {})
    check('build: the measured radius and curve are in meta.json, the packing follows from the count', J[0].returncode == 0 and abs(m['R'] - 0.795) < 1e-9 and q['compression_measured'] == [0.01149, 2.94] and abs(q['packing'] - 590.5/1.5/1520/(math.pi*0.795**2)) < 1e-4, log[0][-1200:])
    check('build without them: Neckar radius, no measured curve', J[1].returncode == 0 and 'compression_measured' not in m0['structure'] and abs(m0['R'] - YD.neckar_radius(1.5, YD.default_tpi(1.5))[0]) < 1e-6 and YD.measured_compression(m0, m0['R']) is None, log[1][-1200:])
    law, k_out = YD.measured_compression(m, m['R']); rc = law[2]; c = 2*m['R']; sv.set_outer(m['R'], k_out, law)
    x = np.array([1.2, 0.99, 0.5, 0.2, 0.06, 0.03, -0.1]); dd = 2*rc + x*(c - 2*rc); Phi, h = sv.outer_law(dd, np); e = 1e-6; num = -(sv.outer_law(dd + e, np)[0] - sv.outer_law(dd - e, np)[0])/(2*e)
    check('law: force = minus the slope of the energy, nothing beyond the free diameter', np.allclose(num, h, rtol=1e-4, atol=1e-8) and Phi[0] == h[0] == 0, (num, h))
    b = c - 2*rc; p = 0.01149*b/2.94*(x[1:5]**-2.94 - 1); check('law: contact pressure = Supp. Eq. 5 of the paper (with its thickness l0), slope k at a light touch', np.allclose(k_out*h[1:5], p, rtol=1e-3) and abs(k_out*h[1]/(0.01*b) - 0.01149) < 4e-4, (k_out*h, p))
    f1, f2 = pn._outer_derivs()(jnp.array(dd)); check('law: the solver derivatives are finite, repulsive and convex', np.isfinite(np.r_[f1, f2]).all() and np.allclose(f1, -h, rtol=1e-5, atol=1e-7) and (np.asarray(f2) >= 0).all(), (f1, f2))
    # pull of two straight yarns along x, stopped at a force
    g = np.linspace(0, 5, 25); A = np.array([[r, u, r + 0.5, 0] for r in range(5) for u in g]); L = np.array([[r, i, g[1]] for r in range(5) for i in range(24)])
    for f in ('fab_axis.csv', 'relaxed_axis.csv'): np.savetxt(os.path.join(d, f), A, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), L, delimiter=',', header='course,seg,l0', comments=''); json.dump(dict(R=0.13, W=1.0, C=1.0, structure=dict(W=1.0, C=1.0)), open(os.path.join(d, 'meta.json'), 'w'))
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'yarn_model', 'stretch_test.py'), '--src', d, '--out', o, '--direction', 'course', '--contact-outer', 'off', '--no-corotate', '--settle', '2', '--settle-tries', '1', '--rounds', '3',
                        '--step', '0.002', '--fine-step', '0.002', '--max-strain', '0.05', '--grip', '1', '--max-force', '3'], capture_output=True, text=True, timeout=600)
    F = [float(v['force_N']) for v in csv.DictReader(open(os.path.join(o, 'stretch_curve.csv')))] if os.path.exists(os.path.join(o, 'stretch_curve.csv')) else [0]
    check('--max-force: the pull ends with the first step above the limit', r.returncode == 0 and len(F) > 2 and F[-1] - F[0] > 3 >= max(F[:-1]) - F[0], (F, r.stdout[-700:], r.stderr[-900:]))
print('ALL OK' if not fails else 'FAILURES: %s' % fails); sys.exit(1 if fails else 0)
