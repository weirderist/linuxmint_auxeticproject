"""Solver parity with corotation and fabric-frame friction (K 2026-12-10 evening, step 0): test_yarn_fire.py predates corotation and fabric-frame friction, and
the FIRE case of test_shell_fold_e2e.py runs --no-corotate. Here the SAME tiny synthetic piece (4 x 4 stitches on a gentle cylinder, as test_shell_fold_e2e) is
folded by shell_fold with the defaults (corotation ON, mu 0.5, contact friction anchors in the fabric frame) once with L-BFGS and once with FIRE, each relaxed
until it settles. REVISED 2026-12-12 after the in-energy corotation (relax_solver.COROT_INSIDE): on 12-10 FIRE's energy rose at every lagged re-turn of kb0 INSIDE a round
(the logged per-round energy, taken after the re-turn, still falls: a FIRE control on the old scheme falls 0.220 -> 0.169 in 9 rounds) and ended 11 % below
L-BFGS. Whether the two minimise the same function is tested on a case that converges: tests/test_yarn_corot_inside.py (5) (old scheme 3.1e-4, fixed 1.3e-5). Neither solver SETTLES this piece in 30 rounds (a slow mode: L-BFGS falls 0.33 %/round at
round 30 and reaches 0.158 at 120 rounds, below FIRE's 0.175 at 30; measured 2026-12-12), so an equal-round comparison measures convergence speed, not the
energy. Checked now: (1) FIRE's elastic energy never rises from one outer round to the next (tolerance 1e-6 relative); (2) the same for L-BFGS; (3) FIRE is not
worse than L-BFGS at equal rounds (end energy <= L-BFGS + 5 %); (4) 0 crossings both; (5) defaults in force. The interior spacing medians are PRINTED, not
checked (at 30 rounds 16.9 vs 14.2 %; L-BFGS at 120 rounds 16.2 %: they approach each other with convergence). The exact same-minimum parity is checked on a
case that converges: tests/test_yarn_corot_inside.py (5). Run from the repository root: python tests/test_solver_parity_corot.py (~20 min on the laptop)"""
import json, os, shutil, sys, tempfile, time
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
gx, gy = NX*SUB + 1, NY*SUB + 1; ii, jj = np.meshgrid(np.arange(gx), np.arange(gy)); x = ii*W/SUB; y = jj*C/SUB; r = 20.0
X = np.stack([r*np.sin(x/r), y, r - r*np.cos(x/r)], -1)
COMMON = ['--linear-path', '--ignore-busy', '--stages', '2', '--stage-iter', '30', '--stage-rounds', '2', '--fold-to', '0.5', '--sides', '4', '--contact-outer', 'auto', '--settle-rounds', '0']
def fold(base, tag, args):
    out = os.path.join(base, 'out_' + tag); shutil.copytree(os.path.join(base, 'built'), out); sv = sys.argv
    sys.argv = ['shell_fold.py', '--run', os.path.join(base, 'shellrun'), '--out', out] + COMMON + args; t = time.time()
    try: sf.main()
    except SystemExit as e: assert e.code in (None, 0, 2), e.code
    finally: sys.argv = sv
    s = json.load(open(os.path.join(out, 'fold_summary.json'))); ls = (s.get('loop_shape') or {}).get('measured') or {}
    r = dict(E=s['end']['total'], cr=(s.get('interlooping') or {}).get('crossings'), wale=ls.get('interior_wale_spacing_median'), course=ls.get('interior_course_spacing_median'),
             frame=(s.get('material') or {}).get('friction_frame'), mu=(s.get('settings') or {}).get('mu'), t=time.time() - t,
             elog=[e['E'] for e in json.load(open(os.path.join(out, 'state.json')))['energy_log']][-30:])
    print('  [%s] %s' % (tag, {k: v for k, v in r.items() if k != 'elog'}), flush=True); return r
with tempfile.TemporaryDirectory() as base:
    sr = os.path.join(base, 'shellrun'); os.makedirs(sr)
    json.dump(dict(kappa_scale=1.0, h_scale=1.0, nu=0.4, sub=SUB, steps=15, iter=10, seed=0, bending='plate', solver='lbfgs', ne=12.0, matrix=[[1, 1], [1, 1]], cpi=CPI, wpi=WPI, tiles=2), open(os.path.join(sr, 'settings.json'), 'w'))
    json.dump(dict(synthetic=True), open(os.path.join(sr, 'metrics.json'), 'w')); np.savez(os.path.join(sr, 'shell.npz'), X=X, W=W, C=C, sub=SUB, nx=NX, ny=NY)
    sv = sys.argv; sys.argv = ['shell_fold.py', '--run', sr, '--out', os.path.join(base, 'built'), '--build-only', '--linear-path', '--ignore-busy']
    try: sf.main()
    finally: sys.argv = sv
    L = fold(base, 'lbfgs', ['--solver', 'lbfgs', '--outer', '30', '--maxiter', '300'])
    F = fold(base, 'fire', ['--solver', 'fire', '--fire-stage-steps', '1000', '--outer', '30', '--maxiter', '3000'])
check('defaults in force: fabric-frame friction on (summary material.friction_frame is True, i.e. corotation on) and mu 0.5 in both runs', L['frame'] is True and F['frame'] is True and L['mu'] == 0.5 and F['mu'] == 0.5, (L['frame'], F['frame'], L['mu'], F['mu']))
def rises(el): return [(k + 1, el[k], el[k + 1]) for k in range(len(el) - 1) if el[k + 1] > el[k]*(1 + 1e-6)]
check('(1) FIRE energy never rises between outer rounds (a sanity check; it does not separate the old scheme, whose logged energy also falls)', len(F['elog']) >= 2 and not rises(F['elog']), rises(F['elog'])[:5])
check('(2) L-BFGS energy never rises between outer rounds', len(L['elog']) >= 2 and not rises(L['elog']), rises(L['elog'])[:5])
check('(3) FIRE not worse than L-BFGS at equal rounds (end energy <= L-BFGS + 5 %)', F['E'] <= 1.05*L['E'], '%.6g vs %.6g (%.2f %%)' % (F['E'], L['E'], 100*(F['E'] - L['E'])/L['E']))
check('(4) crossings: both 0', L['cr'] == 0 and F['cr'] == 0, (L['cr'], F['cr']))
print('interior wale / course spacing medians (printed, not checked; unequal convergence): L-BFGS %.4f / %.4f, FIRE %.4f / %.4f' % (L['wale'], L['course'], F['wale'], F['course']))
print('ALL OK' if ok else 'FAILURES')
