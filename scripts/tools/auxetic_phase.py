"""Length of the auxetic phase (docs/THESIS.md): the strain up to which a piece, pulled from rest, stays wider than at rest by more than 0.2 % (UNSOURCED), without a gap from the start; with the largest widening and the share of the work.
  python scripts/tools/auxetic_phase.py <pull folder> [...]     after stretch_report.py; up to the first yarn break; strain = extension over the distance between the inner clamp edges; width = outline at mid-length and narrowest width
  python scripts/tools/auxetic_phase.py --singal <folder with cotton_<pattern>_<X|Y>.h5>     raw runs of Singal et al. 2024 (github.com/sabetta/stitch-by-stitch), first run apart; needs h5py (system python)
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


def singal(d):
    import h5py
    for p in sorted(glob.glob(os.path.join(d, 'cotton_*.h5'))):
        h = h5py.File(p, 'r'); o = []
        for v in sorted((k for k in h if k.startswith('video')), key=lambda k: int(re.sub(r'\D', '', k))):
            X = np.array(h[v]['traj'], float); n = len(X); W, L = np.hypot(*(X[0] - X[1])), np.hypot(*(X[n - 1] - X[n - 2])); e, w = L/L[0] - 1, W/np.median(W[:5]) - 1; q = [(b + .005, np.nanmedian(w[(e >= b) & (e < b + .01)])) for b in np.arange(0, np.nanmax(e), .01) if ((e >= b) & (e < b + .01)).sum() > 2]; o.append(phase(*zip(*q)))
        print('%-24s first run until %.2f (+%.1f %%) | later runs %s, mean %.2f' % (os.path.basename(p)[7:-3], o[0][0], 100*o[0][1], ' '.join('%.2f' % a for a, _ in o[1:]), np.mean([a for a, _ in o[1:]])))


def self_check():
    e = np.linspace(0, 1, 101); assert phase(e, .1*np.sin(np.pi*e/.5))[0] == .49 and phase(e, -e) == (0., 0.) and phase(e, np.where(e > .5, .1, 0)) == (0., 0.); print('auxetic_phase: ok')


if __name__ == '__main__': self_check() if '--self-check' in sys.argv else singal(sys.argv[2]) if sys.argv[1] == '--singal' else [model(f) for f in sys.argv[1:]]
