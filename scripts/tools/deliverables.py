"""deliverables.py - the static figures and the break-force table of a finished run (final-report deliverables 1-5).

Usage:  python scripts/tools/deliverables.py <relaxed folder> [<pull folder> ...] [--out <dir>]      (default out: <relaxed folder>/deliverables)
Writes  mesh.png (relaxed yarn centrelines, oblique + along the best-fit plane normal; selvedge turn yarns grey),
        yarn_length_change.png/.csv (per-loop yarn length change = migration field of webui/runview.py, as a course x wale map and painted on the yarn),
        strain.png (per-stitch fabric strain against the build; yarn axial strain l/l0 - 1 per segment) of the relaxed state,
        <pull>_strain_steps.png/.csv (the same two fields painted on the DEFORMED yarn at 6 grip steps: 0, 25/50/75 % of the first-break grip, first break, peak force; one plane and one colour scale per field),
        <pull>_graphs_vs_force.png / _nu_curve.png / _report_summary.json (copied from stretch_report), break_force.csv/.md (one row per pull folder: force at the first break and the peak force after it, in N and N/cm of nominal width; plus nu_phase1_work / nu_phase2_work / nu_overall_work and phase2_ill_conditioned, the two-phase work-NPR with its AUDIT A37 flag, empty for a pull without 'two_phase').
        <relaxed>/strain/<wale|course|biaxial>/ (report_summary.json, stretch_summary.json, graphs_vs_force.csv/.png, nu_curve.png, waist.png, map_grip*.png copied from each wale / course pull, biaxial_summary.json + biaxial_curve.csv from a biaxial one, + SOURCE_PULL.txt: the web UI tests view reads them there).
Needs matplotlib (laptop python); runview.py is imported with a stub fastapi when fastapi is missing."""
import argparse, csv, json, shutil, sys, types
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def load_runview():
    try: import fastapi  # noqa: F401
    except ImportError:          # runview only needs APIRouter / HTTPException / Response / HTMLResponse at import time
        class _R:
            def __getattr__(self, n): return lambda *a, **k: (lambda fn: fn)
        class _HTTP(Exception):
            def __init__(self, status_code=500, detail=""): super().__init__(detail); self.status_code = status_code
        fa = types.ModuleType("fastapi"); fa.APIRouter, fa.HTTPException, fa.Response = _R, _HTTP, object
        fr = types.ModuleType("fastapi.responses"); fr.HTMLResponse = object; fa.responses = fr
        sys.modules["fastapi"], sys.modules["fastapi.responses"] = fa, fr
    sys.path.insert(0, str(ROOT / "webui")); import runview; return runview


def _csv(path):
    with open(path, newline="") as fh: return list(csv.DictReader(fh))


def _meta(d):
    q = Path(d) / "meta.json"
    if not q.exists():          # GHOST H 21 Dec (A33): a pull in its own --out folder: the source's meta.json
        try: q = Path(str(json.loads((Path(d) / "stretch_summary.json").read_text()).get("src") or "")) / "meta.json"
        except Exception: pass
    m = json.loads(q.read_text()) if q.exists() else {}
    st = m.get("structure") or {}
    return {k: m.get(k, st.get(k)) for k in ("ne", "cpi", "wpi", "tpi")}


def curves(path):
    """{course id: (n, 3) points in file order}"""
    A = np.loadtxt(path, delimiter=",", skiprows=1, ndmin=2)
    return {int(c): A[A[:, 0] == c][:, 1:4] for c in dict.fromkeys(A[:, 0])}


def plane_basis(P):
    """PCA of all points: (centre, 3x3 with rows = in-plane axes 1, 2 and the normal)"""
    c = P.mean(0); return c, np.linalg.svd(P - c, full_matrices=False)[2]


def _equal3d(ax, P):
    lo, hi = P.min(0), P.max(0); ax.set_box_aspect(hi - lo + 1e-9); ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])


def mesh_png(d, out, plt):
    cur, tur = curves(d / "relaxed_axis.csv"), (curves(d / "relaxed_turns.csv") if (d / "relaxed_turns.csv").exists() else {})
    P = np.vstack(list(cur.values()) + list(tur.values())); c, B = plane_basis(P); m = _meta(d)
    fig = plt.figure(figsize=(13, 6)); a3 = fig.add_subplot(121, projection="3d"); a2 = fig.add_subplot(122)
    cm = plt.get_cmap("viridis")
    for i, (k, X) in enumerate(cur.items()):
        col = cm(i / max(len(cur) - 1, 1)); a3.plot(*X.T, color=col, lw=0.8); Y = (X - c) @ B.T; a2.plot(Y[:, 0], Y[:, 1], color=col, lw=0.8)
    for X in tur.values():
        a3.plot(*X.T, color="0.6", lw=0.8); Y = (X - c) @ B.T; a2.plot(Y[:, 0], Y[:, 1], color="0.6", lw=0.8)
    _equal3d(a3, P); a3.set_title("oblique view"); a3.view_init(25, -60); a2.set_aspect("equal"); a2.set_title("along the best-fit plane normal (colour = course, grey = edge yarns)")
    fig.suptitle("%s: relaxed yarn centrelines (Ne %s, CPI %s, WPI %s)" % (d.name, m["ne"], m["cpi"], m["wpi"]))
    fig.savefig(out / "mesh.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def _paint(ax, f, vals, c, B, cmap, norm, label_ok=True):
    """vals: per vertex, file order of relaxed_axis.csv; each segment takes the mean of its two vertices; NaN = grey."""
    from matplotlib.collections import LineCollection
    k = 0; segs, v = [], []
    for X in f.Xr:
        Y = (X - c) @ B.T; V = vals[k:k + len(X)]; k += len(X)
        segs += list(np.stack([Y[:-1, :2], Y[1:, :2]], 1)); v += list((V[:-1] + V[1:]) / 2)
    v = np.array(v); lc = LineCollection(segs, cmap=cmap, norm=norm, linewidths=1.6); lc.set_array(np.ma.masked_invalid(v)); ax.add_collection(lc)
    ax.autoscale(); ax.set_aspect("equal"); return lc


def _centre(f):
    P = np.vstack(f.Xr); return plane_basis(P)


def length_change(rv, d, out, plt):
    f = rv.fields(d); g, miss = rv.migration_grid(f); c, B = _centre(f)
    with open(out / "yarn_length_change.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["course", "wale", "change"])
        for i, cid in enumerate(f.courses):
            for j in range(f.ncol): w.writerow([int(cid), j, "" if np.isnan(g[i, j]) else "%.6g" % g[i, j]])
    lim = max(float(np.nanpercentile(np.abs(g), 98)), 0.01) if np.isfinite(g).any() else 0.01
    from matplotlib.colors import Normalize
    norm = Normalize(-lim, lim); cmap = plt.get_cmap("RdBu_r").copy(); cmap.set_bad("0.75")
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw=dict(width_ratios=[1, 1.4]))
    im = a.imshow(np.ma.masked_invalid(g), origin="lower", cmap=cmap, norm=norm, aspect="auto"); a.set_xlabel("wale"); a.set_ylabel("course (bottom to top)")
    a.set_title("per-loop change (grey = no matched crossings)", fontsize=10)
    fig.colorbar(im, ax=a, format=lambda x, _: "%.0f %%" % (100 * x))
    vals = rv._vertex_values(f, "migration", "relaxed")[0]; lc = _paint(b, f, vals, c, B, cmap, norm); b.set_title("same values on the relaxed yarn (best-fit plane)", fontsize=10)
    fig.colorbar(lc, ax=b, format=lambda x, _: "%.0f %%" % (100 * x)); fig.suptitle("%s: yarn length change per loop against the as-knitted fabric" % d.name)
    fig.savefig(out / "yarn_length_change.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def strain_png(rv, d, out, plt):
    f = rv.fields(d); c, B = _centre(f); from matplotlib.colors import Normalize
    fig, axs = plt.subplots(1, 2, figsize=(14, 6))
    for ax, field, name in ((axs[0], "fabric", "fabric strain per stitch (area, against the build)"), (axs[1], "strain", "yarn axial strain per segment (l / l0 - 1)")):
        try: v = rv._vertex_values(f, field, "relaxed")[0]
        except Exception as e: ax.set_title("%s: not available (%s)" % (name, getattr(e, "detail", e))); continue
        lim = max(float(np.nanpercentile(np.abs(v), 90)), 1e-6); lc = _paint(ax, f, v, c, B, plt.get_cmap("RdYlGn_r"), Normalize(-lim, lim))
        ax.set_title(name); fig.colorbar(lc, ax=ax, format=lambda x, _: "%.2f %%" % (100 * x), label="tension +, compression -")
    fig.suptitle("%s: strain of the relaxed fabric" % d.name)
    fig.savefig(out / "strain.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def split_curves(pos, ref):
    """step positions (N, 3) in relaxed_axis.csv file order -> list of per-curve arrays with the lengths of ref (the relaxed per-curve arrays); None if the row count differs."""
    return None if len(pos) != sum(map(len, ref)) else np.split(pos, np.cumsum([len(X) for X in ref])[:-1])


def pull_steps(pull):
    """(grip, path) of every saved step axis_grip<eps>.csv, sorted by grip"""
    import re
    return sorted((float(re.search(r"axis_grip([0-9.]+)\.csv$", str(p)).group(1)), p) for p in Path(pull).glob("axis_grip*.csv"))


def pull_strain_png(rv, d, pull, out, plt):
    """Fabric and yarn strain painted on the deformed yarn at 6 grip steps of a pull. The pull folder holds its own copy of the relaxation files, so rv.fields(pull) gives the build
    (X0, loop ids) and the rest lengths l0; a shallow copy with Xr / l_rel / strain replaced by the step then gives each field exactly as for the relaxed state (fabric: against the build;
    yarn: l / l0 - 1 with the run's rest lengths). Force = stretch_curve force_N minus step 0 (as stretch_report). A step whose row count differs (cut yarn) is skipped."""
    import copy; from matplotlib.colors import Normalize
    pull = Path(pull); f0 = rv.fields(pull); steps = pull_steps(pull); G = np.array([g for g, _ in steps])
    rs = json.loads((pull / "report_summary.json").read_text()) if (pull / "report_summary.json").exists() else {}
    fb = (rs.get("first_break") or {}).get("eps_grip"); pk = (rs.get("strength") or {}).get("peak_grip_strain")
    if fb is None: fb = float(G[-1]) * 0.5; pk = float(G[-1])          # no report: evenly spaced steps up to the last one (peak = last)
    if pk is None: pk = fb
    below = lambda x: int(max(np.searchsorted(G, x + 1e-9) - 1, 0))          # last saved step at or before x (the break step itself holds the cut yarn; its predecessor is the loaded state)
    near = lambda x: int(np.argmin(np.abs(G - x)))
    pick = [(0, "step 0")] + [(near(q * fb), "%d %% of break" % (100 * q)) for q in (0.25, 0.5, 0.75)] + [(below(fb), "first break"), (near(pk), "peak force")]
    F = {round(float(r["eps_grip"]), 3): float(r["force_N"]) for r in _csv(pull / "stretch_curve.csv")}; F0 = F.get(0.0, 0.0)
    cols = []          # per panel: (title, {field: per-vertex values} or None, positions)
    for i, lab in pick:
        g, path = steps[i]; X = split_curves(np.loadtxt(path, delimiter=",", skiprows=1)[:, 1:4], f0.Xr)
        if X is None: cols.append(("%s: grip %.3f, point set changed" % (lab, g), None, None)); continue
        f = copy.copy(f0); f.Xr = X; f.l_rel = [np.linalg.norm(np.diff(Y, axis=0), axis=1) for Y in X]; f.strain = [a / b - 1.0 for a, b in zip(f.l_rel, f0.l0)]
        cols.append(("%s\ngrip %.3f, %.3g N" % (lab, g, F.get(round(g, 3), np.nan) - F0), {k: rv._vertex_values(f, k, "relaxed")[0] for k in ("fabric", "strain")}, f))
    ok = [c for c in cols if c[1] is not None]
    if not ok: print("no usable step in", pull); return
    c, B = plane_basis(np.vstack([np.vstack(c_[2].Xr) for c_ in ok]))          # one basis for every panel (PCA of all step points)
    lim = {k: max(float(np.nanpercentile(np.concatenate([np.abs(c_[1][k]) for c_ in ok]), 95)), 1e-6) for k in ("fabric", "strain")}          # one scale per field over all panels
    fig, axs = plt.subplots(2, 6, figsize=(30, 11), squeeze=False); rows = []
    for j, (title, V, f) in enumerate(cols):
        for r, (k, nm) in enumerate((("fabric", "fabric strain per stitch"), ("strain", "yarn axial strain l/l0 - 1"))):
            ax = axs[r, j]; ax.set_axis_off()
            if V is None: ax.set_title(title, fontsize=9); continue
            lc = _paint(ax, f, V[k], c, B, plt.get_cmap("RdYlGn_r"), Normalize(-lim[k], lim[k])); ax.set_title(title if r == 0 else nm, fontsize=9)
            if j == 5: fig.colorbar(lc, ax=axs[r, :].tolist(), format=lambda x, _: "%.1f %%" % (100 * x), label=nm, shrink=0.8)
        if V is not None:
            q = lambda k, p_: float(np.nanpercentile(V[k], p_)); g = steps[pick[j][0]][0]
            rows.append([pick[j][1], g, F.get(round(g, 3), np.nan) - F0] + [x for k in ("fabric", "strain") for x in (q(k, 50), q(k, 90), float(np.nanmax(V[k])))])
    fig.suptitle("%s: strain on the deformed yarn at the pull steps (common plane and colour scale per row = 95th percentile of |value| over all panels; tension +, compression -)" % pull.name)
    fig.savefig(out / ("%s_strain_steps.png" % pull.name), dpi=90, bbox_inches="tight"); plt.close(fig)
    with open(out / ("%s_strain_steps.csv" % pull.name), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["step", "grip", "force_N"] + ["%s_%s" % (k, s) for k in ("fabric", "yarn") for s in ("median", "p90", "max")])
        for r in rows: w.writerow([r[0]] + ["%.6g" % v for v in r[1:]])


def break_row(p):
    """One break-force table row from a pull folder (stretch_summary.json, stretch_curve.csv, report_summary.json, meta.json)."""
    import break_sites
    p = Path(p); S = json.loads((p / "stretch_summary.json").read_text()); rows = _csv(p / "stretch_curve.csv"); h = list(rows[0])
    fc = next(k for k in h if k.lower().startswith("force") and "imbalance" not in k and "precut" not in k)
    gb = S.get("stopped_at_first_break"); gb = float(rows[-1]["eps_grip"]) if gb is None else float(gb)
    use = [r for r in rows if float(r["eps_grip"]) <= gb + 1e-9] or rows
    rs = json.loads((p / "report_summary.json").read_text()) if (p / "report_summary.json").exists() else {}
    sing = rs.get("nu_singal_fit")          # by name (ghost C review 2026-12-18: the first numeric "singal" key could be singal_fit_points or the force cap)
    fb = rs.get("first_break") if isinstance(rs.get("first_break"), dict) and rs["first_break"].get("force_N") is not None else None          # stretch_report: the state interpolated to the yarn breaking strain
    conv = sum(r["converged"].strip().lower() == "true" for r in use) if "converged" in h else None
    tp = rs.get("two_phase") or {}          # S10: two-phase work-NPR (stretch_report 'two_phase'); absent / None in older pulls -> None columns. phase2_ill_conditioned = AUDIT A37 flag
    st = rs.get("strength") or {}; m = _meta(p)          # S6: force_at_break = the force AT the breaking strain (not the pre-cut overshoot, not the last step before it); no break -> largest force
    fbN = st.get('first_break_force_N') if st.get('first_break_force_N') is not None else (float(fb["force_N"]) if fb else None)          # S10: tared, as the N/cm column (the raw force before)
    row = dict(folder=p.name, direction=S.get("direction"), ne=m["ne"], cpi=m["cpi"], wpi=m["wpi"], tpi=m["tpi"], grip_strain_at_break=(float(fb["eps_grip"]) if fb else gb),
                force_at_break_N=(fbN if fbN is not None else max(float(r[fc]) for r in use)), nu_singal=sing, nu_singal_pre=(rs.get('singal_preconditioned') or {}).get('nu'), steps=len(use), converged_steps=conv,
                width_nominal_mm=st.get('width_nominal_mm'), force_at_break_N_per_cm=st.get('first_break_force_N_per_cm'), peak_force_N=st.get('peak_force_N'),
                peak_force_N_per_cm=st.get('peak_force_N_per_cm'), grip_strain_at_peak=st.get('peak_grip_strain'), torn_at_grip_strain=st.get('torn_at_grip_strain'),          # S6 18 Dec (K): per unit width + peak after the first break (stretch_report 'strength')
                nu_phase1_work=tp.get('nu_phase1_work'), nu_phase2_work=tp.get('nu_phase2_work'), nu_overall_work=tp.get('nu_overall_work_from_step0'), nu_phase1_work_centre=tp.get('nu_phase1_work_centre'), nu_phase2_work_centre=tp.get('nu_phase2_work_centre'), phase2_ill_conditioned=tp.get('phase2_ill_conditioned'), phase2_points_under_cap=tp.get('phase2_points_under_cap'), phase2_status=phase2_status(tp),
                looped_share_at_break=(rs.get('looped_share') or {}).get('last_before_break'), unroving_from_grip_strain=(rs.get('looped_share') or {}).get('first_loss_grip_strain'),
                first_over_strain=len(gf := (S.get('first_break') or {}).get('gauge_frac') or []), first_over_strain_at_jaw=sum(x < break_sites.JAW or x > 1 - break_sites.JAW for x in gf), first_over_strain_edge_yarn=sum(x <= -1000 for x in (S.get('first_break') or {}).get('course') or []),          # S11 23 Dec: the overstrained yarn before the first cut; the cut rule 'weakest' cuts only its worst segment
                **gauge_break(p, st.get('width_nominal_mm')), **audit_columns(p, S, rows, use, rs))
    row['strength_status'] = strength_status(row) if list(p.glob('axis_grip*.csv')) else None; return row          # no saved shapes: the site is unknown, not 'no break'


def phase2_status(tp):
    """S10 22 Dec: can the phase-2 work-NPR be set against Singal's? Not when ill-conditioned (A37), and not with fewer than 2 model points inside Singal's force window
    (a slope needs two; every wale pull of 12 stitches has 0 or 1). With 2 or more it is still only partly comparable: nu_phase2_work integrates to the first break, beyond that window. None = no phase-2 value."""
    if tp.get('nu_phase2_work') is None: return None
    if tp.get('phase2_ill_conditioned'): return 'ill-conditioned: not a result'
    n = tp.get('phase2_points_under_cap')
    if n is None: return 'unknown: older report'
    return 'not comparable with Singal: %d point(s) in the force window' % n if n < 2 else "in Singal's force range in part: %d points; value integrated to the break" % n


def strength_status(row):
    """GHOST H 21 Dec (AUDIT A09, A31), S10 22 Dec: one plain label for the force-at-break of a break_row, from ALL sites of the first break step: 'no break'; 'jaw break: not a
    fabric strength (a strip test discards it, ASTM D5034 practice as the project knows it from a secondary summary)' = every site at a jaw; 'mixed: k of n first cuts at the jaw' =
    a lower bound; 'lower bound: ...' = cut inside, but the overstrained yarn reaches into the jaw; 'break site uncertain: one course cut N times' (all in the gauge: the force is valid, the site is not); else 'valid'. The most strained segment just before the cut
    (= the one that breaks first) is named when the run saved that shape."""
    if row.get('first_gauge_break_N') is None and row.get('first_break_at_jaw') is None: return 'no break'
    lp = row.get('looped_share_at_break')          # S10 22 Dec: stretch_report looped_share
    if lp is not None and lp < 0.95: return 'NOT A FABRIC STRENGTH: the loops had pulled out of one another before the first yarn break (%.0f %% of the stitches still looped): open first / last course, pull again with bound edges' % (100*lp)
    n = row.get('max_cuts_one_course_first_step'); k, m = row.get('first_step_cuts_at_jaw') or 0, row.get('first_step_cuts') or 0
    many = 'one course was cut %d times in the first break step (cut rule %s' % (n, row.get('cut_rule') or 'all') if n is not None and n > 1 else ''
    g = row.get('first_site_gauge_frac'); site = '; the most strained segment before the cut was at gauge %.3f (%s)' % (g, 'jaw' if row.get('first_site_at_jaw') else 'inside the gauge') if g is not None else ''
    if row.get('first_break_at_jaw'): return 'jaw break: not a fabric strength (a strip test discards it)' + site
    if k: return 'mixed: %d of %d first cuts at the jaw: the force is a lower bound of the fabric strength, not a valid gauge break%s' % (k, m, site)
    if row.get('first_over_strain_at_jaw'): return 'lower bound: the yarn was cut inside the gauge, but %d of the %d yarn segments above the breaking strain just before lie at the jaw%s' % (row['first_over_strain_at_jaw'], row['first_over_strain'], site)          # S11 23 Dec (seed wale: cut at 0.948, overstrained up to 1.003)
    if row.get('first_over_strain_edge_yarn'): return 'edge break: the yarn that closes the first or last course reached the breaking strain before any loop of the fabric; the first loop broke at %.1f N' % row['first_gauge_break_N']          # S11 23 Dec (surprise 8, courses)
    return 'break site uncertain: %s; the force is valid, the site is not)%s' % (many, site) if many else 'valid'


def audit_columns(p, S, rows, use, rs):
    """GHOST H 21 Dec: caveats that must travel with every break-force row. relaxed_state / relaxed_check_failures (AUDIT A25): the relaxed source's
    own run_checks verdict (state.json of the pull folder, else of the source folder named in stretch_summary 'src' beside it); cut_rule and
    segments_cut_first_break_step (A31: under cut rule 'all' a straightened course is shredded, so break SITES after it are artefacts);
    steps_at_round_cap_pre_break and imbalance_p90 (A14: steps that are not equilibria)."""
    out = {}
    cand = [p / 'state.json'] + ([p.parent / Path(str(S.get('src'))).name / 'state.json'] if S.get('src') else [])
    sj = next((json.loads(c.read_text()) for c in cand if c.is_file()), None)
    out['relaxed_state'] = (sj or {}).get('state'); out['relaxed_check_failures'] = ' | '.join(((sj or {}).get('summary') or {}).get('checks', {}).get('failures') or []) if sj else None
    out['cut_rule'] = S.get('cut_rule', 'all')
    b = next((r for r in rows if r.get('breaks_step') not in (None, '', '0', '0.0')), None)
    out['segments_cut_first_break_step'] = int(float(b['breaks_step'])) if b else None
    pre = [r for r in use if r.get('breaks') in (None, '', '0', '0.0')][1:]
    tf = lambda v: str(v).strip().lower() == 'true'
    out['steps_at_round_cap_pre_break'] = '%d/%d' % (sum(1 for r in pre if not tf(r.get('converged')) and not tf(r.get('stalled'))), len(pre)) if pre else None
    ir = rs.get('imbalance_ratio_p90') if isinstance(rs, dict) else None
    if ir is None:
        ok_ = [r for r in use if r.get('force_N') not in (None, '') and r.get('force_imbalance_N') not in (None, '')]; F0_ = float(use[0]['force_N']) if use and use[0].get('force_N') not in (None, '') else 0.0
        F = [abs(float(r['force_N'])) for r in ok_]; Ft = [abs(float(r['force_N']) - F0_) for r in ok_]; I = [abs(float(r['force_imbalance_N'])) for r in ok_]          # steps whose TARED force > 5 % of the peak (as stretch_report)
        Fm = max(Ft) if Ft else 0.0; q = sorted(i_/f_ for f_, t_, i_ in zip(F, Ft, I) if t_ > 0.05*Fm and f_ > 0)
        import numpy as _np; ir = float(_np.percentile(q, 90)) if q else None          # linear interpolation, as ghost_tools/pull_quality.py
    out['imbalance_p90'] = ir
    return out


def gauge_break(p, width_mm):
    """S7 19 Dec: the first break AWAY FROM THE JAWS (break_sites.py; ASTM D5034-21 discards a break at the edge of or in the jaws). Body yarns only (turn yarns are not in axis_grip*.csv)."""
    import break_sites as bs
    if not list(Path(p).glob("axis_grip*.csv")): return dict(first_break_at_jaw=None, first_gauge_break_N=None, first_gauge_break_N_per_cm=None)
    rows, fi, ws = bs.sites(str(p)); w = (width_mm or 0)/10
    from collections import Counter          # GHOST H 21 Dec (A31): segments cut in ONE course at the first break step (> 1 = that yarn was cut more than once = shredded)
    one = [r for r in rows if r[0] == rows[0][0]]; mx = max(Counter(r[1] for r in one).values()) if rows else None; kj = sum(r[3] for r in one)          # S10: every site of the first step (rows[0] is only the lowest vertex number)
    return dict(first_break_at_jaw=(kj == len(one) if rows else None), first_step_cuts=len(one) if rows else None, first_step_cuts_at_jaw=kj if rows else None,
                first_site_course=ws[1] if ws else None, first_site_gauge_frac=ws[2] if ws else None, first_site_at_jaw=bool(ws[3]) if ws else None,          # the most strained segment just before the first cut
                 first_gauge_break_N=(fi[4] if fi else None), first_gauge_break_N_per_cm=(fi[4]/w if fi and w else None), max_cuts_one_course_first_step=mx)


LINK_FILES = ("report_summary.json", "stretch_summary.json", "graphs_vs_force.csv", "graphs_vs_force.png", "nu_curve.png", "waist.png", "biaxial_summary.json", "biaxial_curve.csv", "source_gate.json")


def link_pull(d, pf):
    """Copy a pull folder's report files into <relaxed>/strain/<direction>/ (what webui/main.py _tests_view reads) + SOURCE_PULL.txt. Returns the direction, None when the folder holds no pull.
    S10: nothing is done when pf already is that folder; a destination without SOURCE_PULL.txt holds a pull made there by the page and is left alone; earlier linked copies are replaced as a set."""
    if (pf / "biaxial_summary.json").exists(): dr = "biaxial"          # S10: a biaxial run writes no stretch_summary.json
    else:
        try: dr = json.loads((pf / "stretch_summary.json").read_text()).get("direction")
        except Exception: dr = None
    if dr not in ("wale", "course", "biaxial"): return None
    dst = d / "strain" / dr; tag = dst / "SOURCE_PULL.txt"
    if dst.exists() and dst.resolve() == pf.resolve(): return dr
    if not tag.exists() and dst.exists() and any(dst.iterdir()): print("NOT linked: %s holds a pull of its own (no SOURCE_PULL.txt)" % dst); return dr
    dst.mkdir(parents=True, exist_ok=True)
    if tag.exists():          # the previous link's copies (only the names link_pull writes) go first, or old maps stay beside the new curve
        for old in [dst / n for n in LINK_FILES] + list(dst.glob("map_grip*.png")): old.unlink(missing_ok=True)
    for src in [pf / n for n in LINK_FILES] + sorted(pf.glob("map_grip*.png")):
        if src.exists(): shutil.copy(src, dst / src.name)
    tag.write_text(pf.name); print("linked %s -> %s" % (pf.name, dst)); return dr


def write_table(rows, out):
    if not rows: return
    h = list(rows[0]); fmt = lambda v: "" if v is None else ("%.4g" % v if isinstance(v, float) else str(v))
    with open(out / "break_force.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(h); [w.writerow([fmt(r[k]) for k in h]) for r in rows]
    (out / "break_force.md").write_text("| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "".join("| " + " | ".join(fmt(r[k]) for k in h) + " |\n" for r in rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("relaxed"); ap.add_argument("pulls", nargs="*"); ap.add_argument("--out")
    a = ap.parse_args(); d = Path(a.relaxed); out = Path(a.out) if a.out else d / "deliverables"; out.mkdir(parents=True, exist_ok=True)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rv = load_runview(); mesh_png(d, out, plt); length_change(rv, d, out, plt); strain_png(rv, d, out, plt)
    rows = []
    for pf in map(Path, a.pulls):
        if link_pull(d, pf) == "biaxial": continue          # no jaws, no tape report: the page draws biaxial_curve.csv
        for n in ("graphs_vs_force.png", "nu_curve.png", "report_summary.json"):
            if (pf / n).exists(): shutil.copy(pf / n, out / ("%s_%s" % (pf.name, n)))
            else: print("missing %s in %s: run  python scripts/yarn_model/stretch_report.py %s" % (n, pf, pf))
        rows.append(break_row(pf)); pull_strain_png(rv, d, pf, out, plt)
    write_table(rows, out); print("wrote", out)


if __name__ == "__main__": main()
