"""miura_seed.py - session 3 (14 Dec 2026), problem 1 STEP 1: a two-family (Miura) fold path for a shell-guided yarn fold, to compare its relaxed
energy with the one-way accordion under the SAME yarn model (no shell hold in the final relaxation: shell_fold FINAL_SHELL_W = 0).

The seed is a RIGID Miura-ori (Schenk & Guest 2013, PNAS 110, 3276): flat parallelogram facets between parallel zigzag crease lines, folded by
alternating translations W = (0, b cos psi, +-b sin psi); the zigzag keeps its segment length a and its sector angle (E . W = e . t), so every
facet is an isometry of the flat sheet (rest lengths unchanged by shell_fold.stage_factors, lambda = 1).
Crease lines = the CENTRE lines of the knit / purl chevron bands (both fold families follow the diagonal band boundaries).
The seed only picks the START; whether the Miura survives is decided by the free final relaxation.

    python docs/research/miura_seed.py --check
    python docs/research/miura_seed.py <fold folder built with --build-only> [--rows-per-col 1.25 --apex-x 6.5 --band 6 --centre-row 3 --cos-end 0.75 --flip]
writes <folder>/shell_path.npz (t, X, end_diff) in shell_fold.shell_path's format (the fold then follows this cached path) and miura_seed.json.
"""
import argparse, json, os, sys
import numpy as np


def zigzag(u, La, Ha, u0):
    """Flat zigzag offset g(u) (v units): triangle wave, kinks at u0 + k La, g(u0) = 0, g(u0 + La) = Ha."""
    p = np.mod(u - u0, 2*La); return np.where(p <= La, p, 2*La - p)*Ha/La


def fold_map(U, V, La, Ha, u0, b, v0, psi, flip=False):
    """Folded positions of flat points (U, V), rigid Miura at fold angle psi (0 = flat). Crease k: v = v0 + k b + g(u)."""
    a2 = La**2 + Ha**2; c = np.cos(psi); Ey = Ha/c
    if Ey**2 > a2 + 1e-12: raise ValueError('psi too large: the zigzag cannot open further (cos psi >= %.3f)' % (Ha/np.sqrt(a2)))
    Lx = np.sqrt(max(a2 - Ey**2, 0.0))
    p = np.mod(U - u0, 2*La); zx = u0 + (U - u0)*Lx/La; zy = np.where(p <= La, p, 2*La - p)*Ey/La          # folded zigzag, plane z = 0
    g = zigzag(U, La, Ha, u0); w = (V - v0 - g)/b; k = np.floor(w); s = w - k; h = b*np.sin(psi)*(-1.0 if flip else 1.0)
    odd = np.mod(k, 2) == 1
    Tz = np.where(odd, h, 0.0); Wz = np.where(odd, -h, h)          # crease k sits at z = h (k odd) or 0; facet k rises by +h (k even) or falls by h
    return np.stack([zx, v0 + zy + k*b*c + s*b*c, Tz + s*Wz], -1)


def self_check():
    """Facet isometry (grid edges inside one facet keep their length) and no tearing, for two fold angles and both signs."""
    La, Ha, b, u0, v0 = 6.0, 5.7, 4.56, 0.5, 2.0; U, V = np.meshgrid(np.linspace(0, 12, 97), np.linspace(-3, 9, 97))
    F = np.stack([U, V, 0*U], -1); kf = np.floor((V - v0 - zigzag(U, La, Ha, u0))/b); pk = np.floor((U - u0)/La)
    for psi in (0.3, 0.7):
        for flip in (False, True):
            X = fold_map(U, V, La, Ha, u0, b, v0, psi, flip)
            for ax in (0, 1):
                d = lambda A: np.linalg.norm(np.diff(A, axis=ax), axis=-1); same = (np.diff(kf, axis=ax) == 0) & (np.diff(pk, axis=ax) == 0)
                assert np.abs(d(F) - d(X))[same].max() < 1e-9, (psi, flip, ax)
                assert d(X).max() < 1.01*d(F).max() + 1e-9, 'tear'
    X = fold_map(U, V, La, Ha, u0, b, v0, 0.0); assert np.abs(X - F).max() < 1e-9, 'psi 0 must be flat'
    for kap in (0.4, 0.74):          # sheared laminate: area kept (det 1), no tearing, facets isometric to the SHEARED flat sheet
        Vs = V - kap*(zigzag(U, La, Ha, u0) - Ha/2); Fs = np.stack([U, Vs, 0*U], -1)
        X = fold_map(U, Vs, La, Ha*(1 - kap), u0, b, v0 + kap*Ha/2, 0.5)
        tri = lambda P: np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1])[..., 2]
        assert np.abs(tri(Fs) - tri(F)).max() < 1e-9, 'shear must keep area'
        for ax in (0, 1):
            d = lambda A: np.linalg.norm(np.diff(A, axis=ax), axis=-1); same = (np.diff(kf, axis=ax) == 0) & (np.diff(pk, axis=ax) == 0)
            assert np.abs(d(Fs) - d(X))[same].max() < 1e-9, ('sheared facet', kap, ax)
            assert d(X).max() < 1.01*d(Fs).max() + 1e-9, 'tear (sheared)'
    print('self-check OK (flat at psi 0, facet isometry, no tearing; sheared laminate keeps area)')


def main():
    a = argparse.ArgumentParser(); A = a.add_argument
    A('folder', nargs='?'); A('--rows-per-col', type=float, default=1.25); A('--apex-x', type=float, default=6.5); A('--band', type=float, default=6.0)
    A('--centre-row', type=float, default=3.0); A('--cos-end', type=float, default=0.75); A('--steps', type=int, default=15); A('--flip', action='store_true'); A('--check', action='store_true')
    A('--axis', choices=('course', 'wale'), default='course', help='course: the creases zigzag along the courses (x; Anas); wale: along the wales (y; Liu C12-W12). '
      'For wale give --kink (row of a kink where the band boundary is at its smallest column), --half (rows between kinks), --amp (columns the boundary moves '
      'between kinks); --band and --centre-row are then in COLUMNS')
    A('--kink', type=float, default=None); A('--half', type=float, default=None); A('--amp', type=float, default=None)          # wale axis: kink row, half period (rows), amplitude (columns)
    A('--shear-to-deg', type=float, default=None, help='session 3 (15 Dec): before folding, shear the flat sheet in-plane (simple shear along the crease-spacing direction, '
      'alternating with the zigzag legs = a compatible, area-keeping laminate; ramped in with the fold) until the legs make this angle with that direction. '
      'Liu 2010 Table 1 relaxed facet gamma 70.5 deg vs as-knit 36 deg (REPORT_NOTES 6.60). Default: no shear (the rigid seed of 6.52)')
    g = a.parse_args()
    if g.check or not g.folder: return self_check()
    sh = np.load(os.path.join(g.folder, 'shell.npz')); W, C, sub = float(sh['W']), float(sh['C']), int(sh['sub']); gy, gx = sh['X'].shape[:2]
    ii, jj = np.meshgrid(np.arange(gx), np.arange(gy)); U, V = ii*W/sub, jj*C/sub          # = shell_fold.flat_grid
    if g.axis == 'course':
        La = (g.apex_x - 0.5)*W; Ha = g.rows_per_col*(La/W)*C; u0 = 0.5*W; b = g.band*C; v0 = g.centre_row*C; uu, vv, sw = U, V, None
    else:          # zig along y: run the same map with the axes swapped (y <-> x), then swap the result back (a mirror, still an isometry)
        La = g.half*C; Ha = g.amp*W; u0 = g.kink*C; b = g.band*W; v0 = g.centre_row*W; uu, vv, sw = V, U, [1, 0, 2]
    kap_end = 0.0 if g.shear_to_deg is None else 1.0 - La/(Ha*np.tan(np.radians(g.shear_to_deg)))          # legs at atan(La / (Ha (1 - kap))) to the spacing direction
    if not 0.0 <= kap_end < 1.0: sys.exit('--shear-to-deg %.1f is not steeper than the as-knit legs (%.1f deg)' % (g.shear_to_deg, np.degrees(np.arctan(La/Ha))))

    def fm(p, kap):
        X = fold_map(uu, vv - kap*(zigzag(uu, La, Ha, u0) - Ha/2), La, Ha*(1 - kap), u0, b, v0 + kap*Ha/2, p, g.flip)
        return X if sw is None else X[..., sw]
    cs = np.linspace(1.0, g.cos_end, g.steps + 1); psis = np.arccos(cs); kaps = kap_end*np.linspace(0, 1, g.steps + 1)          # shear ramps in with the fold
    sheets = np.stack([fm(p, k) for p, k in zip(psis, kaps)])
    ts = np.linspace(0, 1, g.steps + 1); end = sheets[-1]; rx, ry = np.ptp(end[..., 0])/np.ptp(U), np.ptp(end[..., 1])/np.ptp(V)
    with open(os.path.join(g.folder, 'shell_path.npz'), 'wb') as fh: np.savez(fh, t=ts, X=sheets, end_diff=0.0)
    json.dump(dict(seed='rigid Miura (Schenk & Guest 2013)' + ('' if not kap_end else ' on an in-plane sheared laminate (legs to %.1f deg, shear dv/du %.3f)' % (g.shear_to_deg, kap_end*Ha/La)), axis=g.axis, shear_kappa=kap_end, La=La, Ha=Ha, u0=u0, b=b, v0=v0, cos_end=g.cos_end, flip=g.flip, plan_ratio_x=rx, plan_ratio_y=ry,
                   note='crease lines = knit/purl band centre lines (chevron); seed only, the final relaxation is free'), open(os.path.join(g.folder, 'miura_seed.json'), 'w'), indent=1)
    print('Miura path written: %d sheets, end plan ratios x %.3f / y %.3f, depth %.3f' % (len(ts), rx, ry, np.ptp(end[..., 2])))


if __name__ == '__main__': main()
