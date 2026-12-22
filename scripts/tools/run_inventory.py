#!/usr/bin/env python3
"""run_inventory.py (S9 21 Dec, K: "we are running too many tests ... one md file recording all the runs we have ever done") - one row per run
folder in webui/results: kind (relax / pull / biaxial / shell / other), date, Kaggle kernel and state, the key args, the headline result, how often
REPORT_NOTES names it, and a USE verdict from docs/run_verdicts.csv (hand-kept: glob pattern, use, note; the LAST matching pattern wins).
Writes docs/RUN_INVENTORY.md. Rerun after every push / fetch (run-ledger skill).
Usage: python scripts/tools/run_inventory.py [results dir]"""
import csv, fnmatch, glob, json, os, re, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEY_ARGS = ('--direction', '--ne', '--uni-start', '--biax-control', '--no-turns', '--edges', '--solver', '--mu', '--outer', '--resume', '--grip', '--step',
            '--max-strain', '--preclear-rounds', '--cut-rule', '--ds-over-r', '--gain')


def jl(p):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return None


def key_args(a):
    a = [str(x) for x in (a or [])]; out = []
    for i, x in enumerate(a):
        if x in KEY_ARGS: out.append(x[2:] + ('' if i + 1 >= len(a) or a[i + 1].startswith('--') else '=' + a[i + 1]))
    return ' '.join(out)


def info(d):
    f = lambda n: os.path.join(d, n)
    kj = jl(f('kaggle.json')) or {}; jobs = kj.get('jobs') or [{}]; args = jobs[0].get('args')
    if args is None: args = ((jl(f('fold_source.json')) or {}).get('args') or {}); args = ['--%s %s' % (k.replace('_', '-'), v) for k, v in args.items() if k in ('ne', 'outer', 'solver', 'edges')] if isinstance(args, dict) else []
    names = set(os.listdir(d))
    if 'biaxial_summary.json' in names or 'biaxial_curve.csv' in names: kind = 'biaxial'
    elif 'stretch_summary.json' in names or 'stretch_curve.csv' in names: kind = 'pull'
    elif names & {'fold_summary.json', 'fold_checkpoint.npz', 'relax.log', 'shell_settings.json'}: kind = 'relax'
    elif any(n.startswith('shell') for n in names) or 'metrics.json' in names: kind = 'shell'
    else: kind = 'other'
    nested = len(glob.glob(os.path.join(d, '*', '*', 'stretch_summary.json')))
    if nested and kind in ('relax', 'other'): kind += '+pulls(%d)' % nested
    date = (kj.get('pushed') or '')[:16].replace('T', ' ')
    if not date:
        try: date = time.strftime('%Y-%m-%d %H:%M', time.localtime(min(os.path.getmtime(f(n)) for n in names)))
        except ValueError: date = ''
    res = ''
    if kind == 'pull':
        s = jl(f('stretch_summary.json')) or {}; fb = s.get('first_break') or {}
        nu = ((jl(f('report_summary.json')) or {}).get('singal_preconditioned') or {}).get('nu')          # S10: read from stretch_summary.json before, which never holds it
        res = 'first break grip %s, peak %s N%s%s' % (fb.get('grip_strain', '-'), ('%.1f' % s['peak_force_N']) if s.get('peak_force_N') else '-',
                                                    ', nu %.3f (Singal protocol)' % nu if isinstance(nu, (int, float)) else '', '' if s.get('finished') else ', NOT finished')
    elif kind == 'biaxial':
        s = jl(f('biaxial_summary.json')) or {}; fb = s.get('first_break') or {}; w = s.get('nu_work_average') or {}
        res = 'first break eg %s at %s N; work-nu xy %s area %s' % (fb.get('eg', '-'), ('%.1f' % fb['force_N']) if fb.get('force_N') else '-',
                                                                  ('%.2f' % w['pnu_xy']) if w.get('pnu_xy') is not None else '-', ('%.2f' % w['pnu_area']) if w.get('pnu_area') is not None else '-')
    elif kind.startswith('relax'):
        st = (jl(f('state.json')) or {}); fs = jl(f('fold_summary.json')) or {}
        rounds = 0
        if 'relax.log' in names:
            try: rounds = sum(1 for ln in open(f('relax.log'), encoding='utf-8', errors='ignore') if 'outer round' in ln)
            except Exception: pass
        fails = (((st.get('summary') or {}).get('checks') or {}).get('failures') or []) if isinstance(st, dict) else []          # S10: looked for at the top level before, so no failed check was ever shown
        sj, ss_ = st.get('state') if isinstance(st, dict) else None, fs.get('state')          # GHOST H 21 Dec (AUDIT A43): state.json = the post-run check, it wins over the solver status
        stt = (sj + (' (solver: %s)' % ss_ if ss_ and ss_ != sj else '')) if sj else ss_
        res = '%s, %d rounds%s' % (stt or ('no relaxed state' if 'relaxed_axis.csv' not in names else 'relaxed_axis only'), rounds,
                                    (', checks failed: %s' % '; '.join(str(x).split(', beyond')[0] for x in fails)[:160]) if fails else '')
    return dict(kind=kind, date=date, kernel=kj.get('slug', ''), kstate=kj.get('state', ''), args=key_args(args), result=res)


def main():
    res_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'webui', 'results')
    notes = open(os.path.join(ROOT, 'docs', 'REPORT_NOTES.md'), encoding='utf-8', errors='ignore').read()
    vpath = os.path.join(ROOT, 'docs', 'run_verdicts.csv')
    verdicts = list(csv.DictReader(open(vpath, encoding='utf-8'))) if os.path.exists(vpath) else []
    rows = []
    for n in sorted(os.listdir(res_dir)):
        d = os.path.join(res_dir, n)
        if not os.path.isdir(d): continue
        r = dict(folder=n, mentions=len(re.findall(r'(?<![\w-])%s(?![\w-])' % re.escape(n), notes)), use='', note='')
        try: r.update(info(d))
        except Exception as e: r.update(kind='?', date='', kernel='', kstate='', args='', result='read error %s' % type(e).__name__)
        for v in verdicts:
            if fnmatch.fnmatch(n, v['pattern']): r['use'], r['note'] = v['use'], v['note']
        rows.append(r)
    rows.sort(key=lambda r: (r['date'], r['folder']))
    cnt = {}
    for r in rows: cnt[r['use'] or 'UNREVIEWED'] = cnt.get(r['use'] or 'UNREVIEWED', 0) + 1
    out = ['# Run inventory (every run folder in webui/results)', '',
           'GENERATED by `python scripts/tools/run_inventory.py` (%s); do not edit the table by hand: verdicts live in docs/run_verdicts.csv (glob pattern, use, note; last match wins).' % time.strftime('%Y-%m-%d %H:%M'),
           'USE: KEEP = a current result or a state later runs start from; REFERENCE = a judged comparison worth citing, not to be re-run; SUPERSEDED = replaced by a newer run (name the newer one);',
           'DEAD = failed / obsolete physics, nothing to reuse; RUNNING = on Kaggle now. BEFORE PUSHING ANY RUN: search this file for the same pattern + direction + start + args (run-ledger skill).', '',
           'Counts: %s; %d folders.' % (', '.join('%s %d' % kv for kv in sorted(cnt.items())), len(rows)), '',
           '| date | folder | kind | key args | result | Kaggle | REPORT_NOTES mentions | use | note |', '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        out.append('| %s | %s | %s | %s | %s | %s | %d | %s | %s |' % (r['date'], r['folder'], r['kind'], r['args'], r['result'].replace('|', '/'),
                                                                     (r['kernel'] + ' ' + r['kstate']).strip(), r['mentions'], r['use'], r['note'].replace('|', '/')))
    open(os.path.join(ROOT, 'docs', 'RUN_INVENTORY.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('docs/RUN_INVENTORY.md: %d folders; %s' % (len(rows), cnt))


if __name__ == '__main__':
    main()
