"""Two-phase Poisson's ratio curve (K's method, S8 19 Dec 21:15): mechanical work against NPR x, NPR y and NPR by area for a fabric, without pulling it.
  UNFOLDING phase  = the fabric's own fold test (scripts/tools/fold_poisson.py: folded -> fully open, no pull; secant NPRs, constant along a linear unfolding path).
                     Its work is ESTIMATED: the jersey reference's unfolding work per mm^2 of area gained (biaxial clip test, up to its unfold_end) x the fabric's own area
                     gain on unfolding (K: unfolding needs very little force and yarn movement, so the cost is set by how much area opens; estimate, not a pull).
  AFTER UNFOLDING  = the cached jersey reference of the SAME setting (Ne, TPI, CPI, WPI), biaxial clip test from its unfold_end to the break (K's assumption: every pattern
                     of one setting shares this phase; pre-registered check in REPORT_NOTES S8 21:40). Its work is added on top of the fabric's unfolding work.
CACHE: data/jersey_biaxial/<key>/ holds biaxial_curve.csv + biaxial_summary.json of the jersey run, key = setting_key(meta).
    python scripts/tools/two_phase.py <relaxed fabric folder>            (needs fold_poisson.json; writes two_phase.csv and two_phase.png into the folder)
    python scripts/tools/two_phase.py --cache <jersey biaxial run folder>  (stores a finished jersey biaxial run in the cache under its setting)"""
import csv, json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CACHE = os.path.join(ROOT, 'data', 'jersey_biaxial')
KGF = 9.80665


def setting_key(m):
    """Cache key of a run's yarn and density setting (meta.json): count, twist (0 = the default for the count), CPI, WPI."""
    st = m.get('structure') if isinstance(m.get('structure'), dict) else {}
    f = lambda v: ('%g' % float(v)) if v not in (None, '') else '0'
    return 'ne%s_tpi%s_cpi%s_wpi%s' % (f(m.get('ne')), f(m.get('tpi', st.get('tpi'))), f(m.get('cpi')), f(m.get('wpi')))


def _rows(p): return list(csv.DictReader(open(p)))
def _f(v):
    try: return float(v)
    except (TypeError, ValueError): return None


def combine(fold, jrows, jsum, area_fold_mm2):
    """fold: fold_poisson.json dict of the fabric; jrows / jsum: the jersey's biaxial_curve.csv rows and biaxial_summary.json. Returns (rows, notes).
    Work in J (= N m). The unfolding segment is drawn as two points (start, end) carrying the fold test's secant NPRs."""
    s = fold['surface']; ue = jsum.get('unfold_end') or {}; notes = []
    loaded = [r for r in jrows if r.get('step') not in (None, '', 'relaxed')]
    jA0 = _f(next((r.get('A') for r in jrows if r.get('step') == 'relaxed'), None)) or _f(loaded[0].get('A')) if loaded else None
    Wj, Aj = _f(ue.get('work_J')), _f(ue.get('eps_A'))
    if Wj is None or not Aj or not jA0: unit = None; notes.append('the jersey run has no unfolding end (folds never measured flat): unfolding work not estimated')
    else: unit = Wj/(Aj*jA0); notes.append('jersey unfolding cost %.4g J per mm^2 opened (work %.4g J for %.1f %% area gain)' % (unit, Wj, 100*Aj))
    dA = fold['area']['eps']*area_fold_mm2; Wu = unit*dA if unit is not None else 0.0
    out = [dict(phase='unfolding', work_J=0.0, nu_x=s['nu_x'], nu_y=s['nu_y'], nu_area=s['nu_area'], source='fold test'),
           dict(phase='unfolding', work_J=Wu, nu_x=s['nu_x'], nu_y=s['nu_y'], nu_area=s['nu_area'], source='fold test (work estimated)')]
    k0 = next((i for i, r in enumerate(loaded) if r.get('phase') == 'after_unfolding'), None)
    if k0 is None: notes.append('the jersey run never reached the after-unfolding phase: second segment empty')
    else:
        W0 = _f(loaded[k0]['work_J']) or 0.0
        for r in loaded[k0:]:
            out.append(dict(phase='after_unfolding', work_J=Wu + (_f(r['work_J']) or 0.0) - W0, nu_x=_f(r.get('nu_x')), nu_y=_f(r.get('nu_y')), nu_area=_f(r.get('nu_area')),
                            force_N=_f(r.get('force_N')), source='jersey biaxial (same setting)'))
    fb = jsum.get('first_break') or {}
    if fb: notes.append('force at the first yarn break %.4g N (jersey reference), work to it %.4g J on this curve' % (_f(fb.get('force_N')) or float('nan'), Wu + (_f(fb.get('work_J')) or 0.0) - (_f(loaded[k0]['work_J']) if k0 is not None else 0.0)))
    for r in out: r['work_kgfm'] = r['work_J']/KGF
    return out, notes


def run(d):
    fold = json.load(open(os.path.join(d, 'fold_poisson.json'))); m = json.load(open(os.path.join(d, 'meta.json'))); key = setting_key(m); c = os.path.join(CACHE, key)
    if not os.path.exists(os.path.join(c, 'biaxial_summary.json')): sys.exit('no cached jersey biaxial run for %s (data/jersey_biaxial/%s): run the jersey reference first' % (key, key))
    rows, notes = combine(fold, _rows(os.path.join(c, 'biaxial_curve.csv')), json.load(open(os.path.join(c, 'biaxial_summary.json'))), fold['area']['folded_mm2'])
    keys = ['phase', 'work_J', 'work_kgfm', 'nu_x', 'nu_y', 'nu_area', 'force_N', 'source']
    with open(os.path.join(d, 'two_phase.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys, restval=''); w.writeheader(); w.writerows(rows)
    json.dump(dict(setting=key, notes=notes, source='scripts/tools/two_phase.py'), open(os.path.join(d, 'two_phase.json'), 'w'), indent=1)
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4))
        for k, lab in (('nu_x', 'NPR x (pull along the courses)'), ('nu_y', 'NPR y (pull along the wales)'), ('nu_area', 'NPR by area')):
            pts = [(r['work_J'], r[k]) for r in rows if r[k] is not None]
            if pts: ax.plot(*zip(*pts), marker='.', label=lab)
        Wu = rows[1]['work_J']; ax.axvline(Wu, color='grey', lw=0.8, ls='--'); ax.text(Wu, ax.get_ylim()[1], ' unfolding ends', va='top', fontsize=8, color='grey')
        ax.axhline(0, color='k', lw=0.5); ax.set_xlabel('mechanical work (J = N m)'); ax.set_ylabel("Poisson's ratio"); ax.legend(fontsize=8); ax.set_title(os.path.basename(os.path.normpath(d)) + ' | ' + key, fontsize=9)
        fig.tight_layout(); fig.savefig(os.path.join(d, 'two_phase.png'), dpi=120); plt.close(fig)
    except Exception as e: notes.append('plot skipped: %s' % e)
    return rows, notes


def cache(run_dir):
    m = json.load(open(os.path.join(run_dir, 'meta.json'))); c = os.path.join(CACHE, setting_key(m)); os.makedirs(c, exist_ok=True)
    for f in ('biaxial_curve.csv', 'biaxial_summary.json', 'meta.json'): shutil.copy2(os.path.join(run_dir, f), c)
    return c


if __name__ == '__main__':
    if sys.argv[1] == '--cache': print('cached in', cache(sys.argv[2]))
    else:
        rows, notes = run(sys.argv[1]); print('\n'.join(notes)); print('%d points written (two_phase.csv / .png)' % len(rows))
