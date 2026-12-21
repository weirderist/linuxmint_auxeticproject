"""stretch_test --cut-rule (GHOST H 21 Dec, AUDIT A31): three straight parallel yarns along y, gripped at both ends, pulled past the break strain.
A straight yarn carries uniform tension, so every free segment passes the break strain in the same step. --cut-rule all (default, as before) cuts
them ALL (the yarn is shredded); --cut-rule weakest cuts the most strained segment of each yarn piece, re-solves, and the cut yarn unloads, so each
yarn breaks once. Run: python tests/test_cut_rule.py"""
import csv, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YM = os.path.join(HERE, '..', 'scripts', 'yarn_model')
R = 0.13; n = 41; y = np.linspace(0, 10.0, n); xs = (0.0, 1.0, 2.0)
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)), flush=True)
    if not ok: fails.append(name)
with tempfile.TemporaryDirectory() as d:
    flat = [np.c_[np.full(n, x0), y, np.zeros(n)] for x0 in xs]
    A = np.vstack([np.c_[np.full(n, c), Xc] for c, Xc in enumerate(flat)])
    L = np.vstack([np.c_[np.full(n - 1, c), np.arange(n - 1), np.linalg.norm(np.diff(Xc, axis=0), axis=1)] for c, Xc in enumerate(flat)])
    np.savetxt(os.path.join(d, 'fab_axis.csv'), A, delimiter=',', header='course,x,y,z', comments=''); np.savetxt(os.path.join(d, 'relaxed_axis.csv'), A, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(d, 'relaxed_l0.csv'), L, delimiter=',', header='course,seg,l0', comments='')
    json.dump(dict(R=R, W=1.0, C=1.0, structure=dict(W=1.0, C=1.0)), open(os.path.join(d, 'meta.json'), 'w'))
    res = {}
    for rule in ('all', 'weakest'):
        out = os.path.join(d, rule)
        r = subprocess.run([sys.executable, os.path.join(YM, 'stretch_test.py'), '--src', d, '--out', out, '--contact-outer', 'off', '--settle', '2', '--settle-tries', '1', '--rounds', '40',
                            '--step', '0.05', '--fine-step', '0.05', '--max-strain', '0.10', '--direction', 'wale', '--no-corotate', '--level-stages', '0', '--balance-tol', '0',
                            '--tear-frac', '0', '--cut-rule', rule], capture_output=True, text=True)
        check('%s: run ends normally' % rule, r.returncode == 0, r.stdout[-800:] + r.stderr[-1200:])
        if r.returncode: continue
        rows = list(csv.DictReader(open(os.path.join(out, 'stretch_curve.csv'))))
        S = json.load(open(os.path.join(out, 'stretch_summary.json')))
        res[rule] = (max(int(float(r_['breaks_step'] or 0)) for r_ in rows), int(float(rows[-1]['breaks'])), S.get('cut_rule'))
        print('   %s: most cuts in one step %d, total %d, recorded rule %s' % ((rule,) + res[rule]), flush=True)
    if len(res) == 2:
        check('all: a uniformly tensioned yarn is shredded (many cuts per yarn in one step)', res['all'][0] > 3*len(xs), res['all'])
        check('weakest: each yarn breaks once (cuts in the break step = number of yarns)', res['weakest'][0] == len(xs) and res['weakest'][1] == len(xs), res['weakest'])
        check('the rule is recorded in stretch_summary.json', res['all'][2] == 'all' and res['weakest'][2] == 'weakest', (res['all'][2], res['weakest'][2]))
print('ALL OK' if not fails else 'FAILURES: %s' % fails)
sys.exit(1 if fails else 0)
