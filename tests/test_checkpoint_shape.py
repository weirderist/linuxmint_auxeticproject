"""scripts/tools/checkpoint_shape.py: a small fold_checkpoint.npz becomes relaxed_*.csv in a new folder; the source stays untouched; the snapshot can not be pulled.
Run: venv/Scripts/python tests/test_checkpoint_shape.py"""
import json, os, sys, tempfile
import numpy as np
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts')
sys.path[:0] = [os.path.join(S, 'tools'), os.path.join(S, 'yarn_model')]
from checkpoint_shape import convert

def refused(*a):
    try: convert(*a)
    except SystemExit: return True
    return False

with tempfile.TemporaryDirectory() as t:
    src, out = os.path.join(t, 'src'), os.path.join(t, 'out'); os.makedirs(src); rng = np.random.default_rng(0); nc = 3
    X = [np.c_[np.arange(8.0), np.full(8, k), rng.normal(size=8)*0.01] for k in range(nc)] + [rng.normal(size=(4, 3)) for _ in range(nc - 1)]          # 3 courses + 2 turn yarns
    l0 = [np.linalg.norm(np.diff(x, axis=0), axis=1) for x in X]
    save = lambda n: np.savez(os.path.join(src, 'fold_checkpoint.npz'), phase='final', k=5900, **{'X%d' % i: x for i, x in enumerate(X[:n])}, **{'l%d' % i: l for i, l in enumerate(l0[:n])})
    save(5); json.dump(dict(courses=nc), open(os.path.join(src, 'meta.json'), 'w')); open(os.path.join(src, 'fab_axis.csv'), 'w').write('course,x,y,z\n0,0,0,0\n')
    before = {f: open(os.path.join(src, f), 'rb').read() for f in os.listdir(src)}
    r = convert(src, out); assert (r['phase'], r['k'], r['courses'], r['turns']) == ('final', 5900, 3, 2) and r['max_strain'] < 1e-12, r
    from relax_solver import add_turns_from          # the project's own reader takes the turn files back in the solver's order
    from types import SimpleNamespace as NS
    s = NS(yarns=[]); assert add_turns_from(s, out) == 2 and [y.course for y in s.yarns] == [-1, -2] and np.allclose(s.yarns[1].X, X[4], atol=1e-6)
    from stretch_test import source_gate
    ok, why = source_gate(out); assert not ok and 'unfinished' in why[0], why          # a snapshot is never pulled as if it were relaxed
    assert refused(src, src) and refused(src, out)          # never into the source or over an existing result
    assert before == {f: open(os.path.join(src, f), 'rb').read() for f in os.listdir(src)}
    save(4); assert refused(src, os.path.join(t, 'out2'))          # yarn count does not fit the build
print('checkpoint_shape OK')
