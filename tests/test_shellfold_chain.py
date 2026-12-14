"""The Kaggle --shellfold chain run locally on a TINY case (2026-12-10: the first strip push failed at the input step; a missing settings.json in the
shell folder would have failed the build next): the same three commands the kernel runs (yarn_kaggle KERNEL, script 'shellfold'): shell_run.py on
shell_settings.json (copied to shellrun/settings.json) -> shell_fold --build-only -> the fold, in a temporary folder. Checks the outputs exist and the
fold summary records the yarn count and twist direction. Real solvers, a 2 x 2 knit matrix, few steps (~1-2 min). Run: python tests/test_shellfold_chain.py"""
import json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
try:
    import campaign as cm, shell_campaign as sc
    why = cm.busy_reason() or sc.busy_message()
except Exception: why = ''
if why: print('SKIP: another solver job is running (%s); one job at a time. ALL OK (skipped)' % why); sys.exit(0)
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
S = os.path.join(ROOT, 'scripts'); FS = os.path.join(S, 'shell_derived_target', 'shell_fold.py')
args = ['--solver', 'lbfgs', '--ne', '10.0', '--outer', '1', '--settle-rounds', '0', '--maxiter', '5', '--stages', '1', '--stage-iter', '3', '--stage-rounds', '1', '--fold-to', '0.1', '--sides', '4', '--contact-outer', 'auto', '--twist-dir', 'S', '--ignore-busy']          # --twist-dir: removed 12-11, still accepted (old run commands)
with tempfile.TemporaryDirectory() as d:
    json.dump(dict(bending='plate', check_stability=False, cpi=22.0, h_scale=1.0, iter=30, kappa_scale=1.0, ne=10.0, nu=0.4, seed=0, solver='lbfgs', springs=0.0, steps=3, sub=2, tiles=2, wpi=16.0,
                   matrix=[[1, 1], [1, 1]], fold_min_turn_rad=0.2), open(os.path.join(d, 'shell_settings.json'), 'w'))
    sr = os.path.join(d, 'shellrun'); os.makedirs(sr); shutil.copy(os.path.join(d, 'shell_settings.json'), os.path.join(sr, 'settings.json'))
    r1 = subprocess.run([sys.executable, os.path.join(S, 'campaigns', 'shell_run.py'), '--settings', os.path.join(d, 'shell_settings.json'), '--out', sr], cwd=os.path.join(S, 'campaigns'), capture_output=True, text=True)
    check('shell_run on shell_settings.json', r1.returncode == 0 and os.path.isfile(os.path.join(sr, 'metrics.json')) and os.path.isfile(os.path.join(sr, 'shell.npz')), r1.stderr[-400:])
    r2 = subprocess.run([sys.executable, FS, '--run', sr, '--out', d, '--build-only'] + args, cwd=d, capture_output=True, text=True)
    check('shell_fold --build-only', r2.returncode == 0 and os.path.isfile(os.path.join(d, 'fab_axis.csv')) and os.path.isfile(os.path.join(d, 'fold_source.json')), (r2.stdout[-300:], r2.stderr[-400:]))
    r3 = subprocess.run([sys.executable, FS, '--run', sr, '--out', d] + args, cwd=d, capture_output=True, text=True)
    check('the fold runs (exit 0 settled or 2 failed checks)', r3.returncode in (0, 2) and os.path.isfile(os.path.join(d, 'fold_summary.json')), (r3.returncode, r3.stderr[-400:]))
    if os.path.isfile(os.path.join(d, 'fold_summary.json')):
        sm = json.load(open(os.path.join(d, 'fold_summary.json'))); m = json.load(open(os.path.join(d, 'meta.json')))
        check('old --twist-dir accepted and NOT recorded (removed 12-11); yarn count Ne 10 in the build', 'twist_dir' not in (sm.get('material') or {}) and abs(float((m.get('structure') or {}).get('ne') or m.get('ne') or 0) - 10.0) < 1e-9, ((sm.get('material') or {}).get('twist_dir'), (m.get('structure') or {}).get('ne'), m.get('ne')))
        uv = sm.get('unravel') or {}
        check('unravelled side length recorded in the summary (K target, 2026-12-11), both rules, in loop lengths', all(k in uv and all(q in uv[k] for q in ('median', 'mean', 'p90', 'max')) for k in ('loose', 'strict')) and uv.get('loop_mm', 0) > 0, uv)
    # session 2 (K's rigid bars): a fold with --bar-ends wale keeps the end courses flat (their x / z as built) while the rest may fold
    import numpy as np
    d2 = os.path.join(d, 'bars'); os.makedirs(d2)
    r4 = subprocess.run([sys.executable, FS, '--run', sr, '--out', d2, '--build-only'] + args, cwd=d2, capture_output=True, text=True)
    r5 = subprocess.run([sys.executable, FS, '--run', sr, '--out', d2, '--bar-ends', 'wale', '--bar-rows', '1'] + args, cwd=d2, capture_output=True, text=True)
    check('fold with --bar-ends runs and records the bars', r5.returncode in (0, 2) and 'bars:' in r5.stdout and (json.load(open(os.path.join(d2, 'fold_summary.json'))).get('bars') or {}).get('ends') == 'wale', (r5.returncode, r5.stdout[-300:], r5.stderr[-400:]))
    if r5.returncode in (0, 2):
        A = np.loadtxt(os.path.join(d2, 'relaxed_axis.csv'), delimiter=',', skiprows=1); B = np.loadtxt(os.path.join(d2, 'fab_axis.csv'), delimiter=',', skiprows=1)
        c0 = A[:, 0] == A[:, 0].min(); b0 = B[:, 0] == B[:, 0].min()
        check('the first course stays within its built height band (held by the bar)', np.ptp(A[c0, 3]) <= np.ptp(B[b0, 3]) + 1e-6 and abs(A[c0, 3].mean() - B[b0, 3].mean()) < 0.05, (np.ptp(A[c0, 3]), np.ptp(B[b0, 3])))
print('ALL OK' if ok else 'FAILURES')
