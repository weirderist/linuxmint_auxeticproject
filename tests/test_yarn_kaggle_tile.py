"""yarn_kaggle --tile and --cpu fold jobs (caveat 25, 2026-12-09): job scripts, kernel JOBS, kernel metadata, push command, kernel tile branch.
Kaggle CLI and ws_home are mocked (no network, no token). Run: python tests/test_yarn_kaggle_tile.py"""
import json, os, re, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'kaggle'))
import yarn_kaggle as yk

calls = []
def fake_run(args, **k):
    calls.append(list(args))
    if args[:2] == ['datasets', 'status']: return 0, 'ready'
    if args[:2] == ['kernels', 'push']: return 0, 'Kernel version 1 successfully pushed'
    return 0, 'ok'
yk.kc.run = fake_run; yk.kc.username = lambda: 'tester'
with tempfile.TemporaryDirectory() as ws:
    yk.pc.ws_home = lambda: ws
    # 1. main() with --tile: every job is a tile job (push stubbed so main only parses)
    got = {}
    def fake_push(folder, jobs, gpu=True, log=print, hours=None): got.update(folder=folder, jobs=jobs, gpu=gpu, hours=hours); return dict(slug='x', state='pushed')
    real_push = yk.push; yk.push = fake_push
    sv = sys.argv
    sys.argv = ['yarn_kaggle.py', 'push', 'F', '--tile', '--cpu', '--job', 'a', '--contact-outer auto', '--job', 'b', '--curl-size-free']
    yk.main(); sys.argv = sv
    assert [j['script'] for j in got['jobs']] == ['tile', 'tile'] and got['gpu'] is False, got
    assert got['jobs'][0]['args'] == ['--contact-outer', 'auto'] and got['jobs'][1]['args'] == ['--curl-size-free'], got
    sys.argv = ['yarn_kaggle.py', 'push', 'F', '--fold', '--cpu', '--job', 'f', '--stages 1']; yk.main(); sys.argv = sv
    assert got['jobs'][0]['script'] == 'fold' and got['gpu'] is False
    sys.argv = ['yarn_kaggle.py', 'push', 'F', '--job', 'p', '--solver fire']; yk.main(); sys.argv = sv
    assert 'script' not in got['jobs'][0] and got['gpu'] is True
    sys.argv = ['yarn_kaggle.py', 'push', 'F', '--stretch', '--hours', '5', '--job', 'w', '--solver fire']; yk.main(); sys.argv = sv          # 2026-12-13: --hours caps the session
    assert got['hours'] == 5.0 and yk.HARD_S == 11.5*3600 and got['jobs'][0]['args'] == ['--solver', 'fire'], (yk.HARD_S, got)          # passed to push, module defaults untouched
    yk.push = real_push

    # 2. real push (CPU) of a tile job and of a fold job
    def pushed(jobs, folder):
        calls.clear(); rec = yk.push(folder, jobs, gpu=False, log=lambda *a: None)
        kd = os.path.join(rec['workdir'], 'kernel')
        meta = json.load(open(os.path.join(kd, 'kernel-metadata.json'))); src = open(os.path.join(kd, 'yarn_kernel.py')).read()
        push_cmd = [c for c in calls if c[:2] == ['kernels', 'push']][0]
        assert rec['state'] == 'pushed' and meta['enable_gpu'] is False and '--accelerator' not in push_cmd, (rec['state'], meta, push_cmd)
        m = re.search(r"JOBS = json.loads\((.*?)\); BUDGET_S", src); k_jobs = json.loads(eval(m.group(1)))
        os.remove(os.path.join(folder, 'kaggle.json'))          # S10 22 Dec: a second push into a folder with an unfetched run is refused; this fixture folder is reused
        return k_jobs
    with tempfile.TemporaryDirectory() as fd:
        for f in ('fab_axis.csv', 'fab_nodes.csv', 'meta.json'): open(os.path.join(fd, f), 'w').write('x')
        kj = pushed([dict(name='t', args=['--contact-outer', 'auto'], script='tile')], fd)
        assert kj == [dict(name='t', args=['--contact-outer', 'auto'], script='tile')], kj
        # fold: needs fold_source.json naming a shell run with the three files
        sr = os.path.join(fd, 'srcrun'); os.makedirs(sr)
        for f in ('settings.json', 'metrics.json', 'shell.npz'): open(os.path.join(sr, f), 'w').write('{}')
        json.dump(dict(source_run=sr), open(os.path.join(fd, 'fold_source.json'), 'w'))
        kj = pushed([dict(name='f', args=['--stages', '1'], script='fold')], fd)
        assert kj[0]['script'] == 'fold'
        import tarfile
        # input.tar of the last push carries the shell run
        last = sorted(os.listdir(os.path.join(ws, 'kaggle_yarn')))[-1]
        with tarfile.open(os.path.join(ws, 'kaggle_yarn', last, 'dataset', 'input.tar')) as tf: names = tf.getnames()
        assert 'shellrun/shell.npz' in names and 'fold_source.json' in names, names
        # a stretch RESUME push carries the earlier steps' files (review 2026-12-11)
        sd = os.path.join(fd, 'st'); os.makedirs(sd)
        for f in ('meta.json', 'stretch_state.pkl', 'stretch_curve.csv', 'axis_grip0.000.csv', 'axis_grip0.050.csv', 'fab_axis.csv'): open(os.path.join(sd, f), 'w').write('x')
        pushed([dict(name='w2', args=['--resume'], script='stretch')], sd)
        last = sorted(os.listdir(os.path.join(ws, 'kaggle_yarn')))[-1]
        with tarfile.open(os.path.join(ws, 'kaggle_yarn', last, 'dataset', 'input.tar')) as tf: names = tf.getnames()
        assert {'axis_grip0.000.csv', 'axis_grip0.050.csv', 'stretch_curve.csv', 'stretch_state.pkl'} <= set(names), names
        # session 2: a shell-only job carries its settings file; a missing one is refused
        open(os.path.join(fd, 'anas_orient.json'), 'w').write('{}')
        kj = pushed([dict(name='o', args=['anas_orient.json'], script='shell')], fd); assert kj[0]['script'] == 'shell'
        last = sorted(os.listdir(os.path.join(ws, 'kaggle_yarn')))[-1]
        with tarfile.open(os.path.join(ws, 'kaggle_yarn', last, 'dataset', 'input.tar')) as tf: assert 'anas_orient.json' in tf.getnames()
        try: yk.push(fd, [dict(name='x', args=['nope.json'], script='shell')], gpu=False, log=lambda *a: None); raise SystemExit('FAIL: missing settings accepted')
        except SystemExit as e: assert 'settings file' in str(e), e
        # a plain fetch (no --to) of a job that built its fabric on Kaggle copies the built inputs the local folder lacks, and never overwrites (review 2026-12-11)
        lf = os.path.join(fd, 'local'); os.makedirs(lf); open(os.path.join(lf, 'meta.json'), 'w').write('LOCAL')
        wdir = os.path.join(fd, 'wd'); od = os.path.join(wdir, 'output'); os.makedirs(od)
        json.dump(dict(user='tester', slug='s', workdir=wdir, jobs=[dict(name='s1', args=[])]), open(os.path.join(lf, 'kaggle.json'), 'w'))
        src_run = os.path.join(fd, 'kr', 'run'); os.makedirs(os.path.join(src_run, 'shellrun'))
        for f in ('fab_axis.csv', 'fab_nodes.csv', 'fold_source.json', 'relaxed_axis.csv', 'meta.json', 'shellrun/settings.json'): open(os.path.join(src_run, f), 'w').write('KAGGLE')
        with tarfile.open(os.path.join(od, 'out_s1.tar'), 'w') as tf: tf.add(src_run, arcname='run')
        json.dump(dict(jobs=dict(s1=dict(status='done'))), open(os.path.join(od, 'yarn_manifest.json'), 'w'))
        yk.fetch(lf, log=lambda *a: None)
        got = {f: open(os.path.join(lf, f)).read() for f in ('fab_axis.csv', 'fab_nodes.csv', 'fold_source.json', 'relaxed_axis.csv', 'shellrun/settings.json')}
        assert all(v == 'KAGGLE' for v in got.values()), got
        assert open(os.path.join(lf, 'meta.json')).read() in ('LOCAL', 'KAGGLE')          # meta.json follows the old prefix rule (result meta); built files are never overwritten

# 3. kernel template: the tile / fold branches build the right command (exec of those lines with fake paths)
lines = {l.strip().split("'")[3]: l.strip() for l in yk.KERNEL.splitlines() if l.strip().startswith("if j.get('script') ==")}
assert set(lines) == {'fold', 'stretch', 'tile', 'shellfold', 'shell'}, lines.keys()
# shellfold (2026-12-10): the shell run, then the mesh build, then the fold, in that order, from the uploaded shell_settings.json
K = yk.KERNEL; i1, i2, i3 = K.index("'shell_run.py'), '--settings', os.path.join(d, 'shell_settings.json')"), K.index("'--build-only'] + j['args']"), K.index("cmd = [sys.executable, fsd, '--run', sr, '--out', d] + j['args']")
assert i1 < i2 < i3 and 'if rc != 0: break' in K, 'shellfold chain order'
assert K.index("shutil.copy(os.path.join(d, 'shell_settings.json'), os.path.join(sr, 'settings.json'))") < i1, 'the shell run folder gets settings.json (shell_fold reads it) before the shell run'
# resume safety (K 2026-12-10): a shellfold job refuses a folder with a fold checkpoint (or --resume): push and kernel both
import tempfile
with tempfile.TemporaryDirectory() as td:
    open(os.path.join(td, 'shell_settings.json'), 'w').write('{}'); open(os.path.join(td, 'fold_checkpoint.npz'), 'wb').write(b'x')
    try: yk.push(td, [dict(name='s2', args=['--solver', 'lbfgs'], script='shellfold')]); refused = False
    except SystemExit as e: refused = 'fold checkpoint' in str(e)
    assert refused, 'push of a shellfold job onto a fold checkpoint must be refused'
assert "os.path.exists(os.path.join(d, 'fold_checkpoint.npz')) or '--resume' in j['args']: raise SystemExit" in K, 'kernel guard'
# session 2 of a fold BUILT ON KAGGLE (shellfold): fold_source.json records a Kaggle path; fold_inputs must take the fetched shellrun/ instead
with tempfile.TemporaryDirectory() as td:
    os.makedirs(os.path.join(td, 'shellrun'))
    for f in ('settings.json', 'metrics.json', 'shell.npz'): open(os.path.join(td, 'shellrun', f), 'w').write('x')
    json.dump(dict(source_run='/kaggle/working/run_s1/shellrun'), open(os.path.join(td, 'fold_source.json'), 'w'))
    it = dict(yk.fold_inputs(td)); assert all(it['shellrun/' + f] == os.path.join(td, 'shellrun', f) for f in ('settings.json', 'metrics.json', 'shell.npz')) and 'fold_source.json' in it, it
# the kernel finds a shellfold input that Kaggle UNPACKED (2026-12-10: the first strip push failed: only fab_axis.csv was looked for). The kernel's own
# input lines are run against a temporary /kaggle/input laid out as Kaggle does (code tree + an unpacked input folder holding only shell_settings.json)
import shutil as _sh, glob as _gl, tarfile as _tf
src_lines = K[K.index('itar = sorted('):K.index("    else: raise SystemExit('no input.tar, no fab_axis.csv")] + "    else: raise SystemExit('none')" + chr(10)
with tempfile.TemporaryDirectory() as ki:
    os.makedirs(os.path.join(ki, 'ds', 'code', 'scripts', 'run_knit')); open(os.path.join(ki, 'ds', 'code', 'scripts', 'run_knit', 'fab_axis.csv'), 'w').write('course,x,y,z' + chr(10))
    os.makedirs(os.path.join(ki, 'ds', 'input')); open(os.path.join(ki, 'ds', 'input', 'shell_settings.json'), 'w').write('{"ne": 10}')
    _glob_lin = type('G', (), dict(glob=staticmethod(lambda pat, recursive=False: [q.replace(os.sep, '/') for q in _gl.glob(pat, recursive=recursive)])))          # Kaggle runs Linux: forward slashes, as the kernel's '/scripts/' filter expects
    env = dict(os=os, glob=_glob_lin, shutil=_sh, tarfile=_tf, JOBS=[]); exec(src_lines.replace('/kaggle/input', ki.replace(os.sep, '/')), env)
    dest = os.path.join(ki, 'run'); os.makedirs(dest); env['put_input'](dest)
    assert os.path.isfile(os.path.join(dest, 'shell_settings.json')) and not os.path.exists(os.path.join(dest, 'fab_axis.csv')), os.listdir(dest)
import ast; ast.parse(K.replace('__JOBS__', repr('[]')).replace('__BUDGET__', '1.0').replace('__HARD__', '2.0'))          # the kernel template parses
def build(script):
    env = dict(sys=type('S', (), dict(executable='PY')), os=os, W='/w', d='/w/run_t', j=dict(name='t', args=['--a', 'b'], script=script), cmd=['dflt'])
    stmt = lines[script].split(':', 1)[1].strip(); exec(stmt, env); return env['cmd']
tc = build('tile'); assert tc[0] == 'PY' and tc[1] == os.path.join('/w', 'code', 'scripts', 'yarn_model', 'tile_sim.py') and tc[2:] == ['--folder', '/w/run_t', '--a', 'b'], tc
fc = build('fold'); assert fc[1].endswith(os.path.join('shell_derived_target', 'shell_fold.py')) and fc[2:4] == ['--run', os.path.join('/w/run_t', 'shellrun')] and fc[4:6] == ['--out', '/w/run_t'] and fc[-2:] == ['--a', 'b'], fc
# a job with no script keeps the relax_job default
assert "relax_job.py'), '--folder', d] + j['args']" in yk.KERNEL
print('ALL OK')
