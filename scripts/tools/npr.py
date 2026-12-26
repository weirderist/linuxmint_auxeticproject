"""THE definition of Poisson's ratio of a pulled piece (docs/REPORT_NOTES.md, 26 Dec 2026, S15), proven on sheets with a known answer (tests/test_npr_known.py).
  width  = for every free row across the pull the distance between its outermost stitch centres seen from above, averaged over the middle half of the free rows
  length = distance between the inner edges of the clamps, read on the piece as it lies at rest
  rest   = the relaxed piece BEFORE the clamps (docs/PULL_PROTOCOL.md); what the clamps change before the pull is reported on its own (clamp_*)
  ratio  = -(change of width caused by the pull / width at rest) / (extension / free length at rest); no ratio below a strain of 0.2, there the change of width is the result
  python scripts/tools/npr.py <pull folder> [...] [--at 0.25,0.5,1,1.5,2] [--csv out.csv]          needs only the saved positions; up to the first yarn break"""
import csv, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'yarn_model')); import stretch_report as SR
MIN_STRAIN = 0.2
rd = lambda p: np.loadtxt(p, delimiter=',', skiprows=1)


def measure(f):
    """per saved step before the first break: dict of arrays strain, width (middle rows), all_rows (all free rows), settled; changes against rest"""
    m, s = (json.load(open(os.path.join(f, n), encoding='utf-8')) for n in ('meta.json', 'stretch_summary.json')); st = m.get('structure') or m; W, C, nw, nc = st.get('W') or m['W'], st.get('C') or m['C'], m['stitches_per_course'], m['courses']
    ax, g = s['axis'], int(np.ceil(s['grip_rows'])); A0 = rd(os.path.join(f, 'axis_grip0.000.csv')); mc = os.path.join(f, 'material_coords.csv')
    B = rd(mc)[:, 1:] if os.path.exists(mc) else SR.material_coords(A0, rd(os.path.join(f, 'fab_axis.csv'))); fin = np.isfinite(B).all(1); B = np.where(fin[:, None], B, 0.)
    k = np.clip((B[:, 0]//W).astype(int), 0, nw - 1)*nc + np.clip((B[:, 1]//C).astype(int), 0, nc - 1); n = np.maximum(np.bincount(k, fin*1., minlength=nw*nc), 1); near, far = SR.grip_sets(np.where(fin[:, None], B, np.nan), ax, s['grip_rows'], s['pitch_long']); free, J, M, A, ok = None, [], [], [], []
    def shape(X):          # free length, width of the middle rows, width of all free rows
        G = np.stack([(np.bincount(k, X[:, a]*fin, nw*nc)/n).reshape(nw, nc) for a in (ax, 1 - ax)]); G = G if ax == 0 else G.transpose(0, 2, 1)          # (along / across, row along the pull, stitch across)
        w = np.ptp(G[1, g:-g], axis=1); q = len(w)//4; edge = G[0].mean(1); return float((edge[-g - 1] + edge[-g])/2 - (edge[g - 1] + edge[g])/2), float(w[q:len(w) - q].mean()), float(w.mean())
    for r in s['rows']:
        p = os.path.join(f, 'axis_grip%.3f.csv' % r['eps_grip'])
        if r.get('breaks') or not os.path.exists(p): break
        X = rd(p)[:, 1:4]
        if len(X) != len(A0): break
        l, w_, a_ = shape(X); free = l if free is None else free; J.append(X[far, ax].mean() - X[near, ax].mean()); M.append(w_); A.append(a_); ok.append(bool(r.get('converged') or r.get('stalled')))
    if not J: raise ValueError('no pulled step in ' + f)          # refused for overlapping clamps
    L0, M0, A0_ = rest(f, len(A0), B, fin, shape) or (free, M[0], A[0])          # no saved relaxed piece: the clamped start is the reference
    # the clamps are rigid: their travel is the extension
    return dict(strain=(np.array(J) - J[0])/L0, width=(np.array(M) - M[0])/M0, all_rows=(np.array(A) - A[0])/A0_, settled=np.array(ok), free_length=L0, clamp_length=free/L0 - 1, clamp_width=M[0]/M0 - 1, clamp_all=A[0]/A0_ - 1)


def rest(f, n, B, fin, shape):
    """the relaxed piece before the clamps, turned rigidly onto its built axes as stretch_test --align does; None when it is not saved or has other points"""
    p = os.path.join(f, 'relaxed_axis.csv')
    if not os.path.exists(p): return None
    X = rd(p); X = X[X[:, 0] >= 0][:, 1:4]
    if len(X) != n: return None
    a, b = X[fin].mean(0), B[fin].mean(0); U, _, Vt = np.linalg.svd((X[fin] - a).T @ (B[fin] - b)); t = np.sign(np.linalg.det(Vt.T @ U.T)); return shape((X - a) @ (Vt.T @ np.diag([1, 1, t]) @ U.T).T)


def first_phase(q, c='all_rows'):
    """(verdict, strain up to which the piece is wider, largest widening, share at rest): the criterion of 25 Dec 2026, 10:18"""
    import auxetic_phase; return auxetic_phase.passes(q['strain'], q[c], q['settled'])


def read(q, at):
    """[(strain, ratio, step ratio since the strain read before, ratio by all free rows, step at rest, share of steps at rest)]; steps counted from the first after rest"""
    o, last = [], (0., 0.)
    for x in at:
        if x < MIN_STRAIN - 1e-9 or not len(q['strain']) or x > q['strain'][-1] + .005: continue
        w, a = (float(np.interp(x, q['strain'], q[c])) for c in ('width', 'all_rows')); i = int(np.argmin(abs(q['strain'] - x))); up = q['settled'][1:i + 1]
        o.append((x, -w/x, -(w - last[1])/(x - last[0]), -a/x, bool(q['settled'][i]), float(up.mean()) if len(up) else 0.)); last = (x, w)
    return o


if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda n, d: a[a.index(n) + 1] if n in a else d; at = [float(x) for x in opt('--at', '0.25,0.5,1,1.5,2').split(',')]; F = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in ('--at', '--csv'))]; T = []
    for f in F:
        q = measure(f); print(os.path.basename(os.path.normpath(f)))
        print('   clamping alone: width %+.1f %% (whole free piece %+.1f %%), free length %+.1f %%' % (100*q['clamp_width'], 100*q['clamp_all'], 100*q['clamp_length']))
        for c, n in (('all_rows', 'whole free piece'), ('width', 'middle half')):
            v = first_phase(q, c); print('   first phase, %s: %s, wider until %.2f, at most %+.1f %%, %.0f %% at rest; change of width from the first step: %s' % (n, v[0], v[1], 100*v[2], 100*v[3], ' '.join('%.2f:%+.1f%s' % (e, 100*w, '' if k else '*') for e, w, k in zip(q['strain'], q[c], q['settled']) if 0 < e <= .55) + '   (* = not at rest)'))
        for r in read(q, at): print('   strain %.2f: ratio %+.3f (step %+.3f, all rows %+.3f) %s, %3.0f %% of the steps at rest' % (r[0], r[1], r[2], r[3], 'at rest' if r[4] else 'NOT AT REST', 100*r[5])); T.append((os.path.basename(os.path.normpath(f)),) + r)
    if '--csv' in a: csv.writer(open(opt('--csv', ''), 'w', newline='')).writerows([('pull', 'strain', 'ratio', 'step_ratio', 'ratio_all_rows', 'at_rest', 'share_at_rest')] + T)
