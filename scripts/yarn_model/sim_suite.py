"""sim_suite.py - what one Simulate press runs (K 2026-12-08): the fabric as part of an endless repeat, the fabric as a finite cut piece, and quick strain values and graphs for both.
  1. infinite  tile_sim.py on ONE repeat of the stitch matrix with periodic images (Sperl et al. 2022 Sec 7.1), the same straight yarn as the finite run (--ref-scale), no rest-shape reset,
               tile size free (zero mean in-plane stress); Poisson stretch 1, 3, 5 % along courses and wales. Output <folder>/infinite/: the tile repeated to the model's size for the
               viewer (relaxed_axis.csv, relaxed_tube.bin, meta.json) and per-vertex colours (colour_values.npz: loop length, fabric strain).
  2. finite    the finite command given with --finite (short_fold from the Simulate page; relax_job before 2026-12-09), free edges, into <folder> itself.
  3. strain    stretch_test.py on the finite result, wale then course, 2, 4, 6 % grip strain, 3 rounds x 300 iterations per step (a QUICK estimate: steps need not converge;
               the full test to rupture is stretch_test.py with its defaults), then stretch_report.py (maps, curve) into <folder>/strain/<direction>/.
A part that fails is recorded and the next one still runs. Progress: <folder>/suite.json.  Resume: --resume skips the parts already done and resumes the finite command.
Usage: python sim_suite.py --folder <result> --finite '<json list: the finite command>' [--ref-scale 0] [--E 1122.5] [--resume]"""
import argparse, json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fabric_strain as fs
import yarn_defaults as YD

PARTS = ('infinite', 'finite', 'strain')
QUICK = ['--step', '0.02', '--fine-step', '0.02', '--max-strain', '0.06', '--settle', '3', '--settle-tries', '1', '--rounds', '3', '--maxiter', '300']          # numerical choices for a short run
TILE_STRAINS = '0.01,0.03,0.05'

def save(folder, rec):
    p = os.path.join(folder, 'suite.json'); json.dump(rec, open(p + '.tmp', 'w'), indent=1); os.replace(p + '.tmp', p)

def run(cmd, log):
    with open(log, 'a') as f: f.write('$ %s\n' % ' '.join(cmd)); f.flush(); return subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=HERE)

def infinite_view(folder, out):
    """The relaxed tile repeated tiles x tiles times (the model's size), with per-vertex loop length and fabric strain, written as a result-like folder for the viewer.
    Each tile course is a CLOSED loop (its last vertex joins the first vertex of the next copy, tile_sim.topology), so a row is drawn as ONE yarn through all copies, closed at the end
    (drawing the copies apart left a gap at every seam, K 2026-12-08). The tile course starts where its 3 x 3 cut began, a quarter stitch into a loop: it is turned to start at the next
    loop boundary (x = k W) and moved to the baseline's origin, so the view lines up with the baseline."""
    meta = json.load(open(os.path.join(folder, 'meta.json'))); M, W, C, R, nt = meta['matrix'], meta['W'], meta['C'], meta['R'], int(meta.get('tiles') or 1)
    z = np.load(os.path.join(out, 'tile_state.npz')); X, B, off, Lx, Ly, q = z['X'], z['X_built'], z['off'], float(z['Lx']), float(z['Ly']), z['q']
    nyt, nxt = len(off) - 1, len(M[0]); ncol = nxt * nt; sx, sy = 1 + q[0], 1 + q[1]
    turned = []
    for k in range(nyt):
        P, Q = X[off[k]:off[k + 1]], B[off[k]:off[k + 1]]
        xb = np.ceil(Q[0, 0] / W - 1e-9) * W; i = int(np.argmax(np.maximum.accumulate(Q[:, 0]) >= xb))          # first vertex at the next loop boundary
        Q2 = np.vstack([Q[i:], Q[:i] + [Lx, 0, 0]]); P2 = np.vstack([P[i:], P[:i] + [Lx * sx, 0, 0]])
        y0 = np.floor(Q[:, 1].min() / C + 0.5) * C - k * C          # the build's row offset of this tile (rows ny..2ny-1 of the 3 x 3 cut)
        turned.append((P2 - [xb * sx, y0 * sy, 0.0], Q2 - [xb, y0, 0.0]))
    rows_X, rows_B, ids = [], [], []          # one polyline per row (course of the whole fabric), all copies along x joined
    for b in range(nt):
        for k in range(nyt):
            P, Q = turned[k]
            PX = np.vstack([P + [a * Lx * sx, b * Ly * sy, 0.0] for a in range(nt)] + [P[:1] + [nt * Lx * sx, b * Ly * sy, 0.0]])          # closed: the first vertex of the next copy
            QB = np.vstack([Q + [a * Lx, b * Ly, 0.0] for a in range(nt)] + [Q[:1] + [nt * Lx, b * Ly, 0.0]])
            rows_X.append(PX); rows_B.append(QB); ids.append(np.clip(np.floor(np.maximum.accumulate(QB[:, 0]) / W + 1e-9).astype(int), 0, ncol - 1))
    G0, G1 = fs.loop_centres(rows_B, ids, ncol), fs.loop_centres(rows_X, ids, ncol)
    area = fs.grid_strain(G0, G1)[2]
    def arcs(L):          # yarn length per loop: each segment to the loop of its first vertex
        A = np.zeros((len(L), ncol))
        for r, (P, v) in enumerate(zip(L, ids)): np.add.at(A[r], v[:-1], np.linalg.norm(np.diff(P, axis=0), axis=1))
        return A
    A0, A1 = arcs(rows_B), arcs(rows_X); loop = np.where(A0 > 0, A1 / np.where(A0 > 0, A0, 1.0), 1.0)          # each loop against its own as-built length
    np.savez(os.path.join(out, 'colour_values.npz'), loop=fs.per_vertex(loop, ids), fabric=fs.per_vertex(area, ids))
    np.savetxt(os.path.join(out, 'relaxed_axis.csv'), np.vstack([np.c_[np.full(len(P), c), P] for c, P in enumerate(rows_X)]), delimiter=',', header='course,x,y,z', comments='', fmt=['%d', '%.6f', '%.6f', '%.6f'])
    json.dump(dict(R=R, W=W, C=C, matrix=M, tiles=nt, name='infinite repeat of %s' % (meta.get('name') or os.path.basename(folder)), tile_size_change=[float(q[0]), float(q[1])]), open(os.path.join(out, 'meta.json'), 'w'), indent=1)
    import build_knit as bk
    bk.write_obj(os.path.join(out, 'relaxed_tube.obj'), rows_X, R, 8, 'infinite repeat (periodic tile)')

def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0]); a.add_argument('--folder', required=True); a.add_argument('--finite', required=True, help='JSON list: the finite command')
    a.add_argument('--ref-scale', type=float, default=0.0, help='stress-free yarn curvature, as the finite run (0 = straight yarn)'); a.add_argument('--E', type=float, default=YD.STANDARD['E']); a.add_argument('--mu', type=float, default=None); a.add_argument('--bend-scale', type=float, default=None); a.add_argument('--resume', action='store_true')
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
                  '--do', 'rest,poisson', '--strain', TILE_STRAINS, '--max-verts', '40000'] + (['--bend-scale', repr(g.bend_scale)] if g.bend_scale else []), os.path.join(out, 'tile.log'))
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
            rc = run([py, '-u', os.path.join(HERE, 'stretch_test.py'), '--src', d, '--out', out, '--direction', dr, '--ref-scale', repr(g.ref_scale), '--E', repr(g.E)] + (['--mu', repr(g.mu)] if g.mu is not None else []) + (['--bend-scale', repr(g.bend_scale)] if g.bend_scale else []) + QUICK, os.path.join(d, 'strain', dr + '.log'))
            if rc: bad.append('%s exit %s' % (dr, rc)); continue
            run([py, os.path.join(HERE, 'stretch_report.py'), out, '--measured', ''], os.path.join(d, 'strain', dr + '.log'))
        if bad: raise RuntimeError('; '.join(bad))
    part('infinite', infinite); part('finite', finite); part('strain', strain)
    rec['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save(d, rec)
    sys.exit(0 if all(p.get('state') == 'done' for p in rec['parts'].values()) else 1)

if __name__ == '__main__':
    main()
