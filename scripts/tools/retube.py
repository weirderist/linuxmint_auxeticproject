#!/usr/bin/env python3
"""retube.py - redraw the relaxed tube mesh (relaxed_tube.bin / .obj, what the Simulator page shows) of finished results WITH the soft layer pressed at
contacts (2026-12-13, K: the soft layer between the stiff core ~0.7 R and the free radius was not visible in any model). The yarn positions are not
touched: the mesh is rebuilt from relaxed_axis.csv with build_knit.write_obj(..., flatten_core=core), core = yarn_defaults.core_ratio(meta) x R
(Neckar builds) or --core x R. Usage: python retube.py <result folder> [...] [--core 0.69]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(S, 'yarn_model'))
import numpy as np
import build_knit as bk, yarn_defaults as YD

def retube(folder, core=None, sides=16):
    ax = os.path.join(folder, 'relaxed_axis.csv'); mp = os.path.join(folder, 'meta.json')
    if not (os.path.isfile(ax) and os.path.isfile(mp)): return None
    meta = json.load(open(mp)); R = float(meta['R']); c = core if core else YD.core_ratio(meta)
    if not c: return None
    A = np.loadtxt(ax, delimiter=',', skiprows=1)
    curves = [A[A[:, 0] == k][:, 1:] for k in np.unique(A[:, 0])]
    tf = os.path.join(folder, 'relaxed_turns.csv')          # the edge yarns of closed edges, drawn too (as shell_fold does)
    if os.path.isfile(tf): B = np.loadtxt(tf, delimiter=',', skiprows=1); curves += [B[B[:, 0] == k][:, 1:4] for k in np.unique(B[:, 0])]
    nv, nf = bk.write_obj(os.path.join(folder, 'relaxed_tube.obj'), curves, R, sides, 'relaxed state of %s, soft layer pressed at contacts down to the core %.3f R' % (os.path.basename(os.path.abspath(folder)), c), flatten_core=c*R)
    return nv, nf, c

if __name__ == '__main__':
    a = sys.argv[1:]; core = float(a[a.index('--core') + 1]) if '--core' in a else None
    for f in [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] != '--core')]:
        r = retube(f, core); print('%s: %s' % (f, 'skipped (no relaxed_axis.csv / meta.json / core)' if r is None else '%d vertices, %d triangles, core %.3f R' % r), flush=True)
