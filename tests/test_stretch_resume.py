"""stretch_test --resume (2026-12-10, K: the strip's stretch test runs over several Kaggle CPU sessions). A tiny synthetic piece (as test_shell_fold_e2e)
is folded quickly, then stretched: (A) straight to grip strain 0.10; (B) to 0.05, stopped, then --resume to 0.10. B must give the same rows as A
(same grip strains, energies and widths to 1e-9 relative: L-BFGS is deterministic and the pickled state carries the friction memory and the
corotation reference) and say RESUMED. Also: without --resume a finished folder is refused. Real solver (JAX), ~1-2 min.
Run from the repository root: python tests/test_stretch_resume.py"""
import json, os, pickle, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import shell_fold as sf
try:
    import campaign as cm, shell_campaign as sc
    why = cm.busy_reason() or sc.busy_message()
except Exception: why = ''
if why: print('SKIP: another solver job is running (%s); one job at a time. ALL OK (skipped)' % why); sys.exit(0)
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
NX = NY = 4; SUB = 2; CPI, WPI = 22.0, 16.0; W, C = 25.4/WPI, 25.4/CPI
gx, gy = NX*SUB + 1, NY*SUB + 1; ii, jj = np.meshgrid(np.arange(gx), np.arange(gy)); x = ii*W/SUB; y = jj*C/SUB
X = np.stack([x, y, 0*x], -1)          # flat sheet: a quick fold, the stretch test is what is tested
ST = os.path.join(ROOT, 'scripts', 'yarn_model', 'stretch_test.py')
def stretch(src, out, maxs, resume=False, more=()):
    a = [sys.executable, ST, '--src', src, '--out', out, '--direction', 'wale', '--settle', '2', '--settle-tries', '1', '--rounds', '2', '--maxiter', '20', '--step', '0.05', '--max-strain', str(maxs), '--accept-failed-source'] + (['--resume'] if resume else []) + list(more)
    return subprocess.run(a, capture_output=True, text=True)
with tempfile.TemporaryDirectory() as base:
    sr = os.path.join(base, 'shellrun'); os.makedirs(sr)
    json.dump(dict(kappa_scale=1.0, h_scale=1.0, nu=0.4, sub=SUB, steps=15, iter=10, seed=0, bending='plate', solver='lbfgs', ne=12.0, matrix=[[1, 1], [1, 1]], cpi=CPI, wpi=WPI, tiles=2), open(os.path.join(sr, 'settings.json'), 'w'))
    json.dump(dict(synthetic=True), open(os.path.join(sr, 'metrics.json'), 'w')); np.savez(os.path.join(sr, 'shell.npz'), X=X, W=W, C=C, sub=SUB, nx=NX, ny=NY)
    src = os.path.join(base, 'fold'); sv_ = sys.argv
    sys.argv = ['shell_fold.py', '--run', sr, '--out', src, '--linear-path', '--ignore-busy', '--stages', '1', '--stage-iter', '3', '--stage-rounds', '1', '--outer', '2', '--settle-rounds', '0', '--maxiter', '10', '--fold-to', '0.1', '--sides', '4']
    try: sf.main()
    except SystemExit as e: assert e.code in (None, 0, 2), e.code
    finally: sys.argv = sv_
    A, B = os.path.join(base, 'A'), os.path.join(base, 'B')
    ra = stretch(src, A, 0.10); check('A: straight run to 0.10 finishes', ra.returncode == 0, ra.stderr[-400:])
    rs_ = stretch(src, os.path.join(base, 'S'), 0.15, more=['--start-step', '0.04']); g_ = [round(r['eps_grip'], 3) for r in json.load(open(os.path.join(base, 'S', 'stretch_summary.json')))['rows']] if rs_.returncode == 0 else rs_.stderr[-300:]; check('--start-step: small steps up to 0.1, then --step', g_ == [0.0, 0.04, 0.08, 0.12, 0.15], g_)
    rb1 = stretch(src, B, 0.05); check('B: first session to 0.05 finishes and leaves stretch_state.pkl', rb1.returncode == 0 and os.path.exists(os.path.join(B, 'stretch_state.pkl')), rb1.stderr[-400:])
    rr = stretch(src, B, 0.10); check('B: a finished folder is refused without --resume', rr.returncode != 0 and 'never overwritten' in (rr.stdout + rr.stderr))
    rb2 = stretch(src, B, 0.10, resume=True); check('B: --resume continues and says RESUMED', rb2.returncode == 0 and 'RESUMED' in rb2.stdout, rb2.stderr[-400:])
    ja, jb = (json.load(open(os.path.join(d, 'stretch_summary.json'))) for d in (A, B))
    ga, gb = [r['eps_grip'] for r in ja['rows']], [r['eps_grip'] for r in jb['rows']]
    check('same grip strains', ga == gb, (ga, gb))
    ea, eb = (np.array([[r['energy'], r['eps_trans']] for r in j['rows']], float) for j in (ja, jb))
    check('same energies and widths (1e-9 relative)', ea.shape == eb.shape and np.allclose(ea, eb, rtol=1e-9, atol=1e-12), (ea.tolist(), eb.tolist()))
    check('the resume is recorded', bool(jb.get('resumed')), jb.get('resumed'))
    Bh = os.path.join(base, 'Bh'); shutil.copytree(B, Bh); nrow = len(jb['rows'])          # 2026-12-12: --hold N = N more solves at the current grip, run not advanced
    rh = subprocess.run([sys.executable, ST, '--src', src, '--out', Bh, '--direction', 'wale', '--settle', '2', '--settle-tries', '1', '--rounds', '2', '--maxiter', '20', '--step', '0.05', '--max-strain', '0.10', '--resume', '--hold', '2'], capture_output=True, text=True)
    hl = open(os.path.join(Bh, 'hold.csv')).read().split(chr(10)) if os.path.exists(os.path.join(Bh, 'hold.csv')) else []
    check('--hold 2: two rows in hold.csv at the current grip, the run is not advanced', rh.returncode == 0 and len([l for l in hl[1:] if l]) == 2 and all(l.startswith('0.1000,') for l in hl[1:] if l) and len(json.load(open(os.path.join(Bh, 'stretch_summary.json')))['rows']) == nrow, (rh.stdout[-300:], rh.stderr[-300:], hl))
    # session ended right after the LAST settle try (review 2026-12-11): a 'settle' checkpoint with tries == settle_tries and no E0 (as written before the fix)
    S = pickle.load(open(os.path.join(A, 'stretch_state.pkl'), 'rb')); Cd = os.path.join(base, 'C'); os.makedirs(Cd)
    pickle.dump(dict(phase='settle', sim=S['sim'], cref=S['cref'], cfg=S['cfg'], tries=1), open(os.path.join(Cd, 'stretch_state.pkl'), 'wb'))
    rc_ = stretch(src, Cd, 0.05, resume=True)
    check('material clamps, yarn from its breaking load (EI kept), tape rectangle recorded', ja.get('grips') == 'material' and (ja.get('yarn') or {}).get('E_axial_MPa', 0) > 0
          and abs(ja['yarn']['E_axial_MPa']*ja['yarn']['bend_scale'] - ja['yarn']['E_given_MPa']*ja['yarn']['bend_scale_given']) < 1e-9*ja['yarn']['E_given_MPa'] and all(v > 0 for v in ja['tape_points'].values()), (ja.get('grips'), ja.get('yarn'), ja.get('tape_points')))
    # a checkpoint made with other settings (or before the material clamps) is refused
    Dd = os.path.join(base, 'D'); os.makedirs(Dd); S2 = dict(S); S2['cfg'] = dict(S['cfg'], grips='spatial'); pickle.dump(S2, open(os.path.join(Dd, 'stretch_state.pkl'), 'wb'))
    rd = stretch(src, Dd, 0.10, resume=True); check('resume refuses a checkpoint made with other settings', rd.returncode != 0 and 'other settings' in (rd.stdout + rd.stderr), (rd.stdout[-200:], rd.stderr[-300:]))
    check('material markers and the two-grip force are recorded (review 2026-12-11)', ja.get('material_markers') is True and all('force_imbalance_N' in r for r in ja['rows']), (ja.get('material_markers'), list(ja['rows'][0])))
    sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model')); import relax_solver as rsv, copy as _cp
    sm = S['sim']; before = _cp.deepcopy(getattr(sm, 'fric_anchor', None)); kc_ = 1.0
    f0, x_ = rsv.energy_function(sm, kc_, 500.0, friction=False); f1, _ = rsv.energy_function(sm, kc_, 500.0, friction=True)
    same = (before is None and getattr(sm, 'fric_anchor', None) is None) or (before is not None and before[0] == sm.fric_anchor[0] and before[1].keys() == sm.fric_anchor[1].keys() and all(np.allclose(before[1][k], sm.fric_anchor[1][k]) for k in before[1]))
    check('energy_function: without friction = energy_parts total; the friction memory is not changed by the call', abs(f0(x_) - rsv.energy_parts(sm, kc_, 500.0)['total']) < 1e-9*max(1.0, abs(f0(x_))) and same and np.isfinite(f1(x_)))
    check('resume from a settle checkpoint after the last try: no crash, no extra settle try, a curve is written', rc_.returncode == 0 and '1 settle tries' in rc_.stdout and os.path.exists(os.path.join(Cd, 'stretch_curve.csv')), (rc_.stdout[-300:], rc_.stderr[-400:]))
print('ALL OK' if ok else 'FAILURES')
