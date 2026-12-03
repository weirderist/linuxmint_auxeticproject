#!/usr/bin/env python3
"""shell_suite.py - the complete rule and proposer analysis of a pure-shell campaign, one tool after the other, into a NEW folder <campaign>/analysis/suite_<time>/. Reads only.
    python shell_suite.py <campaign> [--kaggle DIR ...] [--steps rules,oos,sr,eval]
--kaggle DIR: unpacked Kaggle session outputs (manifest.json + out/<run>/) holding finished runs this copy of the campaign has not imported.
Sets: originals (primary), all (originals + proposer runs), each with grouped (seed family) and random-fold validation; oos: fitted on originals, tested on the proposer runs. Controls excluded."""
import os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_v, '1')          # task 53b; before numpy
import json, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shell_features as sf, shell_rules as rl          # shell_rules puts the other folders of scripts/ on the path
import shell_campaign as sc, shell_rules_sr as sr, shell_proposer_eval as pe


def kaggle_rows(camp, dirs):
    """Rows (shell_features.dataset form) for the done runs of Kaggle session outputs; the settings must equal the queue's."""
    q = {x['id']: x for x in camp.queue_items()}; rows, failed = [], {}
    for d in dirs:
        man = json.load(open(os.path.join(d, 'manifest.json')))
        for rid, v in man['runs'].items():
            if v.get('status') != 'done': failed[rid] = dict(v, session=os.path.basename(os.path.normpath(d))); continue
            s = q[rid]['settings']; got = json.load(open(os.path.join(d, 'out', rid, 'settings.json')))
            drop = lambda x: {k: w for k, w in x.items() if k != 'fold_min_turn_rad'}
            assert drop(got) == drop(s), 'settings differ for %s' % rid
            m = json.load(open(os.path.join(d, 'out', rid, 'metrics.json')))
            rows.append(dict(run=rid, tier=q[rid].get('tier', 5), source=q[rid].get('source', ''), control=bool(q[rid].get('control')), settings=s,
                             features=sf.features(s['matrix'], s['tiles'], s['cpi'], s['wpi']), targets=sf.targets(m)))
    return rows, failed


def load(camp, dirs):
    base = [r for r in sf.dataset(camp) if not r['control']]; extra, failed = kaggle_rows(camp, dirs)
    have = {r['run'] for r in base}; rows = base + [r for r in extra if r['run'] not in have and not r['control']]
    prop = [r for r in rows if str(r['source']).startswith('proposer')]; orig = [r for r in rows if r['tier'] != 5 and not str(r['source']).startswith('proposer')]
    assert len(orig) + len(prop) == len(rows) and len({r['run'] for r in rows}) == len(rows)
    return orig, prop, failed


def arrays(rows, t):
    keep = [r for r in rows if r['targets'].get(t) is not None and math.isfinite(r['targets'][t])]
    return keep, np.array([[r['features'][k] for k in sf.FEATURES] for r in keep]), np.array([r['targets'][t] for r in keep], float)


def oos_linear(orig, prop):
    out = {}
    for t in sf.TARGETS:
        ko, Xo, yo = arrays(orig, t); _, Xp, yp = arrays(prop, t); g = np.array([sf.family(r['source'], r['run']) for r in ko])
        pred, _ = rl.lasso_fit_predict(Xo, yo, Xp, g); tree = rl.fit_tree(Xo, yo)
        out[t] = dict(lasso=rl.scores(yp, pred, yo.mean()), tree=rl.scores(yp, np.array([rl.predict_tree(tree, x) for x in Xp]), yo.mean()))
    return out


def main():
    a = sys.argv[1:]; camp = sc.Camp(a[0]); assert camp.exists(), 'no such campaign'
    dirs = []
    if '--kaggle' in a:
        for x in a[a.index('--kaggle') + 1:]:
            if x.startswith('--'): break
            dirs.append(os.path.abspath(x))
    steps = (a[a.index('--steps') + 1] if '--steps' in a else 'rules,oos,sr,eval').split(',')
    orig, prop, failed = load(camp, dirs); sets = dict(originals=orig, all=orig + prop)
    out = os.path.join(camp.d, 'analysis', 'suite_' + time.strftime('%Y%m%d-%H%M%S')); os.makedirs(out); times = []
    def save(name, res, t0):
        with open(os.path.join(out, name + '.json'), 'x') as f: json.dump(res, f, indent=1)
        times.append(dict(output=name + '.json', seconds=round(time.time() - t0, 1)))
        with open(os.path.join(out, 'times.json'), 'w') as f: json.dump(times, f, indent=1)
        print('%s %s done in %.0f s' % (time.strftime('%F %T'), name, time.time() - t0), flush=True)
    save('inputs', dict(campaign=camp.name, n_originals=len(orig), n_proposer=len(prop), failed=failed, kaggle_dirs=dirs, originals=[r['run'] for r in orig], proposer=[r['run'] for r in prop]), time.time())
    print('%d originals, %d proposer, failed %s -> %s' % (len(orig), len(prop), list(failed), out), flush=True)
    for step in steps:
        if step == 'oos':
            t0 = time.time(); save('oos_linear_tree', oos_linear(orig, prop), t0)
            t0 = time.time(); save('oos_sr', sr.run_rows(orig + prop, test_runs={r['run'] for r in prop}), t0)
            continue
        for sname, rows in sets.items():
            for vname, rr in (('grouped', rows), ('random', rl.ungrouped(rows))):
                t0 = time.time()
                if step == 'rules': res = dict(targets=[rl.analyse_target(rr, t) for t in sf.TARGETS])
                elif step == 'sr': res = sr.run_rows(rr, with_lofo=vname == 'grouped')
                else: res = pe.evaluate_rows(rr)
                save('%s_%s_%s' % (dict(rules='rules', sr='rules_sr', eval='proposer_eval')[step], sname, vname), dict(res, set=sname, validation=vname, n_rows=len(rr)), t0)
    print('ALL DONE ' + out, flush=True)


if __name__ == '__main__':
    main()
