"""Edge growth of a relaxed piece (loop size, relaxed / built; edge columns vs interior). Review tool, 2026-12-09.  python scripts/tools/measure_edges.py <run folder> ..."""
import sys, json, numpy as np
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'webui')); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import runview as rv, fabric_strain as fs
from pathlib import Path
for d in sys.argv[1:]:
    f = rv.fields(Path(d)); nc = len(f.courses)
    G0 = fs.loop_centres(f.X0, f.vid0, f.ncol); G1 = fs.loop_centres(f.Xr, f.vid0, f.ncol)
    # loop height (y-extent in its own course frame -> use 3D extent along local wale direction approx: distance head-to-feet) = max-min of the vertex distance to the course mean line
    def ext(curves):
        E = np.full((nc, f.ncol), np.nan)
        for i, (P, v) in enumerate(zip(curves, f.vid0)):
            for j in range(f.ncol):
                Q = P[v == j]
                if len(Q) > 2: E[i, j] = np.linalg.norm(Q.max(0) - Q.min(0))
        return E
    e0, e1 = ext(f.X0), ext(f.Xr); r = e1 / e0
    # wale spacing between neighbouring courses (centre distance) vs built
    sp = np.linalg.norm(G1[1:] - G1[:-1], axis=-1) / np.linalg.norm(G0[1:] - G0[:-1], axis=-1)
    print(d, '| courses', nc, 'loops/course', f.ncol)
    print('  loop size ratio per course (mean, min):', ' '.join('%.2f/%.2f' % (np.nanmean(x), np.nanmin(x)) for x in r))
    print('  course spacing ratio per gap (max):', ' '.join('%.2f' % np.nanmax(x) for x in sp))
    print('  edge columns loop size ratio (left, right):', np.nanmean(r[:, 0]).round(2), np.nanmean(r[:, -1]).round(2), ' interior', np.nanmean(r[:, 1:-1]).round(2))
