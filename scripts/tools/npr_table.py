"""Every saved uniaxial pull with the earlier reading and the definition of npr.py side by side -> docs/NPR_OLD_NEW.csv (S15 26 Dec 2026). Reads saved files only.
earlier = strain from the clamp centroids minus a FLAT clamp depth, width = outline over the middle half (nu_protocols.csv; the sign rule until 26 Dec). Verdict = scripts/tools/sign_rule.py's limits at its reading strains, without the control."""
import csv, fnmatch, json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import npr
R = os.path.join(P, 'webui', 'results'); AT = (.25, .5, 1., 1.5, 2.); num = lambda v: '' if v is None else '%.4f' % v


def sign(v, share):          # the limits of sign_rule.py: two readings, half of the steps at rest, +-0.03
    if len(v) < 2: return 'too short'
    if share < .5: return 'not decided'
    return 'negative' if all(x < -.03 for x in v) else 'positive' if all(x > .03 for x in v) else 'no sign'


def one(f):
    d = os.path.join(R, f)
    try:
        s = json.load(open(os.path.join(d, 'stretch_summary.json'), encoding='utf-8')); q = npr.measure(d); o = {}
        if len(q['strain']) < 2: return None
        p = os.path.join(d, 'nu_protocols.csv'); T = [r for r in csv.DictReader(l for l in open(p, encoding='utf-8') if l[0] != '#')][:len(q['strain'])] if os.path.exists(p) else []
        e, w = (np.array([float(r[c] or 'nan') for r in T]) for c in ('eps_grip', 'eps_trans_midwidth')); old = {x: float(-np.interp(x, e, w)/x) for x in AT if len(e) and x <= e[-1] + .005}; new = {r[0]: r for r in npr.read(q, AT)}
        rd = (.5, 1.) if s['direction'] == 'wale' else (1.5, 2.); share = lambda x, k, a: float(np.mean(a[(k > 0) & (k <= x + 1e-9)])) if ((k > 0) & (k <= x + 1e-9)).any() else 0.; vo, vn = [old[x] for x in rd if x in old], [new[x][1] for x in rd if x in new]
        o = dict(pull=f, direction=s['direction'], free_length_mm='%.2f' % q['free_length'], strain_scale='%.3f' % (q['strain'][-1]/e[-1]) if len(e) and e[-1] else '', at_rest='%.2f' % np.mean(q['settled'][1:]))
        for x in AT: o['old_%g' % x] = num(old.get(x)); o['new_%g' % x] = num(new[x][1] if x in new else None); o['all_rows_%g' % x] = num(new[x][3] if x in new else None)
        o['sign_old'], o['sign_new'] = (sign(vo, share(rd[-1] if rd[-1] in old else rd[0], e, q['settled'][:len(e)])) if len(e) else 'no old reading'), sign(vn, share(rd[-1] if rd[-1] in new else rd[0], q['strain'], q['settled'])); return o
    except Exception as x: return dict(pull=f, direction='', error=repr(x)[:150])


if __name__ == '__main__':
    V = [r for r in csv.reader(open(os.path.join(P, 'docs', 'run_verdicts.csv'), encoding='utf-8')) if len(r) > 1]; use = lambda f: next((r[1] for r in reversed(V) if fnmatch.fnmatch(f, r[0])), '')
    F = [f for f in sorted(os.listdir(R)) if os.path.exists(os.path.join(R, f, 'axis_grip0.000.csv')) and os.path.exists(os.path.join(R, f, 'stretch_summary.json')) and use(f) in ('KEEP', 'REFERENCE', 'SUPERSEDED')]
    with ProcessPoolExecutor(6) as p: T = [r for r in p.map(one, F) if r]
    for r in T: r['use'] = use(r['pull'])
    keys = ['pull', 'use', 'direction', 'free_length_mm', 'strain_scale', 'at_rest'] + ['%s_%g' % (a, x) for x in AT for a in ('old', 'new', 'all_rows')] + ['sign_old', 'sign_new', 'error']
    with open(os.path.join(P, 'docs', 'NPR_OLD_NEW.csv'), 'w', newline='', encoding='utf-8') as h: w = csv.DictWriter(h, keys, restval=''); w.writeheader(); w.writerows(T)
    print('%d pulls, %d not readable' % (len(T), sum('error' in r for r in T))); print('\n'.join('%-44s %-9s %s -> %s' % (r['pull'], r['use'], r['sign_old'], r['sign_new']) for r in T if r.get('sign_old') != r.get('sign_new')))
