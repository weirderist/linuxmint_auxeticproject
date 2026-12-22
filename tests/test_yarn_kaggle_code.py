"""yarn_kaggle push records (GHOST H 21 Dec, AUDIT A23 / A26): code_version() gives the git commit, the scripts/ dirty flag and the sha256 of the
shipped code.tar; push() refuses --solver pn on a GPU session before any Kaggle call. No network. Run: python tests/test_yarn_kaggle_code.py"""
import hashlib, os, re, sys, tarfile, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'kaggle'))
import yarn_kaggle as yk
fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)), flush=True)
    if not ok: fails.append(name)
pn = [dict(name='s', script='stretch', args=['--direction', 'wale', '--solver', 'pn', '--rounds', '100'])]
fire = [dict(name='s', script='stretch', args=['--direction', 'wale', '--solver', 'fire'])]
check('pn on a GPU session is refused', bool(yk.gpu_solver_refusal(pn, True)) and 'CPU solver' in yk.gpu_solver_refusal(pn, True))
check('pn on a CPU session passes', yk.gpu_solver_refusal(pn, False) is None)
check('fire on a GPU session passes', yk.gpu_solver_refusal(fire, True) is None)
check('string args are checked too', bool(yk.gpu_solver_refusal([dict(name='f', args='--solver pn --outer 10')], True)))
called = []
yk.kc.username = lambda: called.append(1) or 'nobody'          # must not be reached: the refusal comes first
try: yk.push(tempfile.gettempdir(), pn, gpu=True); check('push refuses pn on GPU', False, 'no SystemExit')
except SystemExit as e: check('push refuses pn on GPU before any Kaggle call', 'CPU solver' in str(e) and not called, (str(e), called))
with tempfile.TemporaryDirectory() as d:
    tp = os.path.join(d, 'code.tar')
    with tarfile.open(tp, 'w') as tf: tf.add(__file__, arcname='x.py')
    cv = yk.code_version(tp)
    check('code_version: 40-hex commit', bool(re.fullmatch(r'[0-9a-f]{40}', cv.get('commit') or '')), cv)
    check('code_version: dirty flag is a bool, paths a list', isinstance(cv.get('scripts_dirty'), bool) and isinstance(cv.get('dirty_paths'), list), cv)
    check('code_version: sha256 of the shipped tar', cv.get('code_tar_sha256') == hashlib.sha256(open(tp, 'rb').read()).hexdigest(), cv)
# S10 22 Dec: a push never loses or doubles a run; the job always ends before Kaggle's 12 h; a resume carries every earlier record. The Kaggle CLI is a stub.
import json
job = lambda: [dict(name='s', script='stretch', args=['--direction', 'biaxial', '--resume'])]; quiet = lambda *a: None
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, 'run'); os.makedirs(f); os.makedirs(os.path.join(d, 'scripts')); kj = os.path.join(f, 'kaggle.json'); calls = []; ans = {}
    for n in ('stretch_state.pkl', 'axis_biax0.000.csv', 'precut_biax0.100.csv', 'axis_grip0.000.csv', 'biaxial_curve.csv', 'biaxial_summary.json', 'source_gate.json', 'material_coords.csv'): open(os.path.join(f, n), 'w').write('x')
    yk.SCRIPTS = os.path.join(d, 'scripts'); yk.pc.ws_home = lambda: d; yk.kc.username = lambda: 'u'; yk.time.sleep = quiet
    yk.kc.run = lambda a, **k: (calls.append(a[:2]), ans.get(tuple(a[:2]), (0, 'ready successfully pushed')))[1]
    old = dict(user='u', slug='old-k', state='running', jobs=[], workdir=d); json.dump(old, open(kj, 'w'))
    def pushed():
        calls.clear()
        try: return yk.push(f, job(), gpu=False, log=quiet, hours=12)
        except SystemExit as e: return str(e)
    for live in ('KernelWorkerStatus.RUNNING', 'KernelWorkerStatus.COMPLETE'):
        ans[('kernels', 'status')] = (0, live); r = pushed()
        check('a second push into a folder with an unfetched run is refused (%s)' % live, isinstance(r, str) and 'old-k' in r and calls == [['kernels', 'status']] and json.load(open(kj))['slug'] == 'old-k', (r, calls))
    def fetched(): json.dump(dict(old, state='job timeout (exit timeout)', fetched='2026-12-22T07:52:00'), open(kj, 'w'))
    fetched()
    ans[('datasets', 'status')] = (1, 'not yet'); r = pushed()
    check('a dataset that never gets ready: no kernel is pushed', isinstance(r, str) and 'no kernel pushed' in r and ['kernels', 'push'] not in calls, r)
    del ans[('datasets', 'status')]; ans[('kernels', 'push')] = (124, 'timed out'); fetched(); r = pushed()
    check('a push call that timed out after Kaggle took the kernel is recorded as pushed', isinstance(r, dict) and r['state'] == 'pushed', r)
    ans[('kernels', 'status')] = (1, '404'); fetched(); r = pushed(); check('a push that really failed stays push failed', isinstance(r, dict) and r['state'] == 'push failed', r)
    ans.clear(); fetched(); r = pushed(); src = open(os.path.join(r['workdir'], 'kernel', 'yarn_kernel.py')).read()
    check('--hours 12 still stops the job at 11.5 h, before the 12 h session end', 'HARD_S = 41400.0' in src, re.findall(r'HARD_S = \S+', src))
    with tarfile.open(os.path.join(r['workdir'], 'dataset', 'input.tar')) as tf: got = set(tf.getnames())
    check('a resume carries the biaxial, pre-cut and source-gate records', set(os.listdir(f)) - {'kaggle.json'} <= got, got)
    def exit_of(state, lane):
        yk.run = lambda *a, **k: dict(slug='s', state=state, fetched='t'); sys.argv = ['yk', 'run', f, lane, '--cpu', '--job', 's', 'x']
        try: yk.main(); return 0
        except SystemExit as e: return e.code
    check('run: a pull stopped by the time cap exits 0 (sim_suite then resumes it)', exit_of('job timeout (exit timeout)', '--stretch') == 0)
    check('run: a failed pull and a capped fold do not', bool(exit_of('job failed (exit 1)', '--stretch')) and bool(exit_of('job timeout (exit timeout)', '--fold')))
    # continue_run: the source's results stay behind
    import numpy as np, subprocess
    s = os.path.join(d, 'src'); os.makedirs(os.path.join(s, 'strain', 'wale')); np.savez(os.path.join(s, 'fold_checkpoint.npz'), phase='done', k=5); json.dump(dict(args=dict(outer=5)), open(os.path.join(s, 'fold_source.json'), 'w'))
    for n in ('relaxed_axis.csv', 'relaxed_l0.csv', 'state.json', 'fold_summary.json', 'kaggle.json', 'fab_axis.csv', 'edge_ties.csv'): open(os.path.join(s, n), 'w').write('{}')
    p = subprocess.run([sys.executable, os.path.join(HERE, '..', 'scripts', 'kaggle', 'continue_run.py'), s, s + '-c', '9'], capture_output=True, text=True)
    check('continue_run copies the inputs, not the results of the source', p.returncode == 0 and sorted(os.listdir(s + '-c')) == ['edge_ties.csv', 'fab_axis.csv', 'fold_checkpoint.npz', 'fold_source.json'], (p.stderr[-300:], os.path.isdir(s + '-c') and os.listdir(s + '-c')))
print('ALL OK' if not fails else 'FAILURES: %s' % fails)
sys.exit(1 if fails else 0)
