"""Length of the auxetic phase (docs/THESIS.md): the strain up to which a piece, pulled from rest, stays wider than at rest by more than 0.2 % (UNSOURCED), without a gap from the start; with the largest widening and the share of the work.
  python scripts/tools/auxetic_phase.py <pull folder> [...]     after stretch_report.py; up to the first yarn break; strain = extension over the distance between the inner clamp edges; width = outline at mid-length and narrowest width
  python scripts/tools/auxetic_phase.py --singal <folder with cotton_<pattern>_<X|Y>.h5>     raw runs of Singal et al. 2024 (github.com/sabetta/stitch-by-stitch), first run apart; needs h5py (system python)
  python scripts/tools/auxetic_phase.py --mean <pull folder> [...]     the criterion of docs/REPORT_NOTES.md, 25 Dec 2026, 10:18: mean width of all free rows of stitches; PASSED / NOT SETTLED / NARROWS
  python scripts/tools/auxetic_phase.py --self-check"""
import csv, glob, json, os, re, sys
import numpy as np
TOL = .002          # more than the scatter of the resting width in Singal's jersey files


def phase(e, w):
    """(end strain, largest widening) of the first stretch of steps with w > TOL; (0, 0) if the piece does not widen from the start"""
    e, w = np.asarray(e, float), np.asarray(w, float); k = np.isfinite(e) & np.isfinite(w); e, w = e[k], w[k]; up = np.flatnonzero(w > TOL)
    if not len(up) or e[up[0]] > .12: return 0., 0.          # .12: first steps of the course pulls are 0.06 to 0.07 long
    j = up[0]
    while j + 1 < len(w) and w[j + 1] > TOL: j += 1
    return float(e[j]), float(w[up[0]:j + 1].max())


def model(f):
    R = [r for r in csv.DictReader(l for l in open(os.path.join(f, 'nu_protocols.csv'), encoding='utf-8') if l[0] != '#')]; S = json.load(open(os.path.join(f, 'stretch_summary.json'), encoding='utf-8'))['rows']
    b = min(len(R), next((i for i, r in enumerate(S) if r.get('breaks')), len(S))); R, S = R[:b], S[:b]; col = lambda c: [float(r[c] or 'nan') for r in R]; e = np.array(col('eps_grip')); F = np.array([s['force_N'] for s in S]) - S[0]['force_N']
    W = np.r_[0, np.cumsum((F[1:] + F[:-1])/2*np.diff(e))]; o, n = phase(e, col('eps_trans_midwidth')), phase(e, col('eps_trans_waist')); k = [bool(s.get('converged')) for s, x in zip(S, e) if 0 < x <= max(o[0], n[0])]
    print('%-32s outline until %.2f (+%.1f %%) | narrowest width until %.2f (+%.1f %%) | %.1f %% of the work to the first break (outline) | settled %d of %d' % (os.path.basename(os.path.normpath(f)), o[0], 100*o[1], n[0], 100*n[1], 100*np.interp(o[0], e, W)/W[-1], sum(k), len(k)))


def passes(e, w, ok):
    """(verdict, end strain, largest widening, settled share) by the criterion: at least +1 % inside an unbroken run of 3 or more steps above +0.2 % that begins at 0.12 or less, half of them settled; w[0] = 0 = rest"""
    n, m = phase(e[1:], w[1:]); g = [i for i in range(1, len(e)) if n and e[i] <= n + 1e-9 and w[i] > TOL]; q = float(np.mean([bool(ok[i]) for i in g])) if g else 0.
    return ('NARROWS' if len(g) < 3 or m < .01 else 'PASSED' if q >= .5 else 'NOT SETTLED'), n, m, q


def mean_width(f):
    """strain and change of the mean width of the free rows, from the stitch centres of every saved step before the first yarn break"""
    import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'yarn_model')); import stretch_report as SR
    rd = lambda p: np.loadtxt(p, delimiter=',', skiprows=1); m = json.load(open(os.path.join(f, 'meta.json'), encoding='utf-8')); s = json.load(open(os.path.join(f, 'stretch_summary.json'), encoding='utf-8')); W, C, nw, nc = m['structure']['W'], m['structure']['C'], m['stitches_per_course'], m['courses']
    ax, g = s['axis'], int(np.ceil(s['grip_rows'])); A0 = rd(os.path.join(f, 'axis_grip0.000.csv')); mc = os.path.join(f, 'material_coords.csv'); B = rd(mc)[:, 1:] if os.path.exists(mc) else SR.material_coords(A0, rd(os.path.join(f, 'fab_axis.csv'))); fin = np.isfinite(B).all(1); B = np.where(fin[:, None], B, 0.)
    k = np.clip((B[:, 0]//W).astype(int), 0, nw - 1)*nc + np.clip((B[:, 1]//C).astype(int), 0, nc - 1); c = np.maximum(np.bincount(k, fin*1., minlength=nw*nc), 1); e, w, ok = [], [], []
    for r in s['rows']:
        p = os.path.join(f, 'axis_grip%.3f.csv' % r['eps_grip'])
        if r.get('breaks') or not os.path.exists(p): break
        X = rd(p)[:, 1:4]
        if len(X) != len(A0): break
        G = (np.bincount(k, X[:, 1 - ax]*fin, nw*nc)/c).reshape(nw, nc); G = G if ax == 0 else G.T; e.append(r['eps_grip']); w.append(float(np.ptp(G[g:-g], axis=1).mean())); ok.append(r.get('converged') or r.get('stalled'))
    return np.array(e), np.array(w)/w[0] - 1, ok


def mean(f):
    n = os.path.basename(os.path.normpath(f))
    if not os.path.exists(os.path.join(f, 'axis_grip0.000.csv')) or not json.load(open(os.path.join(f, 'stretch_summary.json'), encoding='utf-8'))['rows']: print('%-34s no pull (refused)' % n); return
    e, w, ok = mean_width(f); v, n_, m, q = passes(e, w, ok); print('%-34s %-12s wider until %.2f, at most %+.1f %%, %3.0f %% settled | first step %.3f | width at 0.1 / 0.25 / 0.5: %s' % (n, v, n_, 100*m, 100*q, e[1] if len(e) > 1 else 0, ' / '.join('%+.1f %%' % (100*np.interp(x, e, w)) if x <= e[-1] else '-' for x in (.1, .25, .5))), flush=True)


def singal(d):
    import h5py
    for p in sorted(glob.glob(os.path.join(d, 'cotton_*.h5'))):
        h = h5py.File(p, 'r'); o = []
        for v in sorted((k for k in h if k.startswith('video')), key=lambda k: int(re.sub(r'\D', '', k))):
            X = np.array(h[v]['traj'], float); n = len(X); W, L = np.hypot(*(X[0] - X[1])), np.hypot(*(X[n - 1] - X[n - 2])); e, w = L/L[0] - 1, W/np.median(W[:5]) - 1; q = [(b + .005, np.nanmedian(w[(e >= b) & (e < b + .01)])) for b in np.arange(0, np.nanmax(e), .01) if ((e >= b) & (e < b + .01)).sum() > 2]; o.append(phase(*zip(*q)))
        print('%-24s first run until %.2f (+%.1f %%) | later runs %s, mean %.2f' % (os.path.basename(p)[7:-3], o[0][0], 100*o[0][1], ' '.join('%.2f' % a for a, _ in o[1:]), np.mean([a for a, _ in o[1:]])))


def self_check():
    e = np.linspace(0, 1, 101); assert phase(e, .1*np.sin(np.pi*e/.5))[0] == .49 and phase(e, -e) == (0., 0.) and phase(e, np.where(e > .5, .1, 0)) == (0., 0.)
    s = np.r_[0, np.full(5, .02), np.full(5, -.1)]; x = np.arange(11)*.02; assert passes(x, s, [1]*11)[0] == 'PASSED' and passes(x, s, [0]*11)[0] == 'NOT SETTLED' and passes(x, .3*s, [1]*11)[0] == 'NARROWS' and passes(x, -abs(s), [1]*11)[0] == 'NARROWS' and passes(np.arange(11)*.2, s, [1]*11)[0] == 'NARROWS'; print('auxetic_phase: ok')


if __name__ == '__main__': self_check() if '--self-check' in sys.argv else singal(sys.argv[2]) if sys.argv[1] == '--singal' else [mean(f) for f in sys.argv[2:]] if sys.argv[1] == '--mean' else [model(f) for f in sys.argv[1:]]
