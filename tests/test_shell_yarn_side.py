"""relax_job.YARN_SIDE (2026-12-08): a shell sheet whose top/bottom rows lift to +z (the shell's digit-1 curl) moves the yarn there to -z, the side its loop legs (technical face) are on,
and the frame normal of a flat sheet stays +z. Run: python tests/test_shell_yarn_side.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import relax_job as rj

gy, gx, W, C, sub = 11, 9, 1.0, 1.0, 1; jj, ii = np.mgrid[0:gy, 0:gx].astype(float)
X = np.stack([ii, jj, 0.05*(jj - 5)**2], -1)                                      # bent along y, edges up (+z)
sh = dict(X=X, W=W, C=C, sub=sub, nx=gx - 1, ny=gy - 1)
U, N = rj.shell_field(sh); P = np.array([[4.0, 0.0, 0.0], [4.0, 5.0, 0.0], [4.0, 10.0, 0.0]]); T = rj.shell_targets(sh, U, N, P)
assert T[0, 2] < -1 and T[2, 2] < -1 and abs(T[1, 2]) < 1e-9, T
t1, t2, Nf = rj.shell_frames(dict(sh, X=np.stack([ii, jj, 0*ii], -1))); assert np.allclose(Nf[..., 2], 1.0)
print('ALL OK')
