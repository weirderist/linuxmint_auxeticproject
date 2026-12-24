"""The benchmark fabric itself (S11 23 Dec 2026, REPORT_NOTES 23 Dec 07:15): the cotton knits of Singal et al. 2024 rebuilt from the yarn data they measured, compared in absolute units.

    python scripts/tools/singal_fabric.py extract <folder with the raw .h5 files>     writes data/benchmarks/singal2024_fabric_state.csv (needs h5py; system python)
    python scripts/tools/singal_fabric.py report <stitches> [--tag sf]                V1 relaxed spacings, V2 Poisson's ratio, V3 clamp strain at the force limit of the runs t-<pattern>-<stitches>-<tag> and pb-<pattern>-<stitches>-<course|wale>-<tag>

extract: the files hold the width of the fabric at the clamp and the width of the clamp in pixels (fabricSize, clampSize; README there) for the x and the y sample. The paper does not state the
clamp in mm; it follows from the measured area per stitch A (Supp. Table 5): wale spacing x course spacing = (fabric_y / clamp_y)(fabric_x / clamp_x) clamp^2 / 31^2 = A. Runs 2..n, as singal_benchmarks."""
import argparse, csv, glob, json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'data', 'benchmarks', 'singal2024_fabric_state.csv'); RES = os.path.join(ROOT, 'webui', 'results')
YARN = dict(jersey=(12.28, 7.49), garter=(16.05, 7.00), rib=(17.94, 8.81), seed=(17.32, 11.81))          # yarn per stitch mm, area per stitch mm^2 (as in final_reference_values.csv: Supp. Tables 3 and 5, pp. 25, 26)
BAND_V1, BAND_NU = 0.15, 0.15          # UNSOURCED, fixed before the runs. BAND_NU is wider than twice the uncertainty of the paper's own tests in every cell (0.03 to 0.15)
AREA_2U = dict(jersey=0.26, garter=0.22, rib=0.19, seed=0.31)          # twice the uncertainty of the paper's area for its yarn: 2 x sd of the yarn per stitch (Supp. Table 3) and 8.5 % from the clamp width, which must be one but comes out as 34.3 to 38.0 mm (REPORT_NOTES 23 Dec 10:20)


def spacings(fx, fy, area, n=31):
    """(clamp width mm, wale spacing mm, course spacing mm) from fabric width over clamp width of the x sample (its width = the courses) and the y sample (= the wales)"""
    c = (area*n*n/(fx*fy))**0.5; return c, fy*c/n, fx*c/n


def extract(src):
    import h5py; rows = []
    for p in YARN:
        H = {a: h5py.File(glob.glob(os.path.join(src, '*Cotton*%s*%s.h5' % ({'jersey': 'Stockinette'}.get(p, p.capitalize()), a)))[0], 'r') for a in 'XY'}; px = {a: float(np.ravel(H[a]['clampSize'])[0]) for a in H}
        fab = {a: float(np.ravel(H[a]['fabricSize'])[0])/px[a] for a in H}; c, w, k = spacings(fab['X'], fab['Y'], YARN[p][1])
        for a, d in (('X', 'course'), ('Y', 'wale')):
            R = [np.array(H[a][v]['traj'], float)/px[a]*c for v in sorted((v for v in H[a] if v.startswith('video')), key=lambda v: int(v[5:]))[1:]]
            L = [np.hypot(*(T[-1] - T[-2])) for T in R]; W = [np.hypot(*(T[0] - T[1])) for T in R]; m = lambda v: '%.4g' % np.mean(v)
            rows.append(dict(pattern=p, direction=d, clamp_mm='%.1f' % c, wale_spacing_mm='%.3f' % w, course_spacing_mm='%.3f' % k, area_mm2=YARN[p][1], yarn_per_stitch_mm=YARN[p][0], clamp_distance_start_mm=m([x[0] for x in L]), waist_start_over_clamped_width=m([x[0]/fab[a]/c for x in W]), clamp_strain_at_30N=m([np.nanmax(x)/x[0] - 1 for x in L])))
    with open(OUT, 'w', newline='') as fh:
        fh.write('# source: raw runs of Singal et al. 2024, github.com/sabetta/stitch-by-stitch (MIT), data/uniaxial_experiments; Supp. Tables 3 and 5. Derived by scripts/tools/singal_fabric.py extract; the spacings are not stated in the paper\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(open(OUT).read())


def score(nu, ref):
    """(inside the band, RMS, mean difference) of the pairs, and the same for one constant = the mean of ref"""
    f = lambda a: (int((abs(a - ref) <= BAND_NU).sum()), float(np.sqrt(np.mean((a - ref)**2))), float(np.mean(a - ref))); nu, ref = np.asarray(nu, float), np.asarray(ref, float); return f(nu), f(np.full(len(ref), ref.mean()))


def report(n, tag):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import measure_relaxation as mr, final_tables as ft; from judge_worked import settled
    S = [r for r in csv.DictReader(l for l in open(OUT) if not l.startswith('#'))]; T = ft.references(); nu, ref = [], []; pc = lambda a, b: '%+.0f %%' % (100*(float(a)/float(b) - 1))
    print('V1 relaxed piece (along the surface), model / measured: wale spacing | course spacing | area per stitch (IN / OUT: within twice the uncertainty of the paper; in brackets the first band of %.0f %%)' % (100*BAND_V1))
    for p in YARN:
        d = os.path.join(RES, 't-%s-%s-%s' % (p, n, tag)); r = next(r for r in S if r['pattern'] == p)
        if not os.path.exists(os.path.join(d, 'relaxed_axis.csv')): print('  %-7s no relaxed state yet' % p); continue
        w, c = mr.measure(d)[4:6]; a = w*c; print('  %-7s %.2f / %s mm (%s) | %.2f / %s mm (%s) | %.2f / %s mm2 (%s) %s (%s)' % (p, w, r['wale_spacing_mm'], pc(w, r['wale_spacing_mm']), c, r['course_spacing_mm'], pc(c, r['course_spacing_mm']), a, r['area_mm2'], pc(a, r['area_mm2']), *['IN' if abs(a/float(r['area_mm2']) - 1) <= b else 'OUT' for b in (AREA_2U[p], BAND_V1)]))
    print("V2 Poisson's ratio and V3 clamp strain at the force limit, model / measured")
    for r in S:
        d = os.path.join(RES, 'pb-%s-%s-%s-%s' % (r['pattern'], n, r['direction'], tag)); f = os.path.join(d, 'report_summary.json'); q = json.load(open(f)) if os.path.exists(f) else {}
        if q.get('nu_singal_fit') is None: print('  %-7s %-6s no judged pull yet' % (r['pattern'], r['direction'])); continue
        v = T[('nu', r['pattern'].replace('jersey', 'stockinette'), r['direction'])]; m, e, z = q['nu_singal_fit'], q['singal_fit_strain_range'][1], (q.get('singal_preconditioned') or {}).get('nu'); k = settled(json.load(open(os.path.join(d, 'stretch_summary.json')))['rows'])[0]
        if k >= .5: nu.append(m); ref.append(v)          # rule REPORT_NOTES 24 Dec 12:36: strains from step 0; fewer than half of the steps settled = reported, not scored
        print('  %-7s %-6s nu %.3f / %.3f %s | strain %.2f / %s (%s) | %.0f %% of the steps settled%s | second reading, from the first load: %s' % (r['pattern'], r['direction'], m, v, 'IN' if abs(m - v) <= BAND_NU else 'OUT', e, r['clamp_strain_at_30N'], pc(e, r['clamp_strain_at_30N']), 100*k, '' if k >= .5 else ', NOT SCORED', '%.3f' % z if z is not None else 'none'))
    if nu: print('  score over %d cells: inside, RMS, mean difference: model %d, %.3f, %+.3f; one constant %d, %.3f, %+.3f' % ((len(nu),) + sum(score(nu, ref), ())))


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0]); a.add_argument('what', choices=('extract', 'report')); a.add_argument('arg'); a.add_argument('--tag', default='sf'); g = a.parse_args()
    extract(g.arg) if g.what == 'extract' else report(g.arg, g.tag)
