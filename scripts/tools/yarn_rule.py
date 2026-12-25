"""Does the yarn stay where K's yarn rule puts it? (rule REPORT_NOTES 25 Dec 10:16, point 3)
  python scripts/tools/yarn_rule.py [--map <fold with the rule on>] <fold folder> [...]
For every INNER loop (two loops from each edge left out): how much yarn the loop holds at rest against the build (measure_migration.loop_material_shape), and how much the rule gave it
(fold_cell_metrics.csv d_rest = minus gain x stretch of the sheet along the yarn, course mean removed). Correlation 0.30 or higher = the yarn stays (the same as -0.30 or lower against the stretch).
A fold without the rule has no d_rest of its own: --map takes the map of a fold with the rule on = the baseline."""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tools'))
import measure_migration as mm
EDGE, LIMIT = 2, 0.30


def given(d):
    """(ny, nx) relative change of the yarn length the rule set per stitch."""
    a = np.genfromtxt(os.path.join(d, 'fold_cell_metrics.csv'), delimiter=',', names=True); x, y = a['cell_x'].astype(int), a['cell_y'].astype(int)
    g = np.full((y.max() + 1, x.max() + 1), np.nan); g[y, x] = a['d_rest']; return g


def held(d, shape):
    """(ny, nx) relative change of the yarn each loop holds at rest; a loop goes to the cell its built centre lies in."""
    ny, nx = shape; m = json.load(open(os.path.join(d, 'meta.json'))); sh = np.load(os.path.join(d, 'shell.npz')); W, C = float(sh['W']), float(sh['C'])
    Ca = mm.courses(np.loadtxt(os.path.join(d, 'relaxed_axis.csv'), delimiter=',', skiprows=1)); Cb = mm.courses(np.loadtxt(os.path.join(d, 'fab_axis.csv'), delimiter=',', skiprows=1), {k: len(P) for k, P in Ca.items()})
    h = np.full(shape, np.nan)
    for k, v in mm.loop_material_shape(Cb, Ca, nx).items():
        P = Cb[k]; j = int(P[:, 1].mean()//C); q = np.array_split(P[:, 0], nx)
        for i, xs in enumerate(q):
            c = int(np.clip(xs.mean()//W, 0, nx - 1))
            if 0 <= j < ny: h[j, c] = v[i]
    return h


def corr(h, g):
    i = (slice(EDGE, -EDGE),)*2; a, b = h[i].ravel(), g[i].ravel(); ok = np.isfinite(a) & np.isfinite(b)
    return (float(np.corrcoef(a[ok], b[ok])[0, 1]) if ok.sum() > 2 and a[ok].std() > 1e-9 and b[ok].std() > 1e-9 else np.nan), int(ok.sum()), int(ok.size)


def self_check(d=os.path.join(ROOT, 'webui', 'results', 't-jersey-12-m4'), nx=12):
    """A built jersey whose loops are widened by a known map must give that map back."""
    Cb = mm.courses(np.loadtxt(os.path.join(d, 'fab_axis.csv'), delimiter=',', skiprows=1)); W = json.load(open(os.path.join(d, 'meta.json')))['W']; rng = np.random.default_rng(0); Ca, T = {}, {}
    for k, P in Cb.items():
        T[k] = 0.05*rng.standard_normal(nx); Ca[k] = P.copy(); Ca[k][:, 0] = np.interp(P[:, 0], np.arange(nx + 1)*W, np.r_[0, np.cumsum(W*(1 + T[k]))])
    H = mm.loop_material_shape(Cb, Ca, nx); r = corr(np.array([H[k] for k in sorted(Cb)]), np.array([T[k] for k in sorted(Cb)]))[0]
    assert r > 0.8, r; print('OK: a known map comes back with correlation %.2f' % r)


if __name__ == '__main__':
    if '--self-check' in sys.argv: self_check(); sys.exit()
    a = sys.argv[1:]; mp = a[a.index('--map') + 1] if '--map' in a else None
    for d in [x for x in a if x not in ('--map', mp)]:
        g = given(mp or d); h = held(d, g.shape); r, n, N = corr(h, g); e = lambda q: '%.2f / %.2f %%' % tuple(100*np.nanpercentile(np.abs(q[EDGE:-EDGE, EDGE:-EDGE]), (50, 90)))
        print('%-32s correlation %s over %d of %d inner loops -> %s | set by the rule, median / 90th: %s | held at rest: %s' % (os.path.basename(os.path.normpath(d)), '%+.2f' % r if np.isfinite(r) else 'none (nothing set)', n, N,
              'none' if not np.isfinite(r) else 'STAYS' if r >= LIMIT else 'UNDONE', e(g), e(h)))
