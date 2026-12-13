#!/usr/bin/env python3
"""score_shells.py (session 2, 2026-12-13) - fold ratios of fetched shell runs (plan / flat = 1 + shrink_x / shrink_y from each run's metrics.json)
against the Liu C12-W12 targets of Liu 2010 eq. 3 with the measured Table 1 values (courses cos(gamma)/cos(theta_0) = 0.41, wales
sin(theta_0)/sin(gamma) = 0.62; REPORT_NOTES 6.31). A two-family (Miura) fold has BOTH ratios clearly below 1.
Usage: python score_shells.py <folder> [...]   (each folder or any subfolder holds metrics.json; e.g. webui/results/shell-orient-*)
       python score_shells.py --selftest"""
import glob, json, math, os, sys

LIU = (math.cos(1.23)/math.cos(0.62), math.sin(0.62)/math.sin(1.23))          # Liu 2010 Table 1 C12-W12: gamma 1.23, theta_0 0.62 rad


def ratios(metrics):
    return 1.0 + metrics['shrink_x'], 1.0 + metrics['shrink_y']


def score(folder):
    m = sorted(glob.glob(os.path.join(folder, '**', 'metrics.json'), recursive=True))
    if not m: return None
    q = json.load(open(m[0])); fx, fy = ratios(q)
    return dict(courses=fx, wales=fy, thickness=q.get('thickness'), saddle=q.get('stability_saddle'), steps_at_cap=q.get('steps_at_cap'),
                dev_liu=abs(fx - LIU[0]) + abs(fy - LIU[1]))


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        assert abs(LIU[0] - 0.410) < 0.002 and abs(LIU[1] - 0.617) < 0.002, LIU
        assert ratios(dict(shrink_x=-0.6, shrink_y=0.0)) == (0.4, 1.0); print('selftest OK', LIU); sys.exit()
    for f in sys.argv[1:]:
        r = score(f)
        print('%-36s %s' % (os.path.basename(f.rstrip('/\\')), 'no metrics.json' if r is None else
              'courses %.3f wales %.3f  thickness %.2f  saddle %s  steps at cap %s  |dev from Liu %.2f / %.2f| %.3f' % (
                  r['courses'], r['wales'], r['thickness'], r['saddle'], r['steps_at_cap'], LIU[0], LIU[1], r['dev_liu'])))
