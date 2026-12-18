"""Ghost 2026-12-18: friction_args reuses the frame rotations set_corot computed at the same positions (relax_solver._rotations_reuse).
On a real relaxed garter (webui/results/t-garter-12-pn, yarns from relaxed_axis.csv + relaxed_turns.csv; a perturbed copy as the flat
baseline P0) this checks: (1) the anchors, normals and normal forces are BIT-IDENTICAL with and without the reuse; (2) the reuse happens
(only the non-interior rows, the yarn ends, are computed again); (3) after the positions move, nothing is reused and the result still
equals a fresh computation. Run: python tests/test_rot_reuse.py"""
import csv, json, os, sys
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import relax_solver as sv


def build(lines, R, P0, nbf, nbc, kbf):
    Y = type('Y', (), {}); sim = type('S', (), {})(); sim.R = R; sim.params = type('P', (), dict(mu=0.5))(); sim.yarns = []; sim.kb0 = None; sim.fric_anchor = None
    for X in lines: y = Y(); y.X = X.copy(); sim.yarns.append(y)
    sim.fric_frame = (P0, nbf); return sim


def main():
    f = os.path.join(ROOT, 'webui', 'results', 't-garter-12-pn')
    if not os.path.exists(os.path.join(f, 'relaxed_axis.csv')): print('SKIP: %s not present' % f); return
    R = float(json.load(open(os.path.join(f, 'meta.json')))['R']); groups = {}
    for name in ('relaxed_axis.csv', 'relaxed_turns.csv'):
        p = os.path.join(f, name)
        if os.path.exists(p):
            for row in csv.DictReader(open(p)): groups.setdefault((name, int(row['course'])), []).append([float(row['x']), float(row['y']), float(row['z'])])
    lines = [np.array(v) for v in groups.values()]; X = np.vstack(lines); rng = np.random.default_rng(5)
    P0 = X + rng.normal(size=X.shape)*0.4*R; nbf = sv.corotation_neighbours(P0, np.arange(len(P0)))
    tmp = build(lines, R, P0, nbf, None, None); ix = sv.interior_index(tmp); nbc = sv.corotation_neighbours(P0, ix); kbf = rng.normal(size=(len(ix), 3))*0.1
    pairs = cKDTree(X).query_pairs(2.3*R, output_type='ndarray'); pm = np.ones(len(pairs)); keep = sv.FRICTION, sv.OUTER; sv.FRICTION = True; sv.OUTER = None
    rows = [0]; real = sv.frame_rotations
    def counting(Xa, P0a, nb): rows[0] += len(nb); return real(Xa, P0a, nb)
    ok = True
    try:
        a = build(lines, R, P0, nbf, nbc, kbf); sv.set_corot(a, X, P0, kbf, nbc)
        b = build(lines, R, P0, nbf, nbc, kbf); sv.set_corot(b, X, P0, kbf, nbc); b._rot_last = None          # b: no reuse
        sv.frame_rotations = counting
        rows[0] = 0; ra = sv.friction_args(a, X.ravel().copy(), pairs, pm, 1.0); n_a = rows[0]
        rows[0] = 0; rb = sv.friction_args(b, X.ravel().copy(), pairs, pm, 1.0); n_b = rows[0]
        same = all(np.array_equal(u, v) for u, v in zip(ra[:3], rb[:3])); ok &= same
        print('%s (1) reuse vs fresh: anchors, normals, mu Fn bit-identical' % ('PASS' if same else 'FAIL'))
        nu = len(np.unique(pairs.ravel())); ends = nu - int(np.isin(np.unique(pairs.ravel()), ix).sum()); good = n_b == nu and n_a == ends; ok &= good
        print('%s (2) rows computed: with reuse %d (= the %d non-interior pair vertices), without %d (= all %d pair vertices)' % ('PASS' if good else 'FAIL', n_a, ends, n_b, nu))
        X2 = X.copy(); X2[7] += 1e-9          # (3) moved: no reuse, still equal to a fresh computation
        rows[0] = 0; rc = sv.friction_args(a, X2.ravel().copy(), pairs, pm, 1.0); n_c = rows[0]
        c = build(lines, R, P0, nbf, nbc, kbf); c.fric_anchor = None; sv.frame_rotations = real
        sv.friction_args(c, X.ravel().copy(), pairs, pm, 1.0); rd = sv.friction_args(c, X2.ravel().copy(), pairs, pm, 1.0)          # same anchor history as a
        same3 = n_c == nu and all(np.array_equal(u, v) for u, v in zip(rc[:3], rd[:3])); ok &= same3
        print('%s (3) after a 1e-9 move: %d rows computed (no reuse), result = fresh' % ('PASS' if same3 else 'FAIL', n_c))
    finally:
        sv.frame_rotations = real; sv.FRICTION, sv.OUTER = keep
    print('ALL OK' if ok else 'FAILURES'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
