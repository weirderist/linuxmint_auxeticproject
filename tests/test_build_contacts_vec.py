"""Ghost 2026-12-18: relax_state.build_contacts was vectorised (per-pair python loop -> numpy). This test runs the OLD loop (kept here
verbatim) and the new code on (1) a real relaxed garter (webui/results/t-garter-12-pn, yarns from relaxed_axis.csv + relaxed_turns.csv),
(2) the same with random moves, (3) a mirror-symmetric synthetic piece with exact distance ties, and checks that the contact lists are
IDENTICAL (same pairs, same order, same stored distance and wrap angles). Run: python tests/test_build_contacts_vec.py"""
import csv, json, os, sys
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import relax_state as rs


def old_build_contacts(sim, reach=1.15, skip_arc=3.0):          # the pre-2026-12-18 code, verbatim
    P = np.vstack([y.X for y in sim.yarns]); yid = np.concatenate([[k]*len(y.X) for k, y in enumerate(sim.yarns)])
    idx = np.concatenate([np.arange(len(y.X)) for y in sim.yarns]); arc = np.concatenate([np.r_[0, np.cumsum(y.l0)] for y in sim.yarns])
    pairs = cKDTree(P).query_pairs(reach*2*sim.R, output_type='ndarray'); best = {}
    for p, q in pairs:
        if yid[p] == yid[q] and abs(arc[p]-arc[q]) < skip_arc*2*sim.R: continue
        d = float(np.linalg.norm(P[p]-P[q])); key = (yid[p], yid[q], idx[p]//4, idx[q]//4)
        if key not in best or d < best[key][4]: best[key] = (int(yid[p]), int(idx[p]), int(yid[q]), int(idx[q]), d)
    return [rs.Contact(*v, rs.wrap_angle(sim.yarns[v[0]].X, v[1]), rs.wrap_angle(sim.yarns[v[2]].X, v[3])) for v in best.values()]


def make_sim(polylines, R):
    Y = type('Y', (), {}); sim = type('S', (), {})(); sim.R = R; sim.yarns = []
    for X in polylines:
        y = Y(); y.X = np.asarray(X, float); y.l0 = np.linalg.norm(np.diff(y.X, axis=0), axis=1); sim.yarns.append(y)
    return sim


def same(a, b):
    return len(a) == len(b) and all(x == y for x, y in zip(a, b))


def main():
    ok = True; f = os.path.join(ROOT, 'webui', 'results', 't-garter-12-pn')
    cases = []
    if os.path.exists(os.path.join(f, 'relaxed_axis.csv')):
        R = float(json.load(open(os.path.join(f, 'meta.json')))['R']); lines = {}
        for name in ('relaxed_axis.csv', 'relaxed_turns.csv'):
            p = os.path.join(f, name)
            if not os.path.exists(p): continue
            for row in csv.DictReader(open(p)): lines.setdefault((name, int(row['course'])), []).append([float(row['x']), float(row['y']), float(row['z'])])
        real = [np.array(v) for v in lines.values()]; cases.append(('real garter t-garter-12-pn', real, R))
        rng = np.random.default_rng(11)
        for s in range(2): cases.append(('real garter + random moves %d' % s, [X + rng.normal(size=X.shape)*0.05*R for X in real], R))
    else:
        print('SKIP real case: %s not present' % f)
    t = np.linspace(0, 20, 161); sym = []          # mirror-symmetric synthetic piece: exact ties between mirrored pairs
    for k in range(6):
        sym.append(np.c_[t, np.full_like(t, 0.3*k), 0.15*np.sin(t*1.3 + k*np.pi)]); sym.append(np.c_[np.full_like(t, 0.3*k + 0.1), t, -0.15*np.sin(t*1.3 + k*np.pi)])
    cases.append(('synthetic mirror-symmetric (ties)', sym, 0.15))
    for name, pl, R in cases:
        sim = make_sim(pl, R); a = old_build_contacts(sim); b = rs.build_contacts(sim); good = same(a, b); ok &= good
        print('%s %s: %d contacts (old %d)' % ('PASS' if good else 'FAIL', name, len(b), len(a)))
    print('ALL OK' if ok else 'FAILURES'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
