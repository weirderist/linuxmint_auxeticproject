#!/usr/bin/env python3
"""boundary_drive.py (claude2 sandbox, 2026-12-13) - how much of the shell's natural curvature can drive a crease ALONG each knit/purl boundary.

Shell model (shell_sim.py, Niu, Dion & Kamien PNAS 2025): every stitch has the axis-aligned natural curvature kappa0 = s (kx, ky, 0), s = +1 knit / -1 purl
(the shell's default: kx = -k, ky = +k, isotropic bending stiffness with Poisson's ratio 0.4).
Bending energy density 1/2 (kappa - kappa0)^T D (kappa - kappa0), orthotropic D: D11 (bending along the courses), D22 (along the wales), D12, D66 (twist).
A crease along a boundary with in-plane unit normal n = (cos a, sin a) has curvature theta delta (cos^2 a, sin^2 a, cos a sin a); its linear drive is the
jump across the boundary of the natural moment M0 = D kappa0 projected on n n:
    jump(a) = 2 |M0x cos^2 a + M0y sin^2 a|,   M0x = D11 kx + D12 ky,   M0y = D12 kx + D22 ky   (D66 does not enter: kappa0 has no twist).
Reported: relative drive r(a) = |M0x cos^2 a + M0y sin^2 a| / max(|M0x|, |M0y|)  (1 = as strong as the best axis-aligned boundary, 0 = no drive).
With the shell's defaults r(a) = |cos 2a| (zero at a = 45 deg in mm). In general r = 0 at tan^2 a* = -M0x / M0y (only when M0x, M0y have opposite signs),
so the zero-drive angle depends on the curvature ratio ky/kx AND the stiffness ratios: a stiffness- or curl-anisotropic fabric moves it off 45 deg.
Per pattern: the boundary-length-weighted mean of r and the share with r < 0.5. Pure geometry, no solver. Boundary normal = gradient of the +1/-1 stitch
field smoothed over `sigma` cells (as shell_sim.orient_angles). `margin` > 0 drops boundary cells within that many cells of the piece's outer border,
whose gradient is biased by the 'nearest' padding (default 0 = all boundary cells).
Usage: python boundary_drive.py settings.json [...] [--kx -1 --ky 1 --d22 1 --d12 0.4 --margin 0]   (D11 = 1; shell settings files with 'matrix', 'wpi', 'cpi')
"""
import argparse, json
import numpy as np
from scipy.ndimage import gaussian_filter


def moments(kx=-1.0, ky=1.0, D11=1.0, D22=1.0, D12=0.4):
    return D11*kx + D12*ky, D12*kx + D22*ky


def rel_drive(a, kx=-1.0, ky=1.0, D11=1.0, D22=1.0, D12=0.4):
    """r(a) for boundary-normal angle(s) a (radians from the course axis, in mm)."""
    Mx, My = moments(kx, ky, D11, D22, D12)
    return np.abs(Mx*np.cos(a)**2 + My*np.sin(a)**2)/max(abs(Mx), abs(My))


def zero_angle_deg(kx=-1.0, ky=1.0, D11=1.0, D22=1.0, D12=0.4):
    """Boundary-normal angle with no crease drive (degrees from the courses), None if the drive never vanishes (M0x, M0y of the same sign)."""
    Mx, My = moments(kx, ky, D11, D22, D12)
    return None if Mx*My >= 0 else float(np.degrees(np.arctan(np.sqrt(-Mx/My))))


def drive(M, W, C, tiles=1, sigma=1.0, kx=-1.0, ky=1.0, D11=1.0, D22=1.0, D12=0.4, margin=0):
    T = np.tile(np.array(M), (tiles, tiles)); F = np.where(T == 1, 1.0, -1.0)
    edge = np.zeros(T.shape, bool)                                    # cells next to a knit/purl transition (4-neighbour)
    edge[:, :-1] |= T[:, :-1] != T[:, 1:]; edge[:, 1:] |= T[:, :-1] != T[:, 1:]
    edge[:-1, :] |= T[:-1, :] != T[1:, :]; edge[1:, :] |= T[:-1, :] != T[1:, :]
    if margin > 0: edge[:margin, :] = edge[-margin:, :] = edge[:, :margin] = edge[:, -margin:] = False   # drop border cells (padding-biased gradient)
    Fs = gaussian_filter(F, sigma, mode='wrap' if tiles > 1 else 'nearest')
    gy, gx = np.gradient(Fs); gx = gx / W; gy = gy / C                   # per mm (rows = courses along y, columns = wales along x)
    mag = np.hypot(gx, gy); a = np.arctan2(gy, gx); r = rel_drive(a, kx, ky, D11, D22, D12)
    w = mag * edge                                                     # weight: boundary cells, by gradient strength
    if w.sum() == 0: return dict(boundary_cells=0)
    return dict(boundary_cells=int(edge.sum()), mean_abs_cos2a=float((r * w).sum() / w.sum()),          # key name kept: with the defaults r = |cos 2a|
                share_weak=float(((r < 0.5) * w).sum() / w.sum()),
                median_normal_angle_deg=float(np.degrees(np.median(np.abs(np.arctan2(np.abs(gy[edge]), np.abs(gx[edge])))))))


def main():
    p = argparse.ArgumentParser(); p.add_argument('settings', nargs='+')
    p.add_argument('--kx', type=float, default=-1.0); p.add_argument('--ky', type=float, default=1.0)
    p.add_argument('--d22', type=float, default=1.0); p.add_argument('--d12', type=float, default=0.4)
    p.add_argument('--margin', type=int, default=0); g = p.parse_args()
    za = zero_angle_deg(g.kx, g.ky, 1.0, g.d22, g.d12)
    print('kx %g ky %g D11 1 D22 %g D12 %g: zero-drive boundary-normal angle %s' % (g.kx, g.ky, g.d22, g.d12, 'none' if za is None else '%.1f deg' % za))
    for path in g.settings:
        s = json.load(open(path)); W, C = 25.4 / s['wpi'], 25.4 / s['cpi']
        r = drive(s['matrix'], W, C, 1, 1.0, g.kx, g.ky, 1.0, g.d22, g.d12, g.margin)
        print('%-28s %3d x %3d stitches  W %.3f C %.3f mm  ' % (path.replace('\\', '/').split('/')[-1], len(s['matrix'][0]), len(s['matrix']), W, C)
              + '  '.join('%s %s' % (k, ('%.3f' % v) if isinstance(v, float) else v) for k, v in r.items()))


if __name__ == '__main__':
    main()
