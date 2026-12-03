#!/usr/bin/env python3
"""shell_predict.py - software prediction test of the shell rules (replaces the Stage 7 knitting confirmation).
    python shell_predict.py <suite folder> <out json> <run folder>
1. draws new patterns (not in the campaign), inside the approved ranges AND the feature ranges of the campaign's original runs; 2. picks three with clearly different shrink predictions of the linear
rules fitted on the originals; 3. writes the predictions BEFORE running (create-only); 4. runs each with the campaign's FROZEN shell_run.py into <run folder>/P1..P3 and compares."""
import json, math, os, random, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shell_features as sf, shell_rules          # noqa: F401  shell_rules puts the other folders of scripts/ on the path
import shell_campaign as sc

BAND = 'prediction +- the RMSE of the same rule on the proposer runs (choice of band: UNSOURCED)'


def candidate(rng):
    """A random block pattern of 1/2: stripes or rectangles of one digit on the other."""
    h, w = rng.randint(6, 20), rng.randint(6, 20); base = rng.choice((1, 2)); M = [[base] * w for _ in range(h)]; kind = rng.choice(('wale_stripes', 'course_stripes', 'rects'))
    if kind == 'rects':
        for _ in range(rng.randint(2, 8)):
            r, c, a, b = rng.randrange(h), rng.randrange(w), rng.randint(1, h // 2), rng.randint(1, w // 2)
            for i in range(r, min(h, r + a)):
                for j in range(c, min(w, c + b)): M[i][j] = 3 - base
    else:
        p, q = rng.randint(1, 5), rng.randint(1, 5)
        for i in range(h):
            for j in range(w):
                if (j if kind == 'wale_stripes' else i) % (p + q) >= p: M[i][j] = 3 - base
    return M


def predict(rule, f):
    L = rule['lasso']; return L['intercept'] + sum(c['per_unit'] * (f[c['feature']] - c['mean']) for c in L['coefficients'])


def main():
    suite, outp, rundir = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); assert 'campaigns' not in rundir.split(os.sep)
    load = lambda n: json.load(open(os.path.join(suite, n)))
    camp = sc.Camp('shell2'); q = camp.queue_items(); used = {json.dumps(x['settings']['matrix']) for x in q}
    ids = set(load('inputs.json')['originals']); rows = [r for r in sf.dataset(camp) if r['run'] in ids]
    lim = {k: (min(r['features'][k] for r in rows), max(r['features'][k] for r in rows)) for k in sf.FEATURES}
    rules = {t['target']: t for t in load('rules_originals_grouped.json')['targets']}
    oos = load('oos_linear_tree.json'); rmse = {t: oos[t]['lasso']['rmse'] for t in sf.TARGETS}
    rng = random.Random(20261203); cand = []
    while len(cand) < 20000:
        M = candidate(rng); tiles = rng.choice((3, 4)); R = rng.uniform(1.1, 1.6)          # approved (tiles 3-6, R 0.7-1.6) intersected with what shell2 contains
        if len(M) * len(M[0]) * tiles ** 2 > 3600 or len({v for row in M for v in row}) < 2 or json.dumps(M) in used: continue
        cpi, wpi = round(math.sqrt(352 * R), 4), round(math.sqrt(352 / R), 4); f = sf.features(M, tiles, cpi, wpi)
        if not all(lim[k][0] <= f[k] <= lim[k][1] for k in sf.FEATURES): continue
        cand.append(dict(matrix=M, tiles=tiles, cpi=cpi, wpi=wpi, features=f, pred={t: predict(rules[t], f) for t in sf.TARGETS}))
    # shrink < 0 = contraction. A "course" fold (turn about x) goes with contraction along x, "wale" with contraction along y.
    z = lambda c, t: c['pred'][t] / rmse[t]
    picks = [('course', min(cand, key=lambda c: z(c, 'shrink_x') - z(c, 'shrink_y'))), ('wale', min(cand, key=lambda c: z(c, 'shrink_y') - z(c, 'shrink_x'))),
             ('none', max(cand, key=lambda c: min(z(c, 'shrink_x'), z(c, 'shrink_y'))))]
    ess = next(x for x in q if x['id'] in ids)['settings']; thr = (camp.spec_().get('thresholds') or {}).get('fold_min_turn_rad', 0.2)
    def direction(p):
        x, y = p['fold_turn_x_rad'] >= thr, p['fold_turn_y_rad'] >= thr
        return 'both' if x and y else 'course' if x else 'wale' if y else 'none'
    plan = [dict(id='P%d' % n, intended_class=intent + ' (secondary: no reliable rule for fold turn)', settings=dict(ess, matrix=c['matrix'], tiles=c['tiles'], cpi=c['cpi'], wpi=c['wpi'], fold_min_turn_rad=thr),
                 features=c['features'], predicted={t: dict(value=c['pred'][t], band=rmse[t]) for t in sf.TARGETS}, predicted_fold_direction=direction(c['pred'])) for n, (intent, c) in enumerate(picks, 1)]
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    with open(outp, 'x') as f: json.dump(dict(written=time.strftime('%Y-%m-%dT%H:%M:%S'), suite=suite, band=BAND, n_candidates=len(cand), patterns=plan), f, indent=1)
    res = []
    for p in plan:
        d = os.path.join(rundir, p['id']); os.makedirs(d); sp = os.path.join(d, 'settings.json')
        with open(sp, 'w') as f: json.dump(p['settings'], f)
        t0 = time.time()
        with open(os.path.join(d, 'shell.log'), 'w') as log:
            rc = subprocess.run([sys.executable, '-B', '-u', os.path.join(camp.d, 'code', 'shell_run.py'), '--settings', sp, '--out', d], stdout=log, stderr=subprocess.STDOUT).returncode
        r = dict(id=p['id'], rc=rc, wall_s=round(time.time() - t0, 1), stitches=len(p['settings']['matrix']) * len(p['settings']['matrix'][0]) * p['settings']['tiles'] ** 2)
        if rc == 0:
            with open(os.path.join(d, 'metrics.json')) as f: m = json.load(f)
            t = sf.targets(m); pr = p['predicted']
            r.update(fold_direction=m['fold_direction'], predicted_fold_direction=p['predicted_fold_direction'], saddle=m.get('stability_saddle'),
                     targets={k: dict(measured=t[k], predicted=pr[k]['value'], error=t[k] - pr[k]['value'], band=pr[k]['band'], hit=abs(t[k] - pr[k]['value']) <= pr[k]['band']) for k in sf.TARGETS})
        res.append(r)
        with open(os.path.join(rundir, 'results.json'), 'w') as f: json.dump(res, f, indent=1)
        print(json.dumps(r), flush=True)
    print('ALL DONE', flush=True)


if __name__ == '__main__':
    main()
