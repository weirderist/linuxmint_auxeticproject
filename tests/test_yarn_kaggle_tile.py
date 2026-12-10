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
    def fake_push(folder, jobs, gpu=True, log=print): got.update(folder=folder, jobs=jobs, gpu=gpu); return dict(slug='x', state='pushed')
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
    yk.push = real_push

    # 2. real push (CPU) of a tile job and of a fold job
    def pushed(jobs, folder):
        calls.clear(); rec = yk.push(folder, jobs, gpu=False, log=lambda *a: None)
        kd = os.path.join(rec['workdir'], 'kernel')
        meta = json.load(open(os.path.join(kd, 'kernel-metadata.json'))); src = open(os.path.join(kd, 'yarn_kernel.py')).read()
        push_cmd = [c for c in calls if c[:2] == ['kernels', 'push']][0]
        assert rec['state'] == 'pushed' and meta['enable_gpu'] is False and '--accelerator' not in push_cmd, (rec['state'], meta, push_cmd)
        m = re.search(r"JOBS = json.loads\((.*?)\); BUDGET_S", src); k_jobs = json.loads(eval(m.group(1)))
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

# 3. kernel template: the tile / fold branches build the right command (exec of those lines with fake paths)
lines = {l.strip().split("'")[3]: l.strip() for l in yk.KERNEL.splitlines() if l.strip().startswith("if j.get('script') ==")}
assert set(lines) == {'fold', 'stretch', 'tile'}, lines.keys()
def build(script):
    env = dict(sys=type('S', (), dict(executable='PY')), os=os, W='/w', d='/w/run_t', j=dict(name='t', args=['--a', 'b'], script=script), cmd=['dflt'])
    stmt = lines[script].split(':', 1)[1].strip(); exec(stmt, env); return env['cmd']
tc = build('tile'); assert tc[0] == 'PY' and tc[1] == os.path.join('/w', 'code', 'scripts', 'yarn_model', 'tile_sim.py') and tc[2:] == ['--folder', '/w/run_t', '--a', 'b'], tc
fc = build('fold'); assert fc[1].endswith(os.path.join('shell_derived_target', 'shell_fold.py')) and fc[2:4] == ['--run', os.path.join('/w/run_t', 'shellrun')] and fc[4:6] == ['--out', '/w/run_t'] and fc[-2:] == ['--a', 'b'], fc
# a job with no script keeps the relax_job default
assert "relax_job.py'), '--folder', d] + j['args']" in yk.KERNEL
print('ALL OK')
