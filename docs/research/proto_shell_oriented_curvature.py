# PROTOTYPE (not project code), 2026-12-13: each cell's natural-curvature saddle (Niu: kx = -k, ky = +k for digit 1) ROTATED so that its 'x' axis is
# the normal of the nearby knit/purl boundary (direction of the gradient of the smoothed stitch-type field); cells away from boundaries keep x / y.
# usage: shell_oriented.py <settings.json> <out dir> <sigma in cells>
import sys, numpy as np
sys.path[:0] = [r'D:/auxetic_project/scripts/' + p for p in ('shell_model', 'campaigns', 'yarn_model', 'shell_derived_target')]
import shell_sim as ss
from scipy.ndimage import gaussian_filter
settings, out, sigma = sys.argv[1], sys.argv[2], float(sys.argv[3])
ROT = {}
orig = ss.build
def build(M, W, C, sub=1, ntile=(1, 1)):
    X0, tri, hin, sg, (nx, ny) = orig(M, W, C, sub, ntile)
    T = np.tile(np.array(M), (ntile[1], ntile[0])).astype(float); F = gaussian_filter(np.where(T == 1, 1.0, -1.0), sigma, mode='nearest')
    gy, gx = np.gradient(F); gx = gx/W; gy = gy/C; mag = np.hypot(gx, gy)
    c = X0[tri].mean(1); ci = np.clip((c[:, 0]/W).astype(int), 0, T.shape[1] - 1); cj = np.clip((c[:, 1]/C).astype(int), 0, T.shape[0] - 1)
    th = np.arctan2(gy[cj, ci], gx[cj, ci]); near = mag[cj, ci] > 0.15*mag.max(); th[~near] = 0.0
    ROT['th'] = th; print('oriented prototype: %.0f %% of triangles near a boundary; boundary-normal angles (deg) median |.| %.0f' % (100*near.mean(), np.degrees(np.median(np.abs(th[near])))), flush=True)
    return X0, tri, hin, sg, (nx, ny)
def rest_tensor(tri, sg, kx, ky, scale=1.0):
    th = ROT['th']; c, s = np.cos(th), np.sin(th); R = np.stack([np.stack([c, -s], -1), np.stack([s, c], -1)], -2)          # t x 2 x 2
    D = np.diag([kx, ky]); return scale*np.asarray(sg, float)[:, None, None]*np.einsum('tab,bc,tdc->tad', R, D, R)
ss.build = build; ss.rest_tensor = rest_tensor
import shell_run
sys.argv = ['shell_run.py', '--settings', settings, '--out', out]; shell_run.main()
