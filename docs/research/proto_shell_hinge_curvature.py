# PROTOTYPE (not project code): shell guide with natural curvature concentrated at knit/purl boundaries ("hinges").
# usage: shell_hinge.py <settings.json> <out dir> <alpha>   alpha = curvature share kept inside one-type regions (1 = the normal shell)
import sys, os, json, numpy as np
sys.path[:0] = [r'D:/auxetic_project/scripts/' + p for p in ('shell_model', 'campaigns', 'yarn_model', 'shell_derived_target')]
import shell_sim as ss
settings, out, alpha = sys.argv[1], sys.argv[2], float(sys.argv[3])
orig = ss.build
def build(M, W, C, sub=1, ntile=(1, 1)):
    X0, tri, hin, sg, (nx, ny) = orig(M, W, C, sub, ntile)
    T = np.tile(np.array(M), (ntile[1], ntile[0]))
    bd = np.zeros_like(T, bool)
    bd[:, 1:] |= T[:, 1:] != T[:, :-1]; bd[:, :-1] |= T[:, 1:] != T[:, :-1]; bd[1:, :] |= T[1:] != T[:-1]; bd[:-1, :] |= T[1:] != T[:-1]
    c = X0[tri].mean(1); ci = np.clip((c[:, 0]/W).astype(int), 0, T.shape[1] - 1); cj = np.clip((c[:, 1]/C).astype(int), 0, T.shape[0] - 1)
    w = np.where(bd[cj, ci], 1.0, alpha); print('hinge prototype: %.0f %% of triangles in boundary cells, alpha %.2f' % (100*bd[cj, ci].mean(), alpha), flush=True)
    return X0, tri, hin, np.asarray(sg, float)*w, (nx, ny)
ss.build = build
import shell_run
sys.argv = ['shell_run.py', '--settings', settings, '--out', out]; shell_run.main()
