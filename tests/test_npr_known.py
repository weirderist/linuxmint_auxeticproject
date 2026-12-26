"""Poisson's ratio on sheets with a KNOWN answer, through the files and functions of a pulled fabric (S15 26 Dec 2026; limits fixed in docs/REPORT_NOTES.md before the first run). No solver.
Cases, all folded at the start: ideal Miura-ori pulled along each direction (Schenk and Guest 2013: cell S, L, V, H; negative), pleats that open at constant width (zero), pleats that narrow (positive),
pleats whose rows slip sideways past each other (zero). Run: python tests/test_npr_known.py [--old: also what the earlier measures of stretch_report.py say]"""
import contextlib, csv, io, json, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'scripts', x) for x in ('tools', 'yarn_model')]
import npr
LIMIT = .01; AT = (.25, .5, 1.); W, C = 1.5875, 1.15455; NW, NC, PTS = 40, 48, 12          # page density 22 / 16; stitches across and along
tri = lambda t: np.abs((t + 1) % 2 - 1)          # 0, 1, 0 at 0, 1, 2
FLAT = np.array([[c, (i + .5)/PTS*W, (c + .5)*C, 0.] for c in range(NC) for i in range(NW*PTS)])


def miura(th, a, b, gam, X, Y):          # one parallelogram a x b, sector angle gam, folded by th (0 = flat); S, V along the b edges, L, H along the a edges
    dim = lambda t: (b*np.cos(t)*np.tan(gam)/np.sqrt(1 + np.cos(t)**2*np.tan(gam)**2), a*np.sqrt(1 - np.sin(t)**2*np.sin(gam)**2), b/np.sqrt(1 + np.cos(t)**2*np.tan(gam)**2), a*np.sin(t)*np.sin(gam))
    S0, L0, V0, _ = dim(0.); S, L, V, H = dim(th); assert max(abs(np.hypot(S, V) - b), abs(np.hypot(L, H) - a), abs(V*L - a*b*np.cos(gam))) < 1e-9; i = X/S0; j = (Y - V0*tri(i))/L0; return np.c_[i*S, j*L + V*tri(i), H*tri(j)], S/S0, L/L0


def pleat(c, X, Y, ax, half=6*C, narrow=0., slip=0.):          # straight pleats across the pull: length share c of flat, the rest goes into the height
    U = np.c_[X, Y]; s, t = U[:, ax], U[:, 1 - ax]; P = np.zeros((len(X), 3)); P[:, ax] = c*s; P[:, 1 - ax] = (t - t.mean())*(1 - narrow) + slip*s; P[:, 2] = np.sqrt(1 - c*c)*half*tri(s/half); return P


def solve(f, target, lo, hi):          # bisection on a decreasing function
    for _ in range(80): m = (lo + hi)/2; lo, hi = (m, hi) if f(m) > target else (lo, m)
    return (lo + hi)/2


def cases():
    X, Y = FLAT[:, 1], FLAT[:, 2]; a = NC*C/4; gam = np.radians(60); b = NW*W/4/np.sin(gam)          # four panels each way
    for name, ax, k in (('Miura-ori, along L', 1, 2), ('Miura-ori, along S', 0, 1)):
        ref = miura(1.25, a, b, gam, X, Y); st = []
        for e in np.arange(0, 1.0001, .125):
            top = miura(0., a, b, gam, X, Y)[k]/ref[k] - 1
            if e > top: break
            q = miura(solve(lambda th: miura(th, a, b, gam, X[:1], Y[:1])[k]/ref[k] - 1, e, 0., 1.25), a, b, gam, X, Y); st.append((e, q[0], q[3 - k]/ref[3 - k] - 1))
        yield name, ax, st, ref[k]
    E = np.arange(0, 1.0001, .125); c0 = .45
    for ax in (0, 1):
        n = ' (along the %s)' % ('courses', 'wales')[ax]
        yield 'pleats, constant width' + n, ax, [(e, pleat(c0*(1 + e), X, Y, ax), 0.) for e in E], c0
        yield 'pleats, narrowing' + n, ax, [(e, pleat(c0*(1 + e), X, Y, ax, narrow=.4*e), -.4*e) for e in E], c0
        yield 'pleats, rows slip sideways' + n, ax, [(e, pleat(c0*(1 + e), X, Y, ax, slip=.2*e), 0.) for e in E], c0


def write(d, ax, st, k0):
    ps = lambda f, A: np.savetxt(os.path.join(d, f), A, delimiter=',', header='course,x,y,z', comments='', fmt='%.7g'); ps('fab_axis.csv', FLAT); ps('material_coords.csv', FLAT)
    json.dump(dict(W=W, C=C, R=.18, stitches_per_course=NW, courses=NC, structure=dict(W=W, C=C)), open(os.path.join(d, 'meta.json'), 'w')); pl, pt = (W, C) if ax == 0 else (C, W)
    near, far = npr.SR.grip_sets(FLAT[:, 1:], ax, 2., pl); free = k0*((NW, NC)[ax] - 4)*pl; jaw = lambda P: P[far, ax].mean() - P[near, ax].mean(); g0 = jaw(st[0][1]); rows = []
    for e, P, _ in st:
        P = P.copy(); P[near] = st[0][1][near]; P[far] = st[0][1][far]; P[far, ax] += e*free          # clamps are rigid: the clamped rows keep their shape at rest and travel by the strain times the free length
        ps('axis_grip%.3f.csv' % e, np.c_[FLAT[:, 0], P]); rows.append(dict(eps_grip=round(float(e), 3), force_N=float(e), breaks=0, converged=True, stalled=False, max_yarn_strain=0.))
    json.dump(dict(axis=ax, direction=('course', 'wale')[ax], grips='material', grip_rows=2., pitch_long=pl, pitch_trans=pt, grip_lo=0., grip_hi=float(g0), gauge_jaws_mm=float(g0), rows=rows, step=.125, break_strain=.0625), open(os.path.join(d, 'stretch_summary.json'), 'w'))


def old(d):          # the earlier measures: strain and widths as stretch_report.py writes them
    a = sys.argv; sys.argv = ['x', d, '--map-every', '9', '--measured', '']
    try:
        with contextlib.redirect_stdout(io.StringIO()): npr.SR.main()
    except Exception as e: print('      stretch_report stopped after its table: %r' % e)
    finally: sys.argv = a
    R = [r for r in csv.DictReader(l for l in open(os.path.join(d, 'nu_protocols.csv')) if l[0] != '#')]; return np.array([[float(r[c] or 'nan') for c in ('eps_grip', 'eps_trans_midwidth', 'eps_trans_waist', 'eps_trans_tape', 'eps_long_tape')] for r in R])


def run(case):
    name, ax, st, k0 = case; out, bad = [], 0
    with tempfile.TemporaryDirectory() as d:
        write(d, ax, st, k0); q = npr.measure(d); rel = st[0][1]*np.where(np.arange(3) == 1 - ax, .8, 1.); np.savetxt(os.path.join(d, 'relaxed_axis.csv'), np.c_[FLAT[:, 0], rel], delimiter=',', header='course,x,y,z', comments=''); z = npr.measure(d)          # a piece that the clamps alone made 25 % wider: reported apart, not as an effect of the pull
        lim = .002 if name.startswith('pleats') else .01          # the Miura sheet is slanted and not turned onto its built axes here (a real pull is)
        assert abs(z['clamp_width'] - .25) < lim and abs(z['clamp_length']) < lim and np.allclose(z['width'], 1.25*q['width'], atol=2*lim), (name, z['clamp_width'], z['clamp_length'])
        true = {round(float(e), 3): t for e, _, t in st}; got = npr.read(q, AT); O = old(d) if '--old' in sys.argv else None
    assert len(got) >= 2, name
    for e, v, step, al, rest, share in got:
        ex = -true[round(e, 3)]/e; ok = abs(v - ex) <= LIMIT and rest and (abs(v) <= LIMIT if ex == 0 else v*ex > 0); bad += not ok; out.append('%-46s strain %.2f: exact %+.4f, measured %+.4f, all rows %+.4f  %s' % (name, e, ex, v, al, 'ok' if ok else 'WRONG'))
        if O is not None: o = O[int(np.argmin([abs(x[0] - e) for x in st]))]; out.append('      earlier measures: strain read %.3f; ratio outline %+.3f, narrowest place %+.3f, marks %+.3f' % (o[0], -o[1]/o[0], -o[2]/o[0], -o[3]/o[4]))
    return bad, '\n'.join(out)


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as p: R = list(p.map(run, cases()))
    print('\n'.join(r[1] for r in R)); bad = sum(r[0] for r in R); assert not bad, '%d readings outside the limit' % bad
    print('ALL OK')
