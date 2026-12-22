"""Pulls of finished folds as ONE packed Kaggle session (S10b 22 Dec): python scripts/kaggle/packs/pulls_of_folds.py plan|push course|wale <fold folder> [<fold folder> ...]   (2 to 4 folds)
t-<name> -> pb-<name>, with the direction before the tag (t-surprise1-m5 -> pb-surprise1-course-m5). Production arguments of CLAUDE.md COMMANDS; the yarn strength follows from count and twist.
A fold that failed anything but the spacing check is named and left out. Refused for overlapping jaws: fold again with --bar-ends <direction> --bar-rows 2, then pull that."""
import os, shutil, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); sys.path[:0] = [os.path.join(ROOT, 'scripts', 'yarn_model'), os.path.join(ROOT, 'scripts', 'kaggle')]
import json, yarn_pack as yp
from sim_suite import munden_only
RES = os.environ.get('PULLS_RES', os.path.join(ROOT, 'webui', 'results'))
IN = ('edge_ties.csv', 'fab_axis.csv', 'fab_edges.csv', 'fab_nodes.csv', 'fold_checkpoint.npz', 'fold_source.json', 'fold_summary.json', 'meta.json', 'relaxed_axis.csv', 'relaxed_l0.csv', 'relaxed_turns.csv', 'relaxed_turns_l0.csv', 'shell.npz', 'state.json')
mode, dr, folds = sys.argv[1], sys.argv[2], sys.argv[3:]; assert mode in ('plan', 'push') and dr in ('course', 'wale') and folds, __doc__
args = '--direction %s --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns' % dr + (' --step 0.02 --tear-frac 0.5' if dr == 'wale' else ''); runs = []
for f in folds:
    f = os.path.basename(f.rstrip('/')); s = os.path.join(ROOT, 'webui', 'results', f); ok = json.load(open(os.path.join(s, 'state.json'))).get('state') == 'settled'
    if not ok and not munden_only(s): print('LEFT OUT, failed its relaxation:', f); continue
    b, tag = f[2:].rsplit('-', 1); d = os.path.join(RES, 'pb-%s-%s-%s' % (b, dr, tag))
    if os.path.exists(os.path.join(d, 'kaggle.json')): print('LEFT OUT, already pushed:', os.path.basename(d)); continue
    os.makedirs(d, exist_ok=True)
    for x in IN: shutil.copy2(os.path.join(s, x), d)
    runs += ['--run', d, 'stretch', args + ('' if ok else ' --accept-failed-source')]
if len(runs) < 8: sys.exit('fewer than two pulls left: push a single one with yarn_kaggle.py')
sys.argv = ['yarn_pack.py', mode] + runs; yp.main()
