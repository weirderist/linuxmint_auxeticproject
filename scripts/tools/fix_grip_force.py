"""Correct the clamp forces of a SAVED pull (numpy only, no solve). stretch_test.force() took a central difference with h = 1e-3 R, but two pressed yarns overlap their stiff core by
only ~1e-5 to 1e-3 R, so every core contact between a clamped and a free point added up to kc h / 4 (1.5 N at Ne 10). The error depends on the saved positions alone:
corrected = logged - (finite difference - derivative) of the core term over the clamp-to-free pairs. Prints one line per step; rows are returned for a corrected copy of the curve."""
import csv, json, os, shutil, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'yarn_model'))
from stretch_report import material_coords, grip_sets
import yarn_defaults as YD
def corrected(d):
    J = json.load(open(d + '/stretch_summary.json')); meta = json.load(open(d + '/meta.json')); R, ax = meta['R'], J['axis']; EA = J['E']*np.pi*YD.section_radius(meta)**2
    kc = J['kc_ratio']*J['E']*np.pi*R**2/R; core = 2*(J.get('core_over_R') or YD.core_ratio(meta))*R; h = 1e-3*R
    ld = lambda f: np.loadtxt(d + '/' + f, delimiter=',', skiprows=1, ndmin=2)
    m = ld('material_coords.csv') if os.path.exists(d + '/material_coords.csv') else None
    A0 = ld('axis_grip0.000.csv'); cid = A0[:, 0]; Pb = m[:, 1:4] if m is not None else material_coords(np.c_[cid, ld('relaxed_axis.csv')[:, 1:4]], ld('fab_axis.csv')); near, far = grip_sets(Pb, ax, J['grip_rows'], J['pitch_long'])
    E1, ng = np.zeros((0, 3)), 0          # edge yarns lying whole in the jaws (wale pulls): from the final checkpoint, moved with their jaw; in a course pull their free part was never saved: left out
    if J.get('edge_yarns') and ax == 1 and os.path.exists(d + '/stretch_state.pkl'):
        import pickle; pk = pickle.load(open(d + '/stretch_state.pkl', 'rb')); ey = [np.vstack([y.X for y in pk['sim'].yarns if y.course == c]) for c in sorted({y.course for y in pk['sim'].yarns if y.course <= -1000}, reverse=True)]
        E1 = np.vstack(ey); efar = np.concatenate([np.full(len(q), abs(q[:, ax].mean() - J['grip_hi'] - pk['eg']*J['gauge_jaws_mm']) < abs(q[:, ax].mean() - J['grip_lo'])) for q in ey]); eid = np.concatenate([np.full(len(q), -1001 - k) for k, q in enumerate(ey)]); eg_end = pk['eg']
        cid = np.r_[cid, eid]; near, far = np.r_[near, ~efar], np.r_[far, efar]
    out = []
    for r in J['rows']:
        eg = r['eps_grip']; f = d + '/axis_grip%.3f.csv' % eg; res = []
        for name, F, I in (('axis_grip%.3f.csv' % eg, r['force_N'], r['force_imbalance_N']), ('precut_grip%.3f.csv' % eg, r.get('force_N_precut'), r.get('force_imbalance_N_precut'))):
            if F in (None, '') or not os.path.exists(d + '/' + name): res += [None, None]; continue
            P = ld(name)[:, 1:4]
            if len(E1): Q = E1.copy(); Q[efar, ax] -= (eg_end - eg)*J['gauge_jaws_mm']; P = np.vstack([P, Q])
            pr = cKDTree(P).query_pairs(core + 4*h, output_type='ndarray'); pr = pr[(cid[pr[:, 0]] != cid[pr[:, 1]]) | (np.abs(pr[:, 0] - pr[:, 1]) > 6)]
            e = []
            for g in (near, far):
                k = g[pr[:, 0]] ^ g[pr[:, 1]]; a = np.where(g[pr[k, 0]], pr[k, 0], pr[k, 1]); b = np.where(g[pr[k, 0]], pr[k, 1], pr[k, 0]); v = P[a] - P[b]; dd = np.linalg.norm(v, axis=1)
                en = lambda s: 0.5*kc*np.maximum(0.0, core - np.sqrt((v**2).sum(1) + 2*s*v[:, ax] + s*s))**2
                e.append(float(((en(h) - en(-h))/(2*h) + kc*np.maximum(0.0, core - dd)*v[:, ax]/dd).sum()))
            en_, ef = e; res += [F - 0.5*(ef - en_), I - (ef + en_)]
        out.append(dict(eps_grip=eg, F_log=r['force_N'], I_log=r['force_imbalance_N'], F=res[0], I=res[1], Fp_log=r.get('force_N_precut'), Ip_log=r.get('force_imbalance_N_precut'), Fp=res[2], Ip=res[3], breaks=r['breaks'], solves=r.get('balance_solves') or 0, bal=r.get('balanced')))
    return out, J
def write_copy(d, out):
    """A copy of the pull folder (without checkpoints, meshes and images) whose curve and summary hold the corrected forces; the logged ones stay beside them as *_logged. The original folder is not touched."""
    o, J = corrected(d); os.makedirs(out)
    for f in os.listdir(d):
        if os.path.isfile(os.path.join(d, f)) and not f.endswith(('.pkl', '.npz', '.png', '.bin', '.obj')): shutil.copy2(os.path.join(d, f), out)
    rows = list(csv.DictReader(open(d + '/stretch_curve.csv'))); assert len(rows) == len(o) == len(J['rows'])
    for r, q, c in zip(rows, J['rows'], o):
        for x in (r, q):
            for k, v in (('force_N', c['F']), ('force_imbalance_N', c['I']), ('force_N_precut', c['Fp']), ('force_imbalance_N_precut', c['Ip'])):
                if v is not None: x[k + '_logged'] = x.get(k); x[k] = v
            if x.get('balanced') not in (None, ''): x['balanced'] = bool(abs(c['I']) <= 0.1*abs(c['F']) + 0.02)
    J['peak_force_N'] = max([q['F'] for q in o] + [q['Fp'] for q in o if q['Fp'] is not None]); J['clamp_force_corrected'] = 'finite-difference step 1e-3 R removed from the core contact term (fix_grip_force.py)'
    json.dump(J, open(out + '/stretch_summary.json', 'w'), indent=1)
    with open(out + '/stretch_curve.csv', 'w', newline='') as f: w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), restval=''); w.writeheader(); w.writerows(rows)

def in_place(d):
    """Corrected curve and summary in the run folder itself; the files as logged are kept as *_logged. A pull made with the right step (summary 'grip_h') or already corrected is left alone."""
    import tempfile
    J = json.load(open(d + '/stretch_summary.json'))
    if J.get('grip_h') or J.get('clamp_force_corrected'): return 'nothing to correct'
    with tempfile.TemporaryDirectory() as t:
        write_copy(d, os.path.join(t, 'c'))
        for f, k in (('stretch_summary.json', 'stretch_summary_logged.json'), ('stretch_curve.csv', 'stretch_curve_logged.csv')): shutil.copy2(d + '/' + f, d + '/' + k); shutil.copy2(os.path.join(t, 'c', f), d + '/' + f)
    return 'corrected'

if __name__ == '__main__':
    if '--in-place' in sys.argv:          # fix_grip_force.py --in-place <pull folder> ...; then stretch_report.py on each
        for d in sys.argv[1:]:
            if d != '--in-place': print(d, in_place(d))
        sys.exit()
    if '--out' in sys.argv: write_copy(*[a for a in sys.argv[1:] if a != '--out']); sys.exit()          # fix_grip_force.py <pull folder> --out <new folder>
    for d in sys.argv[1:]:
        o, J = corrected(d if os.path.isdir(d) else 'D:/auxetic_project/webui/results/' + d); ok = lambda F, I: abs(I) <= 0.1*abs(F) + 0.02
        for q in o:
            if '-v' in os.environ.get('FGF', ''): print('%.3f log %8.3f %+7.3f -> %8.3f %+7.3f | precut %s' % (q['eps_grip'], q['F_log'], q['I_log'], q['F'], q['I'], '' if q['Fp'] is None else '%.3f %+.3f -> %.3f %+.3f' % (q['Fp_log'], q['Ip_log'], q['Fp'], q['Ip'])))
        pre = [q for q in o[1:] if not q['breaks']]; br = next((q for q in o if q['breaks']), None); mx = lambda k, kp: max([q[k] for q in o] + [q[kp] for q in o if q[kp] is not None])
        low = [q['F_log']/q['F'] for q in pre if 0.3 < q['F'] < 10]
        print('%-30s steps before break %3d: balanced %3d -> %3d | extra solves %3d (all steps %4d) | last step F %.1f -> %.1f | pre-cut F %s | peak %.1f -> %.1f | log/true force, 0.3-10 N: median %.2f max %.2f' % (os.path.basename(d), len(pre), sum(ok(q['F_log'], q['I_log']) for q in pre), sum(ok(q['F'], q['I']) for q in pre), sum(int(q['solves']) for q in pre), sum(int(q['solves']) for q in o), pre[-1]['F_log'], pre[-1]['F'],
              '-' if br is None or br['Fp'] is None else '%.1f -> %.1f' % (br['Fp_log'], br['Fp']), mx('F_log', 'Fp_log'), mx('F', 'Fp'), np.median(low) if low else np.nan, max(low) if low else np.nan), flush=True)
