#!/usr/bin/env python3
"""One figure for the report (2026-12-12, task 77 DONE item 5): Poisson's ratio and transverse strain against longitudinal strain of several model stretch
results (graphs_vs_force.csv written by stretch_report.py) on the same axes as published curves (data/benchmarks/*.csv: eps_long, nu). The published
fabrics are NOT our yarn (wool / other cotton): sign and trend are compared, not values. Points whose grip-force imbalance / force is above 0.5 (not
equilibrated, stretch_report's imbalance_ratio) are drawn as small dots, equilibrated ones as a line.
Usage: python benchmark_overlay.py --out fig.png --run "label=webui/results/<stretch folder>" [--run ...] [--benchmark data/benchmarks/<curve>.csv ...]"""
import argparse, csv, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stretch_report import chart, font

MODEL = [(178, 24, 43), (33, 102, 172), (90, 90, 90), (140, 81, 10)]
PUB = [(33, 160, 44), (230, 120, 0), (120, 60, 170), (0, 150, 170), (200, 60, 120)]

def model_series(folder):
    """(eps_long, nu, eps_trans, equilibrated mask) of the step rows and the break point of <folder>/graphs_vs_force.csv."""
    f = lambda v: float(v) if v not in (None, '') else np.nan
    R = list(csv.DictReader(open(os.path.join(folder, 'graphs_vs_force.csv'))))
    el, et = np.array([f(r.get('eps_long')) for r in R]), np.array([f(r.get('eps_trans')) for r in R])
    ir = np.array([f(r.get('imbalance_ratio')) for r in R]); nu = np.where(np.abs(el) > 1e-9, -et/np.where(el == 0, 1, el), np.nan)
    return el, nu, et, ~(ir > 0.5)          # NaN ratio (older reports, the break point) counts as equilibrated: not flagged

def bench(path):
    B = np.array([[float(v) for v in ln.split(',')[:2]] for ln in open(path) if ln.strip() and not ln.lstrip().startswith(('#', 'eps'))], float).reshape(-1, 2)
    return B[:, 0], B[:, 1]

def main():
    a = argparse.ArgumentParser(description=__doc__.split(chr(10))[0]); a.add_argument('--out', required=True)
    a.add_argument('--run', action='append', default=[], help='label=folder (a stretch result with graphs_vs_force.csv)'); a.add_argument('--benchmark', action='append', default=[])
    a.add_argument('--title', default='course pull: model vs published auxetic knits'); g = a.parse_args()
    if not g.run: sys.exit('give at least one --run label=folder')
    s_nu, s_et = [], []
    for i, rf in enumerate(g.run):
        lab, fo = rf.split('=', 1); el, nu, et, eq = model_series(fo); c = MODEL[i % len(MODEL)]
        if eq.any(): s_nu.append((el[eq], nu[eq], c, 'line', 'model: %s' % lab)); s_et.append((el[eq], et[eq], c, 'line', 'model: %s' % lab))
        if (~eq).any(): s_nu.append((el[~eq], nu[~eq], c, 'dot', 'model: %s, NOT equilibrated' % lab)); s_et.append((el[~eq], et[~eq], c, 'dot', 'model: %s, NOT equilibrated' % lab))
    for i, bf in enumerate(g.benchmark):
        x, y = bench(bf); s_nu.append((x, y, PUB[i % len(PUB)], 'dot', os.path.splitext(os.path.basename(bf))[0] + (' (theory, rigid Miura)' if 'theory' in bf else ' (published, other yarn)')))
    img = Image.new('RGB', (1000, 960), 'white'); d = ImageDraw.Draw(img)
    chart(d, (90, 70, 960, 400), s_nu, 'longitudinal strain', "Poisson's ratio", "%s: Poisson's ratio nu = -eps_trans / eps_long" % g.title)
    chart(d, (90, 560, 960, 850), s_et, 'longitudinal strain', 'transverse strain', 'transverse strain of the model (positive = widens: auxetic)')
    img.save(g.out); print('wrote', g.out)

if __name__ == '__main__': main()
