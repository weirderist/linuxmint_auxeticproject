"""deliverables.py - the static figures and the break-force table of a finished run (final-report deliverables 1-5).

Usage:  python scripts/tools/deliverables.py <relaxed folder> [<pull folder> ...] [--out <dir>]      (default out: <relaxed folder>/deliverables)
Writes  mesh.png (relaxed yarn centrelines, oblique + along the best-fit plane normal; selvedge turn yarns grey),
        yarn_length_change.png/.csv (per-loop yarn length change = migration field of webui/runview.py, as a course x wale map and painted on the yarn),
        strain.png (per-stitch fabric strain against the build; yarn axial strain l/l0 - 1 per segment) - the relaxed state only; pull-step strain is not drawn,
        <pull>_graphs_vs_force.png / _nu_curve.png / _report_summary.json (copied from stretch_report), break_force.csv/.md (one row per pull folder: force at the first break and the peak force after it, in N and N/cm of nominal width).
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
    m = json.loads((Path(d) / "meta.json").read_text()) if (Path(d) / "meta.json").exists() else {}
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
    _equal3d(a3, P); a3.set_title("oblique view"); a3.view_init(25, -60); a2.set_aspect("equal"); a2.set_title("along the best-fit plane normal (colour = course, grey = selvedge turns)")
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
    fig.colorbar(lc, ax=b, format=lambda x, _: "%.0f %%" % (100 * x)); fig.suptitle("%s: yarn length change, loop material coordinate (measure_migration.py)" % d.name)
    fig.savefig(out / "yarn_length_change.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def strain_png(rv, d, out, plt):
    f = rv.fields(d); c, B = _centre(f); from matplotlib.colors import Normalize
    fig, axs = plt.subplots(1, 2, figsize=(14, 6))
    for ax, field, name in ((axs[0], "fabric", "fabric strain per stitch (area, against the build)"), (axs[1], "strain", "yarn axial strain per segment (l / l0 - 1)")):
        try: v = rv._vertex_values(f, field, "relaxed")[0]
        except Exception as e: ax.set_title("%s: not available (%s)" % (name, getattr(e, "detail", e))); continue
        lim = max(float(np.nanpercentile(np.abs(v), 90)), 1e-6); lc = _paint(ax, f, v, c, B, plt.get_cmap("RdYlGn_r"), Normalize(-lim, lim))
        ax.set_title(name); fig.colorbar(lc, ax=ax, format=lambda x, _: "%.2f %%" % (100 * x), label="tension +, compression -")
    fig.suptitle("%s: strain of the relaxed fabric (relaxed state; pull-step strain not drawn)" % d.name)
    fig.savefig(out / "strain.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def break_row(p):
    """One break-force table row from a pull folder (stretch_summary.json, stretch_curve.csv, report_summary.json, meta.json)."""
    p = Path(p); S = json.loads((p / "stretch_summary.json").read_text()); rows = _csv(p / "stretch_curve.csv"); h = list(rows[0])
    fc = next(k for k in h if k.lower().startswith("force") and "imbalance" not in k and "precut" not in k)
    gb = S.get("stopped_at_first_break"); gb = float(rows[-1]["eps_grip"]) if gb is None else float(gb)
    use = [r for r in rows if float(r["eps_grip"]) <= gb + 1e-9] or rows
    rs = json.loads((p / "report_summary.json").read_text()) if (p / "report_summary.json").exists() else {}
    sing = rs.get("nu_singal_fit")          # by name (ghost C review 2026-12-18: the first numeric "singal" key could be singal_fit_points or the force cap)
    fb = rs.get("first_break") if isinstance(rs.get("first_break"), dict) and rs["first_break"].get("force_N") is not None else None          # stretch_report: the state interpolated to the yarn breaking strain
    conv = sum(r["converged"].strip().lower() == "true" for r in use) if "converged" in h else None
    st = rs.get("strength") or {}; m = _meta(p)          # S6: force_at_break = the force AT the breaking strain (not the pre-cut overshoot, not the last step before it); no break -> largest force
    return dict(folder=p.name, direction=S.get("direction"), ne=m["ne"], cpi=m["cpi"], wpi=m["wpi"], tpi=m["tpi"], grip_strain_at_break=(float(fb["eps_grip"]) if fb else gb),
                force_at_break_N=(float(fb["force_N"]) if fb else max(float(r[fc]) for r in use)), nu_singal=sing, steps=len(use), converged_steps=conv,
                width_nominal_mm=st.get('width_nominal_mm'), force_at_break_N_per_cm=st.get('first_break_force_N_per_cm'), peak_force_N=st.get('peak_force_N'),
                peak_force_N_per_cm=st.get('peak_force_N_per_cm'), grip_strain_at_peak=st.get('peak_grip_strain'), torn_at_grip_strain=st.get('torn_at_grip_strain'))          # S6 18 Dec (K): per unit width + peak after the first break (stretch_report 'strength')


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
        for n in ("graphs_vs_force.png", "nu_curve.png", "report_summary.json"):
            if (pf / n).exists(): shutil.copy(pf / n, out / ("%s_%s" % (pf.name, n)))
            else: print("missing %s in %s: run  python scripts/yarn_model/stretch_report.py %s" % (n, pf, pf))
        rows.append(break_row(pf))
    write_table(rows, out); print("wrote", out)


if __name__ == "__main__": main()
