"""Every number that the simulator page serves for the final fabrics == docs/RESULTS_FINAL.md == the pull's own files (S11 23 Dec 2026). Read-only, on the real webui/results; skipped where they are not present.
A difference after a new verdict usually means that scripts/tools/final_tables.py was not run again. Run: python tests/test_page_numbers.py"""
import csv, json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; os.environ['AUX_AUTORESUME'] = '0'; sys.path.insert(0, str(ROOT / 'webui'))
import main
from fastapi.testclient import TestClient
R, md = main.RESULTS, main.FINAL_MD.read_text(encoding='utf8') if main.FINAL_MD.exists() else ''; c = TestClient(main.app); J = lambda p: json.loads(p.read_text())
if not md or not (R / 't-jersey-12-m4').is_dir(): print('SKIPPED: no result folders here'); sys.exit(0)
def table(n):
    T = [[x.strip() for x in l.strip().strip('|').split('|')] for l in md.split('\n## %d. ' % n)[1].split('\n## ')[0].splitlines() if l.startswith('|')]; return [dict(zip(T[0], r)) for r in T[2:]]
key = lambda n: {(r['Pattern'], r['Pull']): r for r in table(n)}
nu, phase, force, relaxed = key(5), key(7), key(9), {r['Run'].strip('`'): r for r in table(2)}
biax, used10 = {r['Pattern']: r for r in table(10)}, set(); NAME = dict(jersey='jersey', garter='garter', rib='1 x 1 rib', seed='seed', random='random', **{'anas-24-w': 'Anas zigzag, transposed', 'anas-24-o': 'Anas zigzag, original', 'liu-24': 'Liu zigzag'}); name = lambda i: next((v for k, v in NAME.items() if i[2:].startswith(k + '-')), None); bad, count, used = [], 0, set(); f = lambda v, d: 'n/a' if v is None else '%.*f' % (d, v)
def eq(what, page, want):
    global count
    count += 1
    if page != want: bad.append(what); print('FAIL  %s: page %r, wanted %r' % (what, page, want))
rows = [r for r in c.get('/api/results?all=1').json() if r['final']]
for r in rows:
    i = r['id']; s = c.get('/api/results/%s/state' % i).json(); U, fold, st = s['tests']['uniaxial'], J(R / i / 'fold_summary.json')['settings'], J(R / i / 'meta.json')['structure']; graphs = {v['sub'][7:]: v for v in s['stretch_sub']}
    eq(i + ' pulls in the list, the results and the graphs', (sorted(x for x in r['tests'] if x != 'biaxial'), sorted(graphs)), (sorted(U), sorted(U))); eq(i + ' yarn', ([x for x in r['info'] if x.startswith('Ne ')][0].split(), s['physics']['E'], s['physics']['mu']), (['Ne', '%g' % st['ne'], 'CPI', '%g' % st['cpi'], 'WPI', '%g' % st['wpi']], fold['E'], fold['mu']))
    eq(i + ' every pull has a result or a reason', all(dr in U or s['missing'][dr] for dr in ('wale', 'course')), True)
    for dr, u in U.items():
        w, k = '%s %s ' % (i, dr), (name(i), dr); said = ' '.join(t for _, t in s['trust'] if t.lower().startswith(dr)); num = lambda p: (re.search(p, said) or [None, '0'])[1]
        q = main._pull_dir(R / i, dr); S, own, G = J(q / 'stretch_summary.json'), J(q / 'report_summary.json')['strength'], graphs[dr]['rows']; m = J(R / i / 'meta.json')
        eq(w + 'direction', (S['direction'], graphs[dr]['direction']), (dr, dr)); eq(w + 'forces of the run', (u['first_break_N'], u['peak_N']), (own['first_break_force_N'], own['peak_force_N']))
        across = m['stitches_per_course'] * 25.4 / st['wpi'] if dr == 'wale' else m['courses'] * 25.4 / st['cpi']; eq(w + 'N per cm of the width across the pull', f(u['first_break_N'] / across * 10, 3), f(u['first_break_N_per_cm'], 3))
        with open(q / 'graphs_vs_force.csv', newline='') as fh: eq(w + 'graph = the file', [x['force_tared_N'] for x in G], [float(x['force_tared_N']) for x in csv.DictReader(fh)])
        eq(w + 'graph from force 0 to the first break', (abs(G[0]['force_tared_N']), G[-1]['kind'], f(G[-1]['force_tared_N'], 4)), (0, 'first yarn break', f(u['first_break_N'], 4)))
        if k not in force: continue
        a, b, p = force[k], nu[k], phase[k]; used.add(k); cap, steps = a['Steps at the round cap before the break'].split('/'); t = u['two_phase']
        eq(w + 'section 9', (f(u['first_break_N'], 1), f(u['first_break_N_per_cm'], 1), f(u['grip_strain_at_break'], 2), f(u['peak_N'], 1), f(u['peak_N_per_cm'], 1), u['strength_status'] or 'no break'), tuple(a[x] for x in ('First yarn break, N', 'N/cm', 'Grip strain', 'Peak, N', 'Peak, N/cm', 'Status of the first break')))
        eq(w + 'section 7', (f(t['nu_phase1_work'], 3), f(t['force_at_boundary_N'], 1), bool(t['phase2_ill_conditioned'])), (p['Phase 1 ν, model'], p['Knee, N'], 'ill-conditioned' in p['Phase 2 ν (status)']))
        eq(w + 'section 5', (f(u['nu_singal_pre'], 3), "ratio %s; measured on another cotton fabric with a yarn 6.7 times as heavy %s " % (b['ν model (preconditioned)'], b['ν Singal et al.']) in said, 'does not agree' in said), (b['ν model (preconditioned)'], b['ν Singal et al.'] != 'n/a', b['Verdict (±0.15)'] == 'OUT'))          # without a published value the page compares with nothing
        eq(w + 'trust lines', (num(r'(\d+) of \d+ steps stopped'), 'not settled in the clamps' in said, f(float(num(r'\+-([\d.]+) N')), 1)), (cap, a['Step 0 settled'] == 'NO', a['± half the grip difference, N']))
    B, b = s['tests']['biaxial'], biax.get(name(i), {}) if i in relaxed else {}          # section 10: side ratios of the strip pulls
    if (b.get('Status') or '').startswith('done'): used10.add(b['Pattern']); q = lambda k: '%s (%s to %s)' % tuple(f(B[k][x], 2) for x in ('median', 'low', 'high')); eq(i + ' section 10', B and ('%d of %d' % (B['usable'], B['extensions']), q('R_x'), q('R_y'), q('R_mean'), f(B['error'], 2)), tuple(b[k] for k in ('Usable extensions', 'R_x', 'R_y', 'R_mean', 'Error of R, median')))
    v = relaxed.get(i, {}); verdict = v.get('Verdict against cotton (±0.10)')
    if verdict in ('IN', 'OUT'): said = [t for _, t in s['trust'] if t.startswith('Relaxed area')]; eq(i + ' section 2', (len(said), '%s of plain jersey; measured on cotton %s ' % (v['A/L² over jersey'], v['Singal et al., cotton']) in said[0], 'does not agree' in said[0]), (1, True, verdict == 'OUT'))
eq('every biaxial result of section 10 is on the page', sorted(used10), sorted(k for k, r in biax.items() if r['Status'].startswith('done')))
eq('every pull of section 9 is on the page', sorted(used), sorted(force))
print('%d fabrics, %d pulls, %d comparisons' % (len(rows), sum(len([t for t in r['tests'] if t != 'biaxial']) for r in rows), count)); print('ALL OK' if not bad else 'FAILED: %s' % bad); sys.exit(1 if bad else 0)
