"""sim_suite.singal_pattern / benchmarks_for (GHOST H 21 Dec, AUDIT A21): the web-UI pull overlays Singal's raw-run curve of the SAME pattern and
direction (data/benchmarks/singal2024_cotton_<pattern>_<direction>.csv) when the stitch matrix is jersey / garter / 1 x 1 rib / seed, and
only then; other matrices keep the older course curves of other fabrics (context). Run: python tests/test_singal_pattern.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'yarn_model'))
import sim_suite as ss
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)), flush=True)
    if not ok: fails.append(name)
cases = {'stockinette': [[1, 1], [1, 1]], 'garter': [[1, 1], [2, 2]], 'rib': [[1, 2], [1, 2]], 'seed': [[1, 2], [2, 1]]}
for name, M in cases.items():
    check('%s recognised' % name, ss.singal_pattern(M) == name, ss.singal_pattern(M))
    big = [row * 6 for row in M] * 6          # the full 12 x 12 matrix of the same pattern
    check('%s recognised at 12 x 12' % name, ss.singal_pattern(big) == name, ss.singal_pattern(big))
    for d in ('course', 'wale'):
        b = ss.benchmarks_for(dict(matrix=M), d)
        check('%s %s: only Singal\'s own curve, file exists' % (name, d), len(b) == 1 and b[0].endswith('singal2024_cotton_%s_%s.csv' % (name, d)) and os.path.isfile(b[0]), b)
check('purl-only is stockinette (the same fabric seen from the back)', ss.singal_pattern([[2, 2], [2, 2]]) == 'stockinette')
for name, M in (('random', [[1, 2, 2], [2, 1, 1], [1, 1, 2]]), ('2 x 2 rib', [[1, 1, 2, 2], [1, 1, 2, 2]]), ('empty', []), ('bad digit', [[1, 3], [1, 2]])):
    check('%s: no Singal pattern' % name, ss.singal_pattern(M) is None, ss.singal_pattern(M))
o = ss.benchmarks_for(dict(matrix=[[1, 2, 2], [2, 1, 1], [1, 1, 2]]), 'course')
check('other matrices keep the older course curves', len(o) == len(ss.COURSE_BENCHMARKS) and not any('singal' in x for x in o), o)
check('other matrices: no wale curve', ss.benchmarks_for(dict(matrix=[[1, 2, 2], [2, 1, 1], [1, 1, 2]]), 'wale') == [])
print('ALL OK' if not fails else 'FAILURES: %s' % fails)
sys.exit(1 if fails else 0)
