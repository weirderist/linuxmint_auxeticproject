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
print('ALL OK' if not fails else 'FAILURES: %s' % fails)
sys.exit(1 if fails else 0)
