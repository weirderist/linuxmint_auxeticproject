"""End-to-end smoke test of shell_fold.main() on a TINY synthetic shell run (caveat 24, 2026-12-09): tests/test_shell_fold.py stubs the solver and never reaches run_fold, so a crash in its
log messages (format string with the wrong argument, 3bc8924, fixed 198534d) slipped through. Here the real solver (JAX) runs on a 4 x 4 stitch piece with a handful of iterations.
Checks only that the code paths run and the outputs are sane, NOT the physics. Several runs: soft contact layer (--contact-outer auto), --macro, --corotate, --table face, --yield-strain,
--edges knitted. Run from the repository root:  python tests/test_shell_fold_e2e.py   (about a minute)"""
import json, os, shutil, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import shell_fold as sf, shell_target as st
t_start = time.time()
try:
    import campaign as cm, shell_campaign as sc
    why = cm.busy_reason() or sc.busy_message()
except Exception: why = ''
if why: print('SKIP: another solver job is running (%s); one job at a time. ALL OK (skipped)' % why); sys.exit(0)

NX = NY = 4; SUB = 2; CPI, WPI = 22.0, 16.0; W, C = 25.4/WPI, 25.4/CPI
gx, gy = NX*SUB + 1, NY*SUB + 1; ii, jj = np.meshgrid(np.arange(gx), np.arange(gy)); x = ii*W/SUB; y = jj*C/SUB; r = 20.0          # a gentle cylinder (isometric), curvature 0.05 /mm
X = np.stack([r*np.sin(x/r), y, r - r*np.cos(x/r)], -1)

def check(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name, info)
    if not cond: print('FAIL'); sys.exit(1)

def fold(args, base, tag):
    out = os.path.join(base, 'out_' + tag); shutil.copytree(os.path.join(base, 'built'), out)
    sv = sys.argv; sys.argv = ['shell_fold.py', '--run', os.path.join(base, 'shellrun'), '--out', out, '--linear-path', '--ignore-busy', '--stages', '1', '--stage-iter', '3', '--stage-rounds', '1', '--outer', '2',
                               '--settle-rounds', '0', '--maxiter', '5', '--fold-to', '0.1', '--sides', '4'] + args
    t = time.time()
    try: sf.main()
    except SystemExit as e: print('  [%s] main() exit code %r (0 settled, 2 = failed checks such as the iteration limit: expected with 5 iterations)' % (tag, e.code), flush=True); assert e.code in (None, 0, 2), e.code
    finally: sys.argv = sv
    print('  [%s] %.1f s' % (tag, time.time() - t), flush=True); return out

def sane(out, tag):
    for f in ('fold_summary.json', 'relaxed_axis.csv', 'state.json', 'fold_check.json'): check('%s: %s written' % (tag, f), os.path.isfile(os.path.join(out, f)))
    sm = json.load(open(os.path.join(out, 'fold_summary.json'))); check('%s: summary schema' % tag, sm.get('schema') == sf.SCHEMA, sm.get('schema'))
    ij = sm.get('interlooping', {}); cr = ij.get('crossings') if isinstance(ij, dict) else None
    if cr is None:          # the crossing counter may sit elsewhere in the summary: search the nested dicts
        def find(d):
            for k, v in d.items():
                if k == 'crossings' and isinstance(v, (int, np.integer)): return v
                if isinstance(v, dict) and find(v) is not None: return find(v)
        cr = find(sm)
    check('%s: crossings is an int' % tag, isinstance(cr, int) and not isinstance(cr, bool), cr)
    a = np.genfromtxt(os.path.join(out, 'relaxed_axis.csv'), delimiter=',', skip_header=1); check('%s: relaxed_axis finite' % tag, a.size > 0 and np.isfinite(a).all(), a.shape)
    json.load(open(os.path.join(out, 'state.json'))); json.load(open(os.path.join(out, 'fold_check.json')))

with tempfile.TemporaryDirectory() as base:
    sr = os.path.join(base, 'shellrun'); os.makedirs(sr)
    json.dump(dict(kappa_scale=1.0, h_scale=1.0, nu=0.4, sub=SUB, steps=15, iter=10, seed=0, bending='plate', solver='lbfgs', ne=12.0, matrix=[[1, 1], [1, 1]], cpi=CPI, wpi=WPI, tiles=2), open(os.path.join(sr, 'settings.json'), 'w'))
    json.dump(dict(synthetic=True), open(os.path.join(sr, 'metrics.json'), 'w')); np.savez(os.path.join(sr, 'shell.npz'), X=X, W=W, C=C, sub=SUB, nx=NX, ny=NY)
    sv = sys.argv; sys.argv = ['shell_fold.py', '--run', sr, '--out', os.path.join(base, 'built'), '--build-only', '--linear-path', '--ignore-busy']
    try: sf.main()
    finally: sys.argv = sv
    check('synthetic piece built', os.path.isfile(os.path.join(base, 'built', 'meta.json')) and os.path.isfile(os.path.join(base, 'built', 'fold_source.json')))
    o = fold(['--contact-outer', 'auto', '--macro', '--yield-strain', '0.01', '--creep-tau', '1', '--hours', '1'], base, 'a'); sane(o, 'soft layer + macro + yield + creep')
    o = fold(['--table', 'face', '--corotate', '--edges', 'knitted'], base, 'b'); sane(o, 'table face + corotate + knitted edges')
    o = fold(['--contact-outer', '1.2', '--no-corotate', '--solver', 'fire', '--fire-stage-steps', '5'], base, 'c'); sane(o, 'fixed soft layer + FIRE + no corotate')
    o = fold(['--ref-inplane', '0.9', '--lock-wale-cN', '12', '--lock-course-cN', '5'], base, 'd'); sane(o, 'split yarn set + locked-in tension (2026-12-09)')
    sm = json.load(open(os.path.join(o, 'fold_summary.json'))); lk = sm.get('lock') or {}; cs = sm.get('class_strain') or {}
    check('d: lock recorded (wale strain > course strain > 0)', lk.get('eps_wale', 0) > lk.get('eps_course', 0) > 0, lk)
    check('d: end strain per class and kept shares recorded', cs.get('n_wale', 0) > 0 and cs.get('n_course', 0) > 0 and 'kept_wale' in lk, cs)
    check('d: split set recorded', sm.get('ref_inplane') == 0.9, sm.get('ref_inplane'))
dt = time.time() - t_start; print('wall time %.1f s' % dt); check('under 90 s', dt < 90)
print('ALL OK')
