"""Simulate (K 2026-12-09; was Short simulate, K 2026-12-06): the Simulator page's fold of a built model, with the yarn values of the Simulate form (--fold-args).
1. one pure-shell run of the model's pattern (matrix, tiles, CPI, WPI) with the shell2 settings (the same as New -> Shell, webui/shellsim.py), into <shell-out>;
2. shell_fold.py on that shell into <out> with the r6c settings K accepted on 2026-12-06 (two-phase contact, settle rounds), the yarn released on 2026-12-08 (R6C below).
Without --in-model shell_fold builds the yarn mesh again into a new <out>; with --in-model <out> is the model folder and the fold is written next to the built model (the Simulator page).
Usage: python short_fold.py --settings <shell settings.json> --shell-out <dir> --out <dir> --ne <Ne>"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SCRIPTS = os.path.dirname(HERE)
# r6c (CLAUDE.md task 75), no plastic set or creep. Yarn set = the standard ref-scale (yarn_defaults): the straight yarn (ref-scale 0) used 2026-12-08 morning held on a flat
# relaxation without the soft contact layer, but in the fold with it the cut edges unravelled (8 x 8 jersey: edge loops +84-88 %; see docs/REPORT_NOTES.md 2.1).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'yarn_model')); import yarn_defaults as YD
R6C = ['--fold-to', '0.5', '--ref-scale', repr(YD.STANDARD['ref_scale']), '--outer', '40', '--settle-rounds', '20', '--maxiter', '300', '--sides', '16', '--contact-outer', 'auto']

def main():
    a = argparse.ArgumentParser(description=__doc__.split(chr(10))[0])
    a.add_argument('--settings', required=True); a.add_argument('--shell-out', required=True); a.add_argument('--out', required=True); a.add_argument('--ne', type=float, required=True); a.add_argument('--in-model', action='store_true', help='--out is the model folder (passed to shell_fold)')
    a.add_argument('--fold-args', default='', help="the Simulate form's yarn values as shell_fold arguments (after R6C, so they win)")
    a.add_argument('--kaggle', action='store_true', help='run the yarn fold on a Kaggle GPU (FIRE) via scripts/kaggle/yarn_kaggle.py: build here, fold there, fetch back')
    a.add_argument('--kaggle-cpu', action='store_true', help='2026-12-13 (K): the same on a Kaggle CPU session (L-BFGS, as this PC)')
    a.add_argument('--resume', action='store_true', help='skip a finished shell run and resume the fold from its checkpoint')
    g = a.parse_args(); fold = R6C + g.fold_args.split()
    cpu = g.kaggle_cpu; g.kaggle = g.kaggle or cpu
    if g.resume and os.path.isfile(os.path.join(g.shell_out, 'metrics.json')): print('simulate: shell run already finished (%s)' % g.shell_out, flush=True)
    else:
        print('simulate: step 1 of 2, shell run into %s' % g.shell_out, flush=True)
        rc = subprocess.call([sys.executable, '-u', os.path.join(SCRIPTS, 'campaigns', 'shell_run.py'), '--settings', g.settings, '--out', g.shell_out], cwd=os.path.join(SCRIPTS, 'campaigns'))
        if rc or not os.path.isfile(os.path.join(g.shell_out, 'metrics.json')): sys.exit('simulate: the shell run failed (exit %s)' % rc)
    base = [sys.executable, '-u', os.path.join(HERE, 'shell_fold.py'), '--run', g.shell_out, '--out', g.out, '--ne', repr(g.ne)] + (['--in-model'] if g.in_model else [])
    if not g.kaggle:
        print('simulate: step 2 of 2, yarn fold: %s' % ' '.join(fold), flush=True)
        sys.exit(subprocess.call(base + fold + (['--resume'] if g.resume else []), cwd=HERE))
    if not g.resume:
        rc = subprocess.call(base + fold + ['--build-only'], cwd=HERE)          # shell.npz and fold_source.json into the model folder: what the Kaggle kernel needs
        if rc: sys.exit('simulate: preparing the Kaggle fold failed (exit %s)' % rc)
    args = (fold if cpu else [x for x in fold if x != '--macro'] + ['--solver', 'fire']) + (['--resume'] if g.resume else [])          # GPU = FIRE (the macro modes are L-BFGS only); Kaggle CPU = L-BFGS as this PC
    print('simulate: step 2 of 2, yarn fold on Kaggle: %s' % ' '.join(args), flush=True)
    sys.exit(subprocess.call([sys.executable, '-u', os.path.join(SCRIPTS, 'kaggle', 'yarn_kaggle.py'), 'run', g.out, '--fold'] + (['--cpu'] if cpu else []) + ['--job', 'sim', ' '.join(args)], cwd=os.path.join(SCRIPTS, 'kaggle')))

if __name__ == '__main__':
    main()
