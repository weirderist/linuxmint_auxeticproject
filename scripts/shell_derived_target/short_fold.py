"""Short simulate (K 2026-12-06): the Simulator page's one-click fold of a built model, with no yarn parameters to enter.
1. one pure-shell run of the model's pattern (matrix, tiles, CPI, WPI) with the shell2 settings (the same as New -> Shell, webui/shellsim.py), into <shell-out>;
2. shell_fold.py on that shell into <out> with the r6c settings K accepted on 2026-12-06 (two-phase contact, settle rounds), the yarn released on 2026-12-08 (R6C below).
Without --in-model shell_fold builds the yarn mesh again into a new <out>; with --in-model <out> is the model folder and the fold is written next to the built model (the Simulator page).
Usage: python short_fold.py --settings <shell settings.json> --shell-out <dir> --out <dir> --ne <Ne>"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SCRIPTS = os.path.dirname(HERE)
# r6c (CLAUDE.md task 75) with the released yarn of 2026-12-08: straight stress-free yarn (ref-scale 0, Tajiri), no plastic set or creep, so edges curl from the yarn's own stress
# (10 x 10 jersey test: holds together, curls as Niu PNAS Fig 2). Same as Kaggle run fold-S000001-k4. The UNSOURCED magnitudes (settle rounds, fold share) are marked in shell_fold.
R6C = ['--fold-to', '0.5', '--ref-scale', '0', '--outer', '40', '--settle-rounds', '20', '--maxiter', '300', '--sides', '16', '--contact-outer', 'auto']

def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--settings', required=True); a.add_argument('--shell-out', required=True); a.add_argument('--out', required=True); a.add_argument('--ne', type=float, required=True); a.add_argument('--in-model', action='store_true', help='--out is the model folder (passed to shell_fold)')
    g = a.parse_args()
    print('short simulate: step 1 of 2, shell run into %s' % g.shell_out, flush=True)
    rc = subprocess.call([sys.executable, '-u', os.path.join(SCRIPTS, 'campaigns', 'shell_run.py'), '--settings', g.settings, '--out', g.shell_out], cwd=os.path.join(SCRIPTS, 'campaigns'))
    if rc or not os.path.isfile(os.path.join(g.shell_out, 'metrics.json')): sys.exit('short simulate: the shell run failed (exit %s)' % rc)
    print('short simulate: step 2 of 2, yarn fold: %s' % ' '.join(R6C), flush=True)
    sys.exit(subprocess.call([sys.executable, '-u', os.path.join(HERE, 'shell_fold.py'), '--run', g.shell_out, '--out', g.out, '--ne', repr(g.ne)] + R6C + (['--in-model'] if g.in_model else []), cwd=HERE))

if __name__ == '__main__':
    main()
