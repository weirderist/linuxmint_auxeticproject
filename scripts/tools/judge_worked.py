"""Reads pack 22 (standard pieces worked across, friction 0.36) by the rule of REPORT_NOTES 24 Dec 08:43 and prints outcome A, B or C; the distance to Singal comes last and decides nothing. Reads only, writes no file.
  python deep_check/scripts/s4/judge_worked.py            after `test` is fetched and stretch_report.py has run on the eight pulls (with the same --benchmark as the present ones)
  python deep_check/scripts/s4/judge_worked.py shapes     after `release` is fetched: only the shapes after working (part c), beside the forecast of one stitch
  python deep_check/scripts/s4/judge_worked.py --self-check"""
import sys, os, json, numpy as np
P = 'D:/auxetic_project/'; R = P + 'webui/results/'; sys.path.insert(0, P + 'scripts/tools')
# cell: new pull, present pull, start fold after working, scatter of repeats, Singal's cotton (Table 12), one-stitch forecast: width, height of the loop length after working, force at 0.10 in mN per stitch (R4 page 2 and section B, C)
CELLS = {'seed wale': ('pb-worked-seed-wale', 'pb-seed-12-wale-m5-r300', 't-worked2-seed-wale', .08, .165, .290, .166, 48), 'seed course': ('pb-worked-seed-course', 'pb-seed-12-course-m5', 't-worked2-seed-course', .06, .435, .230, .204, 1.5),
         'rib wale': ('pb-worked-rib-wale', 'pb-rib-12-wale-m5-r300', 't-worked2-rib-wale', .08, .289, .160, .186, 19), 'rib course': ('pb-worked-rib-course', 'pb-rib-12-course-m5', 't-worked2-rib-course', .06, .205, .128, .233, 10.5),
         'jersey wale': ('pb-worked-jersey-wale', 'pb-jersey-12-wale-m5', 't-worked2-jersey-wale', .08, .412, .294, .181, 43), 'garter course': ('pb-worked-garter-course', 'pb-garter-12-course-m5', 't-worked2-garter-course', .06, .561, .293, .154, 9.2),
         'jersey course': ('pb-ipc36-jersey-course', 'pb-jersey-12-course-bc-m5', None, .06, .420, None, None, None), 'garter wale': ('pb-ipc36-garter-wale', 'pb-garter-12-wale-bw-m5-r300', None, .08, .177, None, None, None)}
js = lambda f: json.load(open(R + f, encoding='utf-8'))
def shape(fold): import measure_relaxation as mr; o = mr.measure(R + fold); return o[4]/o[0], o[5]/o[0], o[4]/o[5]          # width, height as share of the loop length, width / height (SURFACE)
def settled(rows): b = next((i for i, r in enumerate(rows) if r.get('breaks')), len(rows)); k = [bool(r.get('converged')) for r in rows[1:b]]; return float(np.mean(k)) if k else 0., int(max(r.get('crossings') or 0 for r in rows[:b + 1]))
def outcome(hold, settle, shapes):          # hold, settle: one bool per cell; shapes: (seed ok, rib ok)
    bad = max(sum(not h for h in hold), sum(not s for s in settle)); ok = sum(h and s for h, s in zip(hold, settle))
    return 'C: today\'s column stays; the new values only in the text' if bad >= 2 else 'A: the new column headlines the comparison, today\'s stays beside it' if ok >= len(hold) - 1 and all(shapes) else 'B: today\'s column stays the headline, the new one shows the history' if ok >= len(hold) - 1 else 'NOT COVERED BY THE RULE (one cell fails to hold and another to settle): say so'
def shapes():
    out = {}
    for n, (_, _, f, _, _, w, h, _) in CELLS.items():
        if not f: continue
        f += '-c' * os.path.isfile(R + f + '-c/relaxed_axis.csv')          # S13: relaxed on after the cap of 2000 rounds
        if not os.path.isfile(R + f + '/relaxed_axis.csv'): print('%-14s %s not fetched' % (n, f)); continue
        s = out[n] = shape(f); st = js(f + '/state.json').get('state'); print('%-14s after working: %.3f x %.3f of the loop, width / height %.2f, state "%s" | one stitch said %.3f x %.3f (%+.0f %%, %+.0f %%)' % (n, *s, st, w, h, 100*(s[0]/w - 1), 100*(s[1]/h - 1)))
    a = 1.5 <= out['seed wale'][2] <= 2.2 if 'seed wale' in out else None; b = .145 <= out['rib wale'][0] <= .175 if 'rib wale' in out else None; print('(c) SHAPE: seed width / height 1.5 to 2.2 (before 1.33, cloth 1.9): %s | rib width 0.145 to 0.175 (before 0.131, cloth 0.157): %s' % tuple({None: 'missing', True: 'yes', False: 'NO'}[q] for q in (a, b))); return a, b
def main():
    sh = shapes(); hold, sett = [], []; print('\n%-14s %-17s %-9s %-9s | %-22s %-17s | %-22s | %s' % ('cell', 'ratio: now -> new', 'change', 'scatter', 'looped, pass-through', 'settled steps', 'first break, N', 'force at 0.10, mN per stitch: new / stitch'))
    late = []
    for n, (new, old, _, sc, sg, _, _, f10) in CELLS.items():
        if not os.path.isfile(R + new + '/report_summary.json'): print('%-14s %s: no report yet' % (n, new)); continue
        a, b, s = js(new + '/report_summary.json'), js(old + '/report_summary.json'), js(new + '/stretch_summary.json')['rows']; x, y = a['singal_preconditioned']['nu'], b['singal_preconditioned']['nu']; lp = a['looped_share']['last_before_break']; q, cr = settled(s); hold.append(lp >= .99 and cr == 0); sett.append(q >= .8)
        F = float(np.interp(.1, [r['eps_long'] for r in s], [r['force_N'] for r in s]))/12*1e3; print('%-14s %5.3f -> %5.3f    %+.3f    %-9s | %5.1f %%, %d              %3.0f %%%-12s | %5.1f -> %5.1f          | %.1f / %s' % (n, y, x, x - y, 'MOVED' if abs(x - y) > sc else 'within', 100*lp, cr, 100*q, '  REPEAT, 600' if .6 <= q < .8 else '', b['strength']['first_break_force_N'], a['strength']['first_break_force_N'], F, f10 or '-')); late.append((n, y, x, sg))
    if len(hold) == 8 and None not in sh: print('\nOUTCOME ' + outcome(hold, sett, sh))
    else: print('\nno outcome yet: %d of 8 pulls read%s. By hand: did the relaxations after letting go end by the stall rule (relax.log)?' % (len(hold), ', shapes missing' if None in sh else ''))
    if late: print('distance to Singal (decides nothing): inside 0.15 now %d, new %d of %d; RMS now %.3f, new %.3f' % (sum(abs(y - g) <= .15 for _, y, _, g in late), sum(abs(x - g) <= .15 for _, _, x, g in late), len(late), np.sqrt(np.mean([(y - g)**2 for _, y, _, g in late])), np.sqrt(np.mean([(x - g)**2 for _, _, x, g in late]))))
def self_check():
    T, F = True, False; assert outcome([T]*8, [T]*8, (T, T))[0] == 'A' and outcome([T]*8, [T]*7 + [F], (T, T))[0] == 'A' and outcome([T]*8, [T]*8, (T, F))[0] == 'B' and outcome([T]*8, [T]*6 + [F]*2, (T, T))[0] == 'C' and outcome([F]*2 + [T]*6, [T]*8, (T, T))[0] == 'C' and outcome([F] + [T]*7, [T]*7 + [F], (T, T))[0] == 'N'
    assert settled([dict(converged=False), dict(converged=True, crossings=0), dict(converged=False, crossings=0), dict(converged=True, breaks=1, crossings=2)]) == (.5, 2)
    w, h, q = shape('t-seed-12-m5'); assert abs(q - 1.33) < .01; w, h, q = shape('t-rib-12-m5'); assert abs(w - .133) < .002
    global CELLS; CELLS = {n: (c[1], c[1]) + c[2:] for n, c in CELLS.items()}; main(); print('judge_worked: ok (the table above = today\'s pulls against themselves)')
if __name__ == '__main__': self_check() if '--self-check' in sys.argv else shapes() if 'shapes' in sys.argv else main()
