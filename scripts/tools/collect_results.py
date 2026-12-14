#!/usr/bin/env python3
"""collect_results.py (session 2, 2026-12-14; K: "get lots of information ... we need to get the values") - one table of every stretch run in
webui/results (folders holding stretch_summary.json): piece, yarn spacing, clamping (folded / old forced-flat / jaw press / plate jaws / bars),
direction, first break (grip strain, force), nu (central tape marks) at fixed tape strains, the step-0 waist ratio (from waist.csv when present),
the share of balanced steps, and whether the run is finished. Writes docs/RESULTS_SUMMARY.csv and prints it. Rerun after every fetch.
Usage: python scripts/tools/collect_results.py [results dir]"""
import csv, glob, json, os, sys
import numpy as np

STRAINS = (0.05, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0)


def clamping(rec, fsum):
    cf = rec.get('clamp_flat') or {}
    if (fsum.get('bars') or {}).get('ends'): return 'bars(%s,%s rows)' % (fsum['bars']['ends'], fsum['bars'].get('rows'))
    if not cf: return 'folded'
    rule = cf.get('rule', '')
    if rule.startswith('jaw plates'): return 'plate jaws (closed %.2f)' % cf.get('closed_fraction', float('nan'))
    if rule.startswith('jaw press'): return 'jaw press (12-13)'
    return 'old forced-flat'


def row(folder):
    rec = json.load(open(os.path.join(folder, 'stretch_summary.json'))); rows = rec.get('rows') or []
    meta = json.load(open(os.path.join(folder, 'meta.json'))) if os.path.exists(os.path.join(folder, 'meta.json')) else {}
    fs = os.path.join(folder, 'fold_summary.json'); fsum = json.load(open(fs)) if os.path.exists(fs) else {}
    src = os.path.join(folder, 'fold_source.json'); ds = (json.load(open(src)).get('args') or {}).get('ds_over_r') if os.path.exists(src) else None
    el = np.array([float(r['eps_long']) if r.get('eps_long') not in (None, '') else np.nan for r in rows], float)
    nu = np.array([float(r['nu']) if r.get('nu') not in (None, '') else np.nan for r in rows], float)
    br = [r for r in rows if r.get('breaks')]; k = np.isfinite(el) & np.isfinite(nu)
    o = np.argsort(el[k]); xs, ys = el[k][o], nu[k][o]
    at = {('nu@%.2f' % e): (round(float(np.interp(e, xs, ys)), 4) if len(xs) > 1 and xs[0] <= e <= xs[-1] else '') for e in STRAINS}
    w = os.path.join(folder, 'waist.csv'); waist = ''
    if os.path.exists(w):
        W = np.loadtxt(w, delimiter=',', skiprows=1, ndmin=2); W0 = W[W[:, 0] == W[:, 0].min()][:, 2]
        if len(W0) > 2: waist = round(float(np.nanmin(W0[len(W0)//4: 3*len(W0)//4]) / np.nanmean([W0[0], W0[-1]])), 3)
    bal = [r.get('balanced') for r in rows[1:] if r.get('balanced') not in (None, '')]
    F = np.array([float(r['force_N']) if r.get('force_N') not in (None, '') else np.nan for r in rows], float); eg = np.array([float(r['eps_grip']) for r in rows], float)
    pk = np.nanmax(F) if np.isfinite(F).any() else np.nan; on = np.where(F >= 0.05*pk)[0] if np.isfinite(pk) and pk > 0 else []
    toe = round(float(eg[on[0]]), 4) if len(on) else ''          # session 2 (problem 3): grip strain where the force first reaches 5 % of its peak = how long the folds open at ~0 force (5 % UNSOURCED)
    Im = np.array([abs(float(r['force_imbalance_N'])) if r.get('force_imbalance_N') not in (None, '') else np.nan for r in rows], float)
    tk = (eg > 0) & (eg < (float(toe) if toe != '' else np.inf)); strict = '%d/%d' % (int(np.sum(Im[tk] < 0.1*np.abs(F[tk]))), int(tk.sum())) if tk.any() else ''          # session 2: toe steps with |imbalance| < 10 % of |force| and NO absolute floor
    pf = os.path.join(folder, 'stretch_probe.csv'); pv = {}
    if os.path.exists(pf):
        for q in csv.DictReader(open(pf)):
            kt, kn = float(q['k_t_N_per_mm']), float(q['near_reaction_N_per_mm'])
            ok = (q['valid'] == 'True') if 'valid' in q else (kt > 0 and abs(kt + kn) < 0.1*kt)          # files from before the flag: the same jaw-balance rule
            if ok and q.get('nu_t') not in (None, '', 'nan'): pv.setdefault(q['friction'], []).append('%s@%s' % (round(float(q['nu_t']), 3), q['eps_grip']))
    name = os.path.basename(folder) if os.path.basename(os.path.dirname(folder)) != 'strain' else '%s/strain/%s' % (os.path.basename(os.path.dirname(os.path.dirname(folder))), os.path.basename(folder))
    if not meta and os.path.basename(os.path.dirname(folder)) == 'strain':
        mp = os.path.join(os.path.dirname(os.path.dirname(folder)), 'meta.json'); meta = json.load(open(mp)) if os.path.exists(mp) else {}
    return dict(run=name, piece='%sx%s' % (meta.get('courses', '?'), meta.get('stitches_per_course', '?')), ne=meta.get('ne', ''),
                spacing_R=ds if ds is not None else 1.0, clamping=clamping(rec, fsum), direction=rec.get('direction'), grip=rec.get('grip_rows'),
                steps=max(0, len(rows) - 1), last_grip=rows[-1]['eps_grip'] if rows else '', first_break_grip=br[0]['eps_grip'] if br else '',
                first_break_force_N=round(float(br[0].get('force_N_precut', br[0].get('force_N'))), 3) if br else '',
                balanced_share=('%d/%d' % (sum(str(b) == 'True' for b in bal), len(bal))) if bal else '', waist_ratio_step0=waist,
                finished=bool(rec.get('finished')), toe_grip_strain=toe, toe_strictly_balanced=strict, peak_force_N=(round(float(pk), 3) if np.isfinite(pk) else ''),
                probe_nu_t_stick=' '.join(pv.get('stick', [])), probe_nu_t_free=' '.join(pv.get('free', [])), **at)


if __name__ == '__main__':
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(base, 'webui', 'results')
    out = []
    for f in sorted(glob.glob(os.path.join(root, '*', 'stretch_summary.json')) + glob.glob(os.path.join(root, '*', 'strain', '*', 'stretch_summary.json'))):          # also the page's pulls (<model>/strain/<direction>)
        try: out.append(row(os.path.dirname(f)))
        except Exception as e: print('skip %s: %s' % (os.path.basename(os.path.dirname(f)), e))
    dest = os.path.join(base, 'docs', 'RESULTS_SUMMARY.csv')
    if out:
        with open(dest, 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    for r in out: print(r['run'], '|', r['clamping'], '|', r['direction'], '| ds', r['spacing_R'], '| nu@0.1', r['nu@0.10'], '@0.4', r['nu@0.40'], '@1.0', r['nu@1.00'], '| break', r['first_break_grip'], '| waist', r['waist_ratio_step0'], '| toe', r['toe_grip_strain'], '| probe', r['probe_nu_t_stick'] or '-')
    print('%d runs -> %s' % (len(out), dest))
