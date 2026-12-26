"""sim_suite.py - what one Simulate press runs (K 2026-12-08; reworked 2026-12-12 to K's target pipeline, task 77): the fabric as a FINITE cut piece, then the
stretch test to the first yarn break along the wales and along the courses (Poisson's ratio, longitudinal and transverse strain from 0 to the force at break).
  1. finite    the finite command given with --finite (short_fold from the Simulate page; relax_job before 2026-12-09), free edges, into <folder> itself.
  2. strain    stretch_test.py on the finite result, wale then course, to the first yarn break (production pull, S6 2026-12-17: pn, selvedge ties, 100 rounds, Neckar contact, grip 2;
               step 0 settle at stretch_test's defaults), then stretch_report.py (graphs against force, Poisson curve, strain maps) into <folder>/strain/<direction>/.
The endless-repeat part (tile_sim.py, 'infinite') is NOT run any more: K 2026-12-10 "there can be no infinite version ... just the finite version".
tile_sim.py and infinite_view stay in the code so older results with an infinite/ folder still show.
A part that fails is recorded and the next one still runs. Progress: <folder>/suite.json.  Resume: --resume skips the parts already done and resumes the finite command.
Usage: python sim_suite.py --folder <result> --finite '<json list: the finite command>' [--ref-scale 0] [--E 1122.5] [--resume]"""
import argparse, shutil, json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fabric_strain as fs
import yarn_defaults as YD

PARTS = ('finite', 'strain')
TO_BREAK = ['--solver', 'pn', '--corot-blend', '1e-9,1e-2', '--pull-ties', 'selvedge', '--rounds', '100', '--contact-law', 'neckar', '--align', '--max-strain', '40', '--no-turns']          # S9 21 Dec (K 06:40): production reads the pull FROM THE CURLED (relaxed) START: phase 1 = unfolding (curl out), phase 2 = after unfolding; the flat start (--uni-start built) is only the Singal-comparison reference          # S8 19 Dec: = the judged production pull (CLAUDE.md COMMANDS; cut sides are stretch_test's default since S8; wale adds --step 0.02 below)          # S6 18 Dec (K): no --stop-at-break, pulls run on to the tear for the peak force. S6 2026-12-17: the production pull args (REPORT_NOTES 6.63); selvedge ties because bind-off ties carry ~99 % of the force otherwise          # --clamp-flat 5 was added and REMOVED 2026-12-13: on the Liu accordion its first stage stretched yarn 1130 % with 12 pass-throughs (REPORT_NOTES 6.19)          # --stop-at-break 2026-12-12: the graphs end at the first yarn break (K); the 8 x 8 E2E course pull ran on for hours to the tear          # step 0 settle as the 12-11/12 Kaggle strip runs; steps, rounds and the break rule are stretch_test's defaults
BIAX = ['--solver', 'pn', '--corot-blend', '1e-9,1e-2', '--contact-law', 'neckar', '--pull-ties', 'selvedge', '--rounds', '300', '--align', '--max-strain', '0.6', '--stop-at-break', '--biax-start', 'built', '--biax-probe', '0', '--biax-control', 'displacement', '--clip-corner', '2']          # S11 23 Dec: STRIP PULLS as scripts/kaggle/packs/9_biaxial_strips.sh (rule: REPORT_NOTES 23 Dec 11:03); before: equal pull on all four sides with force probes, which failed its check
STRIPS = (('x-h', 'x', '0.005', '0.0025'), ('y-h', 'y', '0.005', '0.0025'), ('x', 'x', '0.01', '0.005'), ('y', 'y', '0.01', '0.005'))          # (folder in strain/biaxial, pulled axis, step, fine step); the half steps are the result, the others give its error
TILE_STRAINS = '0.01,0.03,0.05'
BENCH = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'data', 'benchmarks')
# 2026-12-12: the published knit / purl auxetic curves, all measured along the COURSES (the papers found no effect along the wales); other yarns: compare sign and trend
COURSE_BENCHMARKS = ('hu2011_fig2d_course.csv', 'liu2010_fig6_c12w12_course.csv', 'liu2010_eq5_c12w12_theory_course.csv', 'anas2022_fig18_cotton_lines_course.csv', 'anas2022_fig14_cotton_zigzag_course.csv')

def singal_pattern(matrix):
    """GHOST H 21 Dec (AUDIT A21): Singal et al. 2024's pattern name for a knit / purl repeat (rows = courses, 1 = knit, 2 = purl), or None.
    stockinette = one stitch type; garter = every course one type, neighbouring courses alternate; rib (1 x 1) = every wale one type, neighbouring
    wales alternate; seed = checkerboard. Anything else (Anas, Liu, random) has no Singal benchmark."""
    try:
        import numpy as _np; M = _np.asarray(matrix, int)
        if M.ndim != 2 or M.size == 0 or not set(_np.unique(M)) <= {1, 2}: return None
        if (M == M.flat[0]).all(): return 'stockinette'
        alt = lambda a: (a.shape[0] % 2 == 0) and all((a[i] != a[i + 1]).all() for i in range(a.shape[0] - 1))
        rows_const, cols_const = (M == M[:, :1]).all(), (M == M[:1, :]).all()
        if rows_const and alt(M[:, :1]) and M.shape[0] >= 2: return 'garter'
        if cols_const and alt(M[:1, :].T) and M.shape[1] >= 2: return 'rib'
        if alt(M) and alt(M.T): return 'seed'
    except Exception: return None
    return None

def benchmarks_for(meta, direction):
    """Curves to overlay on a pull's report: Singal's raw-run curve of the SAME pattern and direction when there is one (data/benchmarks/
    singal2024_cotton_<pattern>_<direction>.csv, S9); otherwise the published course curves of OTHER fabrics (context only, as before)."""
    pat = singal_pattern((meta or {}).get('matrix') or [])
    f = os.path.join(BENCH, 'singal2024_cotton_%s_%s.csv' % (pat, direction)) if pat else None
    if f and os.path.isfile(f): return [f]
    return [os.path.join(BENCH, b) for b in (COURSE_BENCHMARKS if direction == 'course' else ())]

def jaws(d):
    """S15 26 Dec: a fabric that is not one of the four plain ones is clamped as it lies (--level-stages 0, as in the judged pulls of folded pieces): moving the clamped stitches to one height pushed
    folded ends into each other. Jersey, garter, rib and seed keep the levelled jaws of the final table."""
    try: M = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8')).get('matrix')
    except (OSError, ValueError): M = None
    return [] if singal_pattern(M or []) else ['--level-stages', '0']

def pull_state(out):
    """'done' (stretch_test wrote 'finished'), 'resume' (started: its checkpoint stretch_state.pkl is there) or 'new'. stretch_curve.csv is written after EVERY
    step, so it does not mean finished (review 2026-12-12: a resumed suite skipped a half-done pull)."""
    for f in ('stretch_summary.json', 'biaxial_summary.json'):          # K S8 19 Dec: the biaxial clip test writes its own summary (and the same stretch_state.pkl checkpoint)
        sp = os.path.join(out, f)
        if os.path.exists(sp) and json.load(open(sp)).get('finished'): return 'done'
    return 'resume' if os.path.exists(os.path.join(out, 'stretch_state.pkl')) else 'new'

def refused(out):
    """The reason when stretch_test refused the pull because the jaws would overlap (stretch_summary.json 'refused'), else ''."""
    try: return json.load(open(os.path.join(out, 'stretch_summary.json'), encoding='utf-8')).get('refused') or ''
    except Exception: return ''

def munden_only(d):
    """S10 22 Dec: True when a relaxation failed ONLY the Munden spacing band (a plain-jersey yardstick; rib, garter and seed miss it) and its knit is intact (unravel within
    stretch_test.UNRAVEL_GATE): the production pulls accept such a source on record, so the page's test must too. A changed interlooping, a broken strain limit,
    an unconverged or an unravelled piece stays refused by stretch_test.source_gate."""
    def jl(n):
        try: return json.load(open(os.path.join(d, n), encoding='utf-8'))
        except Exception: return {}
    st, fs = jl('state.json'), jl('fold_summary.json'); f = ((st.get('summary') or {}).get('checks') or {}).get('failures') or []; u = ((fs.get('unravel') or {}).get('strict') or {}).get('mean')
    return st.get('state') == 'failed' and fs.get('state') == 'settled' and bool(f) and all('Munden band' in str(x) for x in f) and u is not None and u <= 1.0          # 1.0 = stretch_test.UNRAVEL_GATE (not imported: it loads jax); 'settled' = the solver converged: the check list can miss that (t-seed-12-m3, stopped at the round cap, listed only Munden)

def refusal(d):
    """Why stretch_test.source_gate would refuse this fabric ('' = it would not): the same rule, read here before a Kaggle session is spent on the refusal and so that the page can say it."""
    def jl(n):
        try: return json.load(open(os.path.join(d, n), encoding='utf-8'))
        except Exception: return {}
    st, u = jl('state.json'), ((jl('fold_summary.json').get('unravel') or {}).get('strict') or {}).get('mean')
    if munden_only(d): return ''
    if st.get('state') == 'failed': return '; '.join(str(x) for x in ((st.get('summary') or {}).get('checks') or {}).get('failures') or []) or 'it did not come to rest'
    return 'its cut sides unravelled by %.1f loops' % u if u is not None and u > 1.0 else ''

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

def kaggle_pull(d, out, sargs, gpu, cont):
    """A pull on Kaggle (K 2026-12-13): the fold's input files are copied into strain/<dir> (yarn_kaggle INPUT_FILES), yarn_kaggle run pushes that folder as a
    stretch job (CPU: pn; GPU: FIRE), waits and fetches the results back into it; a pull cut off at the Kaggle session end continues with --resume."""
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kaggle')); import yarn_kaggle as yk
    os.makedirs(out, exist_ok=True)
    for f in yk.INPUT_FILES:
        if os.path.isfile(os.path.join(d, f)) and not os.path.exists(os.path.join(out, f)) and not f.startswith('stretch_'): shutil.copy2(os.path.join(d, f), os.path.join(out, f))
    a = list(sargs) + (['--solver', 'fire'] if gpu else []) + (['--resume'] if cont else [])          # GPU = FIRE (K 12-12); CPU = pn (TO_BREAK)
    for k in range(8):          # one Kaggle session is 11.5 h: continue in the next until the pull has finished (8 x 11.5 h cap)
        rc = subprocess.call([sys.executable, '-u', os.path.join(os.path.dirname(HERE), 'kaggle', 'yarn_kaggle.py'), 'run', out, '--stretch'] + ([] if gpu else ['--cpu']) + ['--job', 'pull', ' '.join(a)], cwd=os.path.join(os.path.dirname(HERE), 'kaggle'))
        if pull_state(out) == 'done': return rc
        try: capped = str(json.load(open(os.path.join(out, 'kaggle.json'), encoding='utf-8')).get('state', '')).startswith('job timeout')          # S10: a time-capped session exits 1 like a failure, so the pull was never continued
        except Exception: capped = False
        if rc and not (capped and pull_state(out) == 'resume'): return rc
        a = [x for x in a if x != '--resume'] + ['--resume']
    return 1

def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0]); a.add_argument('--folder', required=True); a.add_argument('--finite', default='', help='JSON list: the finite command (not needed with --only strain)')
    a.add_argument('--ref-scale', type=float, default=0.0, help='stress-free yarn curvature, as the finite run (0 = straight yarn)'); a.add_argument('--E', type=float, default=YD.STANDARD['E']); a.add_argument('--mu', type=float, default=None); a.add_argument('--bend-scale', type=float, default=None); a.add_argument('--resume', action='store_true')
    a.add_argument('--rescue', default='', help='S10b: JSON list, the command of the flat-end fold for a refused pull; {dir} = wale / course, {out} = its folder')
    a.add_argument('--yarn-tenacity', type=float, default=None, help='S10b: optional yarn strength of the form, cN/tex (stretch_test --yarn-tenacity; default by count and twist)'); a.add_argument('--break-strain', type=float, default=None, help='S10b: optional yarn breaking strain, a fraction (stretch_test --break-strain)')
    a.add_argument('--only', choices=PARTS, default=None, help='2026-12-13 (K): run one part only (the page: Simulate = finite, Induce force to break = strain)')
    a.add_argument('--pull-where', choices=('local', 'kaggle_cpu', 'kaggle_gpu'), default='kaggle_cpu', help='where the pulls run (Kaggle: yarn_kaggle run --stretch on a copy of the inputs in strain/<dir>)')
    a.add_argument('--directions', default='wale,course'); a.add_argument('--clamp-flat', type=int, default=0, help='stretch_test --clamp-flat N (flat jaws, K 2026-12-13); 0 = clamps held as folded')
    a.add_argument('--probe-every', type=int, default=0, help='stretch_test --probe-every: tangent probe (nu_t, dF/du, stick / free) at step 0 and every N-th step (session 2, 14 Dec; 0 = off)')
    a.add_argument('--grip', type=float, default=2.0, help='stretch_test --grip: rows / columns in each jaw (session 2: the share of the benchmark specimen held in its jaws, REPORT_NOTES 6.24)')
    g = a.parse_args(); d = os.path.abspath(g.folder); fin = json.loads(g.finite) if g.finite else None; py = sys.executable
    old = json.load(open(os.path.join(d, 'suite.json'))) if g.resume and os.path.exists(os.path.join(d, 'suite.json')) else None
    rec = old or dict(started=time.strftime('%Y-%m-%dT%H:%M:%S'), parts={p: dict(state='waiting') for p in PARTS}, stretch_args=TO_BREAK)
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
    yarn = lambda dr: ['--direction', dr, '--ref-scale', repr(g.ref_scale), '--E', repr(g.E)] + (['--mu', repr(g.mu)] if g.mu is not None else []) + (['--bend-scale', repr(g.bend_scale)] if g.bend_scale else []) + (['--yarn-tenacity', repr(g.yarn_tenacity)] if g.yarn_tenacity else []) + (['--break-strain', repr(g.break_strain)] if g.break_strain else [])
    def strips():
        """The Biaxial Test: four strip pulls one after another, then their judgement (scripts/tools/biaxial_strips.py). Returns the list of faults.
        shortcut: one Kaggle session per pull, about 3 h in all for 12 x 12; one packed session (scripts/kaggle/yarn_pack.py) when that is too slow."""
        top = os.path.join(d, 'strain', 'biaxial'); O = {n: os.path.join(top, n) for n, *_ in STRIPS}
        if os.path.exists(os.path.join(top, 'biaxial_strips.json')) and not g.resume: return ['biaxial: an earlier test is in the folder']
        if refusal(d): return ['biaxial: not pulled, because the relaxed fabric failed its own check (%s)' % refusal(d)]
        for n, axis, step, fine in STRIPS:
            st = pull_state(O[n]); cont = st == 'resume'
            if st == 'done': continue
            os.makedirs(top, exist_ok=True); sargs = yarn('biaxial') + BIAX + ['--biax-axis', axis, '--step', step, '--fine-step', fine] + (['--accept-failed-source'] if munden_only(d) else [])
            rc = run([py, '-u', os.path.join(HERE, 'stretch_test.py'), '--src', d, '--out', O[n]] + sargs + (['--resume'] if cont else []), O[n] + '.log') if g.pull_where == 'local' else kaggle_pull(d, O[n], sargs, g.pull_where == 'kaggle_gpu', cont)
            if rc: return ['biaxial, pull %s: exit %s' % (n, rc)]
        rc = run([py, os.path.join(os.path.dirname(HERE), 'tools', 'biaxial_strips.py'), O['x-h'], O['y-h'], '--half', O['x'], O['y'], '--out', top], os.path.join(top, 'judge.log'))
        return ['biaxial: the four pulls could not be judged (exit %s)' % rc] if rc else []
    def strain():
        if not os.path.exists(os.path.join(d, 'relaxed_axis.csv')): raise RuntimeError('no relaxed finite fabric to stretch')
        bad = []
        for dr in [x for x in g.directions.split(',') if x in ('wale', 'course', 'biaxial')]:          # K S8 19 Dec: 'biaxial' = the clip test (stretch_test --direction biaxial): no jaws, no tape report
            if dr == 'biaxial': bad += strips(); continue
            out = os.path.join(d, 'strain', dr)
            if os.path.exists(os.path.join(out, 'stretch_summary.json')) and not g.resume: bad.append('%s: an earlier test is in the folder' % dr); continue
            st = pull_state(out)
            if st == 'done': continue
            os.makedirs(os.path.dirname(out), exist_ok=True); flat = out + '-flat'; has_flat = lambda: os.path.exists(os.path.join(flat, 'relaxed_axis.csv'))
            for rescued in (False, True):          # S10b 22 Dec (K: any setting must give a result): a piece that curls until the jaws would overlap is folded again with its ends held flat, and pulled from there
                src = flat if has_flat() else d; cont = pull_state(out) == 'resume' and not refused(out)
                if not cont and refusal(src): rc = 1; bad.append('%s: not pulled, because the relaxed fabric failed its own check (%s)' % (dr, refusal(src))); break
                sargs = yarn(dr) + TO_BREAK + jaws(src) + (['--step', '0.02', '--tear-frac', '0.5'] if dr == 'wale' else []) + (['--clamp-flat', str(g.clamp_flat)] if g.clamp_flat else []) + ['--grip', repr(g.grip)] + (['--probe-every', str(g.probe_every)] if g.probe_every else []) + (['--accept-failed-source'] if munden_only(src) else [])
                if refused(out) and src == d: rc = 1          # refused in an earlier session: do not run it again
                elif g.pull_where == 'local': rc = run([py, '-u', os.path.join(HERE, 'stretch_test.py'), '--src', src, '--out', out] + sargs + (['--resume'] if cont else []), os.path.join(d, 'strain', dr + '.log'))
                else: rc = kaggle_pull(src, out, sargs, g.pull_where == 'kaggle_gpu', cont)
                if not refused(out) or rescued or src == flat or not g.rescue: break
                print('suite: %s pull refused (%s): folding the piece again with flat %s ends' % (dr, refused(out), dr), flush=True)
                keep = out + '-refused'; k = 1
                while os.path.exists(keep): k += 1; keep = '%s-refused%d' % (out, k)
                os.replace(out, keep)          # kept, never deleted
                subprocess.call([x.replace('{dir}', dr).replace('{out}', flat) for x in json.loads(g.rescue)], cwd=os.path.dirname(HERE))          # shortcut: one Kaggle session; a flat-end fold cut off at 12 h ends here as an error, continue it when 24 x 24 pieces need it
                if not has_flat(): rc = 1; bad.append('%s: the fold with flat ends gave no relaxed fabric' % dr); break
            if rc: bad.append('%s exit %s' % (dr, rc)); continue
            bm = [x for b in benchmarks_for(json.load(open(os.path.join(d, 'meta.json'))) if os.path.exists(os.path.join(d, 'meta.json')) else {}, dr) for x in ('--benchmark', b)]          # GHOST H 21 Dec (A21): Singal's same-pattern curve when there is one; else the other fabrics' course curves (task 77 item 5)
            run([py, os.path.join(HERE, 'stretch_report.py'), out, '--measured', ''] + bm, os.path.join(d, 'strain', dr + '.log'))
        if bad: raise RuntimeError('; '.join(bad))
    if g.only and rec['parts'].get(g.only, {}).get('state') == 'done': rec['parts'][g.only] = dict(state='waiting')          # review 2026-12-13: a page button runs its part AGAIN (a half-done pull still continues: pull_state); before, a second press found 'done' and did nothing
    if g.only != 'strain': part('finite', finite)
    if g.only != 'finite': part('strain', strain)
    rec['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save(d, rec)
    sys.exit(0 if all(rec['parts'].get(p, {}).get('state') == 'done' for p in PARTS if g.only in (None, p)) else 1)          # an older record may still list 'infinite'

if __name__ == '__main__':
    main()
