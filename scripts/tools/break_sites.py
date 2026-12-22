"""Where every yarn break of a pull sits (S7 19 Dec): the run records only the FIRST break's place (stretch_summary first_break).
A cut keeps the vertices and their order (stretch_test.cut_over), so in each axis_grip*.csv a broken segment is one longer than l0 x (1 + break strain):
its two ends drift apart after the cut. Place = material position along the gauge (0 = near clamp, 1 = far clamp), as stretch_test does for the first break.
JAW BREAK = a break at the edge of or in the jaws (ASTM D5034-21: such a result is discarded); here gauge fraction < JAW or > 1 - JAW.
Usage: python scripts/tools/break_sites.py <pull folder> [--jaw 0.05]   -> prints the first break inside the gauge and writes break_sites.csv."""
import argparse, glob, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'yarn_model'))
from stretch_report import material_coords, grip_sets, tape_sets

def load(p): return np.loadtxt(p, delimiter=',', skiprows=1)

JAW = 0.05          # UNSOURCED: the jaw zone as a share of the gauge (ASTM says only "at the edge of or in the jaws")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('pull'); ap.add_argument('--jaw', type=float, default=JAW); g = ap.parse_args()
    rows, first_in, worst = sites(g.pull, g.jaw); S = json.load(open(os.path.join(g.pull, 'stretch_summary.json')))
    print('run record first break:', S.get('first_break'))
    print('located %d broken segments; first: grip %s, gauge %s; jaw breaks (within %.2f of a clamp) %d' % (len(rows), rows[0][0] if rows else '-', [r[2] for r in rows if r[0] == rows[0][0]], g.jaw, sum(r[3] for r in rows)))
    if worst: print('MOST STRAINED SEGMENT before the first cut: grip %.3f, course %d, gauge %.3f%s, strain %.2f %%' % (worst[0], worst[1], worst[2], ' (JAW)' if worst[3] else '', 100*worst[4]))
    if first_in: print('FIRST BREAK INSIDE THE GAUGE: grip %.3f, course %d, gauge %.3f; force %.4g N' % (first_in[0], first_in[1], first_in[2], first_in[4]))
    else: print('no break inside the gauge')


def sites(d, jaw=JAW):
    """(rows, first_in, worst): rows = (eps_grip, course, gauge_frac, jaw_break 0/1, force N above step 0) per broken body-yarn segment, by step and then in VERTEX order (within one
    step the file order is not the break order); worst = (eps_grip, course, gauge_frac, jaw 0/1, strain) of the most strained segment in the saved shape just BEFORE the first cut
    (precut_grip<eps>.csv; that segment breaks first), None without that file. Writes break_sites.csv."""
    S = json.load(open(os.path.join(d, 'stretch_summary.json'))); ax = int(S['axis']); lim = float(S['break_strain'])
    src_ = str(S.get('src') or '')          # GHOST H 21 Dec (A33): a pull written to its own --out has no inputs beside it: fall back to the source folder
    inp = lambda n: os.path.join(d, n) if os.path.exists(os.path.join(d, n)) or not os.path.exists(os.path.join(src_, n)) else os.path.join(src_, n)
    meta = json.load(open(inp('meta.json'))); st = json.load(open(inp('state.json'))) if os.path.exists(inp('state.json')) else {}
    pitch = st.get('C' if ax == 1 else 'W') or meta.get('C' if ax == 1 else 'W')
    steps = sorted(glob.glob(os.path.join(d, 'axis_grip*.csv')), key=lambda p: float(re.search(r'grip([\d.]+)\.csv', p).group(1)))
    A0 = load(steps[0]); cid = A0[:, 0].astype(int)
    Pb = material_coords(A0, load(inp('fab_axis.csv'))); near, far = grip_sets(Pb, ax, S.get('grip_rows', 2.0), pitch); gl, gh = tape_sets(Pb, ax, near, far)['gauge']
    L0 = load(inp('relaxed_l0.csv')); same = cid[1:] == cid[:-1]
    assert same.sum() == len(L0), 'segment count %d vs relaxed_l0 %d' % (same.sum(), len(L0))
    seg = np.where(same)[0]; frac = (0.5*(Pb[seg, ax] + Pb[seg + 1, ax]) - gl)/(gh - gl); course = cid[seg]
    # force that broke the step's yarns: linear between the previous step (largest yarn strain e1, force F1) and the pre-cut state (e2, F2) at the breaking strain,
    # as stretch_report does for the first break; the pre-cut force alone overshoots by up to a step (seed wale: 11 % above the peak)
    curve, prev, F0 = {}, None, None          # F0 = the step-0 force: tared as stretch_report (S10: untared before, 0.2 % apart at most)
    for r in __import__('csv').DictReader(open(os.path.join(d, 'stretch_curve.csv'))):
        F = float(r['force_N']); F0 = F if F0 is None else F0
        if r.get('force_N_precut') and prev:
            (F1, e1), F2, e2 = prev, float(r['force_N_precut']), float(r['max_yarn_strain_precut'])
            F = F2 if e2 <= e1 else F1 + (F2 - F1)*min(max((lim - e1)/(e2 - e1), 0.0), 1.0)
        curve[round(float(r['eps_grip']), 3)] = F - F0; prev = (float(r['force_N']), float(r['max_yarn_strain']))
    seen = np.zeros(len(seg), bool); rows = []; first_in = None; isjaw_ = lambda i: bool(frac[i] < jaw or frac[i] > 1 - jaw)
    for p in steps:
        eg = float(re.search(r'grip([\d.]+)\.csv', p).group(1)); X = load(p)[:, 1:]
        e = np.linalg.norm(X[seg + 1] - X[seg], axis=1)/L0[:, 2] - 1; new = (e > lim) & ~seen
        for i in np.where(new)[0]:
            isjaw = isjaw_(i); rows.append((eg, int(course[i]), round(float(frac[i]), 3), int(isjaw), curve.get(round(eg, 3), float('nan'))))
            if not isjaw and first_in is None: first_in = rows[-1]
        seen |= new
    with open(os.path.join(d, 'break_sites.csv'), 'w') as fh:
        fh.write('eps_grip,course,gauge_frac,jaw_break,force_N_precut\n'); [fh.write('%.3f,%d,%.3f,%d,%.4g\n' % r) for r in rows]
    pre, worst = os.path.join(d, 'precut_grip%.3f.csv' % rows[0][0]) if rows else '', None
    if os.path.exists(pre):
        X = load(pre)[:, 1:]; e = np.linalg.norm(X[seg + 1] - X[seg], axis=1)/L0[:, 2] - 1; i = int(np.argmax(e)); worst = (rows[0][0], int(course[i]), round(float(frac[i]), 3), int(isjaw_(i)), float(e[i]))
    return rows, first_in, worst

if __name__ == '__main__':
    main()
