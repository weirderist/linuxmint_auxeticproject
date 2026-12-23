"""scripts/tools/singal_fabric.py (S11 23 Dec 2026): spacings from the two sample widths and the area per stitch, the score against one constant, the committed benchmark file against the
reference values. Run: python tests/test_singal_fabric.py"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools')); import singal_fabric as sf, final_tables as ft
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:600]), flush=True)
    if not ok: fails.append(name)
c, w, k = sf.spacings(31*2.0/36, 31*3.5/36, 7.0); check('spacings: a made-up piece (wale 3.5, course 2.0 mm, clamp 36 mm) comes back', abs(c - 36) < 1e-9 and abs(w - 3.5) < 1e-9 and abs(k - 2.0) < 1e-9, (c, w, k))
m, one = sf.score([0.5, 0.2, 0.3], [0.4, 0.2, 0.6]); check('score: inside, RMS and mean difference; the constant is the mean of the paper', m[0] == 2 and abs(m[1] - (0.1/3)**0.5) < 1e-9 and abs(m[2] + 0.2/3) < 1e-9 and one[0] == 1 and abs(one[2]) < 1e-12, (m, one))
S = list(csv.DictReader(l for l in open(sf.OUT) if not l.startswith('#'))); T = ft.references(); s = lambda p: p.replace('jersey', 'stockinette')
check('file: eight cells; area = wale x course spacing and yarn per stitch as in the reference values', len(S) == 8 and all(abs(float(r['wale_spacing_mm'])*float(r['course_spacing_mm']) - T[('stitch_area_mm2', s(r['pattern']), '')]) < 0.02 and float(r['yarn_per_stitch_mm']) == T[('loop_length_mm', s(r['pattern']), '')] == sf.YARN[r['pattern']][0] for r in S), S[:2])
print('ALL OK' if not fails else 'FAILURES: %s' % fails); sys.exit(1 if fails else 0)
