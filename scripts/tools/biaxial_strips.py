"""Biaxial Poisson effect from two STRIP PULLS (stretch_test --direction biaxial --biax-axis x and y; REPORT_NOTES 23 Dec 2026, 06:40, 08:20 and 11:03).

REPORTED: the side ratios R_x and R_y = stress of the held sides / stress of the pulled sides, each from ONE pull, and their mean R_mean = sign x sqrt(|R_x R_y|) (= sqrt(nu_x nu_y) of a linear sheet).
R < 0: the held sides go slack, the fabric is auxetic under biaxial load. An extension counts (ok = 1) if in all four pulls the steps around it are settled and the error of R is at most 0.15. Error = the larger of the difference between
the two step sizes and half the difference between the two held sides over the pulled force (the clips of the pulled sides also hold the piece sideways and can carry that difference, so unequal held
sides are no lack of equilibrium). ok_0820 = the rule before: opposite sides within 5 % of the change of the pulled force; jersey and rib were run under it and failed it.
NOT REPORTED, for information: nu_x, nu_y, nu_area below. They combine two pulls, and the garter pilot showed that the pulls do not add up (equal pull / sum of the strips up to 1.5).

In a strip pull one pair of sides moves out and the other pair keeps its distance: the force that builds up on the held pair is the Poisson effect. At one extension e the
two pulls give two load cases of the plane relation sigma = Q eps (sigma = normal force / side width, N/mm, minus its value at step 0; eps = strain of the interior bands):
    Q = [s(x pull) s(y pull)] [eps(x pull) eps(y pull)]^-1,   nu_x = Q21 / Q22,   nu_y = Q12 / Q11,   nu_area = 1 - (E_x + E_y) / (2 B)   (stretch_test.probe_constants)
nu_x = pull along the courses, nu_y = along the wales. These are SECANT values: one number for the way from step 0 to e, not a tangent. Loading only, so no friction reversal.
Also written: the measured side ratio of each pull, R = held stress / pulled stress, which needs no combination of two runs.

    python scripts/tools/biaxial_strips.py <x pull folder> <y pull folder> [--half <x pull> <y pull>] [--out <folder>]
--half = the same two pulls with half the step: the largest difference of nu is the numerical error. Writes biaxial_strips.csv and .json into --out (default: the x folder)."""
import argparse, csv, json, os, time
import numpy as np

GRID = 0.01          # spacing of the common extensions; numerical choice
GAP, ERR = 0.05, 0.15          # limits of the rule (UNSOURCED screening values, REPORT_NOTES 23 Dec 06:40)


def curve(folder):
    """(interior strain [n, 2], stress above step 0 [n, 2] N/mm, first-break strain or None) of the steps before the first yarn break"""
    with open(os.path.join(folder, 'biaxial_curve.csv'), newline='') as fh: rows = [r for r in csv.DictReader(fh) if r['step'] != 'relaxed']
    a = rows[0]['pull_axis']; pre = [r for r in rows if not int(float(r['breaks'] or 0))]
    f = lambda k: np.array([float(r[k]) for r in pre]); eps, sig = np.c_[f('eps_x'), f('eps_y')], np.c_[f('tension_x_N_mm'), f('tension_y_N_mm')]
    eps = (1 + eps) / (1 + eps[0]) - 1; k = 'xy'.index(a); N = np.c_[f('normal_left_N'), f('normal_right_N'), f('normal_bottom_N'), f('normal_top_N')]; m = N[:, 2*k:2*k + 2].mean(1); on = eps[:, k] >= 0.02          # imbalance = largest difference of opposite sides over the change of the pulled force
    imb = float(np.max(np.maximum(abs(N[on, 0] - N[on, 1]), abs(N[on, 2] - N[on, 3]))/abs(m[on] - m[0]))) if on.any() else None; brk = len(pre) < len(rows); unsettled = [r['step'] for r in pre[1:] if r['converged'] != 'True' and r['stalled'] != 'True']
    gap = np.maximum(abs(N[:, 0] - N[:, 1]), abs(N[:, 2] - N[:, 3]))/np.maximum(abs(m - m[0]), 1e-12); bad = (gap > GAP) | np.array([r['step'] in unsettled or i == 0 for i, r in enumerate(pre)])          # per step: not to be used
    side = 0.5*abs(N[:, 2 - 2*k] - N[:, 3 - 2*k])/np.maximum(abs(m - m[0]), 1e-12); uns = np.array([r['step'] in unsettled or i == 0 for i, r in enumerate(pre)])          # half the difference of the held pair over the pulled force
    return dict(axis=a, eps=eps, sig=sig - sig[0], bad=bad, uns=uns, side=side, broke=brk, end=float(eps[-1, k]), imbalance=imb, unsettled=unsettled, steps=len(pre) - 1)


def usable(c, e, mask='bad'):
    """the steps on both sides of the extension e are settled (mask 'uns') and, for the older rule, balanced ('bad')"""
    x = c['eps'][:, 'xy'.index(c['axis'])]; i = int(np.searchsorted(x, e)); return i < len(x) and not c[mask][max(i - 1, 0):i + 1].any()


def constants(cx, cy, e):
    """in-plane constants at the common extension e (linear interpolation between the steps of each pull)"""
    at = lambda c, k: [np.interp(e, c['eps'][:, k], c[q][:, j]) for q in ('sig', 'eps') for j in (0, 1)]
    X, Y = at(cx, 0), at(cy, 1); S, E = np.array([X[:2], Y[:2]]).T, np.array([X[2:], Y[2:]]).T; Q = S @ np.linalg.inv(E); (Q11, Q12), (Q21, Q22) = Q
    Ex, Ey, B = Q11 - Q12*Q21/Q22, Q22 - Q12*Q21/Q11, 0.5*Q.sum()
    return dict(e=float(e), nu_x=Q21/Q22, nu_y=Q12/Q11, nu_area=1 - 0.5*(Ex + Ey)/B, R_x=X[1]/X[0], R_y=Y[0]/Y[1], R_mean=float(np.sign(X[1]/X[0]) if (X[1]/X[0])*(Y[0]/Y[1]) > 0 else 0)*abs(X[1]/X[0]*Y[0]/Y[1])**0.5, Q11=Q11, Q12=Q12, Q21=Q21, Q22=Q22, E_x=Ex, E_y=Ey, B=B)


def table(fx, fy):
    cx, cy = curve(fx), curve(fy); assert (cx['axis'], cy['axis']) == ('x', 'y'), 'give the x pull first, then the y pull'
    n = int(np.floor(min(cx['end'], cy['end'])/GRID + 1e-9)); return cx, cy, [constants(cx, cy, GRID*(i + 1)) for i in range(n)]


def main():
    A = argparse.ArgumentParser(description=__doc__.split('\n')[0]); A.add_argument('x'); A.add_argument('y'); A.add_argument('--half', nargs=2); A.add_argument('--out'); g = A.parse_args()
    cx, cy, T = table(g.x, g.y); out = g.out or g.x; hx, hy, HT = table(*g.half) if g.half else (None, None, []); H = {round(r['e'], 6): r for r in HT}; C = [c for c in (cx, cy, hx, hy) if c]
    for r in T:
        h = H.get(round(r['e'], 6)); r['step_error'] = max(abs(r[k] - h[k]) for k in ('R_x', 'R_y')) if h else None; r['side_error'] = max(float(np.interp(r['e'], c['eps'][:, 'xy'.index(c['axis'])], c['side'])) for c in (cx, cy)); r['error'] = max(r['step_error'], r['side_error']) if h else None
        r['ok'] = int(bool(h) and r['error'] <= ERR and all(usable(c, r['e'], 'uns') for c in C)); r['ok_0820'] = int(bool(h) and r['step_error'] <= ERR and all(usable(c, r['e']) for c in C))
    if T:
        with open(os.path.join(out, 'biaxial_strips.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(T[0])); w.writeheader(); w.writerows(T)
    json.dump(dict(finished=time.strftime('%Y-%m-%dT%H:%M:%S'), x_pull=os.path.basename(os.path.normpath(g.x)), y_pull=os.path.basename(os.path.normpath(g.y)), half=g.half, **{'%s_%s' % (k, c['axis']): c[k] for c in (cx, cy) for k in ('end', 'broke', 'imbalance', 'unsettled', 'steps')}, ok_extensions=[r['e'] for r in T if r['ok']], extensions=len([r for r in T if r['e'] > 0.0199]), last=T[-1] if T else None),
              open(os.path.join(out, 'biaxial_strips.json'), 'w'), indent=1, default=float)
    for c in (cx, cy): print('%s pull: %d steps before the first break, extension %.3f, %s, opposite sides differ by at most %s, unsettled steps %s' % (c['axis'], c['steps'], c['end'], 'broke' if c['broke'] else 'NO BREAK', '-' if c['imbalance'] is None else '%.1f %%' % (100*c['imbalance']), c['unsettled'] or 'none'))
    k = [r for r in T if r['ok'] and r['e'] > 0.0199]; n = len([r for r in T if r['e'] > 0.0199]); print('usable at %d of %d extensions from 0.02 to the break (PASS from half): %s   [rule of 08:20: %d]' % (len(k), n, 'PASS' if n and 2*len(k) >= n else 'FAIL', sum(r['ok_0820'] for r in T if r['e'] > 0.0199)))
    for q in ('R_x', 'R_y', 'R_mean'):
        if k: print('  %-6s %.3f to %.3f   (median error %.3f, largest %.3f)' % (q, min(r[q] for r in k), max(r[q] for r in k), np.median([r['error'] for r in k]), max(r['error'] for r in k)))
    print('    e    R_x    R_y  R_mean ok | not reported: nu_x   nu_y nu_area Q12/Q21 | error of R: steps, sides')
    for r in T: print('%5.2f %6.3f %6.3f %6.3f  %s | %19.3f %6.3f %6.3f %7.2f | %s' % (r['e'], r['R_x'], r['R_y'], r['R_mean'], 'x' if r['ok'] else '-', r['nu_x'], r['nu_y'], r['nu_area'], r['Q12']/r['Q21'], '-' if r['step_error'] is None else '%.3f, %.3f' % (r['step_error'], r['side_error'])))


if __name__ == '__main__': main()
