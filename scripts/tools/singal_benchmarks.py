"""singal_benchmarks.py - Singal et al. 2024 raw cotton uniaxial runs -> full-curve benchmark CSVs for stretch_report --benchmark.

Source: github.com/sabetta/stitch-by-stitch (MIT), data/uniaxial_experiments/experimentData/outputData_Pearlized Cotton <pattern> <X|Y>.h5
(README there: traj = tracked points per frame: right pin, left pin, ..., bottom clamp, top clamp (last two); forces in N).
Singal protocol (SI p. 17-19, 38): longitudinal strain from the clamp marks, transverse from the left / right pins, first run = initialisation (discarded; that this is video1 follows from the captions, 'the four experiment runs', and five videos in the files),
loaded to 30 N. Per file: runs 2..n, secant nu = -eps_t / eps_l, binned on eps_l (bin width 0.02), mean over runs; plus the run-wise linear-fit nu.
Usage: python scripts/tools/singal_benchmarks.py <experimentData folder> [--out data/benchmarks]
Check (S9 20 Dec): the run-wise fits reproduce Supp. Table 12 within 0.04 for all 8 cells."""
import argparse, glob, os
import numpy as np


def runs(path):
    import h5py
    h = h5py.File(path, 'r'); out = []
    for v in sorted((k for k in h if k.startswith('video')), key=lambda k: int(k[5:]))[1:]:          # video1 = the discarded initialisation run
        T = np.array(h[v]['traj']); F = np.array(h[v]['forces']); n = T.shape[0]
        W = np.hypot(*(T[0] - T[1])); L = np.hypot(*(T[n - 1] - T[n - 2]))
        el, et = L/L[0] - 1, W/W[0] - 1; m = np.isfinite(el) & np.isfinite(et) & (F > 0)
        out.append((el[m], et[m], F[m]))
    return h.attrs['description'].replace('Pearlized Cotton ', '').replace(' NEW', ''), out


def curve(rs, bw=0.02):
    """Mean secant nu and force per eps_l bin over the runs (bins with fewer than 2 runs dropped)."""
    top = min(r[0].max() for r in rs); edges = np.arange(bw, top + bw, bw); rows = []
    for a, b in zip(edges[:-1], edges[1:]):
        nu = [np.mean(-et[(el >= a) & (el < b)]/el[(el >= a) & (el < b)]) for el, et, F in rs if ((el >= a) & (el < b)).any()]
        f = [np.mean(F[(el >= a) & (el < b)]) for el, et, F in rs if ((el >= a) & (el < b)).any()]
        if len(nu) >= 2: rows.append((0.5*(a + b), float(np.mean(nu)), float(np.mean(f)), float(np.std(nu))))
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--out', default=os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'benchmarks')); g = ap.parse_args()
    for p in sorted(glob.glob(os.path.join(g.src, '*Cotton*.h5'))):
        name, rs = runs(p); pat, ax = name.rsplit(' ', 1); d = 'course' if ax == 'X' else 'wale'
        fits = [-np.polyfit(el, et, 1)[0] for el, et, F in rs if len(el) > 10]; rows = curve(rs)
        fn = os.path.join(g.out, 'singal2024_cotton_%s_%s.csv' % (pat.lower(), d))
        with open(fn, 'w') as fh:
            fh.write('# source: Singal K. et al. (2024) Programming mechanics in knitted materials, stitch by stitch. Nat. Commun. 15, 2622; raw data github.com/sabetta/stitch-by-stitch (MIT), %s\n' % os.path.basename(p))
            fh.write('# sample: Halcyon 082L pearl cotton 3/2, machine knit (Taitexma), 31 x 31 stitches, %s, pulled along %s (Singal %s axis) to 30 N\n' % (pat, d, ax))
            fh.write('# method: scripts/tools/singal_benchmarks.py: runs 2..%d (run 1 = initialisation, discarded), secant nu = -eps_t/eps_l per frame, mean per eps_l bin of 0.02; run-wise linear-fit nu %s (mean %.3f)\n' % (len(rs) + 1, ' '.join('%.3f' % x for x in fits), np.mean(fits)))
            fh.write('# protocol: singal (preconditioned: axial from the clamp marks, transverse from the left / right pins, zero at the start of a counted run)\n')
            fh.write('eps_long,nu,force_N,nu_sd\n' + ''.join('%.3f,%.4f,%.3f,%.4f\n' % r for r in rows))
        print('%-28s fit nu %.3f, %d points to eps %.2f' % (os.path.basename(fn), np.mean(fits), len(rows), rows[-1][0] if rows else 0))


if __name__ == '__main__':
    main()
