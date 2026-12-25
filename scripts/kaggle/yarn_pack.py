"""Several INDEPENDENT yarn jobs in ONE Kaggle CPU session, side by side (ghost I, 22 Dec 2026). Opt-in; yarn_kaggle.py stays the single-job lane.

Why: a pull or fold with --solver pn runs on about one core (SuperLU is serial) and holds ~0.6-1.2 GB, but a Kaggle CPU session has several cores and ~30 GB; the
yarn_kaggle kernel runs its jobs one after another, so the other cores idle. The solver is NOT multithreaded here: every job is its own process on its own core(s).

  python scripts/kaggle/yarn_pack.py push [--workers N] [--hours H] --run <folder> <lane> "<args>" --run <folder> <lane> "<args>" ...
      lane = stretch | fold | shellfold | tile (the same arguments as yarn_kaggle.py's --stretch / --fold / --shellfold / --tile)
  python scripts/kaggle/yarn_pack.py plan ...same...      builds nothing on Kaggle: prints what would be pushed (folders, inputs, refusals)
  python scripts/kaggle/yarn_kaggle.py status|fetch <folder>      as always, folder by folder (each folder keeps its own kaggle.json; the kernel is shared)

Notes. The session ends when its SLOWEST job ends and only then can anything be fetched: pack jobs of similar length. Longest first is started first when there are more
jobs than workers (order given = order started). A job that fails or runs into the time cap does not touch the others. yarn_kaggle.py cancel refuses on a packed folder
(it would stop every job in the session); yarn_pack.py cancel <folder> --all does it on purpose. The manifest records CPU seconds and peak RAM per job, so the first packed
session measures how much the shared cores slow each job down."""
import json, os, sys, tarfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yarn_kaggle as yk
kc, pc = yk.kc, yk.pc

MIN_FREE_GB = 3.0          # a waiting job starts only when this much RAM is free (measured peak per 12 x 12 job 0.6-0.8 GB, 24 x 24 1.2 GB, docs/REPORT_NOTES S7); UNSOURCED margin

KERNEL = r'''
import glob, json, os, shutil, sys, tarfile, time, subprocess
RUNS = json.loads(__RUNS__); WORKERS = __WORKERS__; BUDGET_S = __BUDGET__; HARD_S = __HARD__; MIN_FREE_GB = __MINFREE__
W = os.environ.get('PACK_W', '/kaggle/working'); IN = os.environ.get('PACK_IN', '/kaggle/input'); t0 = time.time()
man = dict(jobs={}, pack=[r['name'] for r in RUNS], t_start=time.strftime('%Y-%m-%dT%H:%M:%S'), cpus=os.cpu_count())
def save():
    p = os.path.join(W, 'yarn_manifest.json')
    with open(p + '.tmp', 'w') as f: json.dump(man, f, indent=1)
    os.replace(p + '.tmp', p)
def unpack(name, dst):          # <name>.pack = a tar under a name Kaggle does not unpack; if it was unpacked anyway, its marker file tells which folder it is
    f = sorted(glob.glob(os.path.join(IN, '**', name + '.pack'), recursive=True)); f = [q for q in f if os.path.isfile(q)]
    if f:
        with tarfile.open(f[0]) as tf: tf.extractall(dst)
        return
    m = sorted(glob.glob(os.path.join(IN, '**', 'PACK_MARK_' + name), recursive=True))
    if not m: raise SystemExit('no %s.pack under %s' % (name, IN))
    shutil.copytree(os.path.dirname(m[0]), dst, dirs_exist_ok=True)
unpack('code', os.path.join(W, 'code')); S = os.path.join(W, 'code', 'scripts')
def commands(r, d):
    a = r['args']; fold = os.path.join(S, 'shell_derived_target', 'shell_fold.py'); sr = os.path.join(d, 'shellrun')
    if r['script'] == 'stretch': return [([sys.executable, os.path.join(S, 'yarn_model', 'stretch_test.py'), '--src', d, '--out', d] + a, d)]
    if r['script'] == 'tile': return [([sys.executable, os.path.join(S, 'yarn_model', 'tile_sim.py'), '--folder', d] + a, d)]
    a = a + ['--ignore-busy']          # shell_fold refuses to start next to another solver job (one at a time: the laptop's rule); here every job has its own core (first pack, 22 Dec 19:07: refused)
    if r['script'] == 'fold': return [([sys.executable, fold, '--run', sr, '--out', d] + a, d)]
    os.makedirs(sr, exist_ok=True); shutil.copy(os.path.join(d, 'shell_settings.json'), os.path.join(sr, 'settings.json')); cs = os.path.join(S, 'campaigns')
    return [([sys.executable, os.path.join(cs, 'shell_run.py'), '--settings', os.path.join(d, 'shell_settings.json'), '--out', sr], cs),
            ([sys.executable, fold, '--run', sr, '--out', d, '--build-only'] + a, d), ([sys.executable, fold, '--run', sr, '--out', d] + a, d)]
def free_gb():
    try: return next(float(l.split()[1])/1048576 for l in open('/proc/meminfo') if l.startswith('MemAvailable'))
    except (OSError, StopIteration): return 1e9
cpus = sorted(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else list(range(os.cpu_count() or 1))
N = max(1, min(WORKERS or len(cpus), len(RUNS))); share = [cpus[i::N] or cpus for i in range(N)]; man['workers'] = N
class Job:
    def __init__(self, r, slot):
        self.r, self.slot, self.t, self.rc, self.cpu, self.rss, self.p = r, slot, time.time(), 0, 0.0, 0, None
        self.d = os.path.join(W, 'run_' + r['name']); os.makedirs(self.d, exist_ok=True); unpack(r['name'], self.d); mk = os.path.join(self.d, 'PACK_MARK_' + r['name'])
        if os.path.exists(mk): os.remove(mk)          # shell_fold builds only into a folder without foreign files (first pack, 22 Dec 19:07: refused)
        self.todo = commands(r, self.d); self.log = open(os.path.join(self.d, 'relax.log'), 'w'); self.next()
    def next(self):
        c, cwd = self.todo.pop(0)
        if self.todo: self.log.write('PRE: ' + ' '.join(c) + chr(10)); self.log.flush()
        n = str(len(share[self.slot])); env = dict(os.environ, OMP_NUM_THREADS=n, OPENBLAS_NUM_THREADS=n, MKL_NUM_THREADS=n, CUDA_VISIBLE_DEVICES=str(self.slot))          # GPU session (T4 x2): one card per job; no effect on a CPU session
        pin = (lambda: os.sched_setaffinity(0, share[self.slot])) if hasattr(os, 'sched_setaffinity') else None          # own core(s): JAX sizes its thread pool from the affinity
        self.p = subprocess.Popen(c, stdout=self.log, stderr=subprocess.STDOUT, cwd=cwd, env=env, preexec_fn=pin)
    def poll(self):          # True when the whole job is over
        if hasattr(os, 'wait4'):
            pid, st, ru = os.wait4(self.p.pid, os.WNOHANG)
            if pid == 0: rc = None
            else: rc = os.waitstatus_to_exitcode(st); self.p.returncode = rc; self.cpu += ru.ru_utime + ru.ru_stime; self.rss = max(self.rss, ru.ru_maxrss/1024)
        else: rc = self.p.poll()
        if rc is None:
            if time.time() - t0 < HARD_S: return False
            self.p.kill(); self.p.wait(); self.rc = 'timeout'; return True
        self.rc = rc
        if rc == 0 and self.todo: self.next(); return False
        return True
    def close(self):
        self.log.close(); w = time.time() - self.t
        man['jobs'][self.r['name']] = dict(status='done' if self.rc == 0 else 'timeout' if self.rc == 'timeout' else 'failed', exit=self.rc, seconds=round(w, 1), cpu_seconds=round(self.cpu, 1), peak_rss_mb=round(self.rss), args=self.r['args'])
        with tarfile.open(os.path.join(W, 'out_%s.tar' % self.r['name']), 'w') as tf: tf.add(self.d, arcname='run')
        shutil.rmtree(self.d, ignore_errors=True); save()
save(); wait = list(RUNS); live = {}
while wait or live:
    for s in range(N):
        if s in live or not wait: continue
        if time.time() - t0 > BUDGET_S:
            for r in wait: man['jobs'][r['name']] = dict(status='skipped', reason='budget')
            wait = []; save(); break
        if live and free_gb() < MIN_FREE_GB: break
        r = wait.pop(0)
        try: live[s] = Job(r, s)
        except BaseException as e: man['jobs'][r['name']] = dict(status='failed', exit=repr(e)[:300]); save()
    for s in [s for s, j in live.items() if j.poll()]: live.pop(s).close()
    time.sleep(__POLL__)
man['t_end'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save()
'''


def kernel_text(runs, workers=0, budget=yk.BUDGET_S, hard=yk.HARD_S, poll=2.0):
    t = KERNEL
    for k, v in (('__RUNS__', repr(json.dumps(runs))), ('__WORKERS__', repr(int(workers))), ('__BUDGET__', repr(float(budget))), ('__HARD__', repr(float(hard))), ('__MINFREE__', repr(MIN_FREE_GB)), ('__POLL__', repr(poll))): t = t.replace(k, v)
    return t


def input_items(folder, script, args):
    """The files of one run, by yarn_kaggle.push's rules (same lists, same refusals)."""
    j = lambda f: os.path.join(folder, f)
    items = [(f, j(f)) for f in yk.INPUT_FILES if os.path.isfile(j(f))]
    if os.path.isfile(j('stretch_state.pkl')):
        items += [(f, j(f)) for f in sorted(os.listdir(folder)) if (f.startswith(('axis_grip', 'axis_biax', 'precut_')) and f.endswith('.csv'))
                  or f in ('stretch_curve.csv', 'stretch_summary.json', 'biaxial_curve.csv', 'biaxial_summary.json', 'material_coords.csv', 'source_gate.json')]
    if script == 'fold': items += yk.fold_inputs(folder)
    if script == 'shellfold':
        if os.path.isfile(j('fold_checkpoint.npz')) or '--resume' in args: raise SystemExit('%s holds a fold checkpoint (or --resume was given): use the lane fold with --resume' % folder)
        if not os.path.isfile(j('shell_settings.json')): raise SystemExit('%s: a shellfold run needs shell_settings.json' % folder)
        items.append(('shell_settings.json', j('shell_settings.json')))
    if not items: raise SystemExit('%s: nothing to push' % folder)
    return list(dict(items).items())


fire = lambda r: ' --solver fire' in ' ' + ' '.join(r['args'])          # all jobs fire = a GPU session (two cards, so two workers; the weekly quota counts the session once: 38.66 h for 34.4 h of jobs, week to 26 Dec 2026)


def check(runs):
    """Refusals that need no network; returns the runs with unique job names."""
    if len(runs) < 2: raise SystemExit('a pack needs at least two --run (one job: yarn_kaggle.py push)')
    seen = set()
    for k, r in enumerate(runs):
        r['folder'] = os.path.abspath(r['folder'])
        if not os.path.isdir(r['folder']): raise SystemExit('no folder ' + r['folder'])
        if r['folder'] in seen: raise SystemExit('folder given twice: ' + r['folder'])
        if r['script'] not in ('stretch', 'fold', 'shellfold', 'tile'): raise SystemExit('unknown lane %r (stretch | fold | shellfold | tile)' % r['script'])
        seen.add(r['folder']); r['name'] = 'p%d' % k
    if len({fire(r) for r in runs}) > 1: raise SystemExit('--solver fire (GPU) and CPU solvers do not share a session')
    return runs


def build(runs, dsd):
    """Write code.pack and one <name>.pack per run into the dataset folder."""
    skip = lambda ti: None if ('__pycache__' in ti.name or ti.name.endswith('.pyc') or '/legacy' in ti.name or '/run_knit' in ti.name) else ti
    mark = os.path.join(os.path.dirname(dsd), 'mark'); open(mark, 'w').close()
    with tarfile.open(os.path.join(dsd, 'code.pack'), 'w') as tf: tf.add(yk.SCRIPTS, arcname='scripts', filter=skip); tf.add(mark, arcname='PACK_MARK_code')
    for r in runs: yk._tar(os.path.join(dsd, r['name'] + '.pack'), input_items(r['folder'], r['script'], r['args']) + [('PACK_MARK_' + r['name'], mark)])


def push(runs, workers=0, hours=None, log=print):
    runs = check(runs); gpu = fire(runs[0]); workers = 2 if gpu else workers
    for r in runs:
        old = yk.open_run(r['folder'])
        if old: raise SystemExit('%s already has an unfetched Kaggle run (%s): fetch or cancel it first' % (r['folder'], old))
    user = kc.username()
    if not user: raise SystemExit('no KAGGLE_USERNAME in %s' % kc.ENV)
    while True:
        slug = 'auxetic-pack-%s' % time.strftime('%m%d%H%M%S'); wd = os.path.join(pc.ws_home(), 'kaggle_yarn', slug)
        try: os.makedirs(wd); break
        except FileExistsError: time.sleep(1.0)
    dsd = os.path.join(wd, 'dataset'); kd = os.path.join(wd, 'kernel'); os.makedirs(dsd); os.makedirs(kd); build(runs, dsd)
    json.dump(dict(title=slug, id='%s/%s' % (user, slug), licenses=[dict(name='CC0-1.0')]), open(os.path.join(dsd, 'dataset-metadata.json'), 'w'))
    rc, o = kc.run(['datasets', 'create', '-p', dsd, '-q'], timeout=1800); log('dataset:', rc, o.strip()[-200:])
    if rc != 0: raise SystemExit('dataset upload failed: ' + o.strip()[-300:])
    for _ in range(90):
        if 'ready' in kc.run(['datasets', 'status', '%s/%s' % (user, slug)])[1].lower(): break
        time.sleep(10)
    else: raise SystemExit('dataset %s not ready after 15 min: no kernel pushed' % slug)
    hard = min(float(hours)*3600, yk.HARD_S) if hours else yk.HARD_S; budget = min(yk.BUDGET_S, 0.7*hard) if hours else yk.BUDGET_S; ks = slug + '-k'
    open(os.path.join(kd, 'yarn_kernel.py'), 'w').write(kernel_text([{k: r[k] for k in ('name', 'script', 'args')} for r in runs], workers, budget, hard))
    json.dump(dict(id='%s/%s' % (user, ks), title=ks, code_file='yarn_kernel.py', language='python', kernel_type='script', is_private=True, enable_gpu=gpu, enable_internet=False,
                   dataset_sources=['%s/%s' % (user, slug)], competition_sources=[], kernel_sources=[]), open(os.path.join(kd, 'kernel-metadata.json'), 'w'))
    rc, o = kc.run(['kernels', 'push', '-p', kd] + (['--accelerator', yk.ACCELERATOR] if gpu else []), timeout=600); log('push:', rc, o.strip()[-200:])
    if rc != 0 and kc.run(['kernels', 'status', '%s/%s' % (user, ks)])[0] == 0: rc, o = 0, 'success: the push call failed but the kernel exists. ' + o
    ok = rc == 0 and 'success' in o.lower(); code = yk.code_version(os.path.join(dsd, 'code.pack'))
    for r in runs:          # one record per folder: yarn_kaggle status / fetch read the job name and the shared kernel from it
        yk._wj(os.path.join(r['folder'], 'kaggle.json'), dict(slug=ks, dataset=slug, user=user, gpu=gpu, jobs=[dict(name=r['name'], args=r['args'], script=r['script'])], pack=[os.path.basename(q['folder']) for q in runs],
               workdir=wd, pushed=time.strftime('%Y-%m-%dT%H:%M:%S'), state='pushed' if ok else 'push failed', push_out=o.strip()[-300:], code=code))
    return ks, ok


def cancel_all(folder):
    rec = yk._rj(os.path.join(folder, 'kaggle.json')) or {}
    if not rec.get('pack'): raise SystemExit('not a packed folder: yarn_kaggle.py cancel')
    rc, o = kc.run(['kernels', 'delete', '%s/%s' % (rec['user'], rec['slug']), '-y']); print('delete:', rc, o.strip()[-200:])
    if rc == 0:
        for n in rec['pack']:
            p = os.path.join(os.path.dirname(os.path.abspath(folder)), n, 'kaggle.json'); q = yk._rj(p)
            if q and q.get('slug') == rec['slug'] and not q.get('fetched'): q['state'] = 'cancelled'; yk._wj(p, q)


def parse(a):
    runs = []; i = 0; w = 0; h = None
    while i < len(a):
        if a[i] == '--run' and i + 3 < len(a) + 0: runs.append(dict(folder=a[i + 1], script=a[i + 2].lstrip('-'), args=a[i + 3].split())); i += 4
        elif a[i] == '--workers': w = int(a[i + 1]); i += 2
        elif a[i] == '--hours': h = float(a[i + 1]); i += 2
        else: raise SystemExit('unknown argument %r' % a[i])
    return runs, w, h


def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == 'cancel':
        if '--all' not in a: sys.exit('this stops EVERY job of the packed session: add --all')
        return cancel_all(a[1])
    runs, w, h = parse(a[1:])
    if a[0] == 'plan':
        for r in check(runs): it = input_items(r['folder'], r['script'], r['args']); print('%s  %-10s %-36s %3d input files, %.1f MB  %s' % (r['name'], r['script'], os.path.basename(r['folder']), len(it), sum(os.path.getsize(p) for _, p in it)/1e6, ' '.join(r['args'])))
    elif a[0] == 'push':
        ks, ok = push(runs, w, h); print(json.dumps(dict(slug=ks, state='pushed' if ok else 'push failed', runs=len(runs))))
        if not ok: sys.exit(1)
    else: sys.exit(__doc__)


if __name__ == '__main__':
    main()
