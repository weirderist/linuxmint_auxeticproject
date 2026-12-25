"""yarn_pack.py (several independent jobs in one Kaggle CPU session): the kernel text runs here on STUB job scripts (sleep + write a file; no simulation, no network).
Checks: jobs overlap in time and never exceed the worker count; a crashing job and a job over the time cap do not touch the others; an input Kaggle unpacked is still found;
one output archive per job, read back by yarn_kaggle.fetch; refusals; yarn_kaggle.cancel refuses on a packed folder."""
import json, os, shutil, subprocess, sys, tarfile, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'kaggle'))
import yarn_kaggle as yk, yarn_pack as yp
bad = []
def ok(name, c, info=''):
    print(('PASS ' if c else 'FAIL ') + name + ((' ' + str(info)) if info != '' else ''), flush=True)
    if not c: bad.append(name)
T = tempfile.mkdtemp(prefix='yarn_pack_')
try:
    sc = os.path.join(T, 'scripts'); os.makedirs(os.path.join(sc, 'yarn_model')); os.makedirs(os.path.join(sc, 'shell_derived_target')); os.makedirs(os.path.join(sc, 'campaigns'))
    stub = ("import sys, os, time, json\na = sys.argv[1:]; d = a[a.index('--out') + 1]; t0 = time.time(); s = float(a[a.index('--sleep') + 1]) if '--sleep' in a else 0.2\n"
            "print('job in', d, flush=True)\nif '--boom' in a: raise SystemExit(3)\ntime.sleep(s)\n"
            "json.dump([t0, time.time(), open(os.path.join(d, 'meta.json')).read() if os.path.exists(os.path.join(d, 'meta.json')) else None], open(os.path.join(d, 'stretch_%s.json' % ('built' if '--build-only' in a else 'summary')), 'w'))\n")
    for p in (('yarn_model', 'stretch_test.py'), ('shell_derived_target', 'shell_fold.py'), ('campaigns', 'shell_run.py')): open(os.path.join(sc, *p), 'w').write(stub)
    F = []
    for k in range(5):
        f = os.path.join(T, 'res', 'f%d' % k); os.makedirs(f); F.append(f); json.dump(dict(id=k), open(os.path.join(f, 'meta.json'), 'w')); json.dump({}, open(os.path.join(f, 'shell_settings.json'), 'w'))
    yk.SCRIPTS = sc
    runs = yp.check([dict(folder=F[0], script='stretch', args=['--sleep', '1.5']), dict(folder=F[1], script='stretch', args=['--sleep', '1.5']), dict(folder=F[2], script='stretch', args=['--boom']),
                     dict(folder=F[3], script='stretch', args=['--sleep', '60']), dict(folder=F[4], script='shellfold', args=['--sleep', '1'])])
    dsd = os.path.join(T, 'wd', 'dataset'); W = os.path.join(T, 'wd', 'output'); os.makedirs(dsd); os.makedirs(W); yp.build(runs, dsd)
    ok('one archive per run + the code', sorted(os.listdir(dsd)) == ['code.pack', 'p0.pack', 'p1.pack', 'p2.pack', 'p3.pack', 'p4.pack'])
    u = os.path.join(dsd, 'p1'); os.makedirs(u)          # as if Kaggle had unpacked this one
    with tarfile.open(os.path.join(dsd, 'p1.pack')) as tf: tf.extractall(u)
    os.remove(os.path.join(dsd, 'p1.pack'))
    ker = os.path.join(T, 'k.py'); open(ker, 'w').write(yp.kernel_text([{k: r[k] for k in ('name', 'script', 'args')} for r in runs], workers=2, budget=1000, hard=6, poll=0.05))
    t = time.time(); p = subprocess.run([sys.executable, ker], env=dict(os.environ, PACK_W=W, PACK_IN=dsd), capture_output=True, text=True, timeout=120); w = time.time() - t
    ok('kernel ends by itself', p.returncode == 0, p.stderr[-300:]); man = json.load(open(os.path.join(W, 'yarn_manifest.json'))); st = {k: v['status'] for k, v in man['jobs'].items()}
    ok('a crash and a timeout stay with their own job', st == dict(p0='done', p1='done', p2='failed', p3='timeout', p4='done'), st)
    ok('session cut at the cap, not at the slow job', w < 20, '%.1f s' % w)
    X = {}
    for r in runs:
        with tarfile.open(os.path.join(W, 'out_%s.tar' % r['name'])) as tf: tf.extractall(os.path.join(T, 'x', r['name']))
        q = os.path.join(T, 'x', r['name'], 'run', 'stretch_summary.json'); X[r['name']] = json.load(open(q)) if os.path.exists(q) else None
    ok('two workers: the first two jobs overlap', min(X['p0'][1], X['p1'][1]) - max(X['p0'][0], X['p1'][0]) > 0.5)
    ok('every job got its own input', json.loads(X['p0'][2])['id'] == 0 and json.loads(X['p1'][2])['id'] == 1 and json.loads(X['p4'][2])['id'] == 4)
    ok('shellfold: shell, build and fold steps ran', os.path.exists(os.path.join(T, 'x', 'p4', 'run', 'stretch_built.json')) and 'PRE: ' in open(os.path.join(T, 'x', 'p4', 'run', 'relax.log')).read())
    ok('manifest has the numbers that size the next pack', all(k in man['jobs']['p0'] for k in ('seconds', 'cpu_seconds', 'peak_rss_mb')) and man['workers'] == 2)
    # the Linux branch (Kaggle): os.wait4, exit status, CPU pinning, emulated here by a shim in front of the kernel text (no Linux on this PC: the logic is tested, not the system calls)
    shim = '''
import os, subprocess
_P = {}; _Popen = subprocess.Popen; PINS = []
def _po(c, preexec_fn=None, **k):
    p = _Popen(c, **k); _P[p.pid] = p; preexec_fn and preexec_fn(); return p
subprocess.Popen = _po; os.WNOHANG = 1; os.sched_getaffinity = lambda p: {0, 1, 2, 3}; os.sched_setaffinity = lambda p, c: PINS.append(sorted(c))
class _RU: ru_utime, ru_stime, ru_maxrss = 1.5, 0.5, 512000
def _w4(pid, fl): rc = _P[pid].poll(); return (0, 0, _RU) if rc is None else (pid, (rc & 0xff) << 8, _RU)
os.wait4 = _w4; os.waitstatus_to_exitcode = lambda st: st >> 8
import atexit, json; atexit.register(lambda: json.dump(PINS, open(os.path.join(os.environ['PACK_W'], 'pins.json'), 'w')))
'''
    W2 = os.path.join(T, 'wd2'); os.makedirs(W2); open(ker, 'w').write(shim + yp.kernel_text([{k: r[k] for k in ('name', 'script', 'args')} for r in runs if r['name'] != 'p3'], budget=1000, hard=30, poll=0.05))
    p = subprocess.run([sys.executable, ker], env=dict(os.environ, PACK_W=W2, PACK_IN=dsd), capture_output=True, text=True, timeout=60); m2 = json.load(open(os.path.join(W2, 'yarn_manifest.json'))) if p.returncode == 0 else {}
    ok('Linux branch: states, exit code, CPU seconds (summed over a job\'s steps), RAM', p.returncode == 0 and {k: v['status'] for k, v in m2['jobs'].items()} == dict(p0='done', p1='done', p2='failed', p4='done') and m2['jobs']['p2']['exit'] == 3
       and m2['jobs']['p0']['cpu_seconds'] == 2.0 and m2['jobs']['p4']['cpu_seconds'] == 6.0 and m2['jobs']['p0']['peak_rss_mb'] == 500, p.stderr[-300:] or m2.get('jobs'))
    ok('Linux branch: as many workers as cores, one core each', m2.get('workers') == 4 and {tuple(x) for x in json.load(open(os.path.join(W2, 'pins.json')))} == {(0,), (1,), (2,), (3,)})
    # the unchanged fetch reads one job of the pack from the shared kernel
    calls = []; yk.kc.run = lambda c, timeout=None: (calls.append(c), (0, 'ok'))[1]
    for r in runs: yk._wj(os.path.join(r['folder'], 'kaggle.json'), dict(slug='s', user='u', workdir=os.path.join(T, 'wd'), jobs=[dict(name=r['name'], args=r['args'], script=r['script'])], pack=['f0', 'f1', 'f2', 'f3', 'f4'], state='running'))
    r1 = yk.fetch(F[1], log=lambda *a: None); r2 = yk.fetch(F[2], log=lambda *a: None)
    ok('yarn_kaggle.fetch: own job, own state', r1['state'] == 'fetched' and r2['state'].startswith('job failed') and json.loads(json.load(open(os.path.join(F[1], 'stretch_summary.json')))[2])['id'] == 1, (r1['state'], r2['state']))
    ok('fetch downloads only its own archive', any('out_p1' in str(c) for c in calls) and not any('[^/]*' in str(c) for c in calls))
    calls.clear(); c = yk.cancel(F[0], log=lambda *a: None); ok('yarn_kaggle.cancel refuses on a packed folder', c is False and not calls)
    def refuses(rs):
        try: yp.check(rs); return False
        except SystemExit: return True
    ok('refusals: one run, a folder twice, unknown lane, fire', refuses([dict(folder=F[0], script='stretch', args=[])]) and refuses([dict(folder=F[0], script='stretch', args=[])]*2)
       and refuses([dict(folder=F[0], script='relax', args=[]), dict(folder=F[1], script='stretch', args=[])]) and refuses([dict(folder=F[0], script='fold', args=['--solver', 'fire']), dict(folder=F[1], script='stretch', args=[])]))
    gp = yp.check([dict(folder=F[k], script='shellfold', args=['--final-solver', 'pn', '--solver', 'fire']) for k in (0, 1)]); ok('two GPU folds share a session, one card each; a pn final solver is no GPU job', all(map(yp.fire, gp)) and not yp.fire(dict(args=['--final-solver', 'fire'])) and 'CUDA_VISIBLE_DEVICES=str(self.slot)' in yp.kernel_text([]))
    rs, w_, h_ = yp.parse(['--workers', '3', '--run', 'a', '--stretch', '--direction wale', '--hours', '6', '--run', 'b', 'fold', '--resume']); ok('command line', [r['script'] for r in rs] == ['stretch', 'fold'] and rs[0]['args'] == ['--direction', 'wale'] and (w_, h_) == (3, 6.0))
finally: shutil.rmtree(T, ignore_errors=True)
print('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad)); sys.exit(1 if bad else 0)
