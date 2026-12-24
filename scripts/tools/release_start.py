"""T13 helper: a relaxed piece that was pulled a little and is let go: makes a new fold folder whose start is the pulled shape, free of clamps, friction memory empty. Relaxation then goes on with the normal command (--fold ... --resume).
usage: release_start.py <fold folder> <pull folder with stretch_state.pkl> <new folder> <outer rounds> [--allow-broken: for tests only]
All yarns of the body and of the closed edges are taken from the pull; the short side turns, which a pull leaves out, are left out here too (--edges cutsides: a specimen with cut sides). Until S12 24 Dec they were moved with their nearest yarn point and torn: the course ends drift up to 12 mm apart, a turn is 1.1 to 1.3 mm long. Never writes into the two source folders."""
import sys, os, json, pickle, shutil, time, numpy as np
S = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'scripts') + '/'; sys.path[:0] = [S + d for d in ('yarn_model', 'shell_derived_target', 'shell_model', 'tools', 'campaigns')]
F, P, D, outer = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); assert not os.path.exists(D), 'exists: ' + D
s = pickle.load(open(os.path.join(P, 'stretch_state.pkl'), 'rb')); Y = {}
for y in s['sim'].yarns: Y.setdefault(int(y.course), []).append(y.X)
assert '--allow-broken' in sys.argv or all(len(v) == 1 for v in Y.values()), 'a yarn is broken in this pull: use a pull that stopped before the first break'
Y = {k: np.vstack(v) for k, v in Y.items()}; z = np.load(os.path.join(F, 'fold_checkpoint.npz'), allow_pickle=False); d = {k: z[k] for k in z.files}; n = sum(k[0] == 'X' and k[1:].isdigit() for k in d)
ax = np.loadtxt(os.path.join(F, 'relaxed_axis.csv'), delimiter=',', skiprows=1); tu = np.loadtxt(os.path.join(F, 'relaxed_turns.csv'), delimiter=',', skiprows=1); old, new, keep, turns = [], [], [], 0
def course(X):          # which course is this yarn of the checkpoint? by its saved relaxed positions
    for A in (ax, tu):
        for c in np.unique(A[:, 0]):
            q = A[A[:, 0] == c, 1:4]
            if q.shape == X.shape and np.abs(q - X).max() < 1e-3: return int(c)
for i in range(n):
    X = d['X%d' % i]; c = course(X)
    if c in Y and Y[c].shape == X.shape: old.append(X); new.append(Y[c].copy()); keep.append(i)
    else: assert c is not None and -1000 < c < 0, 'yarn %d of the fold is no side turn and is not in the pull' % i; turns += 1
A, B = np.vstack(old), np.vstack(new); assert len(old) == len(Y), 'yarns of the pull not found in the fold'
rows = lambda a, less: np.concatenate([np.split(a, np.cumsum([len(d['X%d' % i]) - less for i in range(n)])[:-1])[i] for i in keep])          # per-vertex (less 2) and per-segment (less 1) arrays without the turns
for k, less in (('kb0', 2), ('set_kb', 2), ('set_l', 1)):
    if k in d: d[k] = rows(d[k], less)
L0 = [d['l%d' % i] for i in keep]
for i in range(n): del d['X%d' % i], d['l%d' % i]
for i, (X, l) in enumerate(zip(new, L0)): d['X%d' % i], d['l%d' % i] = X, l
mx = max(float((np.linalg.norm(np.diff(X, axis=0), axis=1)/l).max()) - 1 for X, l in zip(new, L0)); assert mx < .1, 'the start stretches a yarn by %.0f %%' % (100*mx)
for k in ('fa_n', 'fa_fr', 'fa_ij', 'fa_v'): d.pop(k, None)
d['phase'] = np.array('final'); d['k'] = np.array(0); d['elog'] = np.array('[]'); d['continuation_note'] = np.array('%s: T13 start = %s pulled to %.3f (%s) and let go' % (time.strftime('%Y-%m-%d %H:%M'), os.path.basename(F.rstrip('/')), float(s.get('eg', float('nan'))), os.path.basename(P.rstrip('/'))))
shutil.copytree(F, D, ignore=shutil.ignore_patterns('kaggle.json', 'state.json', 'relaxed_*', 'edge_ties.csv', 'fold_summary.json', 'fold_check.json', 'strain', 'deliverables')); np.savez(os.path.join(D, 'fold_checkpoint.npz'), **d)
f = os.path.join(D, 'fold_source.json'); q = json.load(open(f)); q['args'].update(outer=outer, edges='cutsides'); q.setdefault('continuations', []).append(dict(src=F, pull=P, outer=outer, note='T13 pulled and let go')); json.dump(q, open(f, 'w'), indent=1)
size = lambda Z: np.ptp(Z, 0).round(2); print('%s: %d yarns from the pull, %d side turns left out, largest yarn strain of the start %.2f %%; size before %s, now %s mm; then: yarn_kaggle.py push <it> --cpu --fold --job f "<same args as the fold> --outer %d --resume"' % (D, len(old), turns, 100*mx, size(A), size(B), outer))
