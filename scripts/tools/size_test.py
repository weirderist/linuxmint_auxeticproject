"""K's size test (26 Dec 2026; rule in docs/REPORT_NOTES.md, S15): how much smaller is the relaxed yarn mesh than the flat fabric it was built from, split into loops and folds (curl counts as folding), and does more
folding go with more widening?  python scripts/tools/size_test.py  -> docs/SIZE_TEST.csv, and the comparison with the saved pulls. Reads saved files only."""
import csv, fnmatch, json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import npr, auxetic_phase
R = os.path.join(P, 'webui', 'results')


def factors(G, pitch):
    """(loops, folds) along axis 0 of the stitch centres G [along, across, xyz], xyz = (along, across, height)"""
    H = (G[1:, 1:] + G[:-1, 1:] + G[1:, :-1] + G[:-1, :-1])/4; path = np.linalg.norm(np.diff(H, axis=0), axis=2).sum(0).mean(); return path/((len(H) - 1)*pitch), np.ptp(H[..., 0], axis=0).mean()/path


def size(d):
    m = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8')); st = m.get('structure') or m; W, C, nw, nc = st.get('W') or m['W'], st.get('C') or m['C'], m['stitches_per_course'], m['courses']
    A = npr.rd(os.path.join(d, 'relaxed_axis.csv')); A = A[A[:, 0] >= 0]; B = npr.SR.material_coords(A, npr.rd(os.path.join(d, 'fab_axis.csv'))); ok = np.isfinite(B).all(1); X, B = A[ok, 1:4], B[ok]
    U, _, Vt = np.linalg.svd((X - X.mean(0)).T @ (B - B.mean(0))); s = np.sign(np.linalg.det(Vt.T @ U.T)); X = (X - X.mean(0)) @ (Vt.T @ np.diag([1, 1, s]) @ U.T).T
    k = np.clip((B[:, 0]//W).astype(int), 0, nw - 1)*nc + np.clip((B[:, 1]//C).astype(int), 0, nc - 1); n = np.maximum(np.bincount(k, minlength=nw*nc), 1); G = np.stack([np.bincount(k, X[:, a], nw*nc)/n for a in range(3)], -1).reshape(nw, nc, 3)
    return factors(G, W) + factors(G.swapaxes(0, 1)[..., [1, 0, 2]], C)          # loops, folds along the courses; loops, folds along the wales


def fold(f):
    try: return f, size(os.path.join(R, f))
    except Exception as e: return f, repr(e)[:80]


def pull(f):
    d = os.path.join(R, f); ax = json.load(open(os.path.join(d, 'stretch_summary.json'), encoding='utf-8'))['axis']; q = npr.measure(d); n, top = auxetic_phase.phase(q['strain'][1:], q['width'][1:]); up = (q['strain'] > 0) & (q['strain'] <= max(n, .25)); return f, ax, size(d), n, top, float(np.mean(q['settled'][up])) if up.any() else 0.


def spearman(x, y, n=20000):
    rk = lambda v: np.array([(np.sum(v < a) + np.sum(v <= a) + 1)/2 for a in v]); a, b = rk(np.array(x)), rk(np.array(y)); r = float(np.corrcoef(a, b)[0, 1]); g = np.random.default_rng(0); return r, float(np.mean([np.corrcoef(a, g.permutation(b))[0, 1] >= r - 1e-12 for _ in range(n)]))


def self_check():
    x = np.linspace(0, 40, 41); G = np.zeros((41, 9, 3)); G[..., 0] = .5*x[:, None]; G[..., 1] = np.arange(9); G[..., 2] = np.sqrt(.75)*np.abs((x/8 + 1) % 2 - 1)[:, None]*8          # pleats: half of the length in the folds
    l, f = factors(G, 1.); assert abs(l - 1) < .06 and abs(f - .5) < .03, (l, f)          # the 2 x 2 average cuts the crease corners a little
    l, f = factors(G.swapaxes(0, 1)[..., [1, 0, 2]], 1.); assert abs(l - 1) < 1e-9 and abs(f - 1) < 1e-9; assert spearman([1, 2, 3, 4, 5], [2, 3, 4, 5, 9])[0] > .999; print('size_test: ok')


if __name__ == '__main__':
    self_check()
    V = [r for r in csv.reader(open(os.path.join(P, 'docs', 'run_verdicts.csv'), encoding='utf-8')) if len(r) > 1]; use = lambda f: next((r[1] for r in reversed(V) if fnmatch.fnmatch(f, r[0])), ''); good = [f for f in sorted(os.listdir(R)) if use(f) in ('KEEP', 'REFERENCE')]
    F = [f for f in good if f.startswith('t-') and os.path.exists(os.path.join(R, f, 'relaxed_axis.csv'))]; key = {}
    for f in good:          # one pull per fabric and direction of the present physics
        m = re.fullmatch(r'(pb|ph)-(.+?)-(wale|course)(-b[cw])?(-m[45]|-l0)?(-r300)?', f) if f.startswith('pb-') else re.fullmatch(r'(ph)-(.+?)(flat)?-(wale|course)', f)
        if not m or 'gain' in f or not os.path.exists(os.path.join(R, f, 'axis_grip0.000.csv')) or len(json.load(open(os.path.join(R, f, 'stretch_summary.json'), encoding='utf-8')).get('rows') or []) < 3: continue          # no steps = refused
        if f.startswith('pb-'):
            if not m[5]: continue
            k = (m[2].replace('-12', '').replace('-24', '24'), m[3], bool(m[4])); r = 2 + bool(m[6])
        else: k = (m[2], m[4], bool(m[3])); r = 1
        if k not in key or r > key[k][0]: key[k] = (r, f)
    with ProcessPoolExecutor(6) as p: S = list(p.map(fold, F)); Q = list(p.map(pull, [v[1] for v in key.values()]))
    with open(os.path.join(P, 'docs', 'SIZE_TEST.csv'), 'w', newline='', encoding='utf-8') as h:
        w = csv.writer(h); w.writerow(['relaxed piece', 'use', 'along courses: total', 'loops', 'folds', 'along wales: total', 'loops', 'folds'])
        for f, s in S: w.writerow([f, use(f)] + ([s] if isinstance(s, str) else ['%.3f' % v for v in (s[0]*s[1], s[0], s[1], s[2]*s[3], s[2], s[3])]))
    rows = [(k, f, s[1 if ax == 1 else 3], s[1]*s[3], n, top, q) for k, (f, ax, s, n, top, q) in zip(key, Q)]
    for k, f, fa, both, n, top, q in sorted(rows, key=lambda r: r[2]): print('%-38s flat ends %d | folds across %.2f, hidden %3.0f %% | wider until %.2f, at most %+5.1f %% | %3.0f %% at rest' % (f, k[2], fa, 100*(1 - fa), n, 100*top, 100*q))
    for lab, T in (('FREE ENDS (the rule)', [r for r in rows if not r[0][2]]), ('with flat-ended pieces', rows), ('free ends, steps at rest only', [r for r in rows if not r[0][2] and r[6] >= .5]), ('free ends, wales', [r for r in rows if not r[0][2] and r[0][1] == 'wale']), ('free ends, courses', [r for r in rows if not r[0][2] and r[0][1] == 'course'])):
        print('%-32s n %2d | hidden width against widening: rho %+.2f (p %.3f) | against length of the phase: rho %+.2f (p %.3f)' % ((lab, len(T)) + spearman([1 - r[2] for r in T], [r[5] for r in T]) + spearman([1 - r[2] for r in T], [r[4] for r in T])))
