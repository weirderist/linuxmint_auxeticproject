"""sim_suite.py - what one Simulate press runs (K 2026-12-08): the fabric as part of an endless repeat, the fabric as a finite cut piece, and quick strain values and graphs for both.
  1. infinite  tile_sim.py on ONE repeat of the stitch matrix with periodic images (Sperl et al. 2022 Sec 7.1), the same straight yarn as the finite run (--ref-scale), no rest-shape reset,
               tile size free (zero mean in-plane stress); Poisson stretch 1, 3, 5 % along courses and wales. Output <folder>/infinite/: the tile repeated to the model's size for the
               viewer (relaxed_axis.csv, relaxed_tube.bin, meta.json) and per-vertex colours (colour_values.npz: loop length, fabric strain).
  2. finite    the finite command given with --finite (relax_job, or short_fold for Short simulate), free edges, into <folder> itself.
  3. strain    stretch_test.py on the finite result, wale then course, 2, 4, 6 % grip strain, 3 rounds x 300 iterations per step (a QUICK estimate: steps need not converge;
               the full test to rupture is stretch_test.py with its defaults), then stretch_report.py (maps, curve) into <folder>/strain/<direction>/.
A part that fails is recorded and the next one still runs. Progress: <folder>/suite.json.  Resume: --resume skips the parts already done and resumes the finite command.
Usage: python sim_suite.py --folder <result> --finite '<json list: the finite command>' [--ref-scale 0] [--E 500] [--resume]"""
import argparse, json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fabric_strain as fs

PARTS = ('infinite', 'finite', 'strain')
QUICK = ['--step', '0.02', '--fine-step', '0.02', '--max-strain', '0.06', '--settle', '3', '--settle-tries', '1', '--rounds', '3', '--maxiter', '300']          # numerical choices for a short run
TILE_STRAINS = '0.01,0.03,0.05'

def save(folder, rec):
    p = os.path.join(folder, 'suite.json'); json.dump(rec, open(p + '.tmp', 'w'), indent=1); os.replace(p + '.tmp', p)

def run(cmd, log):
    with open(log, 'a') as f: f.write('$ %s\n' % ' '.join(cmd)); f.flush(); return subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=HERE)

def infinite_view(folder, out):
    """The relaxed tile repeated tiles x tiles times (the model's size), with per-vertex loop length and fabric strain, written as a result-like folder for the viewer."""
    meta = json.load(open(os.path.join(folder, 'meta.json'))); M, W, R, nt = meta['matrix'], meta['W'], meta['R'], int(meta.get('tiles') or 1)
    z = np.load(os.path.join(out, 'tile_state.npz')); X, B, off, Lx, Ly, q = z['X'], z['X_built'], z['off'], float(z['Lx']), float(z['Ly']), z['q']
    nyt, nxt = len(off) - 1, len(M[0]); ncol = nxt * nt
    rows_X, rows_B, ids = [], [], []          # one entry per (row, copy along x): the display polylines; a row = one course of the whole repeat
    for b in range(nt):
        for k in range(nyt):
            for a in range(nt):
                P, Q = X[off[k]:off[k + 1]], B[off[k]:off[k + 1]]
                rows_X.append(P + [a * Lx * (1 + q[0]), b * Ly * (1 + q[1]), 0.0]); rows_B.append(Q + [a * Lx, b * Ly, 0.0])
                xr = np.maximum.accumulate(Q[:, 0]) - Q[0, 0]          # yarn progress along x from the course start (the tile course starts wherever its 3 x 3 cut begins, mid-loop)
                ids.append(a * nxt + np.clip(np.floor(xr / W).astype(int), 0, nxt - 1))          # one loop per W of progress: a leaning leg stays with its loop
    row = lambda L: [np.vstack(L[r * nt:(r + 1) * nt]) for r in range(nt * nyt)]          # copies joined per row for the loop grid
    rid = [np.concatenate(ids[r * nt:(r + 1) * nt]) for r in range(nt * nyt)]
    G0, G1 = fs.loop_centres(row(rows_B), rid, ncol), fs.loop_centres(row(rows_X), rid, ncol)
    area = fs.grid_strain(G0, G1)[2]
    def arcs(L):          # yarn length per loop: each segment to the loop of its first vertex
        A = np.zeros((nt * nyt, ncol))
        for r, (P, v) in enumerate(zip(row(L), rid)):
            seg = np.linalg.norm(np.diff(P, axis=0), axis=1); seg[np.abs(np.diff(v)) > 1] = 0.0          # no segment across a copy seam
            np.add.at(A[r], v[:-1], seg)
        return A
    A0, A1 = arcs(rows_B), arcs(rows_X); loop = np.where(A0 > 0, A1 / np.where(A0 > 0, A0, 1.0), 1.0)          # each loop against its own as-built length (the last loop of a row has no closing segment in either)
    np.savez(os.path.join(out, 'colour_values.npz'), loop=fs.per_vertex(loop, ids_by_poly(ids, nt)), fabric=fs.per_vertex(area, ids_by_poly(ids, nt)))
    np.savetxt(os.path.join(out, 'relaxed_axis.csv'), np.vstack([np.c_[np.full(len(P), c), P] for c, P in enumerate(rows_X)]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    json.dump(dict(R=R, W=W, C=meta['C'], matrix=M, tiles=nt, name='infinite repeat of %s' % (meta.get('name') or os.path.basename(folder)), tile_size_change=[float(q[0]), float(q[1])]), open(os.path.join(out, 'meta.json'), 'w'), indent=1)
    import build_knit as bk
    bk.write_obj(os.path.join(out, 'relaxed_tube.obj'), rows_X, R, 8, 'infinite repeat (periodic tile)')

def ids_by_poly(ids, nt):
    """per_vertex wants one id array per grid row in file order; the file holds the polylines (row, copy) in order, so a row's ids are its copies' ids one after the other."""
    return [np.concatenate(ids[r * nt:(r + 1) * nt]) for r in range(len(ids) // nt)]

def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0]); a.add_argument('--folder', required=True); a.add_argument('--finite', required=True, help='JSON list: the finite command')
    a.add_argument('--ref-scale', type=float, default=0.0, help='stress-free yarn curvature, as the finite run (0 = straight yarn)'); a.add_argument('--E', type=float, default=500.0); a.add_argument('--resume', action='store_true')
    g = a.parse_args(); d = os.path.abspath(g.folder); fin = json.loads(g.finite); py = sys.executable
    old = json.load(open(os.path.join(d, 'suite.json'))) if g.resume and os.path.exists(os.path.join(d, 'suite.json')) else None
    rec = old or dict(started=time.strftime('%Y-%m-%dT%H:%M:%S'), parts={p: dict(state='waiting') for p in PARTS}, quick_stretch=QUICK, tile_strains=TILE_STRAINS)
    def part(name, fn):
        if rec['parts'][name].get('state') == 'done': print('suite: %s already done' % name, flush=True); return
        rec['parts'][name] = dict(state='running', t0=time.time()); save(d, rec); print('suite: %s' % name, flush=True)
        try: note = fn(); st = 'done'
        except Exception as e: note, st = str(e), 'failed'
        rec['parts'][name].update(state=st, t1=time.time(), note=note); save(d, rec); print('suite: %s %s %s' % (name, st, note or ''), flush=True)

    def infinite():
        out = os.path.join(d, 'infinite'); os.makedirs(out, exist_ok=True)
        rc = run([py, '-u', os.path.join(HERE, 'tile_sim.py'), '--folder', d, '--out', out, '--E', repr(g.E), '--ref-scale', repr(g.ref_scale), '--reset', '0', '--rounds', '3', '--free-size',
                  '--do', 'rest,poisson', '--strain', TILE_STRAINS, '--max-verts', '40000'], os.path.join(out, 'tile.log'))
        if rc: raise RuntimeError('tile_sim exit %s (see infinite/tile.log)' % rc)
        infinite_view(d, out)
    def finite():
        cmd = list(fin)
        if g.resume:
            if '--job' in cmd: i = cmd.index('--job') + 2; cmd[i] += ' --resume'          # Kaggle: inside the job's own arguments (as webui/main.py _launch)
            else: cmd.append('--resume')
        rc = subprocess.call(cmd, cwd=os.path.dirname(HERE))
        if rc and not os.path.exists(os.path.join(d, 'relaxed_axis.csv')): raise RuntimeError('finite run exit %s, no relaxed fabric' % rc)
        return 'exit %s' % rc if rc else None          # relax_job exits 2 when the last solve hit its iteration limit: the fabric is still there
    def strain():
        if not os.path.exists(os.path.join(d, 'relaxed_axis.csv')): raise RuntimeError('no relaxed finite fabric to stretch')
        bad = []
        for dr in ('wale', 'course'):
            out = os.path.join(d, 'strain', dr)
            if os.path.exists(os.path.join(out, 'stretch_summary.json')) and not g.resume: bad.append('%s: an earlier test is in the folder' % dr); continue
            if os.path.exists(os.path.join(out, 'stretch_curve.csv')): continue          # resumed: this direction finished
            os.makedirs(os.path.dirname(out), exist_ok=True)
            rc = run([py, '-u', os.path.join(HERE, 'stretch_test.py'), '--src', d, '--out', out, '--direction', dr, '--ref-scale', repr(g.ref_scale)] + QUICK, os.path.join(d, 'strain', dr + '.log'))
            if rc: bad.append('%s exit %s' % (dr, rc)); continue
            run([py, os.path.join(HERE, 'stretch_report.py'), out, '--measured', ''], os.path.join(d, 'strain', dr + '.log'))
        if bad: raise RuntimeError('; '.join(bad))
    part('infinite', infinite); part('finite', finite); part('strain', strain)
    rec['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save(d, rec)
    sys.exit(0 if all(p.get('state') == 'done' for p in rec['parts'].values()) else 1)

if __name__ == '__main__':
    main()
