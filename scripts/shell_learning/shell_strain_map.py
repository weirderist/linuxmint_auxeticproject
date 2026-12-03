#!/usr/bin/env python3
"""shell_strain_map.py - WHERE does the shell stretch and compress, and which pattern places predict it. Reads saved shells only.
    python shell_strain_map.py <campaign> <out folder> [--limit N] [--workers 6] [--no-search] [--no-rules]
Per stitch (mean of its triangles): area = membrane area strain, ex = strain along the course (matrix x), ey = along the wale (y). Positive = tension, negative = compression.
Every shell is checked against: TM wale / course lines (majority share >= shell_features.MAJORITY), the majority and the diluting loop inside them, majority-share bins, distance to the other loop type,
size of the single-type region, loop type, sheet edge. Controls: a per-run least-squares fit with all of these at once, and a circular-shift null (the same mask moved to a random place).
Then strain RULES: run-level strain summaries as targets of the linear / tree rules and the open-ended search, with leave-one-seed-family-out and fit-on-originals / test-on-proposer.
This is membrane strain of an elastic shell: it has no yarn, no loop length and no loop migration."""
import os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_v, '1')
import json, math, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shell_features as sf, shell_rules as rl          # shell_rules puts the other folders of scripts/ on the path
import shell_campaign as sc, shell_rules_sr as sr, shell_strain as ss

FIELDS = ('area', 'ex', 'ey', 'abs_area')
EDGE = 2          # stitches from the sheet edge counted as edge (UNSOURCED)
SHIFTS = 50       # null placements per run (UNSOURCED)
BINS = ((0.0, 0.6, '<0.60'), (0.6, 0.75, '0.60-0.75'), (0.75, 0.9, '0.75-0.90'), (0.9, 0.999999, '0.90-<1'), (0.999999, 2.0, '1.00'))
RUN_TARGETS = ('strain_rms_area', 'strain_mean_area', 'strain_mean_ex', 'strain_mean_ey', 'strain_rms_ex', 'strain_rms_ey', 'strain_comp_share', 'strain_p95_abs')


def stitch_fields(X, W, C, sub):
    """{field: (rows, cols) array} per stitch; row j of the array = matrix row j (y = j C), as shell_sim.build."""
    gy, gx, _ = X.shape; V = X.reshape(-1, 3); T, s1, s2, _n = ss.triangle_kinematics(X, W, C, sub)
    ii, jj = np.meshgrid(np.arange(gx), np.arange(gy)); P0 = np.stack([ii * W / sub, jj * C / sub], -1).reshape(-1, 2)
    p, q = V[T], P0[T]; F = np.stack([p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]], -1) @ np.linalg.inv(np.stack([q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]], -1))
    tri = dict(area=s1 * s2 - 1, ex=np.linalg.norm(F[:, :, 0], axis=1) - 1, ey=np.linalg.norm(F[:, :, 1], axis=1) - 1)
    nxq, nyq = gx - 1, gy - 1
    out = {k: v.reshape(nyq, nxq, 2).mean(2).reshape(nyq // sub, sub, nxq // sub, sub).mean((1, 3)) for k, v in tri.items()}
    out['abs_area'] = np.abs(out['area']); return out


def other_distance(T, cap=3):
    """City-block distance (stitches, capped) to the nearest stitch of the other loop type, inside the sheet."""
    d = np.full(T.shape, cap, int)
    for v in (1, 2):
        grown = T != v
        for k in range(1, cap):
            g = grown.copy(); g[1:] |= grown[:-1]; g[:-1] |= grown[1:]; g[:, 1:] |= grown[:, :-1]; g[:, :-1] |= grown[:, 1:]
            d[(T == v) & g & ~grown & (d == cap)] = k; grown = g
    return d


def categories(T):
    """{name: bool mask (rows, cols)}."""
    R, Cn = T.shape; k = T == 1; w1 = k.mean(0); c1 = k.mean(1); wm = np.maximum(w1, 1 - w1)[None, :] * np.ones((R, 1)); cm = np.maximum(c1, 1 - c1)[:, None] * np.ones((1, Cn))
    wmaj = np.where(w1 >= 0.5, 1, 2)[None, :]; cmaj = np.where(c1 >= 0.5, 1, 2)[:, None]; tw = wm >= sf.MAJORITY; tc = cm >= sf.MAJORITY
    d = other_distance(T); lab, n = sr.labels4(T); size = np.bincount(lab.ravel(), minlength=n)[lab]
    jj, ii = np.indices(T.shape); edge = np.minimum(np.minimum(jj, R - 1 - jj), np.minimum(ii, Cn - 1 - ii)) < EDGE
    m = {'tm_wale': tw, 'tm_course': tc, 'tm_wale_only': tw & ~tc, 'tm_course_only': tc & ~tw, 'tm_both': tw & tc, 'tm_none': ~tw & ~tc,
         'tm_wale_majority_loop': tw & (T == wmaj), 'tm_wale_diluting_loop': tw & (T != wmaj), 'tm_course_majority_loop': tc & (T == cmaj), 'tm_course_diluting_loop': tc & (T != cmaj),
         'next_to_other_type': d == 1, 'two_from_other_type': d == 2, 'three_plus_inside_one_type': d >= 3, 'region_small(<10)': size < 10, 'region_mid(10-49)': (size >= 10) & (size < 50), 'region_large(50+)': size >= 50,
         'loop_1_knit': k, 'loop_2_purl': ~k, 'sheet_edge': edge}
    for lo, hi, name in BINS: m['wale_share_' + name] = (wm >= lo) & (wm < hi); m['course_share_' + name] = (cm >= lo) & (cm < hi)
    return m


def analyse(M, tiles, X, W, C, sub, seed=0):
    T = sf.tile(M, tiles); f = stitch_fields(X, W, C, sub); assert f['area'].shape == T.shape, (f['area'].shape, T.shape)
    cats = categories(T); rng = np.random.default_rng(seed); out = dict(cat={}, enrich={}, null={})
    inner = ~cats['sheet_edge']
    for region, keep in (('all', np.ones(T.shape, bool)), ('inner', inner)):
        if keep.sum() < 4: continue
        comp = keep & (f['area'] <= np.quantile(f['area'][keep], 0.10)); tens = keep & (f['area'] >= np.quantile(f['area'][keep], 0.90))
        for name, m in cats.items():
            a, b = m & keep, ~m & keep
            if a.sum() == 0 or b.sum() == 0: continue
            out['cat'][region + '|' + name] = [float(a.sum() / keep.sum())] + [float(f[k][a].mean()) for k in FIELDS] + [float(f[k][a].mean() - f[k][b].mean()) for k in FIELDS]
            base = a.sum() / keep.sum(); out['enrich'][region + '|' + name] = [float(a[comp].sum() / max(comp.sum(), 1) / base), float(a[tens].sum() / max(tens.sum(), 1) / base)]
    for name in ('tm_wale', 'tm_course', 'next_to_other_type', 'three_plus_inside_one_type'):          # null: the same mask, circularly shifted
        m = cats[name]
        if m.all() or not m.any(): continue
        real = np.array([f[k][m].mean() - f[k][~m].mean() for k in FIELDS]); null = []
        for _ in range(SHIFTS):
            s = np.roll(m, (rng.integers(T.shape[0]), rng.integers(T.shape[1])), (0, 1)); null.append([f[k][s].mean() - f[k][~s].mean() for k in FIELDS])
        null = np.array(null); out['null'][name] = [[float(real[i]), float(null[:, i].mean()), float((1 + (np.abs(null[:, i]) >= abs(real[i])).sum()) / (SHIFTS + 1))] for i in range(len(FIELDS))]
    jj, ii = np.indices(T.shape); ed = 1.0 / (1 + np.minimum(np.minimum(jj, T.shape[0] - 1 - jj), np.minimum(ii, T.shape[1] - 1 - ii)))
    names = ('tm_wale', 'tm_course', 'tm_wale_diluting_loop', 'tm_course_diluting_loop', 'next_to_other_type', 'loop_1_knit')
    A = np.stack([np.ones(T.size)] + [cats[n].ravel().astype(float) for n in names] + [ed.ravel()], 1)
    cols = np.r_[True, A[:, 1:].std(0) > 0]; ols = {}
    for k in FIELDS:
        c = np.full(A.shape[1], np.nan); c[cols] = np.linalg.lstsq(A[:, cols], f[k].ravel(), rcond=None)[0]
        ols[k] = {n: (None if math.isnan(v) else float(v)) for n, v in zip(names + ('near_edge',), c[1:])}
    out['ols'] = ols
    a, ex, ey = f['area'], f['ex'], f['ey']
    out['run'] = dict(strain_rms_area=float(np.sqrt((a ** 2).mean())), strain_mean_area=float(a.mean()), strain_mean_ex=float(ex.mean()), strain_mean_ey=float(ey.mean()),
                      strain_rms_ex=float(np.sqrt((ex ** 2).mean())), strain_rms_ey=float(np.sqrt((ey ** 2).mean())), strain_comp_share=float((a < 0).mean()), strain_p95_abs=float(np.quantile(np.abs(a), 0.95)))
    return out


def one(args):
    camp_dir, rid, src = args
    d = os.path.join(camp_dir, 'runs', rid)
    with open(os.path.join(d, 'settings.json')) as f: s = json.load(f)
    X, W, C, sub = ss.load(os.path.join(d, 'shell.npz'))
    with open(os.path.join(d, 'metrics.json')) as f: m = json.load(f)
    r = analyse(s['matrix'], s['tiles'], X, W, C, sub, seed=int(rid[1:]))
    r.update(id=rid, source=src, family=sf.family(src, rid), fold=m.get('fold_direction'), tiles=s['tiles'], features=sf.features(s['matrix'], s['tiles'], s['cpi'], s['wpi']), settings=s)
    return r


def agg(values, families):
    """mean over family means, 95 % half-width (1.96 SE over families), share of runs > 0, n runs."""
    v = np.array(values, float); g = {}
    for x, fam in zip(v, families): g.setdefault(fam, []).append(x)
    fm = np.array([np.mean(x) for x in g.values()]); se = fm.std(ddof=1) / math.sqrt(len(fm)) if len(fm) > 1 else float('nan')
    return float(fm.mean()), float(1.96 * se), float((v > 0).mean()), len(v)


def tables(res):
    groups = {'originals': [r for r in res if not r['source'].startswith('proposer')], 'originals: random patterns': [r for r in res if r['source'].startswith('random')],
              'originals: seed families': [r for r in res if r['source'].startswith(('seed', 'edit'))], 'proposer runs': [r for r in res if r['source'].startswith('proposer')]}
    for fd in ('wale', 'course', 'both', 'none'): groups['fold ' + fd] = [r for r in res if r['fold'] == fd]
    for t in sorted({r['tiles'] for r in res}): groups['tiles %d' % t] = [r for r in res if r['tiles'] == t]
    out = {}
    for gname, rr in groups.items():
        if len(rr) < 20: continue
        G = dict(n=len(rr), cat={}, enrich={}, null={}, ols={}, run={})
        for key in sorted({k for r in rr for k in r['cat']}):
            have = [r for r in rr if key in r['cat']]; fam = [r['family'] for r in have]; vals = np.array([r['cat'][key] for r in have])
            G['cat'][key] = dict(n=len(have), share_of_stitches=float(vals[:, 0].mean()), mean={k: agg(vals[:, 1 + i], fam)[:2] for i, k in enumerate(FIELDS)},
                                 contrast={k: agg(vals[:, 5 + i], fam) for i, k in enumerate(FIELDS)})
            en = np.array([r['enrich'][key] for r in have]); G['enrich'][key] = dict(most_compressed=agg(en[:, 0], fam)[:2], most_stretched=agg(en[:, 1], fam)[:2])
        for name in ('tm_wale', 'tm_course', 'next_to_other_type', 'three_plus_inside_one_type'):
            have = [r for r in rr if name in r['null']]
            if not have: continue
            G['null'][name] = {k: dict(n=len(have), real=float(np.mean([r['null'][name][i][0] for r in have])), shifted=float(np.mean([r['null'][name][i][1] for r in have])),
                                       share_runs_p05=float(np.mean([r['null'][name][i][2] <= 0.05 for r in have]))) for i, k in enumerate(FIELDS)}
        for k in FIELDS:
            G['ols'][k] = {}
            for n in rr[0]['ols'][k]:
                have = [r for r in rr if r['ols'][k][n] is not None]
                if have: G['ols'][k][n] = agg([r['ols'][k][n] for r in have], [r['family'] for r in have])
        for t in RUN_TARGETS: G['run'][t] = agg([r['run'][t] for r in rr], [r['family'] for r in rr])[:2]
        out[gname] = G
    return out


def report(tb, n_failed, name='shell2'):
    pc = lambda v: '%+.3f' % (100 * v)
    md = ['# %s: where the shell stretches and compresses' % name, '', 'Written %s by `shell_strain_map.py`. Strain in **percent**; positive = tension, negative = compression. `ex` = along the course, `ey` = along the wale.' % time.strftime('%F %H:%M'),
          'Intervals are 95 %% half-widths over seed families. **Membrane strain of an elastic shell: no yarn, no loop length, no loop migration.** Queued runs not analysed: %d.' % n_failed, '',
          'Contrast = mean strain inside the category minus mean strain outside it, within the same sheet. Enrichment = share of the 10 % most compressed (or stretched) stitches that lie in the category, divided by the category\'s share of all stitches (1 = no preference).']
    for g in tb:
        G = tb[g]; md += ['', '## %s (%d runs)' % (g, G['n']), '', 'Typical size: rms area strain %.3f %%, 95th percentile of |area strain| %.3f %%.' % (100 * G['run']['strain_rms_area'][0], 100 * G['run']['strain_p95_abs'][0])]
        keys = [k for k in G['cat'] if g == 'originals' or k.startswith('all|')]
        md += ['', '| region / category | share of stitches | area contrast | ex contrast | ey contrast | abs area contrast | enrich. compressed | enrich. stretched |', '|---|---|---|---|---|---|---|---|']
        for k in keys:
            c, e = G['cat'][k], G['enrich'][k]
            md.append('| %s | %.2f | %s | %.2f | %.2f |' % (k.replace('|', ' / '), c['share_of_stitches'], ' | '.join('%s +-%.3f' % (pc(c['contrast'][f][0]), 100 * c['contrast'][f][1]) for f in FIELDS_ORDER),
                                                       e['most_compressed'][0], e['most_stretched'][0]))
        md += ['', 'Circular-shift null (same mask, random place):', '', '| mask | field | real contrast | shifted contrast | share of runs with p <= 0.05 |', '|---|---|---|---|---|']
        md += ['| %s | %s | %s | %s | %.2f |' % (n, f, pc(v['real']), pc(v['shifted']), v['share_runs_p05']) for n, d in G['null'].items() for f, v in d.items()]
        md += ['', 'All factors at once (per-run least squares; mean coefficient):', '', '| factor | area | ex | ey | abs area |', '|---|---|---|---|---|']
        md += ['| %s | %s |' % (n, ' | '.join('%s +-%.3f' % (pc(G['ols'][f][n][0]), 100 * G['ols'][f][n][1]) for f in FIELDS_ORDER)) for n in G['ols']['area']]
    return '\n'.join(md) + '\n'


FIELDS_ORDER = FIELDS          # column order of the report


def main():
    a = sys.argv[1:]; camp = sc.Camp(a[0]); outdir = os.path.abspath(a[1]); os.makedirs(outdir)
    workers = int(a[a.index('--workers') + 1]) if '--workers' in a else 6; limit = int(a[a.index('--limit') + 1]) if '--limit' in a else None
    q = {x['id']: x for x in camp.queue_items()}; ids = sorted(r for r in os.listdir(os.path.join(camp.d, 'runs')) if r in q and not q[r].get('control') and os.path.isfile(os.path.join(camp.d, 'runs', r, 'metrics.json')))
    if limit: ids = ids[::max(1, len(ids) // limit)][:limit]
    def save(name, obj):
        with open(os.path.join(outdir, name), 'x', encoding='utf8') as f: f.write(obj if isinstance(obj, str) else json.dumps(obj))
        print('%s wrote %s' % (time.strftime('%F %T'), name), flush=True)
    print('%s %d runs, %d workers' % (time.strftime('%F %T'), len(ids), workers), flush=True)
    with ProcessPoolExecutor(workers) as ex: res = list(ex.map(one, [(camp.d, r, q[r].get('source', '')) for r in ids], chunksize=4))
    save('per_run.json', [{k: v for k, v in r.items() if k not in ('features', 'settings')} for r in res])
    tb = tables(res); save('tables.json', tb); save('strain_report.md', report(tb, len(q) - len(ids), camp.name))
    if '--no-rules' in a: print('ALL DONE ' + outdir, flush=True); return
    rows = [dict(run=r['id'], source=r['source'], tier=q[r['id']].get('tier'), control=False, settings=r['settings'], features=r['features'], targets=r['run']) for r in res]
    orig = [r for r in rows if not r['source'].startswith('proposer')]; prop = [r for r in rows if r['source'].startswith('proposer')]
    rules = {}
    X = lambda rr: np.array([[r['features'][k] for k in sf.FEATURES] for r in rr])
    for t in RUN_TARGETS:
        g = rl.analyse_target(orig, t); rnd = rl.analyse_target(rl.ungrouped(orig), t); e = dict(grouped=g, random_cv_r2=dict(lasso=rnd.get('lasso', {}).get('cv_r2'), tree=rnd.get('tree', {}).get('cv_r2')))
        if prop and g['status'] == 'ok':
            y = lambda rr: np.array([r['targets'][t] for r in rr])
            pred, _ = rl.lasso_fit_predict(X(orig), y(orig), X(prop), np.array([sf.family(r['source'], r['run']) for r in orig])); tree = rl.fit_tree(X(orig), y(orig))
            e['oos'] = dict(lasso=rl.scores(y(prop), pred, y(orig).mean()), tree=rl.scores(y(prop), np.array([rl.predict_tree(tree, x) for x in X(prop)]), y(orig).mean()))
        rules[t] = e; print('%s rules %s done' % (time.strftime('%F %T'), t), flush=True)
    save('strain_rules_linear_tree.json', rules)
    if '--no-search' not in a:
        save('strain_rules_search_originals.json', sr.run_rows(orig, targets=RUN_TARGETS, with_lofo=True))
        if prop: save('strain_rules_search_oos.json', sr.run_rows(rows, targets=RUN_TARGETS, test_runs={r['run'] for r in prop}))
    print('ALL DONE ' + outdir, flush=True)


if __name__ == '__main__':
    main()
