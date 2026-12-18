"""Height maps (plane removed) of the shell guide (shell.npz X) and of the relaxed yarn (relaxed_axis.csv), seen along the best-fit normal."""
import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def basis(P):
    c = P.mean(0); _, _, Vt = np.linalg.svd(P - c, full_matrices=False); return c, Vt
out = sys.argv[1]; runs = sys.argv[2:]
fig, axs = plt.subplots(2, len(runs), figsize=(4.2*len(runs), 8), squeeze=False)
for j, d in enumerate(runs):
    for i, (lab, P) in enumerate((('shell', np.load(os.path.join(d, 'shell.npz'))['X'].reshape(-1, 3)), ('yarn', np.loadtxt(os.path.join(d, 'relaxed_axis.csv'), delimiter=',', skiprows=1)[:, 1:4]))):
        c, V = basis(P); Y = (P - c) @ V.T; ax = axs[i, j]
        s = ax.scatter(Y[:, 0], Y[:, 1], c=Y[:, 2], s=3 if lab == 'yarn' else 8, cmap='RdBu_r', vmin=-np.percentile(abs(Y[:, 2]), 98), vmax=np.percentile(abs(Y[:, 2]), 98))
        ax.set_aspect('equal'); ax.set_title('%s\n%s (height range %.1f mm)' % (os.path.basename(d), lab, np.ptp(Y[:, 2])), fontsize=8); fig.colorbar(s, ax=ax, shrink=0.6)
fig.savefig(out, dpi=80, bbox_inches='tight')
