"""Short simulate (K 2026-12-06): the Simulator page's one-click fold of a built model, with no yarn parameters to enter.
1. one pure-shell run of the model's pattern (matrix, tiles, CPI, WPI) with the shell2 settings (the same as New -> Shell, webui/shellsim.py), into <shell-out>;
2. shell_fold.py on that shell into <out> with the settings of run fold-S000617-r6c, which K accepted on 2026-12-06 (two-phase contact, settle rounds, plastic set and creep).
shell_fold builds the yarn mesh again from the same pattern, CPI, WPI and Ne (the model folder itself is never touched).
Usage: python short_fold.py --settings <shell settings.json> --shell-out <dir> --out <dir> --ne <Ne>"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SCRIPTS = os.path.dirname(HERE)
# r6c (CLAUDE.md task 75): every magnitude here is one of shell_fold's own documented options; the UNSOURCED ones (yield, creep, settle rounds, fold share) are marked there
R6C = ['--fold-to', '0.5', '--yield-strain', '0.01', '--creep-tau', '1.0', '--hours', '3.0', '--outer', '40', '--settle-rounds', '20', '--maxiter', '300', '--sides', '16', '--contact-outer', 'auto']

def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--settings', required=True); a.add_argument('--shell-out', required=True); a.add_argument('--out', required=True); a.add_argument('--ne', type=float, required=True)
    g = a.parse_args()
    print('short simulate: step 1 of 2, shell run into %s' % g.shell_out, flush=True)
    rc = subprocess.call([sys.executable, '-u', os.path.join(SCRIPTS, 'campaigns', 'shell_run.py'), '--settings', g.settings, '--out', g.shell_out], cwd=os.path.join(SCRIPTS, 'campaigns'))
    if rc or not os.path.isfile(os.path.join(g.shell_out, 'metrics.json')): sys.exit('short simulate: the shell run failed (exit %s)' % rc)
    print('short simulate: step 2 of 2, yarn fold with the r6c settings: %s' % ' '.join(R6C), flush=True)
    sys.exit(subprocess.call([sys.executable, '-u', os.path.join(HERE, 'shell_fold.py'), '--run', g.shell_out, '--out', g.out, '--ne', repr(g.ne)] + R6C, cwd=HERE))

if __name__ == '__main__':
    main()
