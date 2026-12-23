"""Does a pulled knit come out auxetic? The rule of docs/REPORT_NOTES.md, 24 Dec 2026, 03:45 and 03:50 (fixed before the runs), and nothing else.
  python scripts/tools/sign_rule.py <pull folder> <pull folder of the jersey control | none> --read 0.5,1.0     (after stretch_report.py on both)
Measure = the second method of the videos: strain = distance between the clamps, width = outline at mid-length, both from rest; ratio = -width / strain.
AUXETIC only if the ratio is below -0.03 at every reading strain the pull reaches (at least two), at least half of the steps up to there settled, and the control is above +0.03 at the same strains as far as it reaches (at least one)."""
import csv, json, sys
from pathlib import Path
import numpy as np

BAND = 0.03          # UNSOURCED, fixed before the runs


def curve(folder):
    """clamp strain, ratio and 'step settled', per step"""
    f = Path(folder); rows = [r for r in csv.DictReader(ln for ln in open(f / 'nu_protocols.csv', encoding='utf-8') if ln[0] != '#')]; ok = [bool(r['converged']) for r in json.load(open(f / 'stretch_summary.json', encoding='utf-8'))['rows']]
    n = min(len(rows), len(ok)); return np.array([float(r['eps_grip']) for r in rows[:n]]), np.array([float(r['eps_trans_midwidth']) for r in rows[:n]]), np.array(ok[:n])


def read(e, w, ok, at):
    """[(strain, ratio, share of settled steps up to it)] for the reading strains the pull reaches"""
    return [(x, float(-np.interp(x, e, w) / x), float(ok[(e > 0) & (e <= x + 1e-9)].mean())) for x in at if x <= e[-1] + 1e-9]


def verdict(knit, control):
    if len(knit) < 2: return 'NOT DECIDED: the pull reaches fewer than two reading strains'
    if knit[-1][2] < 0.5: return 'NOT DECIDED: fewer than half of the steps settled (repeat with 300 rounds)'
    if all(v > BAND for _, v, _ in knit): return 'NOT AUXETIC (PPR at every reading strain)'
    if not all(v < -BAND for _, v, _ in knit): return 'NO SIGN: not below -%.2f at every reading strain' % BAND
    if not control: return 'NEGATIVE, but NO CALL: the control is missing or reaches no reading strain'
    c = [x for x in control if x[0] <= knit[-1][0]]
    return 'AUXETIC: the knit widens, jersey of the same size narrows' if all(v > BAND for _, v, _ in c) else 'NEGATIVE, but NO CALL: the jersey control is not PPR either'


def main(a):
    at = [float(x) for x in a[a.index('--read') + 1].split(',')]; K = read(*curve(a[0]), at); C = [] if a[1] == 'none' else read(*curve(a[1]), at)
    for n, R in ((a[0], K), (a[1], C)): print('%-34s %s' % (Path(n).name, '   '.join('%.2f: %+.3f (%.0f %% settled)' % (x, v, 100 * s) for x, v, s in R) or 'no reading strain reached'))
    print(verdict(K, C))


def self_check():
    e = np.linspace(0, 1.2, 61); on = np.ones(61, bool); at = (0.5, 1.0); aux, ppr = read(e, 0.2 * e, on, at), read(e, -0.3 * e, on, at); off = on.copy(); off[5:50] = False
    assert abs(aux[0][1] + 0.2) < 1e-9 and abs(ppr[1][1] - 0.3) < 1e-9
    assert verdict(aux, ppr).startswith('AUXETIC') and verdict(aux, ppr[:1]).startswith('AUXETIC') and verdict(ppr, []).startswith('NOT AUXETIC')
    assert verdict(aux, aux).startswith('NEGATIVE') and verdict(aux, []).startswith('NEGATIVE') and verdict(read(e, 0.2 * e, off, at), ppr).startswith('NOT DECIDED') and verdict(aux[:1], ppr).startswith('NOT DECIDED')
    assert verdict([(0.5, -0.2, 1), (1.0, 0.1, 1)], ppr).startswith('NO SIGN') and verdict([(0.5, -0.02, 1), (1.0, -0.2, 1)], ppr).startswith('NO SIGN'); print('sign_rule: ok')


if __name__ == '__main__': self_check() if '--self-check' in sys.argv else main(sys.argv[1:])
