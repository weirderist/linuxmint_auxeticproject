#!/usr/bin/env python3
"""shell_rule_success.py - where do the linear shell rules work? (K 2026-12-04). Read only on the campaign; numpy only.

Rules fitted on the ORIGINAL runs (suite file rules_originals_grouped.json) are applied to the PROPOSER runs, which they never saw.
Success: |predicted - measured| <= the rule's own error on all those runs (RMSE; UNSOURCED choice, the band of the 2026-12-03 prediction test).
Baseline: the same test when the prediction is simply the originals' average. A rule is only worth using where it beats that.
Usage: python shell_rule_success.py <campaign dir> <rules_originals_grouped.json> <out.md>"""
import json, sys
import numpy as np
import shell_features as sf

NEAR_PCT = 95          # "inside the training cloud": nearest-original distance below this percentile of the originals' own. UNSOURCED
MIN_R2 = 0.2           # the project's weak-rule line


def rate(err, band):
    return 100.0 * float(np.mean(np.abs(err) <= band))


def main(camp, rules, out):
    lines = lambda n: (json.loads(s) for s in open('%s/%s' % (camp, n), encoding='utf8') if s.strip())
    q = {x['id']: x for x in lines('queue.jsonl') if 'settings' in x}
    done = {x['id']: x for x in lines('index.jsonl') if x.get('status') == 'done'}
    rows = []
    for rid, x in done.items():
        s = q[rid]['settings']; m = x['metrics']
        rows.append(dict(f=sf.features(s['matrix'], s['tiles'], s['cpi'], s['wpi']), y=sf.targets(m), fold=m.get('fold_direction'), new=str(q[rid].get('source', '')).startswith('proposer:')))
    old = [r for r in rows if not r['new']]; new = [r for r in rows if r['new']]
    names = sorted(old[0]['f'])
    A = np.array([[r['f'][n] for n in names] for r in old]); B = np.array([[r['f'][n] for n in names] for r in new])
    mu, sd = A.mean(0), A.std(0); sd[sd == 0] = 1; A, B = (A - mu) / sd, (B - mu) / sd
    own = np.sqrt(((A[:, None] - A[None]) ** 2).sum(-1)); np.fill_diagonal(own, np.inf)
    near = np.sqrt(((B[:, None] - A[None]) ** 2).sum(-1)).min(1) <= np.percentile(own.min(1), NEAR_PCT)
    for r, n in zip(new, near): r['near'] = bool(n)
    groups = [('all new patterns', lambda r: True), ('similar to training patterns', lambda r: r['near']), ('unlike training patterns', lambda r: not r['near']),
              ('has wale or course axes', lambda r: r['f']['tm_wale_share'] + r['f']['tm_course_share'] > 0), ('no axes', lambda r: r['f']['tm_wale_share'] + r['f']['tm_course_share'] == 0)]
    groups += [('tiles %d' % t, lambda r, t=t: r['f']['tiles'] == t) for t in sorted({r['f']['tiles'] for r in new})]
    groups += [('result folded: %s' % c, lambda r, c=c: str(r['fold']) == c) for c in sorted({str(r['fold']) for r in new})]
    md = ['# Linear shell rules: where they work', '', '%d original runs to fit, %d new runs to test. Shell model only, not confirmed on fabric.' % (len(old), len(new)),
          '"Success" = prediction within the rule\'s typical error. "Average" = success of just guessing the average. "Gain" is the difference: near 0 means the rule adds nothing there.',
          'The "result folded" rows are known only after a run, so they describe the errors; they cannot be used to choose a rule beforehand.', '']
    for t in json.load(open(rules, encoding='utf8'))['targets']:
        name, L = t['target'], t['lasso']; terms = [c for c in L['coefficients'] if 'mean' in c]
        pred = lambda r: L['intercept'] + sum(c['per_unit'] * (r['f'][c['feature']] - c['mean']) for c in terms)
        have = [r for r in new if r['y'][name] is not None]
        y = np.array([r['y'][name] for r in have]); e = np.array([pred(r) for r in have]) - y
        base = np.mean([r['y'][name] for r in old if r['y'][name] is not None]) - y
        band = float(np.sqrt(np.mean(e ** 2))); r2 = 1 - np.mean(e ** 2) / np.var(y)
        md += ['## %s' % name, '', 'value = %.5g %s' % (L['intercept'], ' '.join('%+.4g*(%s - %.4g)' % (c['per_unit'], c['feature'], c['mean']) for c in terms)),
               '', 'R2 on new runs %.2f; band +- %.4g. %s' % (r2, band, 'Usable.' if r2 >= MIN_R2 else '**Weak: do not use.**'), '',
               '| where | runs | success % | average % | gain |', '|---|---|---|---|---|']
        for label, keep in groups:
            i = np.array([bool(keep(r)) for r in have])
            if i.sum() >= 10:
                a, b = rate(e[i], band), rate(base[i], band)
                md.append('| %s | %d | %.0f | %.0f | %+.0f |' % (label, i.sum(), a, b, a - b))
        md.append('')
    open(out, 'w', encoding='utf8').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    assert rate(np.array([0.0, 2.0]), 1.0) == 50.0
    main(*sys.argv[1:4])
