"""final_tables.py - every results table and figure of the final report, regenerated from the run folders by ONE command (S10 22 Dec):

    python scripts/tools/final_tables.py            (options: --tag m4,m5  the production set; --results <dir>; --out <dir>)

Writes docs/RESULTS_FINAL.md, docs/img/final_*.png and refreshes the generated tables inside docs/WRITEUP.md (between its '<!-- BEGIN table <name> -->' and
'<!-- END table <name> -->' lines). Run it after every fetch / verdict: a run enters the tables as soon as docs/run_verdicts.csv calls it KEEP.
Production set = the folders of webui/results whose name carries the tag (one of the tags, default m4,m5) with use KEEP in docs/run_verdicts.csv (glob patterns, the LAST match wins, as run_inventory.py).
Nothing is typed in here: model values come from the run folders (state.json, fold_summary.json, relax.log, meta.json, report_summary.json, stretch_summary.json, biaxial_summary.json,
biaxial_curve.csv, two_phase_uniaxial.csv) through measure_relaxation.measure, deliverables.break_row and run_inventory.info; published values and the
acceptance bands come from data/benchmarks/final_reference_values.csv; Singal's curves from data/benchmarks/singal2024_cotton_*.csv.
Needs matplotlib (laptop python)."""
import argparse, csv, fnmatch, os, re, shutil, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'scripts' / 'tools'), str(ROOT / 'scripts' / 'yarn_model')]
import deliverables as dv, measure_relaxation as mr, run_inventory as ri
from sim_suite import singal_pattern
from stretch_report import SINGAL_STITCHES

INCH = 25.4          # mm
NAMES = dict(jersey='jersey', garter='garter', rib='1 x 1 rib', seed='seed', random='random', liu='Liu zigzag', anas='Anas zigzag')
TESTS = ('relaxed', 'course', 'wale', 'biaxial')


def num(v, d=3):
    """a value to d decimals, 'n/a' for a missing one"""
    return 'n/a' if v is None or (isinstance(v, float) and not np.isfinite(v)) else '%.*f' % (d, v)


def table(head, rows):
    return '\n'.join('| %s |' % ' | '.join(str(c) for c in r) for r in [head, ['---'] * len(head)] + rows)


def references(path=ROOT / 'data' / 'benchmarks' / 'final_reference_values.csv'):
    """{(quantity, pattern, direction): float}"""
    with open(path, encoding='utf-8') as fh: return {(r['quantity'], r['pattern'], r['direction']): float(r['value']) for r in csv.DictReader(ln for ln in fh if not ln.startswith('#'))}


def parse(name, tag):
    """(test, pattern key) of a production folder, None for any other: t- / pb- / bx-<pattern>-<size>[-w | -o][-course | -wale]...-<tag>[-r300][-c]. -r300 = the pull repeated with 300 solver rounds a step (REPORT_NOTES 23 Dec 02:53). w / o = the transposed / original orientation."""
    m = re.fullmatch(r'(t|pb|bx)-([a-z]+)-(\d+)((?:-[a-z]+)*)-(?:%s)(-r300)?(-strip300-x-h)?(-c)*' % '|'.join(map(re.escape, tag.split(','))), name)
    if not m or m[2] not in NAMES: return None
    words = m[4].split('-'); test = {'t': 'relaxed', 'bx': 'biaxial'}.get(m[1]) or next((w for w in words if w in ('course', 'wale')), None)
    return (test, m[2] + next(('-' + w for w in words if w in ('w', 'o')), '')) if test else None


def label(key):
    p, _, o = key.partition('-'); return NAMES[p] + {'w': ', transposed', 'o': ', original'}.get(o, '')


def collect(res, tag, verdicts):
    """production folders: [dict(dir, name, test, key, use, kaggle)]"""
    out = []
    for n in sorted(os.listdir(res)):
        p = parse(n, tag)
        if not p or not (res / n).is_dir(): continue
        use = [v['use'] for v in verdicts if fnmatch.fnmatch(n, v['pattern'])]
        out.append(dict(dir=res / n, name=n, test=p[0], key=p[1], use=use[-1] if use else '', kaggle=(ri.jl(res / n / 'kaggle.json') or {}).get('state', '')))
    return sorted(out, key=lambda x: (rank(x['key']), TESTS.index(x['test']), len(x['name'])))          # the free piece before its bar-ends variant


def rank(key): return list(NAMES).index(key.split('-')[0]), key


def cell(runs, key, test):
    """coverage of one pattern x test"""
    r = [x for x in runs if (x['key'], x['test']) == (key, test)]; uses = {x['use'] for x in r}
    if 'KEEP' in uses: return 'done'
    if 'REFERENCE' in uses and 'RUNNING' not in uses: return 'judged, not usable yet'
    if 'RUNNING' not in uses: return 'not run'
    return 'running' if any(x['use'] == 'RUNNING' and x['kaggle'] in ('pushed', 'running', 'queued', '') for x in r) else 'fetched, not judged'


def relax_row(d):
    s, st = ri.jl(d / 'fold_summary.json') or {}, ri.jl(d / 'state.json') or {}
    n = re.findall(r'^outer round (\d+):.*?(?:largest move ([\d.e-]+) R)?(?:, t .*)?$', (d / 'relax.log').read_text(encoding='utf-8', errors='ignore'), re.M)          # the counter runs on through a continuation
    L, _, _, _, ws, cs, rs = mr.measure(str(d))[:7]; f = ((st.get('summary') or {}).get('checks') or {}).get('failures') or []
    return dict(bars=bool(s.get('bars')), settled=s.get('state') == 'settled', rounds=n[-1][0] if n else None, move=n[-1][1] if n else None, unravel=(s.get('unravel') or {}).get('strict') or {}, guide=s.get('min_fraction'), strain=(s.get('yarn_strain') or {}).get('max_stretch'),
                mu=((ri.jl(d / 'fold_source.json') or {}).get('args') or {}).get('mu'), checks='; '.join(str(x).split(' that relaxation')[0] for x in f) or 'none', cpi=INCH / cs, wpi=INCH / ws, a_l2=rs, L=L, meta=ri.jl(d / 'meta.json') or {})


def relaxation(runs, ref):
    R = [(x, relax_row(x['dir'])) for x in runs if x['test'] == 'relaxed' and x['use'] == 'KEEP']
    base = next((r['a_l2'] for x, r in R if x['key'] == 'jersey' and not r['bars']), None)
    al = lambda p: ref['stitch_area_mm2', p, ''] / ref['loop_length_mm', p, ''] ** 2; band = ref['band_area_ratio', '', '']; rows, fields = [], []
    for x, r in R:
        p = singal_pattern(r['meta'].get('matrix') or []); q = r['a_l2'] / base if base else None; s = al(p) / al('stockinette') if p else None
        v = 'reference' if p == 'stockinette' else 'n/a' if None in (q, s) else 'IN' if abs(q - s) <= band else 'OUT'
        rows.append([label(x['key']) + (', bar ends' if r['bars'] else ''), '`%s`' % x['name'], 'yes' if r['settled'] else 'NO', r['rounds'], r['move'], r['checks'], '%s / %s' % (num(r['unravel'].get('mean'), 2), num(r['unravel'].get('max'), 2)),
                     num(r['guide'], 1), '%.1f / %.1f' % (r['cpi'], r['wpi']), num(r['a_l2'], 4), num(q, 2), num(s, 2), '%s to %s' % tuple(num(ref.get(('area_ratio_all_yarns_' + e, p, '')), 2) for e in ('min', 'max')) if p and p != 'stockinette' else 'n/a', 'n/a' if r['bars'] else v])
        c = x['dir'] / 'deliverables' / 'yarn_length_change.csv'
        if c.exists() and not r['bars']:
            G = sorted((float(q_['change']), 'course %s, wale %s' % (q_['course'], q_['wale'])) for q_ in dv._csv(c) if q_['change']); g = np.abs([v for v, _ in G])
            fields.append([label(x['key']), num(r['L'], 2), len(g), '%.1f %%' % (100 * np.median(g)), '%.1f %%' % (100 * np.percentile(g, 90))] + ['%+.1f %% (%s)' % (100 * v, w) for v, w in (G[0], G[-1])] + ['%.3f %%' % (100 * r['strain'])])
    return (table(['Pattern', 'Run', 'Converged', 'Rounds', 'Largest move in the last round, x R', 'Checks failed', 'Unravelled at the cut sides, loops (mean / max)', 'Guide fraction reached', 'Relaxed CPI / WPI',
                   'A/L²', 'A/L² over jersey', 'Singal et al., cotton', 'Singal et al., all yarns', 'Verdict against cotton (±%.2f)' % band], rows),
            table(['Pattern', 'Yarn per loop, mm', 'Loops matched', 'Yarn-length change per loop, median size', '90th percentile of the size', 'Largest loss', 'Largest gain', 'Largest yarn axial strain'], fields))


def friction(runs, other):
    """the free relaxations of both friction coefficients side by side: did the knit survive?"""
    return table(['Pattern', 'Run', 'Friction coefficient', 'Checks failed', 'Unravelled at the cut sides, loops (mean / max)'],
                 [[label(x['key']), '`%s`' % x['name'], num(r['mu'], 1), r['checks'], '%s / %s' % (num(r['unravel'].get('mean'), 2), num(r['unravel'].get('max'), 2))]
                  for x, r in ((x, relax_row(x['dir'])) for x in sorted([x for x in runs if x['use'] == 'KEEP'] + other, key=lambda x: rank(x['key'])) if x['test'] == 'relaxed' and (x['dir'] / 'fold_summary.json').exists()) if not r['bars']])


def pull_rows(runs):
    """[(run, break_row, report_summary, stretch_summary, Singal pattern)] of the KEEP pulls, pattern by pattern, course before wale"""
    P = [x for x in runs if x['test'] in ('course', 'wale') and x['use'] == 'KEEP']
    return [(x, dv.break_row(x['dir']), ri.jl(x['dir'] / 'report_summary.json') or {}, ri.jl(x['dir'] / 'stretch_summary.json') or {}, singal_pattern((ri.jl(x['dir'] / 'meta.json') or {}).get('matrix') or [])) for x in P]


def uniaxial(P, ref):
    band = ref['band_nu', '', '']; nu, phase, pairs = [], [], []
    for x, b, R, S, p in P:
        A = singal_curve(p, x['test']); c = next(iter((R.get('singal_curve') or {}).values()), {}); q = next(iter((R.get('singal_curve_after_unfolding') or {}).values()), {}); t = R.get('two_phase') or {}; z = t.get('curl_marker') or {}
        s = ref.get(('nu', p, x['test'])); m = b['nu_singal_pre']; ok = None if None in (s, m) else abs(m - s) <= band
        if ok is not None: pairs.append((m, s))
        nu.append([label(x['key']), x['test'], num(m), num(s), 'not validated' if ok is None else 'IN' if ok else 'OUT', num(c.get('rms')), num(c.get('bias')), c.get('points', 'n/a'), '%.2f to %.2f' % tuple(c['strain_range']) if c.get('strain_range') else 'n/a',
                   '%s / %s' % (num(((R.get('singal_preconditioned') or {}).get('strain_range') or [None])[-1], 2), num(A[-1, 0], 2) if A is not None else 'n/a'), num((R.get('tester_gauge') or {}).get('mm'), 2)])
        phase.append([label(x['key']), x['test'], num(t.get('boundary_grip_strain'), 2), num(t.get('force_at_boundary_N'), 1), num(b['nu_phase1_work']), num(q.get('nu_phase1_work')), '%s (%s)' % (num(b['nu_phase2_work'], 2), b['phase2_status']), '%s / %s' % (num(b['nu_phase1_work_centre'], 2), num(b['nu_phase2_work_centre'], 2)), num(b['nu_overall_work'], 2),
                      '%s / %s' % (num(z.get('ratio_step0'), 1), num(z.get('ratio_last_before_break'), 1))])
    score = 'No score yet: fewer than 3 cells have a published value.'
    if len(pairs) > 2:
        M, Q = np.array(pairs).T; k = Q.mean(); rms = lambda v: float(np.sqrt(np.mean((v - Q) ** 2))); inn = lambda v: int((np.abs(v - Q) <= band).sum())
        score = ('Score over the %d cells that have a published value: %d inside the band; RMS difference %.3f; mean difference (model minus paper) %+.3f%s. For comparison, one constant equal to the mean of the published '
                 'values (%.3f), which uses no model at all, scores %d inside the band and an RMS difference of %.3f.' % (len(Q), inn(M), rms(M), (M - Q).mean(), '; correlation coefficient %.2f' % np.corrcoef(M, Q)[0, 1] if len(Q) >= 8 else '', k, inn(k), rms(k)))
    return (table(['Pattern', 'Pull', 'ν model (preconditioned)', 'ν Singal et al.', 'Verdict (±%.2f)' % band, 'Curve RMS', 'Curve mean, model − paper', 'Points', 'Strain range', 'Strain at the force cap, model / paper', 'Free length at step 0, mm'], nu), score,
            table(['Pattern', 'Pull', 'Knee, grip strain', 'Knee, N', 'Phase 1 ν, model', 'Phase 1 ν, Singal et al.', 'Phase 2 ν (status)', 'Phase 1 / 2 ν without the edge stitches', 'Overall ν from step 0', 'Height over the flat build, step 0 / last step before the break'], phase))


def grip_gap(S):
    """half the difference between the two grip forces (N) at the last step before the first yarn break: how well the break force is known from equilibrium alone"""
    r = [q for q in S.get('rows') or [] if not q.get('breaks')]; v = r[-1].get('force_imbalance_N') if r else None; return None if v is None else abs(v) / 2


def strength(P):
    return table(['Pattern', 'Pull', 'First yarn break, N', '± half the grip difference, N', 'N/cm', 'Grip strain', 'Peak, N', 'Peak, N/cm', 'Status of the first break', 'Steps at the round cap before the break', 'Step 0 settled'],
                 [[label(x['key']), x['test'], num(b['force_at_break_N'], 1), num(grip_gap(S), 1), num(b['force_at_break_N_per_cm'], 1), num(b['grip_strain_at_break'], 2), num(b['peak_force_N'], 1), num(b['peak_force_N_per_cm'], 1), b['strength_status'],
                   b['steps_at_round_cap_pre_break'], 'yes' if any((S.get('settle') or {}).get(k) for k in ('converged', 'stalled')) else 'NO'] for x, b, R, S, p in P])


def biaxial(runs, keys, ref=None):
    rows, M, S = [], [], []
    for k in keys:
        d = next((x['dir'] for x in runs if (x['key'], x['test'], x['use']) == (k, 'biaxial', 'KEEP') and (x['dir'] / 'biaxial_strips.csv').exists()), None)
        if d is None: rows.append([label(k), cell(runs, k, 'biaxial')] + [''] * 7); continue
        C = [r for r in dv._csv(d / 'biaxial_strips.csv') if float(r['e']) > 0.0199]; U = [r for r in C if r['ok'] == '1']; v = lambda f: [float(r[f]) for r in U]; s = lambda f: '%s (%s to %s)' % tuple(num(q, 2) for q in (np.median(v(f)), min(v(f)), max(v(f)))) if U else 'n/a'
        w = [(ref or {}).get(('nu', k.replace('jersey', 'stockinette'), q)) for q in ('course', 'wale')]; o = None if None in w else float(np.sign(w[0])*abs(w[0]*w[1])**0.5)
        if o is not None and 2*len(U) >= len(C): M.append(float(np.median(v('R_mean')))); S.append(o)
        rows.append([label(k), 'done' if 2*len(U) >= len(C) else 'done, too few usable extensions', '%d of %d' % (len(U), len(C)), '%s to %s' % (num(float(U[0]['e']), 2), num(float(U[-1]['e']), 2)) if U else 'n/a'] + [s(f) for f in ('R_x', 'R_y', 'R_mean')] + [num(np.median(v('error')), 2) if U else 'n/a', num(o, 2)])
    T = table(['Pattern', 'Status', 'Usable extensions', 'From / to extension', 'R_x', 'R_y', 'R_mean', 'Error of R, median', 'Singal et al., same mean'], rows)
    if len(M) > 1: a, b = np.array(M), np.array(S); q = lambda x: float(np.sqrt(np.mean((x - b)**2))); T += '\n\nR_mean against the uniaxial values over %d patterns: RMS difference %.3f, mean difference %+.3f. One constant equal to the mean of the published values (%.3f), which uses no model, has an RMS difference of %.3f.' % (len(M), q(a), (a - b).mean(), b.mean(), q(np.full(len(b), b.mean())))
    return T


def nu_curve(d):
    """a pull step by step up to the first yarn break: (force N, strain, secant nu) on the preconditioned Singal strains (both zero at the first loaded step), and the secant nu from step 0
    of the steps before the force knee"""
    r = [q for q in dv._csv(d / 'two_phase_uniaxial.csv') if q['phase'] != 'boundary']; F, L, T = (np.array([float(q[k]) for q in r]) for k in ('force_tared_N', 'eps_long_from0', 'eps_trans_from0'))
    q = ri.jl(d / 'report_summary.json').get('singal_preconditioned'); j = int(np.argmin(np.abs(L - q['first_load_grip_strain']))) if q else len(L) - 1          # no loaded step before the break: empty curve
    u = np.array([q['phase'] == 'unfolding' for q in r]); u[0] = False
    l, t = (1 + L[j:]) / (1 + L[j]) - 1, (1 + T[j:]) / (1 + T[j]) - 1; return F[j + 1:], l[1:], -t[1:] / l[1:], -T[u] / L[u]


def singal_curve(p, test):
    """Singal's mean curve of the pattern and direction (strain, secant nu, force N); None for a pattern the paper does not have"""
    c = ROOT / 'data' / 'benchmarks' / ('singal2024_cotton_%s_%s.csv' % (p, test))
    return np.array([[float(v) for v in ln.split(',')[:3]] for ln in c.read_text(encoding='utf-8').splitlines() if ln and not ln.startswith(('#', 'eps'))]) if c.exists() else None


def start(P):
    """the first part of each curve: does the pull begin auxetic?"""
    rows = []
    for x, b, R, S, p in P:
        A = singal_curve(p, x['test']); F, l, nu, un = nu_curve(x['dir']); pos = A[:, 1] > 0 if A is not None else []
        rows.append([label(x['key']), x['test']] + (['n/a'] * 2 if A is None else ['%s at %s' % (num(A[0, 1], 2), num(A[0, 0], 2)), 'positive from the start' if pos.all() else 'positive from strain %s' % num(A[np.flatnonzero(~pos)[-1] + 1, 0], 2),
                    ]) + ['%s at %s' % (num(nu[0], 2), num(l[0], 2)) if len(nu) else 'no loaded step before the break', '%s to %s' % (num(un.min(), 2), num(un.max(), 2)), '%d of %d' % ((un < 0).sum(), len(un))])
    return table(['Pattern', 'Pull', 'ν Singal et al., first point (at strain)', 'Sign of the published curve', 'ν model, first loaded step (at strain)', 'ν model from step 0 up to the knee, range', 'Steps before the knee with ν < 0'], rows)


def figures(P, img):
    """one figure per pattern: nu against force from the first load to the first yarn break, course and wale pull, with Singal's curve; black and white, told apart by line and marker"""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False}); made = []
    for key in dict.fromkeys(x['key'] for x, *_ in P):
        Q = [q for q in P if q[0]['key'] == key]; fig, axs = plt.subplots(1, len(Q), figsize=(5.4 * len(Q), 4.4), squeeze=False, sharey=True, layout='constrained')
        for ax, (x, b, R, S, p) in zip(axs[0], Q):
            F, _, nu, _ = nu_curve(x['dir']); A = singal_curve(p, x['test']); m = ri.jl(x['dir'] / 'meta.json'); n = m['courses'] if x['test'] == 'course' else m['stitches_per_course']
            ax.plot(F, nu, 'k-', lw=1.6, marker='o', ms=4, markevery=max(len(F) // 15, 1), label='model')
            if A is not None: ax.plot(A[:, 2] * n / SINGAL_STITCHES, A[:, 1], ls='--', color='0.45', lw=1.6, marker='s', mfc='white', ms=4.5, markevery=3, label='Singal et al. 2024, cotton')
            ax.axhline(0, color='0.75', lw=0.8, zorder=0); ax.axvline(b['force_at_break_N'], color='k', lw=1.2, ls=':'); ax.set_xscale('log')
            ax.set_title('%s, pull along the %ss\ndotted line: first yarn break, %.1f N' % (label(key), x['test'], b['force_at_break_N']), fontsize=10); ax.set_xlabel('grip force (N) on a width of %d stitches, log scale' % n); ax.xaxis.set_major_formatter('{x:g}')
        axs[0][0].set_ylabel("Poisson's ratio ν (secant from the first load)")
        axs[0][0].legend(frameon=False, loc='best', fontsize=9); f = img / ('final_nu_force_%s.png' % key); fig.savefig(f, dpi=150); plt.close(fig); made.append(f)
    return made


def refresh(text, tables):
    """replace the generated blocks of a document; an unknown name is an error, so a renamed table cannot go stale unseen"""
    return re.sub(r'(<!-- BEGIN table (\w+)[^\n]*-->\n).*?(<!-- END table \2 -->)', lambda m: m[1] + tables[m[2]] + '\n' + m[3], text, flags=re.S)


def build(res, tag, img, verdicts, sens):
    ref = references(); runs = collect(res, tag, verdicts); keys = list(dict.fromkeys(x['key'] for x in runs)); P = pull_rows(runs)
    T = {}; T['relaxation'], T['fields'] = relaxation(runs, ref); T['uniaxial'], T['score'], T['phases'] = uniaxial(P, ref); T['start'] = start(P); T['strength'] = strength(P); T['friction'] = friction([], [x for x in collect(res, sens, verdicts) if x['use'] != 'SUPERSEDED']); T['biaxial'] = biaxial(runs, keys, ref)
    T['coverage'] = table(['Pattern', 'Relaxed mesh', 'Course pull', 'Wale pull', 'Biaxial'], [[label(k)] + [cell(runs, k, t) for t in TESTS] for k in keys])
    figs = figures(P, img)
    for x in runs:          # deliverables 1 to 3 of every judged relaxation, as deliverables.py drew them
        if x['test'] == 'relaxed' and x['use'] == 'KEEP' and not (ri.jl(x['dir'] / 'fold_summary.json') or {}).get('bars'):
            for n in ('mesh', 'yarn_length_change', 'strain'):
                s = x['dir'] / 'deliverables' / (n + '.png')
                if s.exists(): figs.append(Path(shutil.copy(s, img / ('final_%s_%s.png' % (n, x['key'])))))
                else: print('missing %s: run deliverables.py' % s)
    return T, figs


CAPTIONS = (('coverage', 'Coverage: pattern x test', 'done = finished and judged; judged, not usable yet = finished, but the verdict in docs/run_verdicts.csv keeps it out of the tables; running = on Kaggle now; not run = no run exists.'),
            ('relaxation', 'Relaxed state per pattern', 'Converged = ended by the energy rule or the stall rule of the solver, not by the round cap; R = yarn radius. A/L² = relaxed area per stitch along the fabric surface over yarn per loop squared. Singal et al. (2024): Supp. Tables 3 (p. 25) and 5 (p. 26), cotton. '
             "The tolerance of the verdict is the project's own acceptance band (UNSOURCED). The range over all yarns of the paper (Supp. Tables 2, 3, 5, 6, pp. 25-27) was added after the results were seen: context, not a criterion. The spacing check is a band for plain jersey, so rib, garter and seed can fail it with an intact knit. The guide fraction is the share of the shell's fold path reached before the yarn-strain guard stopped it. 'Bar ends' = end wales held flat; it is only the start of the jersey course pull."),
            ('friction', 'Friction sensitivity of the relaxed state', 'The same relaxation with two friction coefficients; none of them is a production result: all have the older edges (selvedge turn yarns), so only the friction differs. The breaking strain and the modulus are the same.'),
            ('fields', 'Yarn-length change and yarn strain of the relaxed pieces', 'Change of the yarn length of each loop against the as-knitted build, for the loops whose crossings could be followed (courses and wales counted from 0); largest tensile strain of a yarn segment.'),
            ('uniaxial', "Uniaxial pulls: Poisson's ratio by the preconditioned Singal protocol", "ν = minus the slope of a straight-line fit of waist strain against clamp strain, both zero at the first loaded step, up to 30 N scaled by the stitch count (the force cap). Singal et al. (2024), Supp. Table 12 (p. 43). The tolerance of the verdict is the project's own acceptance band "
             "(UNSOURCED; the paper's standard deviations are far smaller). Curve = secant ν against the paper's raw runs over the strain range shown. Free length = distance of the clamp centres at step 0 minus one grip depth; every clamp strain is divided by it."),
            ('score', 'Score of the uniaxial cells', ''),
            ('phases', "Uniaxial pulls: the two phases, work-weighted Poisson's ratio", 'Phase 1 = unfolding, phase 2 = after unfolding; the boundary is the force knee. A phase-2 value may be compared with the paper only when its status is comparable. The overall value contains phase 2 and inherits its status. Last column: height range of the middle of the piece over that of the flat as-knitted build; well above 1 = curl or folds still present.'),
            ('start', "Start of the pulls: sign of the Poisson's ratio at small strain", 'Published curves: mean of the raw runs, zero at the start of a counted run. Model, first loaded step: both strains zero at the first load. Model from step 0: secant from the curled relaxed piece, slack included.'),
            ('strength', 'Force at the first yarn break', 'Width = stitches across times the as-knitted spacing. A jaw break is a lower bound of the fabric strength. At rest the two grips pull equally; half their difference at the last step before the break is given as the uncertainty of the force. A step at the round cap had not met either stopping rule when it was accepted.'),
            ('biaxial', 'Biaxial test: side ratios from strip pulls', 'R = force of the held sides / force of the pulled sides, per width and above the start (scripts/tools/biaxial_strips.py): median over the usable extensions, smallest to largest in brackets. R_x: pull along the courses, R_y: along the wales, R_mean = square root of their product with their sign. Negative = auxetic under biaxial load. Usable: settled in all four pulls and error at most 0.15 (UNSOURCED). Last column: the same mean of the uniaxial Poisson ratios of Singal et al. (2024), Supp. Table 12.'))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--tag', default='m4,m5'); ap.add_argument('--sensitivity', default='m2,m3', help='tags of the friction-sensitivity relaxations: both friction coefficients with the SAME (older) edges'); ap.add_argument('--results', default=str(ROOT / 'webui' / 'results')); ap.add_argument('--out', default=str(ROOT / 'docs')); g = ap.parse_args()
    out = Path(g.out); img = out / 'img'; img.mkdir(parents=True, exist_ok=True)
    with open(ROOT / 'docs' / 'run_verdicts.csv', encoding='utf-8') as fh: verdicts = list(csv.DictReader(fh))
    T, figs = build(Path(g.results), g.tag, img, verdicts, g.sensitivity)
    L = ['# Final results (generated)', '', 'GENERATED by `python scripts/tools/final_tables.py` on %s from the runs tagged `%s` with use KEEP in docs/run_verdicts.csv. Do not edit by hand. Every value is a model result unless a column names a paper.' % (time.strftime('%Y-%m-%d %H:%M'), g.tag)]
    for i, (k, title, note) in enumerate(CAPTIONS, 1): L += ['', '## %d. %s' % (i, title), ''] + ([note, ''] if note else []) + [T[k]]
    L += ['', '## %d. Figures' % (len(CAPTIONS) + 1), ''] + ['![%s](img/%s)' % (f.stem, f.name) for f in figs]
    (out / 'RESULTS_FINAL.md').write_text('\n'.join(L) + '\n', encoding='utf-8'); w = out / 'WRITEUP.md'
    if w.exists(): w.write_text(refresh(w.read_text(encoding='utf-8'), T), encoding='utf-8')
    print('wrote %s, %d figures%s' % (out / 'RESULTS_FINAL.md', len(figs), ', refreshed %s' % w if w.exists() else ''))


if __name__ == '__main__': main()
