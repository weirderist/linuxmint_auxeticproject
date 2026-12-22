"""Turn the fold_checkpoint.npz of an UNFINISHED relaxation (12 h Kaggle cap: no relaxed_axis.csv written) into the files the viewers and measuring tools read.
    venv/Scripts/python scripts/tools/checkpoint_shape.py webui/results/<folder> --out <new or empty folder>
Writes relaxed_axis.csv, relaxed_l0.csv, relaxed_turns.csv, relaxed_turns_l0.csv (relax_solver.write_yarns), copies meta.json and fab_axis.csv, and a state.json
that says 'failed: unfinished', so stretch_test's source gate refuses to pull a snapshot. The source folder is only read. Analysis only: nothing is relaxed here."""
import argparse, json, os, shutil, sys
from types import SimpleNamespace as NS
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'yarn_model'))


def convert(src, out):
    """Write the shape saved in src/fold_checkpoint.npz into out; returns dict(phase, k, courses, turns, points, max_strain)."""
    from relax_solver import write_yarns
    src, out = os.path.realpath(src), os.path.realpath(out)
    if os.path.isdir(out) and os.listdir(out): sys.exit('%s is not empty; never overwritten' % out)          # also refuses --out = the source folder
    meta = json.load(open(os.path.join(src, 'meta.json'))); nc = int(meta['courses'])
    with np.load(os.path.join(src, 'fold_checkpoint.npz'), allow_pickle=False) as z:
        n = sum(k[0] == 'X' and k[1:].isdigit() for k in z.files); phase, k = str(z['phase']), int(z['k'])
        yarns = [NS(course=i if i < nc else nc - 1 - i if i < 2*nc - 1 else -1001 - (i - 2*nc + 1), X=z['X%d' % i], l0=z['l%d' % i]) for i in range(n)]          # courses first, then the turn yarns -1, -2, ... (relax_solver.selvedge_turns), then the edge yarns -1001, -1002 (edge_yarns)
    if n not in (nc, 2*nc - 1, 2*nc + 1): sys.exit('%d yarns in the checkpoint, but meta.json has %d courses (expected %d, or %d with selvedge turns)' % (n, nc, nc, 2*nc - 1))
    if any(len(y.l0) != len(y.X) - 1 or not np.isfinite(y.X).all() for y in yarns): sys.exit('the checkpoint is damaged: non-finite points or a wrong number of rest lengths')
    os.makedirs(out, exist_ok=True); write_yarns(out, NS(yarns=yarns))
    for f in ('meta.json', 'fab_axis.csv', 'fab_edges.csv'):
        if f != 'fab_edges.csv' or os.path.exists(os.path.join(src, f)): shutil.copy2(os.path.join(src, f), out)
    why = 'unfinished relaxation: snapshot of %s, phase %s, round %d (checkpoint_shape.py)' % (os.path.basename(src), phase, k)
    json.dump(dict(state='failed', summary=dict(checks=dict(ok=False, failures=[why]))), open(os.path.join(out, 'state.json'), 'w'), indent=1)
    for name, ys in (('relaxed', yarns[:nc]), ('relaxed_turns', yarns[nc:])):          # self-check: the files read back give the checkpoint, to the rounding of the format
        if not ys: continue
        A = np.loadtxt(os.path.join(out, name + ('_axis' if name == 'relaxed' else '') + '.csv'), delimiter=',', skiprows=1); L = np.loadtxt(os.path.join(out, name + '_l0.csv'), delimiter=',', skiprows=1)
        ok = all(np.allclose(A[A[:, 0] == y.course, 1:], y.X, rtol=0, atol=1e-6) and np.allclose(L[L[:, 0] == y.course, 2], y.l0, rtol=1e-8) for y in ys)
        if not ok or len(A) != sum(len(y.X) for y in ys): sys.exit('self-check failed: %s files do not read back as the checkpoint' % name)
    strain = max(float(np.abs(np.linalg.norm(np.diff(y.X, axis=0), axis=1)/y.l0 - 1).max()) for y in yarns)
    return dict(phase=phase, k=k, courses=nc, turns=n - nc, points=sum(len(y.X) for y in yarns), max_strain=strain)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0]); a.add_argument('folder'); a.add_argument('--out', required=True); g = a.parse_args()
    r = convert(g.folder, g.out)
    print('%s: phase %s, round %d, %d courses + %d turn yarns, %d points, largest yarn strain %.3f %%; self-check OK -> %s' % (g.folder, r['phase'], r['k'], r['courses'], r['turns'], r['points'], 100*r['max_strain'], g.out))
