"""Reads the finished endless repeats (tile_result.json, tile_state.npz, meta.json) and applies the rule of T11 (docs/REPORT_NOTES.md, 24 Dec 2026, written before any run; tool of the deep check). Changes nothing.
usage: python judge_tiles.py <all T11 folders, with and without -mu, all plain jerseys among them>      | --selftest"""
import json, os, sys, numpy as np

# key in the folder name: (measured, what "folded" means: ('w', limit, measured) width per wale over that of jersey | ('a', limit, measured) width / height of a loop over that of jersey, stretch range of the value, direction that decides, sign)
MEASURED = {'own-pattern1': ('-0.33 at 0.25, -0.31 at 0.50, -0.28 at 1.0 along the wales; along the courses -0.05, -0.09, -0.13 (Hu 2011, wool, same chart); at rest 0.31 x 0.54 of jersey (own sample, videos measured 23 Dec)', ('a', 0.75, 0.57), (0.25, 1.0), ('wales',), -1),
            'own-miura': ('-0.08 at 0.50, -0.13 at 1.0 along the courses; at rest 0.24 x 0.69 of jersey (own sample, videos measured 23 Dec)', ('a', 0.75, 0.34), (0.50, 1.0), ('courses',), -1),
            'jersey-12x8': ('+0.51 / +0.53 along the wales (Tiritoglu 2021)', None, (0.02, 0.20), ('wales', 'courses'), +1), 'foldable': ('-0.20 along the wales (Tiritoglu 2021)', ('w', 0.6, 0.38), (0.02, 0.20), ('wales',), -1),
            'zig-12x12': ('-0.15 along the wales, -0.60 along the courses (largest values, Goncalves 2018)', ('w', 0.6, 0.22), (0.02, 0.20), ('wales', 'courses'), -1),
            'z4x6': ('+0.33 along the wales (Tiritoglu 2021; width 0.84 of jersey)', None, (0.02, 0.20), ('wales',), +1), 'z4x8': ('+0.29 along the wales (Tiritoglu 2021; width 0.81 of jersey)', None, (0.02, 0.20), ('wales',), +1)}
KEY = lambda name: next((k for k in MEASURED if k in name), None)

def value(P, lo, hi):
    """mean of the secant ratio over the stretch range lo to hi (way out only, trapezoid); largest difference between way out and way back at the same stretch (from 0.1 on); lowest energy difference"""
    s = [p['strain'] for p in P]; k = int(np.argmax(s)); out = P[:k + 1]; back = {round(p['strain'], 6): p for p in P[k + 1:]}; x = np.array([p['strain'] for p in out]); y = np.array([p['nu'] for p in out])
    g = (x >= lo - 1e-9) & (x <= hi + 1e-9); X, Y = x[g], y[g]; mean = float(np.sum((X[1:] - X[:-1])*(Y[1:] + Y[:-1])/2)/(X[-1] - X[0])) if len(X) > 1 else float('nan'); o = {round(p['strain'], 6): p for p in out}; c = [(o[e], back[e]) for e in back if e in o]
    return mean, max((abs(a['nu'] - b['nu']) for a, b in c if a['strain'] >= 0.0999), default=None), min(((b['E'] - a['E'])/abs(a['E']) for a, b in c), default=None), list(zip(x.tolist(), y.round(3).tolist()))

def judge(folder, ref=None, worked=False):          # worked: read the stretch curves with friction from the friction-free rest state (--mu-pull)
    r = json.load(open(os.path.join(folder, 'tile_result.json'))); m = json.load(open(os.path.join(folder, 'meta.json'))); M = r['matrix']; mu = r['args'].get('mu') or 0.0; L = np.array([r['Lx'], r['Ly']]); R = r['R']; why = []; h = r.get('rest') or []
    EA = r['args']['E']*np.pi*(m['structure'].get('R_section') or R)**2; q = np.array(r['rest_state']['q'][:2]); size = L*(1 + q)/[len(M[0]), len(M)]          # width per wale, height per course, mm
    if len(h) >= 4:
        Q = np.array([x['q'][:2] for x in h[-4:]]); dq = float(np.abs(Q - Q[-1]).max()/(1 + Q[-1]).min()); dE = abs(h[-1]['E'] - h[-4]['E'])/abs(h[-1]['E'])
        if dq > 0.002: why.append('size still changes %.2f %% in 3 rounds' % (100*dq))
        if dE > 1e-4: why.append('energy still changes %.3f %%' % (100*dE))
        if not mu and h[-1]['gx_max'] > 1e-6*EA: why.append('largest force %.1e N above %.1e' % (h[-1]['gx_max'], 1e-6*EA))
        if h[-1]['passed']: why.append('%d pass-throughs' % h[-1]['passed'])
        if h[-1]['closest'] < 0.6: why.append('closest yarns %.2f of a diameter' % h[-1]['closest'])
    else: why.append('rest rounds not in this file (continued run: look at the file before)')
    def spread(X, qq): X = np.asarray(X); return bool(((np.ptp(X[:, :2], axis=0) + 3*R) > 2*L*(1 + np.asarray(qq[:2]))).any())          # the points of one repeat reach over two repeats: contacts with the next but one image are not counted
    f = os.path.join(folder, 'tile_state.npz')
    if os.path.exists(f):
        with np.load(f) as z: spread(z['X'], z['q']) and why.append('the fold reaches over two repeats: contacts can be missing')
    key = KEY(os.path.basename(os.path.normpath(folder))); lo, hi = MEASURED[key][2] if key else (0.02, 0.20)
    out = dict(name=os.path.basename(os.path.normpath(folder)), mu=mu, size=size, rest=not why, why=why); rel = None if ref is None else size/ref['size']; out['rel'] = rel
    mr, mu = mu, (r['args'].get('mu_pull') or 0.0) if worked else mu; out['mu'] = mu
    for a, k in (('wales', 'poisson_y'), ('courses', 'poisson_x')):
        k += '_mu' if worked else ''
        if not r.get(k): out[a] = None; continue
        P = r[k]; top = int(np.argmax([p['strain'] for p in P])); base = h[-1]['passed'] if h else 0; fault = lambda p: 'pass-throughs' if p['passed'] > base else 'reaches over two repeats' if spread(p['X'], p['q']) else 'not at rest' if not mu and p['gx_max'] > 1e-6*EA else ''
        n = next((i for i, p in enumerate(P[:top + 1]) if fault(p)), top + 1); end = P[n - 1]['strain'] if n else 0.0; v, back, e, curve = value(P if n > top else P[:n] or P[:1], lo, min(hi, end)) ; bad = []          # a fault cuts the curve there; what lies before it may be read if it covers half of the range
        if end < min(hi, max(0.5*(lo + hi), 0.1)) - 1e-9 or not np.isfinite(v): bad.append('only good up to stretch %.2f (%s)' % (end, fault(P[n]) if n < len(P) else 'pull ended'))
        elif n <= top: out.setdefault('note', []).append('%s: read up to %.2f only (%s)' % (a, end, fault(P[n])))
        if not mu and back is not None and back > 0.05: bad.append('way back differs by %.2f' % back)
        if not mu and e is not None and e < -1e-4: bad.append('way back has lower energy (%.2f %%): not the lowest rest state' % (100*e))
        out[a] = dict(mean=v, back=back, curve=curve, ok=not bad and out['rest'], why=bad, sign='positive' if v > 0.05 else 'negative' if v < -0.05 else 'about zero')
    return out

def lines(X, off, nW, Lxy):
    """contour and plan length of the repeat across the wales (0) and along them (1): lines through the middles of the stitches, closed over the border of the repeat. A stitch = an equal share of its course's yarn."""
    c = np.array([[X[a:b][(np.arange(b - a)*nW//(b - a)) == j].mean(0) for j in range(nW)] for a, b in zip(off[:-1], off[1:])]); d = lambda ax, sh: np.diff(np.concatenate([c, np.take(c, [0], ax) + sh], ax), axis=ax)
    return np.array([np.linalg.norm(d(1, np.array([Lxy[0], 0, 0])), axis=2).sum(1).mean(), np.linalg.norm(d(0, np.array([0, Lxy[1], 0])), axis=2).sum(0).mean()]), np.asarray(Lxy, float)

def folds(folder, worked):
    """how the width changes: loops and folds apart (R2, section 3; F1), and the force per stitch"""
    s = os.path.join(folder, 'tile_state.npz'); r = json.load(open(os.path.join(folder, 'tile_result.json')))
    if not os.path.exists(s): return
    with np.load(s) as z: off = z['off']; X0 = z['X_built']
    nW, nC = len(r['matrix'][0]), len(r['matrix']); L = np.array([r['Lx'], r['Ly']])
    if len(off) == nC: off = np.r_[off, len(X0)]
    for a, k, ax in (('wales', 'poisson_y', 1), ('courses', 'poisson_x', 0)):
        P = r.get(k + ('_mu' if worked else '')) or []; P = P[:int(np.argmax([p['strain'] for p in P])) + 1] if P else P
        if len(P) < 2: continue
        G = [(p['strain'], p[('sx', 'sy')[ax]]*(L/[nW, nC])[1 - ax]*1e3, *lines(np.asarray(p['X']), off, nW, L*(1 + np.asarray(p['q'][:2])))) for p in P]; _, _, S0, W0 = G[0]; o = 1 - ax          # counted from the first step
        print('   folds and loops, pulled along the %s, counted from stretch %.2f; fold ratio there: across the pull %.2f, along it %.2f (1 = flat)' % (a, G[0][0], W0[o]/S0[o], W0[ax]/S0[ax]))
        for e, F, S, W in G[1:]: g = lambda q: (100*(S[q]/S0[q] - 1), 100*(W[q]/S[q]/(W0[q]/S0[q]) - 1)); print('      %.2f: width %+5.1f %% = loops %+5.1f, folds %+5.1f | length: loops %+5.1f, folds %+5.1f | %.1f mN per stitch%s' % (e, 100*(W[o]/W0[o] - 1), *g(o), *g(ax), F, '   (F1 expects about 7 to 11 while folds open along the wales)' if ax and e == G[1][0] else ''))

def show(o):
    key = KEY(o['name']); print('\n%s   (friction %.2f)   at rest: %s' % (o['name'], o['mu'], 'yes' if o['rest'] else 'NO: ' + '; '.join(o['why'])))
    print('   per loop %.3f mm wide, %.3f mm high' % tuple(o['size']) + ('' if o['rel'] is None else '; share of plain jersey: width %.2f, height %.2f%s' % (*o['rel'], '' if not key or MEASURED[key][1] is None else ' (measured: %s %.2f)' % ({'w': 'width', 'a': 'width / height'}[MEASURED[key][1][0]], MEASURED[key][1][2]))) + ('' if o['rel'] is None else ', width / height %.2f' % (o['rel'][0]/o['rel'][1])))
    for a in ('wales', 'courses'):
        if o[a]: print('   pulled along the %-7s mean ratio %+.3f = %s%s   %s' % (a, o[a]['mean'], o[a]['sign'], '' if o[a]['ok'] else '  [NOT READ: %s]' % ('; '.join(o[a]['why']) or 'start not at rest'), '  '.join('%.2f:%+.2f' % c for c in o[a]['curve'])))
    for n in o.get('note', []): print('   note: ' + n)
    if key: print('   measured: ' + MEASURED[key][0])

def verdict(L, what='friction %.2f' % 0):
    """the sentences that may be written (R2, rule 6). L = results of ONE friction value, plain jersey first"""
    g = {k: [o for o in L if KEY(o['name']) == k] for k in MEASURED}; S = lambda k, a: {(o[a]['sign'] if o[a] and o[a]['ok'] else 'not read') for o in g[k]} or {'missing'}
    def fold(k):
        if not MEASURED[k][1]: return True
        how, lim, _ = MEASURED[k][1]; return all(o['rel'] is not None and (o['rel'][0] if how == 'w' else o['rel'][0]/o['rel'][1]) < lim for o in g[k])
    right = {k: all(S(k, a) == {'positive' if MEASURED[k][4] > 0 else 'negative'} for a in MEASURED[k][3]) and fold(k) for k in MEASURED}
    print('\nVERDICT, %s (right = sign as measured in every direction named, folded as measured, at rest):' % what)
    for k in MEASURED: print('   %-13s %s' % (k, 'RIGHT' if right[k] else 'missing' if not g[k] else 'no'))
    aux = [k for k in MEASURED if MEASURED[k][4] < 0 and right[k]]; flat = right['z4x6'] and right['z4x8']
    if not right['jersey-12x8']: t = 'no sentence: the control failed, look for a fault of the program first'
    elif not aux: t = 'the headline is lost: "the model does not reproduce a measured auxetic knit"; no NPR call anywhere'
    else: t = '"the yarn model makes plain jersey narrower and %s wider, as measured"' % ' and '.join(aux) + ('; and "it tells the auxetic from the not auxetic knits": both narrow zigzags are positive too' if flat else '; NOT "it tells auxetic from not auxetic": the narrow zigzags are wrong or not read')
    print('MAY BE WRITTEN: ' + t); return right

def selftest():
    import tempfile
    def make(d, name, q, nu, back=0.0, passed=0):
        f = os.path.join(d, name); os.makedirs(f); X = [[0.0, 0.0, 0.0], [5.0, 5.0, 1.0]]; h = [dict(q=[*q, 0], E=1.0, gx_max=1e-6, passed=passed, closest=0.7)]*5
        P = lambda n: [dict(strain=s, nu=n + (back if k > 4 else 0), E=1.0 + s, gx_max=1e-6, passed=passed, X=X, q=[*q, 0]) for k, s in enumerate((.02, .05, .1, .15, .2, .1, .05))]
        json.dump(dict(matrix=[[1]*12]*8, Lx=24.0, Ly=12.0, R=0.27, args=dict(E=1900.0, mu=0.0), rest=h, rest_state=dict(q=[*q, 0]), poisson_x=P(nu[1]), poisson_y=P(nu[0])), open(f + '/tile_result.json', 'w')); json.dump(dict(structure=dict(R_section=0.2)), open(f + '/meta.json', 'w')); return f
    with tempfile.TemporaryDirectory() as d:
        J = judge(make(d, 'tile-tir-jersey-12x8', (0, 0), (.4, .4))); A = [J] + [judge(make(d, *a), J) for a in (('tile-tir-foldable', (-.6, 0), (-.2, -.1)), ('tile-rant-zig-12x12', (-.7, -.2), (-.2, -.5)), ('tile-tir-z4x6', (-.1, 0), (.3, .3)), ('tile-tir-z4x8', (-.1, 0), (.3, .3)), ('tile-own-miura', (-.7, 0), (.1, -.1)))]
        assert abs(J['wales']['mean'] - .4) < 1e-9; v = verdict(A); assert v['jersey-12x8'] and v['foldable'] and v['zig-12x12'] and v['z4x6'] and v['z4x8'] and not v['own-pattern1'] and not v['own-miura']          # the last: its stretch range (0.5 to 1.0) was not reached
        assert not verdict([J, judge(make(d, 'x-foldable', (-.1, 0), (-.2, -.1)), J)])['foldable']          # negative but not folded: not read as success
        C = judge(make(d, 'y-foldable', (-.6, 0), (-.2, -.1), back=.2), J); assert not C['wales']['ok']; D = judge(make(d, 'z-foldable', (-.6, 0), (-.2, -.1), passed=3), J); assert not D['rest']
    X = np.concatenate([np.c_[np.linspace(0, 20, 200, endpoint=False) + .05, np.full(200, c + .5), np.zeros(200)] for c in range(4)]); off = np.arange(0, 801, 200); S, W = lines(X, off, 20, (20., 4.)); assert np.allclose(S, [20, 4]) and np.allclose(W, [20, 4])
    Y = X.copy(); Y[:, 2] = .8*np.abs(X[:, 0] % 20 - 10); Y[:, 0] *= .6; S, W = lines(Y, off, 20, (12., 4.)); assert abs(W[0]/S[0] - .6) < .03 and abs(S[1] - 4) < 1e-9, (S, W)          # ribs of 10 wales folded to 0.6 across, untouched along; a crease is cut short by one stitch
    print('selftest passed')

if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']: selftest(); sys.exit()
    fam = lambda f: os.path.basename(os.path.normpath(f)).split('-')[1]; isB = lambda f: bool(json.load(open(os.path.join(f, 'tile_result.json')))['args'].get('mu')); F = sys.argv[1:]; V = {}
    for name, what, sel, worked in (('C', 'C = MAIN: folded without friction (worked cloth), pulled WITH friction', [f for f in F if not isB(f)], True), ('A', 'A = no friction at all (Singal)', [f for f in F if not isB(f)], False), ('B', 'B = friction from the flat build on (as our cut pieces)', [f for f in F if isB(f)], False)):
        if not sel: print('\n(no runs for %s)' % what); continue
        ref = {fam(f): judge(f) for f in sel if 'jersey' in f}; L = [judge(f, ref.get(fam(f)), worked) for f in sel]; print('\n' + '#'*100 + '\n' + what); [(show(o), folds(f, worked)) for o, f in zip(L, sel)]; V[name] = (L, verdict(L, what))
    if 'C' in V:          # rule 7: C decides; A and B only add words
        opp = {'positive': 'negative', 'negative': 'positive'}; print('\nWORDS TO ADD (rule 7):')
        for o in V['C'][0]:
            for a in ('wales', 'courses'):
                if not o[a] or not o[a]['ok']: continue
                s = {n: next((q[a]['sign'] for q in V[n][0] if q['name'].replace('-mu', '') == o['name'] and q[a] and q[a]['ok']), 'not read') for n in 'AB' if n in V}; w = [x for n, x in (('A', '"with friction as in cloth"'), ('B', '"after the cloth has been worked"')) if s.get(n) == opp.get(o[a]['sign'])]
                print('   %-28s %-8s C %-10s A %-10s B %-10s %s' % (o['name'], a, o[a]['sign'], s.get('A', '-'), s.get('B', '-'), ' and '.join(w) or ('independent of friction' if set(s.values()) == {o[a]['sign']} else '')))
