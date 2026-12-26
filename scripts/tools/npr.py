"""THE definition of Poisson's ratio of a pulled piece (docs/REPORT_NOTES.md, 26 Dec 2026, S15), proven on sheets with a known answer (tests/test_npr_known.py).
  width  = for every free row across the pull the distance between its outermost stitch centres seen from above, averaged over the middle half of the free rows
  length = distance between the inner edges of the clamps, read on the piece as it lies at rest
  ratio  = -(width / width at rest - 1) / (length / length at rest - 1); rest = relaxed piece, clamps on, before the pull; no ratio below a strain of 0.2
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
    for r in s['rows']:
        p = os.path.join(f, 'axis_grip%.3f.csv' % r['eps_grip'])
        if r.get('breaks') or not os.path.exists(p): break
        X = rd(p)[:, 1:4]
        if len(X) != len(A0): break
        G = np.stack([(np.bincount(k, X[:, a]*fin, nw*nc)/n).reshape(nw, nc) for a in (ax, 1 - ax)]); G = G if ax == 0 else G.transpose(0, 2, 1)          # (along / across, row along the pull, stitch across)
        w = np.ptp(G[1, g:-g], axis=1); q = len(w)//4; edge = G[0].mean(1)
        if free is None: free = float((edge[-g - 1] + edge[-g])/2 - (edge[g - 1] + edge[g])/2)
        J.append(X[far, ax].mean() - X[near, ax].mean()); M.append(w[q:len(w) - q].mean()); A.append(w.mean()); ok.append(bool(r.get('converged') or r.get('stalled')))
    if not J: raise ValueError('no pulled step in ' + f)          # refused for overlapping clamps
    # the clamps are rigid: their travel is the extension, and it is divided by the free length at rest
    return dict(strain=(np.array(J) - J[0])/free, width=np.array(M)/M[0] - 1, all_rows=np.array(A)/A[0] - 1, settled=np.array(ok), free_length=free)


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
        for r in read(q, at): print('   strain %.2f: ratio %+.3f (step %+.3f, all rows %+.3f) %s, %3.0f %% of the steps at rest' % (r[0], r[1], r[2], r[3], 'at rest' if r[4] else 'NOT AT REST', 100*r[5])); T.append((os.path.basename(os.path.normpath(f)),) + r)
    if '--csv' in a: csv.writer(open(opt('--csv', ''), 'w', newline='')).writerows([('pull', 'strain', 'ratio', 'step_ratio', 'ratio_all_rows', 'at_rest', 'share_at_rest')] + T)
