"""Simulate (K 2026-12-09; was Short simulate, K 2026-12-06): the Simulator page's fold of a built model, with the yarn values of the Simulate form (--fold-args).
1. one pure-shell run of the model's pattern (matrix, tiles, CPI, WPI) with the shell2 settings (the same as New -> Shell, webui/shellsim.py), into <shell-out>;
2. shell_fold.py on that shell into <out> with the production protocol of REPORT_NOTES 6.63 (S4-S6, 2026-12-17; PROD below): straight rest yarn (ref-scale 0), first and last courses closed by real yarn (--edges bound), gain 0, L-BFGS guide stages and projected Newton (pn) final relaxation on CPU, the stall rule stops before --outer.
Without --in-model shell_fold builds the yarn mesh again into a new <out>; with --in-model <out> is the model folder and the fold is written next to the built model (the Simulator page).
Usage: python short_fold.py --settings <shell settings.json> --shell-out <dir> --out <dir> --ne <Ne>"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SCRIPTS = os.path.dirname(HERE)
# PROD = the production guided protocol, REPORT_NOTES 6.63 (S4-S6; S6 2026-12-17): straight rest yarn, bound edges (S10b 22 Dec: with 'turns' a course pull unroves; bound held in pb-garter-12-course-m4), gain 0, full fold (shell_fold's default --fold-to 1.0), stall rule stops before --outer.
PROD = ['--ref-scale', '0', '--outer', '6000', '--settle-rounds', '400', '--maxiter', '300', '--sides', '16', '--contact-outer', 'auto', '--corotate', '--ds-over-r', '1.0', '--gain', '0', '--edges', 'bound', '--corot-blend', '1e-9,1e-2']

CPU = ['--solver', 'lbfgs', '--final-solver', 'pn']          # S10b 22 Dec: pn in the guide stages left the first stage over the yarn's breaking strain (t-rib-12-m4); L-BFGS stages do not (t-rib-12-m5)

def main():
    a = argparse.ArgumentParser(description=__doc__.split(chr(10))[0])
    a.add_argument('--settings', required=True); a.add_argument('--shell-out', required=True); a.add_argument('--out', required=True); a.add_argument('--ne', type=float, required=True); a.add_argument('--in-model', action='store_true', help='--out is the model folder (passed to shell_fold)')
    a.add_argument('--fold-args', default='', help="the Simulate form's yarn values as shell_fold arguments (after PROD, so they win)")
    a.add_argument('--kaggle', action='store_true', help='run the yarn fold on a Kaggle GPU (FIRE) via scripts/kaggle/yarn_kaggle.py: build here, fold there, fetch back')
    a.add_argument('--kaggle-cpu', action='store_true', help='2026-12-13 (K): the same on a Kaggle CPU session (projected Newton pn, the production solver)')
    a.add_argument('--resume', action='store_true', help='skip a finished shell run and resume the fold from its checkpoint')
    a.add_argument('--reuse-shell', action='store_true', help='S10b 22 Dec: --shell-out holds a finished shell run: use it, start a NEW fold (the flat-end fold of a refused pull)')
    g = a.parse_args(); fold = PROD + g.fold_args.split()
    cpu = g.kaggle_cpu; g.kaggle = g.kaggle or cpu
    if (g.resume or g.reuse_shell) and os.path.isfile(os.path.join(g.shell_out, 'metrics.json')): print('simulate: shell run already finished (%s)' % g.shell_out, flush=True)
    else:
        print('simulate: step 1 of 2, shell run into %s' % g.shell_out, flush=True)
        rc = subprocess.call([sys.executable, '-u', os.path.join(SCRIPTS, 'campaigns', 'shell_run.py'), '--settings', g.settings, '--out', g.shell_out], cwd=os.path.join(SCRIPTS, 'campaigns'))
        if rc or not os.path.isfile(os.path.join(g.shell_out, 'metrics.json')): sys.exit('simulate: the shell run failed (exit %s)' % rc)
    base = [sys.executable, '-u', os.path.join(HERE, 'shell_fold.py'), '--run', g.shell_out, '--out', g.out, '--ne', repr(g.ne)] + (['--in-model'] if g.in_model else [])
    if not g.kaggle:
        print('simulate: step 2 of 2, yarn fold: %s' % ' '.join(fold), flush=True)
        sys.exit(subprocess.call(base + fold + CPU + (['--resume'] if g.resume else []), cwd=HERE))
    if not g.resume:
        rc = subprocess.call(base + fold + ['--build-only'], cwd=HERE)          # shell.npz and fold_source.json into the model folder: what the Kaggle kernel needs
        if rc: sys.exit('simulate: preparing the Kaggle fold failed (exit %s)' % rc)
    args = (fold + CPU if cpu else fold + ['--solver', 'fire']) + (['--resume'] if g.resume else [])          # GPU = FIRE (the macro modes are L-BFGS only); Kaggle CPU = L-BFGS stages, pn final
    print('simulate: step 2 of 2, yarn fold on Kaggle: %s' % ' '.join(args), flush=True)
    for k in range(4):          # one Kaggle session is 11.5 h: 576 stitches took 7 to 13 h. A time-capped fold is fetched with its checkpoint: continue it (as sim_suite.kaggle_pull does for a pull)
        rc = subprocess.call([sys.executable, '-u', os.path.join(SCRIPTS, 'kaggle', 'yarn_kaggle.py'), 'run', g.out, '--fold'] + (['--cpu'] if cpu else []) + ['--job', 'sim', ' '.join(args)], cwd=os.path.join(SCRIPTS, 'kaggle'))
        try: capped = str(json.load(open(os.path.join(g.out, 'kaggle.json'), encoding='utf-8')).get('state', '')).startswith('job timeout')
        except Exception: capped = False
        if not capped or not os.path.isfile(os.path.join(g.out, 'fold_checkpoint.npz')): break
        args = [x for x in args if x != '--resume'] + ['--resume']
    sys.exit(rc)

if __name__ == '__main__':
    main()
