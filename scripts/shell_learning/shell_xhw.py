#!/usr/bin/env python3
"""shell_xhw.py - cross-hardware check (task 55): re-run finished runs with the campaign's FROZEN shell_run.py on this CPU, outside campaigns/, and compare.
    python shell_xhw.py <campaign dir> <out dir> RUN_ID [RUN_ID ...]
Reads the campaign only (-B: no __pycache__ is written into its code folder). Writes <out>/<id>/ and <out>/xhw.json."""
import json, os, shutil, subprocess, sys, time
import numpy as np


def rigid_distance(A, B):
    """(max, rms) vertex distance after the best rotation + translation of B onto A (Kabsch, no reflection)."""
    A = np.asarray(A, float).reshape(-1, 3); B = np.asarray(B, float).reshape(-1, 3)
    a, b = A - A.mean(0), B - B.mean(0); U, _, Vt = np.linalg.svd(b.T @ a); U[:, -1] *= np.sign(np.linalg.det(U @ Vt))
    d = np.linalg.norm(b @ U @ Vt - a, axis=1); return float(d.max()), float(np.sqrt((d ** 2).mean()))


def compare(ref, new):
    mr, mn = (json.load(open(os.path.join(p, 'metrics.json'))) for p in (ref, new)); rel, other = {}, {}
    for k, v in mr.items():
        if k == 'solver_seconds': continue
        w = mn.get(k)
        if isinstance(v, float) and isinstance(w, float): rel[k] = abs(v - w) / max(abs(v), abs(w), 1e-12)
        elif v != w: other[k] = [v, w]
    mx, rms = rigid_distance(np.load(os.path.join(ref, 'shell.npz'))['X'], np.load(os.path.join(new, 'shell.npz'))['X'])
    return dict(max_vertex_mm=mx, rms_vertex_mm=rms, max_relative_difference=max(rel.values()), relative=rel, non_float_mismatch=other,
                U_final=[mr['U_final'], mn['U_final']], fold={k: [mr.get(k), mn.get(k)] for k in mr if k.startswith('fold')})


if __name__ == '__main__':
    camp, out, ids = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
    if 'campaigns' in out.split(os.sep): sys.exit('the output folder must be outside campaigns/')
    res = []
    for rid in ids:
        ref, new = os.path.join(camp, 'runs', rid), os.path.join(out, rid); os.makedirs(new, exist_ok=False); t0 = time.time()
        shutil.copy(os.path.join(ref, 'settings.json'), new)
        with open(os.path.join(new, 'shell.log'), 'w') as f:
            subprocess.run([sys.executable, '-B', '-u', os.path.join(camp, 'code', 'shell_run.py'), '--settings', os.path.join(new, 'settings.json'), '--out', new], stdout=f, stderr=subprocess.STDOUT, check=True)
        r = dict(run=rid, cpu_wall_s=round(time.time() - t0, 1), **compare(ref, new)); res.append(r)
        r['matches_manifest'] = json.load(open(os.path.join(new, 'provenance.json')))['matches_manifest']
        json.dump(res, open(os.path.join(out, 'xhw.json'), 'w'), indent=1)
        print(rid, 'max %.3g mm, rms %.3g mm, rel %.3g, mismatches %s' % (r['max_vertex_mm'], r['rms_vertex_mm'], r['max_relative_difference'], r['non_float_mismatch']), flush=True)
