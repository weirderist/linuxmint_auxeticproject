"""Reading aid for a folded piece, to be read BESIDE the verdict of scripts/tools/sign_rule.py; it changes nothing in the rule and writes no file.
  python deep_check/scripts/s4/look_beside.py <fold folder> [<pull folder>] [--at 0.1,0.25,0.5,1.0,1.5,2.0]        (system python or venv; folder names or paths; pull folder only once stretch_report.py has run)
Lines 1 to 3, piece at rest: size of one stitch seen from above, as share of plain relaxed jersey (1.54 x 1.15 mm at 22 / 16, t-jersey-12-m4; other densities scaled with the build), split into loops (length along the cloth) x folds.
Table, for each clamp strain: width change by four measures (rule = outline at mid-length; all rows outside the clamps, mean +- 1 standard error, 3 rows = 1 value; inner marks = columns at 1/4 and 3/4 of the width, middle third of the length; loops / folds = scripts/yarn_model/width_split.py), loops and folds along the pull, force per stitch across the pull, share of settled steps up to there."""
import sys, os, json, csv, numpy as np
P_ = 'D:/auxetic_project/'; sys.path.insert(0, P_ + 'scripts/yarn_model'); import stretch_report as SR, width_split as ws
JW, JC, BW, BC = 1.54, 1.15, 1.5875, 1.15455          # relaxed plain jersey of our yarn (measure_relaxation, surface); its build grid
REAL = [('Pattern 1, K, video', .31, .54), ('Miura-ori, K, video', .24, .69), ('zigzag 12 x 12, Rant 2017', .20, .72)]
path = lambda n: n if os.path.isdir(n) else P_ + 'webui/results/' + n
rd = lambda f: np.loadtxt(f, delimiter=',', skiprows=1)
def rest(d):
    m = json.load(open(d + '/meta.json')); A = rd(d + '/relaxed_axis.csv'); Pb = SR.material_coords(A, rd(d + '/fab_axis.csv')); ok = np.isfinite(Pb).all(1); X = A[:, 1:4]; W, C = m['W'], m['C']; q = []
    for c, pitch, jer in ((0, W, JW*W/BW), (1, C, JC*C/BC)):
        o = Pb[:, 1 - c]; lo, hi = np.percentile(o[ok], [2, 98]); idx = np.flatnonzero(ok & (o > lo + .25*(hi - lo)) & (o < lo + .75*(hi - lo))); S, L = ws.line_lengths(X, Pb, idx, c, pitch); t = Pb[idx, c]; n = (np.percentile(t, 98) - np.percentile(t, 2))/pitch*(1 - 1/max(2, round((np.percentile(t, 98) - np.percentile(t, 2))/pitch)))          # first to last bin centre
        r_ = (Pb[idx, 1 - c]//(m['C'] if c == 0 else m['W'])).astype(int); O = np.mean([np.percentile(X[idx[r_ == u], c], 99) - np.percentile(X[idx[r_ == u], c], 1) for u in np.unique(r_)])/round(np.ptp(t)/pitch); q.append((L/n, L/n/jer, S/n/jer, L/S, O/jer))
    st = json.load(open(d + '/state.json')); (w, sw, lw, fw, ow), (h, sh, lh, fh, oh) = q
    print('AT REST  %s: %d wales x %d courses, state "%s"' % (os.path.basename(d.rstrip('/')), m['stitches_per_course'], m['courses'], st.get('state')))
    print('   one stitch from above %.2f x %.2f mm = %.2f x %.2f of plain jersey (width x height, first to last stitch); by the outline %.2f x %.2f (a cut piece of one or two repeats lies between the two); real cloth: %s' % (w, h, sw, sh, ow, oh, '; '.join('%s %.2f x %.2f' % r for r in REAL)))
    print('   of this, loops %.2f x %.2f, folds %.2f x %.2f (1 = as in flat jersey / lying flat)%s' % (lw, lh, fw, fh, '   NOT FOLDED across the wales' if fw > .8 else ''), flush=True)
def pull(d, at):
    m = json.load(open(d + '/meta.json')); s = json.load(open(d + '/stretch_summary.json')); W, C = m['structure']['W'], m['structure']['C']; nw, nc = m['stitches_per_course'], m['courses']; ax = s['axis']; g = int(s['grip_rows']) + 1; R = s['rows']
    A0 = rd(d + '/axis_grip0.000.csv'); mc = d + '/material_coords.csv'; B = rd(mc)[:, 1:] if os.path.exists(mc) else SR.material_coords(A0, rd(d + '/fab_axis.csv')); fin = np.isfinite(B).all(1); B = np.where(fin[:, None], B, 0.)
    k = np.clip((B[:, 0]//W).astype(int), 0, nw - 1)*nc + np.clip((B[:, 1]//C).astype(int), 0, nc - 1); w_ = fin.astype(float); cnt = np.maximum(np.bincount(k, w_, minlength=nw*nc), 1)
    def grid(e):
        X = rd(d + '/axis_grip%.3f.csv' % e)[:, 1:4]
        if len(X) != len(A0): return None          # a yarn was cut: other point count
        G = np.stack([np.bincount(k, X[:, a]*w_, nw*nc)/cnt for a in range(3)], -1).reshape(nw, nc, 3); return G if ax == 0 else G.swapaxes(0, 1)          # [along, across, xyz]
    out = lambda G: np.ptp(G[g:-g, :, 1 - ax], axis=1); n1 = nc if ax == 0 else nw; a, b = n1//4, n1 - 1 - n1//4
    def marks(G): z = G[len(G)//3: len(G) - len(G)//3, :, 1 - ax]; return np.abs(z[:, b] - z[:, a])
    G0 = grid(0.); w0, m0 = out(G0), marks(G0); rec, sp = ws.split(d); s0 = sp[0]; rule = {round(float(r['eps_grip']), 4): float(r['eps_trans_midwidth']) for r in csv.DictReader(l for l in open(d + '/nu_protocols.csv') if l[0] != '#')}
    scale = max(1e-9, float(np.median([x/float(r['eps_grip']) for x, r in zip(list(rule)[1:], R[1:]) if float(r['eps_grip']) > 0])))          # the report counts strain between the inner jaw edges
    ok = np.array([bool(r.get('converged')) for r in R]); eg = np.array([float(r['eps_grip']) for r in R])*scale; n = {0: nc, 1: nw}[ax]; print('PULL  %s: along the %s, %d stitches across the pull, %d steps to a clamp strain of %.2f' % (os.path.basename(d.rstrip('/')), 'courses' if ax == 0 else 'wales', n, len(R) - 1, eg[-1]))
    print('   strain | width: rule      all rows (mean +- s.e.)   inner marks (spread) | loops    folds | along the pull: loops  folds | force per stitch | settled'); seen = set()
    for x in at:
        if x > eg[-1] + .02: break
        i = int(np.argmin(np.abs(eg - x)))
        if i in seen or i == 0: continue
        seen.add(i); e = float(R[i]['eps_grip']); f = d + '/axis_grip%.3f.csv' % e; G = grid(e) if os.path.exists(f) else None; q = next((r for r in sp if abs(r['grip'] - round(e, 3)) < 6e-4), None); ru = min(rule, key=lambda z: abs(z - eg[i])); t = '   %5.2f  |   %+6.1f %%' % (eg[i], 100*rule[ru])
        if G is not None: r_ = out(G)/w0 - 1; mk = marks(G)/m0 - 1; se = r_.std(ddof=1)/np.sqrt(len(r_)/3); t += '      %+6.1f +- %.1f %% %-6s     %+6.1f %% (%.1f)    |' % (100*r_.mean(), 100*se, 'wider' if r_.mean() > 2*se else 'narrow' if r_.mean() < -2*se else 'open', 100*mk.mean(), 100*mk.std())
        else: t += '      (shape not saved or yarn cut)                  |'
        t += ' %+6.1f %+7.1f |                 %+6.1f %+6.1f |' % (100*q['eps_S'], 100*q['eps_fold'], 100*(q['S_long']/s0['S_long'] - 1), 100*(q['fold_long']/s0['fold_long'] - 1)) if q else ' -  - | - - |'
        print(t + ' %8.1f mN     | %3.0f %%' % (1e3*float(R[i]['force_N'])/n, 100*ok[1:i + 1].mean()), flush=True)
    print('   force (R4 H, friction included, good to a factor of 2, our Ne 10 cloth): a fold opens at about 7 to 8 mN per stitch along the wales, 6 to 7 along the courses; the loops stay locked up to about 35 mN along the wales, 5 along the courses')
if __name__ == '__main__':
    av = sys.argv[1:]; at = [float(x) for x in av[av.index('--at') + 1].split(',')] if '--at' in av else [.1, .25, .5, .75, 1., 1.5, 2.]; av = av[:av.index('--at')] if '--at' in av else av
    rest(path(av[0])); [pull(path(p), at) for p in av[1:]]
