#!/usr/bin/env python3
"""yarn_kaggle.py - run yarn relaxations (scripts/yarn_model/relax_job.py) on a Kaggle GPU (tasks 56 and 58, 2026-11-28).

    python yarn_kaggle.py push  <result folder> --job NAME "relax_job arguments" [--job NAME2 "..."] [--cpu]
    python yarn_kaggle.py status <result folder>
    python yarn_kaggle.py cancel <result folder>          (deletes the kernel: frees its GPU slot; the Simulate page Cancel does this too)
    python yarn_kaggle.py fetch  <result folder> [--into NAME] [--to DIR]   (NAME: which job's output to copy into the folder; default the first job;
                                                                      DIR: copy that job's whole folder into a new folder DIR instead, for several jobs)
    python yarn_kaggle.py run    <result folder> --job ...            (push, wait, fetch: what the Simulate page starts in the background)
    --fold: the job arguments are shell_fold.py's; --stretch: stretch_test.py's (the folder holds a relaxed fabric)
    --shellfold: shell_run.py on <folder>/shell_settings.json, then shell_fold --build-only and the fold (arguments shell_fold's), one job (2026-12-10)

What it sends: ONE private dataset per push, auxetic-yarn-<stamp>, with code.tar (the whole scripts/ folder, so relax_job finds its modules the same way as here) and input.tar (the built
fabric of the result folder: fab_axis.csv, fab_nodes.csv, meta.json, and shell.npz / relaxed files when present). The kernel runs every job one after the other, each on a fresh copy of the
input, with the job's own arguments (relax_job --folder is set by the kernel); --solver fire is the GPU solver. Each job's folder is packed into out_<NAME>.tar with its wall time in
yarn_manifest.json. Nothing else is uploaded (no .env: the credentials stay on this machine, read by kaggle_cli.py from AUXETIC_ENV, default %USERPROFILE%\\.auxetic_kaggle.env here).
Records: <result folder>/kaggle.json (slug, dataset, jobs, state) - the Simulate page reads it. Work folder: platform_compat.ws_home()/kaggle_yarn/<slug>/ (outside the repository).
fetch copies ONLY files the job wrote or changed (relaxed_*, state.json, meta.json, checkpoint*, diagnostics.csv, shell.npz, relax.log); the built fab_* files are never overwritten."""
import io, json, os, shutil, sys, tarfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE)); SCRIPTS = os.path.join(ROOT, 'scripts')
if os.name == 'nt': os.environ.setdefault('AUXETIC_ENV', os.path.join(os.path.expanduser('~'), '.auxetic_kaggle.env'))
import kaggle_cli as kc
sys.path.insert(0, os.path.join(SCRIPTS, 'campaigns')); import platform_compat as pc

INPUT_FILES = ('tile_state.npz', 'fab_axis.csv', 'fab_edges.csv', 'fab_nodes.csv', 'meta.json', 'shell.npz', 'relaxed_axis.csv', 'relaxed_l0.csv', 'checkpoint.npz', 'fold_checkpoint.npz', 'state.json', 'edge_ties.csv', 'fold_summary.json', 'stretch_state.pkl', 'relaxed_turns.csv', 'relaxed_turns_l0.csv')          # S6 2026-12-17: selvedge turn yarns (shell_fold --edges turns) travel to a pull / resume
FETCH_PREFIX = ('relaxed_', 'state.json', 'meta.json', 'checkpoint', 'diagnostics.csv', 'shell.npz', 'relax.log', 'fold_', 'stretch_', 'axis_grip', 'biaxial_', 'axis_biax', 'edge_ties.csv', 'precut_', 'material_coords.csv', 'source_gate.json', 'tile_')          # 'tile_' = tile_sim's result, axis and state (tile lane). S10 22 Dec: the three before it were dropped by every fetch (pre-cut shapes, clamp / tape coordinates, the --accept-failed-source record). K S8 19 Dec: 'biaxial_' / 'axis_biax' = the biaxial clip test's curve, summary and axes (stretch_test --direction biaxial)
# edge_ties.csv (2026-12-10): the knitted-sample ties (shell_fold --edges knitted) travel with a fold's fetch and a stretch / resume push; without them a stretch
# test of a knitted fold ran with free cut edges
# fold_summary.json (2026-12-10): stretch_test --contact-law source reads the fold's contact law and stiffness rule from it; without it the kernel fell back to
# Neckar + the modulus rule (the same as current folds record, by luck, not by design). No driver reads it before writing its own.
# stretch_state.pkl (2026-12-10): stretch_test --resume continues from it in the next session (fetched by the 'stretch_' prefix).
ACCELERATOR = 'NvidiaTeslaT4'          # 2026-11-28: a GPU kernel pushed WITHOUT --accelerator stayed QUEUED for hours (it waited for a retired default type) and blocked one of the 2 GPU session slots
BUDGET_S = 8 * 3600          # stop starting jobs after this (Kaggle GPU sessions end at 12 h; UNSOURCED margin)
HARD_S = 11.5 * 3600         # a running job is stopped here so its folder is still packed before the 12 h end (stretch_test saves every strain point as it goes); --hours never raises it

KERNEL = r'''
import json, os, subprocess, sys, tarfile, time, glob, shutil
JOBS = json.loads(__JOBS__); BUDGET_S = __BUDGET__; HARD_S = __HARD__
W = '/kaggle/working'; t0 = time.time(); man = dict(jobs={}, t_start=time.strftime('%Y-%m-%dT%H:%M:%S'))
# Kaggle unpacks archives in a dataset (2026-11-28: code.tar arrived as a folder): accept the archive or the unpacked folder
tars = sorted(glob.glob('/kaggle/input/**/code.tar', recursive=True)); rj = sorted(glob.glob('/kaggle/input/**/scripts/yarn_model/relax_job.py', recursive=True))
if tars:
    with tarfile.open(tars[0]) as tf: tf.extractall(os.path.join(W, 'code'))
elif rj: shutil.copytree(os.path.dirname(os.path.dirname(os.path.dirname(rj[0]))), os.path.join(W, 'code'))
else: raise SystemExit('no code.tar and no scripts/yarn_model/relax_job.py under /kaggle/input')
itar = sorted(glob.glob('/kaggle/input/**/input.tar', recursive=True)); iax = [f for f in (sorted(glob.glob('/kaggle/input/*/fab_axis.csv')) or sorted(glob.glob('/kaggle/input/**/fab_axis.csv', recursive=True))) if '/scripts/' not in f]          # 2026-12-07: the unpacked code.tar holds scripts/run_knit/fab_axis.csv, which sorts first and was taken as the fabric          # the dataset's top folder first (not a copy inside the code tree)
iss = [f for f in sorted(glob.glob('/kaggle/input/**/shell_settings.json', recursive=True)) if '/scripts/' not in f]
ijs = [f for j in JOBS if j.get('script') == 'shell' for f in sorted(glob.glob('/kaggle/input/**/' + j['args'][0], recursive=True)) if '/scripts/' not in f]          # session 2: shell-only settings files, if Kaggle unpacked input.tar          # shellfold input (2026-12-10: the first strip push failed: Kaggle unpacked input.tar and only fab_axis.csv was looked for)
def put_input(d):
    if itar:
        with tarfile.open(itar[0]) as tf: tf.extractall(d)
    elif iax: shutil.copytree(os.path.dirname(iax[0]), d, dirs_exist_ok=True)          # with sub-folders (shellrun/)
    elif iss: shutil.copytree(os.path.dirname(iss[0]), d, dirs_exist_ok=True)
    elif ijs: shutil.copytree(os.path.dirname(ijs[0]), d, dirs_exist_ok=True)          # 2026-12-10: a shellfold input (only shell_settings.json) unpacked by Kaggle: no fab_axis.csv yet
    else: raise SystemExit('no input.tar, no fab_axis.csv and no shell_settings.json under /kaggle/input')
try:
    import jax; man['jax'] = jax.__version__; man['devices'] = [str(d) for d in jax.devices()]
except Exception as e: man['jax_error'] = repr(e)
def save():
    with open(os.path.join(W, 'yarn_manifest.json.tmp'), 'w') as f: json.dump(man, f, indent=1)
    os.replace(os.path.join(W, 'yarn_manifest.json.tmp'), os.path.join(W, 'yarn_manifest.json'))
save()
for j in JOBS:
    if time.time() - t0 > BUDGET_S: man['jobs'][j['name']] = dict(status='skipped', reason='budget'); save(); continue
    d = os.path.join(W, 'run_' + j['name']); os.makedirs(d, exist_ok=True)
    put_input(d)
    cmd = [sys.executable, os.path.join(W, 'code', 'scripts', 'yarn_model', 'relax_job.py'), '--folder', d] + j['args']
    if j.get('script') == 'fold': cmd = [sys.executable, os.path.join(W, 'code', 'scripts', 'shell_derived_target', 'shell_fold.py'), '--run', os.path.join(d, 'shellrun'), '--out', d] + j['args']
    if j.get('script') == 'stretch': cmd = [sys.executable, os.path.join(W, 'code', 'scripts', 'yarn_model', 'stretch_test.py'), '--src', d, '--out', d] + j['args']
    if j.get('script') == 'tile': cmd = [sys.executable, os.path.join(W, 'code', 'scripts', 'yarn_model', 'tile_sim.py'), '--folder', d] + j['args']
    if j.get('script') == 'shell': cmd = [sys.executable, os.path.join(W, 'code', 'scripts', 'campaigns', 'shell_run.py'), '--settings', os.path.join(d, j['args'][0]), '--out', os.path.join(d, 'shell_' + j['name'])]          # session 2: shell-only run (args = [settings file])
    pre = []
    if j.get('script') == 'shellfold':          # 2026-12-10 (K: build the shell on Kaggle CPU): shell run -> yarn mesh build (shell_fold --build-only) -> the fold, one job
        if os.path.exists(os.path.join(d, 'fold_checkpoint.npz')) or '--resume' in j['args']: raise SystemExit('shellfold job %s: the input holds a fold checkpoint (or --resume was given): a shell run + rebuild would overwrite it; push the next session as --fold ... --resume' % j['name'])
        sr = os.path.join(d, 'shellrun'); os.makedirs(sr, exist_ok=True); fsd = os.path.join(W, 'code', 'scripts', 'shell_derived_target', 'shell_fold.py')
        shutil.copy(os.path.join(d, 'shell_settings.json'), os.path.join(sr, 'settings.json'))          # shell_run writes shell.npz + metrics.json only; shell_fold reads <run>/settings.json
        pre = [([sys.executable, os.path.join(W, 'code', 'scripts', 'campaigns', 'shell_run.py'), '--settings', os.path.join(d, 'shell_settings.json'), '--out', sr], os.path.join(W, 'code', 'scripts', 'campaigns')),
               ([sys.executable, fsd, '--run', sr, '--out', d, '--build-only'] + j['args'], d)]
        cmd = [sys.executable, fsd, '--run', sr, '--out', d] + j['args']
    t1 = time.time(); log = open(os.path.join(d, 'relax.log'), 'w'); rc = 0
    for pc_, cwd_ in pre:
        log.write('PRE: ' + ' '.join(pc_) + chr(10)); log.flush()
        try: rc = subprocess.run(pc_, stdout=log, stderr=subprocess.STDOUT, cwd=cwd_, timeout=max(60.0, HARD_S - (time.time() - t0))).returncode
        except subprocess.TimeoutExpired: rc = 'timeout'
        if rc != 0: break
    if rc == 0:
        try: rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=d, timeout=max(60.0, HARD_S - (time.time() - t0))).returncode
        except subprocess.TimeoutExpired: rc = 'timeout'
    log.close()
    man['jobs'][j['name']] = dict(status='done' if rc == 0 else 'timeout' if rc == 'timeout' else 'failed', exit=rc, seconds=round(time.time() - t1, 1), args=j['args']); save()
    with tarfile.open(os.path.join(W, 'out_%s.tar' % j['name']), 'w') as tf: tf.add(d, arcname='run')
    shutil.rmtree(d, ignore_errors=True)
man['t_end'] = time.strftime('%Y-%m-%dT%H:%M:%S'); save()
'''


def _rj(p, d=None):
    try: return json.load(open(p, encoding='utf8'))
    except (OSError, ValueError): return d


def _wj(p, x):
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf8') as f: json.dump(x, f, indent=1)
    os.replace(tmp, p)


def code_version(tar_path=None):
    """GHOST H 21 Dec (AUDIT A23): the code a job runs, for its record: git commit of the repository, whether scripts/ had uncommitted changes
    (the job ships the WORKING TREE's scripts/, not the commit), the changed paths, and the sha256 of code.tar when given. Never fails a push."""
    import hashlib, subprocess
    out = {}
    try:
        out['commit'] = subprocess.run(['git', '-C', ROOT, '--no-optional-locks', 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=30).stdout.strip() or None
        st = subprocess.run(['git', '-C', ROOT, '--no-optional-locks', 'status', '--porcelain', '--', 'scripts'], capture_output=True, text=True, timeout=30).stdout.splitlines()
        out['scripts_dirty'] = bool(st); out['dirty_paths'] = [l[3:] for l in st][:20]
    except Exception as e: out['git_error'] = str(e)[:200]
    if tar_path and os.path.isfile(tar_path):
        h = hashlib.sha256()
        with open(tar_path, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
        out['code_tar_sha256'] = h.hexdigest()
    return out


def gpu_solver_refusal(jobs, gpu):
    """GHOST H 21 Dec (AUDIT A26): pn (projected Newton, sparse LU on the CPU) on a GPU session spends GPU quota for a CPU solver (CLAUDE.md: GPU push =
    --solver fire only); 10 earlier jobs did it. Returns the refusal text or None."""
    if not gpu: return None
    bad = [j.get('name') for j in jobs if '--solver pn' in ' '.join(j.get('args') or []) if isinstance(j.get('args'), list)] +           [j.get('name') for j in jobs if isinstance(j.get('args'), str) and '--solver pn' in j['args']]
    return ('job(s) %s use --solver pn (a CPU solver) on a GPU session: push with --cpu, or use --solver fire on the GPU' % bad) if bad else None


def _tar(path, items):
    with tarfile.open(path, 'w') as tf:
        for arc, src in items: tf.add(src, arcname=arc)


def fold_inputs(folder):
    """Extra files of a shell-guided fold built here with shell_fold --build-only: the shell run it came from (as shellrun/), the fold marker and, if present, rules_model.json and the cached path."""
    src = _rj(os.path.join(folder, 'fold_source.json'))
    if not src: raise SystemExit('not a fold folder: build it first with shell_fold.py --run ... --out ... --build-only')
    run = src['source_run'] if os.path.isdir(src['source_run']) else os.path.join(folder, 'shellrun')          # a fold built on Kaggle (shellfold job) records a Kaggle path: its fetched shellrun/ is used
    items = [('shellrun/' + f, os.path.join(run, f)) for f in ('settings.json', 'metrics.json', 'shell.npz')]
    items += [(f, os.path.join(folder, f)) for f in ('fold_source.json', 'shell_path.npz', 'rules_model.json') if os.path.isfile(os.path.join(folder, f))]
    return items


def open_run(folder):
    """S10 22 Dec: the Kaggle run this folder still owes a fetch (text) or None. A second push replaced kaggle.json: the first kernel ran on with no record, and two outputs could mix in the folder."""
    rec = _rj(os.path.join(folder, 'kaggle.json'))
    if not rec or rec.get('fetched') or rec.get('state') in ('fetched', 'cancelled', 'push failed', 'error'): return None
    st = status(folder)[0]
    return None if st in ('cancelled', 'error') else '%s: %s' % (rec.get('slug'), st)


def push(folder, jobs, gpu=True, log=print, hours=None):
    why = gpu_solver_refusal(jobs, gpu)
    if why: raise SystemExit(why)
    old = open_run(folder)
    if old: raise SystemExit('this folder already has an unfetched Kaggle run (%s): fetch or cancel it first (if its kernel was deleted on the website: rename kaggle.json)' % old)
    user = kc.username()
    if not user: raise SystemExit('no KAGGLE_USERNAME in %s' % kc.ENV)
    folder = os.path.abspath(folder)
    while True:          # two pushes in the same second got the same name and the second crashed (2026-12-09): claim the work folder atomically, else wait a second
        stamp = time.strftime('%m%d%H%M%S'); slug = 'auxetic-yarn-%s' % stamp; wd = os.path.join(pc.ws_home(), 'kaggle_yarn', slug)
        try: os.makedirs(wd); break
        except FileExistsError: time.sleep(1.0)
    dsd = os.path.join(wd, 'dataset'); kd = os.path.join(wd, 'kernel'); os.makedirs(dsd); os.makedirs(kd)
    skip = lambda tarinfo: None if ('__pycache__' in tarinfo.name or tarinfo.name.endswith('.pyc') or '/legacy' in tarinfo.name or '/run_knit' in tarinfo.name) else tarinfo
    with tarfile.open(os.path.join(dsd, 'code.tar'), 'w') as tf: tf.add(SCRIPTS, arcname='scripts', filter=skip)
    items = [(f, os.path.join(folder, f)) for f in INPUT_FILES if os.path.isfile(os.path.join(folder, f))]
    if os.path.isfile(os.path.join(folder, 'stretch_state.pkl')):          # a stretch RESUME also carries the earlier steps' files (review 2026-12-11: else a --to fetch of the next
        items += [(f, os.path.join(folder, f)) for f in sorted(os.listdir(folder))          # session has no axis_grip0.000.csv / earlier curve and stretch_report fails)
                  if (f.startswith(('axis_grip', 'axis_biax', 'precut_')) and f.endswith('.csv')) or f in ('stretch_curve.csv', 'stretch_summary.json', 'biaxial_curve.csv', 'biaxial_summary.json', 'material_coords.csv', 'source_gate.json')]          # S10: + the biaxial, pre-cut and source-gate records
    if any(j.get('script') == 'fold' for j in jobs): items += fold_inputs(folder)
    for j in jobs:          # session 2: shell-only jobs carry their settings file (shell_run.py format) from the folder
        if j.get('script') == 'shell':
            if not j['args'] or not all(os.path.isfile(os.path.join(folder, a_)) for a_ in j['args']): raise SystemExit('a --shell job needs the name of a settings file in the folder as its argument (further arguments: extra input files, e.g. an init_shell npz)')
            items += [(a_, os.path.join(folder, a_)) for a_ in j['args'] if (a_, os.path.join(folder, a_)) not in items]
    if any(j.get('script') == 'shellfold' for j in jobs):
        if os.path.isfile(os.path.join(folder, 'fold_checkpoint.npz')) or any('--resume' in j['args'] for j in jobs if j.get('script') == 'shellfold'): raise SystemExit('this folder holds a fold checkpoint (or --resume was given): push the next session with --fold ... --resume, not --shellfold (it would rebuild and overwrite the fold)')
        if not os.path.isfile(os.path.join(folder, 'shell_settings.json')): raise SystemExit('a shellfold push needs <folder>/shell_settings.json (shell_run.py settings: matrix, tiles, cpi, wpi, ne, ...)')
        items.append(('shell_settings.json', os.path.join(folder, 'shell_settings.json')))
    _tar(os.path.join(dsd, 'input.tar'), items)
    json.dump(dict(title=slug, id='%s/%s' % (user, slug), licenses=[dict(name='CC0-1.0')]), open(os.path.join(dsd, 'dataset-metadata.json'), 'w'))
    rc, o = kc.run(['datasets', 'create', '-p', dsd, '-q'], timeout=1800); log('dataset:', rc, o.strip()[-200:])
    if rc != 0: raise SystemExit('dataset upload failed: ' + o.strip()[-300:])
    for _ in range(90):
        rc, o = kc.run(['datasets', 'status', '%s/%s' % (user, slug)])
        if 'ready' in o.lower(): break
        time.sleep(10)
    else: raise SystemExit('dataset %s not ready after 15 min (%s): no kernel pushed (it would start without its input)' % (slug, o.strip()[-120:]))
    hard = min(float(hours)*3600, HARD_S) if hours else HARD_S          # S10: --hours 12 let the job run until Kaggle's own 12 h end, so packing its folder raced the kill
    budget = min(BUDGET_S, 0.7*hard) if hours else BUDGET_S
    open(os.path.join(kd, 'yarn_kernel.py'), 'w').write(KERNEL.replace('__JOBS__', repr(json.dumps(jobs))).replace('__BUDGET__', repr(float(budget))).replace('__HARD__', repr(float(hard))))
    ks = slug + '-k'          # the kernel needs a name of its own: the same name as its dataset is refused (409 Conflict, 2026-11-28)
    json.dump(dict(id='%s/%s' % (user, ks), title=ks, code_file='yarn_kernel.py', language='python', kernel_type='script', is_private=True, enable_gpu=bool(gpu), enable_internet=False,
                   dataset_sources=['%s/%s' % (user, slug)], competition_sources=[], kernel_sources=[]), open(os.path.join(kd, 'kernel-metadata.json'), 'w'))
    rc, o = kc.run(['kernels', 'push', '-p', kd] + (['--accelerator', ACCELERATOR] if gpu else []), timeout=600); log('push:', rc, o.strip()[-200:])
    if rc != 0 and kc.run(['kernels', 'status', '%s/%s' % (user, ks)])[0] == 0: rc, o = 0, 'success: the push call failed but the kernel exists. ' + o          # S10: a call cut off after Kaggle took it was recorded as 'push failed' and pushed again
    rec = dict(slug=ks, dataset=slug, user=user, gpu=bool(gpu), jobs=jobs, workdir=wd, pushed=time.strftime('%Y-%m-%dT%H:%M:%S'), state='pushed' if rc == 0 and 'success' in o.lower() else 'push failed', push_out=o.strip()[-300:],
               code=code_version(os.path.join(dsd, 'code.tar')))          # GHOST H 21 Dec (A23): which code made this result
    _wj(os.path.join(folder, 'kaggle.json'), rec); return rec


def status(folder):
    rec = _rj(os.path.join(folder, 'kaggle.json'))
    if not rec: raise SystemExit('no kaggle.json in this folder')
    rc, o = kc.run(['kernels', 'status', '%s/%s' % (rec['user'], rec['slug'])]); s = o.strip().lower()
    if rc != 0: return 'unknown: ' + o.strip()[-120:], rec          # a failed check (network) says nothing about the kernel: 2026-12-08 a failed call was saved as state 'error'
    st ='complete' if 'complete' in s else 'error' if 'error' in s else 'cancelled' if 'cancel' in s else 'running' if 'running' in s else 'queued' if 'queued' in s else ('unknown: ' + o.strip()[-120:])
    if not rec.get('fetched'): rec['state'] = st; rec['checked'] = time.strftime('%Y-%m-%dT%H:%M:%S'); _wj(os.path.join(folder, 'kaggle.json'), rec)
    return st, rec


def cancel(folder, log=print):
    """Stop the Kaggle session of this folder: delete its kernel (frees the GPU slot; as kaggle_controller does for a stuck queue). Returns True when the delete worked."""
    rec = _rj(os.path.join(folder, 'kaggle.json'))
    if not rec or rec.get('fetched') or rec.get('state') in ('fetched', 'cancelled', 'complete', 'error'): return False          # 'fetched' (time) also covers 'job timeout' / 'job failed': a finished kernel is never deleted
    if rec.get('pack'): log('packed session: the kernel also runs ' + ', '.join(rec['pack']) + ' (yarn_pack.py cancel <folder> --all stops them all)'); return False          # ghost I 22 Dec 2026
    rc, o = kc.run(['kernels', 'delete', '%s/%s' % (rec['user'], rec['slug']), '-y']); log('delete:', rc, o.strip()[-200:])
    if rc == 0: rec['state'] = 'cancelled'; rec['checked'] = time.strftime('%Y-%m-%dT%H:%M:%S'); _wj(os.path.join(folder, 'kaggle.json'), rec)
    return rc == 0


def fetch(folder, into=None, log=print, to=None):
    folder = os.path.abspath(folder); rec = _rj(os.path.join(folder, 'kaggle.json')); od = os.path.join(rec['workdir'], 'output'); os.makedirs(od, exist_ok=True)
    # only the job archives and the manifest (2026-12-09): the kernel's output also holds the unpacked code/ tree (thousands of small files), which over a
    # slow link took >10 min and broke off ('Connection broken') before out_<job>.tar arrived
    pat = r'(out_[^/]*\.tar|yarn_manifest\.json)$' if not rec.get('pack') else r'(out_%s\.tar|yarn_manifest\.json)$' % (into or rec['jobs'][0]['name'])          # ghost I 22 Dec: a packed session holds other folders' archives too
    rc, o = kc.run(['kernels', 'output', '%s/%s' % (rec['user'], rec['slug']), '-p', od, '--file-pattern', pat], timeout=3600); log('output:', rc, o.strip()[-200:])
    man = _rj(os.path.join(od, 'yarn_manifest.json'), {}) or {}; name = into or rec['jobs'][0]['name']; tp = os.path.join(od, 'out_%s.tar' % name)
    if not os.path.isfile(tp): raise SystemExit('no output of job %s (manifest: %s)' % (name, json.dumps(man.get('jobs', {}))[:300]))
    ex = os.path.join(od, 'x_' + name); os.makedirs(ex, exist_ok=True)
    with tarfile.open(tp) as tf:
        try: tf.extractall(ex, filter='data')
        except TypeError: tf.extractall(ex)
    run = os.path.join(ex, 'run'); copied = []
    if to:          # the job's whole folder into a NEW folder of its own (2026-12-09: fetching job B into the result folder overwrote job A's files there)
        to = os.path.abspath(to)
        if os.path.exists(to): raise SystemExit('--to %s exists: never overwritten' % to)
        shutil.copytree(run, to); copied = [to]
    for f in ([] if to else sorted(os.listdir(run))):
        if f.startswith(FETCH_PREFIX) and f != 'fold_source.json' and os.path.isfile(os.path.join(run, f)): shutil.copy2(os.path.join(run, f), os.path.join(folder, f)); copied.append(f)
    if not to:          # inputs the KERNEL built (a shellfold job builds the fabric on Kaggle): copied when the local folder lacks them, never overwritten (review 2026-12-11:
        for f in ('fab_axis.csv', 'fab_edges.csv', 'fab_nodes.csv', 'fold_source.json', 'shell_path.npz', 'shell.npz', 'meta.json', 'shellrun'):          # else no built fabric here)
            src, dst = os.path.join(run, f), os.path.join(folder, f)
            if os.path.exists(dst) or not os.path.exists(src): continue
            (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, dst); copied.append(f)
    job = man.get('jobs', {}).get(name, {})
    rec.update(state='fetched' if job.get('status') == 'done' else 'job %s (exit %s)' % (job.get('status', 'unknown'), job.get('exit')), fetched=time.strftime('%Y-%m-%dT%H:%M:%S'), fetched_job=name, manifest=man, copied=copied); _wj(os.path.join(folder, 'kaggle.json'), rec)
    return rec


def run(folder, jobs, gpu=True, poll_s=60, log=print, hours=None):
    rec = push(folder, jobs, gpu, log, hours)
    if rec['state'] != 'pushed': raise SystemExit('push failed: ' + rec.get('push_out', ''))
    while True:
        time.sleep(poll_s); st, rec = status(folder); log(time.strftime('%H:%M:%S'), 'kaggle', st)
        if st in ('complete', 'error', 'cancelled'): break
    return fetch(folder, log=log) if st == 'complete' else rec


def _jobs(a):
    out = []; i = 0
    while i < len(a):
        if a[i] == '--job': out.append(dict(name=a[i + 1], args=a[i + 2].split())); i += 3
        else: i += 1
    return out


def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    cmd, folder = a[0], a[1]
    if cmd in ('push', 'run'):
        jobs = _jobs(a[2:])
        if not jobs: sys.exit('give at least one --job NAME "relax_job arguments"')
        if '--fold' in a:          # shell-guided fold: the arguments are shell_fold.py's (without --run / --out; rules as --rules rules_model.json, copied into the folder)
            for j in jobs: j['script'] = 'fold'
        if '--stretch' in a:          # stretch_test.py on a relaxed folder (relaxed_*, meta.json, fab_axis.csv, fold_checkpoint.npz); the arguments are stretch_test's (without --src / --out)
            for j in jobs: j['script'] = 'stretch'
        if '--shellfold' in a:          # shell run + mesh build + fold in one job (2026-12-10): <folder>/shell_settings.json; the arguments are shell_fold.py's
            for j in jobs: j['script'] = 'shellfold'
        if '--shell' in a:          # session 2: shell-only runs (shell_run.py); each job's argument = a settings file in the folder; fetch each with --into NAME --to NEW_FOLDER
            for j in jobs: j['script'] = 'shell'
        if '--tile' in a:          # tile_sim.py on the folder's meta.json (endless tile: natural curvature kx, ky into tile_result.json); the arguments are tile_sim's (without --folder)
            for j in jobs: j['script'] = 'tile'
        hours = float(a[a.index('--hours') + 1]) if '--hours' in a else None          # 2026-12-13: a shorter session cap (e.g. the GPU quota left): jobs are stopped and packed before it
        r = (push if cmd == 'push' else run)(folder, jobs, gpu='--cpu' not in a, hours=hours); print(json.dumps({k: r.get(k) for k in ('slug', 'state', 'copied')}))
        capped = '--stretch' in a and r.get('fetched') and str(r.get('state')).startswith('job timeout')          # S10: a pull stopped by the time cap is checkpointed and fetched: exit 0, so sim_suite.kaggle_pull resumes it (it gave up)
        if r.get('state') not in ('pushed', 'fetched') and not capped: sys.exit('Kaggle: ' + str(r.get('state')))
    elif cmd == 'status': print(status(folder)[0])
    elif cmd == 'cancel': print('cancelled' if cancel(folder) else 'nothing to cancel or delete failed')
    elif cmd == 'fetch': print(json.dumps(fetch(folder, a[a.index('--into') + 1] if '--into' in a else None, to=a[a.index('--to') + 1] if '--to' in a else None).get('copied')))
    else: sys.exit(__doc__)


if __name__ == '__main__':
    main()
