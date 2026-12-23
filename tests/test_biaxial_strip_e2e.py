"""End-to-end STRIP pulls (stretch_test --direction biaxial --biax-axis x | y; S11 23 Dec 2026) on a tiny cross-laid net (every yarn runs through the middle of its clips): only one pair of sides moves, the held pair
keeps its distance, no probes run, the logged work belongs to the moved pair, and biaxial_strips.py reads the result. Both pulls run at the same time. Run: python tests/test_biaxial_strip_e2e.py"""
import csv, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model'); sys.path[:0] = [YM, os.path.join(HERE, '..', 'scripts', 'tools')]
import stretch_test as st, biaxial_strips as bs
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:1500]), flush=True)
    if not ok: fails.append(name)
R = 0.13; W = C = 1.0; n = 5; m = 25; lim = n*W; g = np.linspace(0, lim, m)
with tempfile.TemporaryDirectory() as d:
    Y = [np.c_[g, np.full(m, (c + 0.5)*C), np.zeros(m)] for c in range(n)] + [np.c_[np.full(m, (k + 0.5)*W), g, np.full(m, 2*R)] for k in range(n)]          # yarns along x, then yarns along y lying on them
    A = np.array([[c, *p] for c, X in enumerate(Y) for p in X]); L = np.array([[c, i, g[1]] for c in range(2*n) for i in range(m - 1)])
    for f in ('fab_axis.csv', 'relaxed_axis.csv'): np.savetxt(os.path.join(d, f), A, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), L, delimiter=',', header='course,seg,l0', comments=''); json.dump(dict(R=R, W=W, C=C, structure=dict(W=W, C=C)), open(os.path.join(d, 'meta.json'), 'w'))
    clip = {s: np.concatenate([i for i, s_, _ in st.clip_groups(A[:, 1:3], 0, lim, 0, lim, W, C) if s_ == s]) for s in ('left', 'right', 'bottom', 'top')}; out = {a: os.path.join(d, 'strip_' + a) for a in 'xy'}
    J = {a: subprocess.Popen([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out[a], '--direction', 'biaxial', '--align', '--contact-outer', 'off', '--no-corotate', '--settle', '2', '--settle-tries', '1', '--rounds', '3',
                              '--step', '0.002', '--fine-step', '0.002', '--max-strain', '0.004', '--biax-control', 'displacement', '--biax-axis', a, '--level-stages', '0'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for a in 'xy'}
    for a, p in J.items():
        log = p.communicate(timeout=900)[0]; f = os.path.join(out[a], 'biaxial_curve.csv'); q = [x for x in csv.DictReader(open(f)) if x['step'] != 'relaxed'] if os.path.exists(f) else []
        check('strip %s: ends with three states and no probe' % a, p.returncode == 0 and len(q) == 3 and not q[-1].get('pnu_xy'), log[-1500:])
        if len(q) < 3: continue
        k = 'xy'.index(a); b = 'yx'[k]; mv = np.subtract(*(np.loadtxt(os.path.join(out[a], x), delimiter=',', skiprows=1)[:, 1:3] for x in ('axis_biax0.004.csv', 'axis_biax0.000.csv'))); s = float(q[-1]['s_%s_mm' % a])
        lo, hi, ho = (('left', 'right', ('bottom', 'top')), ('bottom', 'top', ('left', 'right')))[k]; held = np.concatenate([clip[x] for x in ho])
        check('strip %s: the moved clips go straight out by the traverse' % a, s > 0 and np.allclose(mv[clip[lo], k], -s, atol=2e-6) and np.allclose(mv[clip[hi], k], s, atol=2e-6) and np.allclose(mv[np.r_[clip[lo], clip[hi]], 1 - k], 0, atol=2e-6), (s, mv[clip[lo]], mv[clip[hi]]))
        check('strip %s: the held clips keep their distance but slide along the pull' % a, np.allclose(mv[held, 1 - k], 0, atol=2e-6) and np.abs(mv[held, k]).max() > 0.1*s and float(q[-1]['s_%s_mm' % b]) == 0, mv[held])
        w = 0.5*sum((float(u['force_N']) + float(v['force_N']))*(float(v['s_mm']) - float(u['s_mm'])) for u, v in zip(q, q[1:]))/1000
        check('strip %s: work = area under the force of the moved pair, which carries the load' % a, abs(w - float(q[-1]['work_J'])) < 1e-9 and float(q[-1]['tension_%s_N_mm' % a]) > 10*abs(float(q[-1]['tension_%s_N_mm' % b])), (w, q[-1]['work_J'], q[-1]['tension_x_N_mm'], q[-1]['tension_y_N_mm']))
        N = {x: float(q[-1]['normal_%s_N' % x]) for x in clip}; check('strip %s: the two moved sides pull equally hard' % a, N[lo] > 0 and abs(N[lo] - N[hi]) < 0.02*N[lo], N)
    if not fails:
        cx, cy = bs.curve(out['x']), bs.curve(out['y']); r = bs.constants(cx, cy, min(cx['end'], cy['end'])); check('biaxial_strips reads both pulls: loose crossed yarns have almost no Poisson effect', max(abs(r['nu_x']), abs(r['nu_y'])) < 0.1, r)
print('ALL OK' if not fails else 'FAILURES: %s' % fails); sys.exit(1 if fails else 0)
