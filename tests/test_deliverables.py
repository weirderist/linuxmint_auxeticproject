"""Break-force table logic of scripts/tools/deliverables.py on a synthetic pull folder."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "tools"))
import deliverables as dv

with tempfile.TemporaryDirectory() as t:
    p = Path(t) / "p-x"; p.mkdir()
    (p / "stretch_curve.csv").write_text("eps_grip,force_N,force_imbalance_N,converged\n0.0,0.0,0.1,True\n0.1,5.0,0.1,True\n0.2,3.0,0.1,False\n")
    (p / "stretch_summary.json").write_text(json.dumps(dict(direction="course", stopped_at_first_break=0.1)))
    (p / "meta.json").write_text(json.dumps(dict(ne=10.0, cpi=22, wpi=16, structure=dict(tpi=10.1))))
    (p / "report_summary.json").write_text(json.dumps(dict(nu_singal_fit=0.4)))
    r = dv.break_row(p)
    assert r["force_at_break_N"] == 5.0 and r["steps"] == 2 and r["converged_steps"] == 2 and r["tpi"] == 10.1 and r["nu_singal"] == 0.4 and r["direction"] == "course", r
    (p / "stretch_summary.json").write_text(json.dumps(dict(direction="course")))      # no break flag: whole curve
    r = dv.break_row(p); assert r["steps"] == 3 and r["converged_steps"] == 2 and r["grip_strain_at_break"] == 0.2, r
    dv.write_table([r], Path(t)); assert "force_at_break_N" in (Path(t) / "break_force.md").read_text()
    # S6 (ghost C review): the force interpolated to the breaking strain (report_summary first_break) wins; a failed Singal fit gives None, not another key
    (p / "report_summary.json").write_text(json.dumps(dict(nu_singal_fit=None, singal_fit_points=0, singal_F_cap_N=30.0, first_break=dict(force_N=4.2, eps_grip=0.13))))
    r = dv.break_row(p); assert r["force_at_break_N"] == 4.2 and r["grip_strain_at_break"] == 0.13 and r["nu_singal"] is None, r
    # S6 18 Dec (K): per unit width and the peak after the first break, from report_summary 'strength'
    (p / "report_summary.json").write_text(json.dumps(dict(first_break=dict(force_N=4.2, eps_grip=0.13), strength=dict(width_nominal_mm=20.0, first_break_force_N_per_cm=2.1, peak_force_N=9.0, peak_force_N_per_cm=4.5, peak_grip_strain=0.3, torn_at_grip_strain=0.5))))
    q = json.loads((p / "report_summary.json").read_text()); q["strength"]["first_break_force_N"] = 4.1; (p / "report_summary.json").write_text(json.dumps(q)); assert dv.break_row(p)["force_at_break_N"] == 4.1          # S10: the tared force
    r = dv.break_row(p); assert r["force_at_break_N_per_cm"] == 2.1 and r["peak_force_N"] == 9.0 and r["peak_force_N_per_cm"] == 4.5 and r["torn_at_grip_strain"] == 0.5, r
    (p / "report_summary.json").write_text(json.dumps(dict(nu_singal_fit=0.4))); r = dv.break_row(p); assert r["peak_force_N"] is None and r["width_nominal_mm"] is None, r          # older report: columns empty
    # S10: two-phase work-NPR + the A37 flag; an older report (no two_phase, or two_phase null) gives None columns
    assert all(r[k] is None for k in ("nu_phase1_work", "nu_phase2_work", "nu_overall_work", "phase2_ill_conditioned")), r
    (p / "report_summary.json").write_text(json.dumps(dict(two_phase=None))); r = dv.break_row(p); assert r["nu_phase1_work"] is None and r["phase2_ill_conditioned"] is None, r
    (p / "report_summary.json").write_text(json.dumps(dict(two_phase=dict(nu_phase1_work=-0.006, nu_phase2_work=1.77, nu_overall_work_from_step0=0.3, phase2_ill_conditioned=True))))
    r = dv.break_row(p); assert (r["nu_phase1_work"], r["nu_phase2_work"], r["nu_overall_work"], r["phase2_ill_conditioned"]) == (-0.006, 1.77, 0.3, True), r
    dv.write_table([r], Path(t)); assert "phase2_ill_conditioned" in (Path(t) / "break_force.csv").read_text()
# 18 Dec: pull-step positions are split back into the relaxed curves (pull_strain_png); a changed row count (cut yarn) gives None
import numpy as np
ref = [np.zeros((4, 3)), np.zeros((2, 3)), np.zeros((5, 3))]; pos = np.arange(33.0).reshape(11, 3); sp = dv.split_curves(pos, ref)
assert [len(x) for x in sp] == [4, 2, 5] and np.array_equal(np.vstack(sp), pos) and dv.split_curves(pos[:-1], ref) is None


def test_link_pull(tmp_path):
    """link_pull copies a pull's report files into <relaxed>/strain/<direction>/ and names the source; a folder without a pull is skipped."""
    d, pf = tmp_path / "relaxed", tmp_path / "pb-x-wale"; d.mkdir(); pf.mkdir()
    (pf / "stretch_summary.json").write_text(json.dumps(dict(direction="wale"))); (pf / "report_summary.json").write_text("{}"); (pf / "map_grip0.100.png").write_text("png")
    dv.link_pull(d, pf); s = d / "strain" / "wale"
    assert (s / "report_summary.json").exists() and (s / "stretch_summary.json").exists() and (s / "map_grip0.100.png").exists() and not (s / "nu_curve.png").exists()
    assert (s / "SOURCE_PULL.txt").read_text() == "pb-x-wale"
    bx, e = tmp_path / "bx-x", tmp_path / "empty"; bx.mkdir(); e.mkdir(); b = tmp_path / "r2"; assert dv.link_pull(b, e) is None and not (b / "strain").exists()
    (bx / "biaxial_summary.json").write_text("{}"); (bx / "biaxial_curve.csv").write_text("step\n")          # S10: a biaxial run has no stretch_summary.json
    assert dv.link_pull(b, bx) == "biaxial" and (b / "strain" / "biaxial" / "biaxial_curve.csv").exists()
    q = tmp_path / "pb-y-wale"; q.mkdir(); (q / "stretch_summary.json").write_text(json.dumps(dict(direction="wale"))); (q / "source_gate.json").write_text("{}"); (s / "notes.txt").write_text("mine")
    dv.link_pull(d, q)          # another pull: the old copies go as a set, other files stay
    assert (s / "SOURCE_PULL.txt").read_text() == "pb-y-wale" and (s / "source_gate.json").exists() and (s / "notes.txt").exists() and not (s / "map_grip0.100.png").exists() and not (s / "report_summary.json").exists()
    own = d / "strain" / "course"; own.mkdir(); (own / "stretch_summary.json").write_text(json.dumps(dict(direction="course", mine=1))); (q / "stretch_summary.json").write_text(json.dumps(dict(direction="course")))
    assert dv.link_pull(d, q) == "course" and "mine" in (own / "stretch_summary.json").read_text() and not (own / "SOURCE_PULL.txt").exists()          # a page-made pull is never overwritten
    assert dv.link_pull(d, own) == "course" and dv.link_pull(d, s) == "wale"          # source == destination: nothing to do
with tempfile.TemporaryDirectory() as t: test_link_pull(Path(t))          # the file is run as a script (no pytest here)
# S10 22 Dec: phase 2 is set against Singal only with >= 2 points in the force window; the strength label names the run's own cut rule and a jaw site
ps = lambda **k: dv.phase2_status(dict(dict(nu_phase2_work=0.2, phase2_ill_conditioned=False, phase2_points_under_cap=5), **k))
assert "in part: 5 points" in ps() and ps(phase2_points_under_cap=None) == "unknown: older report" and ps(phase2_points_under_cap=1).startswith("not comparable") and ps(phase2_ill_conditioned=True).startswith("ill") and ps(nu_phase2_work=None) is None
st_ = lambda jaw, k, n, many=1, **q: dv.strength_status(dict(first_gauge_break_N=1.0, first_break_at_jaw=jaw, first_step_cuts=n, first_step_cuts_at_jaw=k, max_cuts_one_course_first_step=many, cut_rule="weakest", **q))
assert st_(True, 2, 2, 2).startswith("jaw break") and st_(False, 0, 1) == "valid" and "cut rule weakest" in st_(False, 0, 2, 2) and dv.strength_status({}) == "no break"
assert st_(False, 0, 1, first_over_strain_edge_yarn=1).startswith("edge break") and st_(False, 0, 1, first_over_strain_edge_yarn=0) == "valid"          # S11 23 Dec: the bind-off yarn went first (surprise 8, courses)
assert st_(False, 3, 5, 3).startswith("mixed: 3 of 5 first cuts at the jaw") and "lower bound" in st_(False, 3, 5) and "gauge 0.022 (jaw)" in st_(False, 3, 5, first_site_gauge_frac=0.022, first_site_at_jaw=True)


def pull_folder(p, cuts, pre=None):
    """Synthetic wale pull: 8 straight yarns along y, 100 segments of 0.2 mm, clamps 2 rows deep (gauge y 2..18, 5 % jaw zone = y < 2.8). cuts / pre = {(yarn, segment): strain} after / before the first cut."""
    p.mkdir(); Y = np.arange(101) * 0.2; g = np.vstack([np.c_[np.full(101, k), np.full(101, float(k)), Y, np.zeros(101)] for k in range(8)])
    def w(name, m):
        A = g.copy()
        for (k, j), e in m.items(): A[k * 101 + j + 1:(k + 1) * 101, 2] += 0.2 * e
        np.savetxt(p / name, A, delimiter=",", header="course,x,y,z", comments="")
    w("fab_axis.csv", {}); w("axis_grip0.000.csv", {}); w("axis_grip0.100.csv", cuts)
    if pre: w("precut_grip0.100.csv", pre)
    np.savetxt(p / "relaxed_l0.csv", np.array([(k, j, 0.2) for k in range(8) for j in range(100)]), delimiter=",", header="course,segment,l0", comments="")
    (p / "meta.json").write_text(json.dumps(dict(C=1.0, W=1.0))); (p / "stretch_summary.json").write_text(json.dumps(dict(axis=1, break_strain=0.0625, grip_rows=2.0)))
    (p / "stretch_curve.csv").write_text("eps_grip,force_N,max_yarn_strain\n0.0,0.0,0.0\n0.1,5.0,0.05\n"); return dv.gauge_break(p, 10.0)


with tempfile.TemporaryDirectory() as t:          # S10: the label came from the first LISTED cut (lowest vertex number); now from all cuts of the first step, and the pre-cut shape names the most strained segment
    t = Path(t); J, G, G2 = (1, 11), (3, 50), (0, 50)          # J at y 2.3 = in the jaw zone; G, G2 at mid-gauge, G2 listed before J
    a = pull_folder(t / "a", {J: 1.0, G: 1.0}, {J: 0.07, G: 0.08}); b = pull_folder(t / "b", {J: 1.0, G2: 1.0}); c = pull_folder(t / "c", {J: 1.0}); d = pull_folder(t / "d", {G: 1.0})
    assert all((q["first_break_at_jaw"], q["first_step_cuts"], q["first_step_cuts_at_jaw"]) == (False, 2, 1) for q in (a, b)), (a, b)
    assert (a["first_site_course"], a["first_site_at_jaw"]) == (3, False) and abs(a["first_site_gauge_frac"] - 0.506) < 1e-3 and b["first_site_course"] is None, (a, b)
    assert c["first_break_at_jaw"] is True and d["first_break_at_jaw"] is False and d["first_step_cuts_at_jaw"] == 0, (c, d)

import break_table as bt          # S10: the -m3 pulls were skipped by the name pattern, and old-yarn pulls filled the table
with tempfile.TemporaryDirectory() as t:
    R = Path(t); (R / "docs").mkdir(); old = dv.ROOT
    for n, eb in (("pb-rib-12-wale-m3", bt.YD.BREAK_STRAIN), ("pb-jersey-12-course-bc-m3", bt.YD.BREAK_STRAIN), ("pb-t-rib-12-wale", 0.07)):
        q = R / "webui" / "results" / n; q.mkdir(parents=True); (q / "stretch_summary.json").write_text(json.dumps(dict(direction="wale", break_strain=eb, mu=bt.YD.STANDARD["mu"])))
        (q / "stretch_curve.csv").write_text("eps_grip,force_N\n0.0,0.0\n0.1,5.0\n"); (q / "report_summary.json").write_text("{}")
    dv.ROOT = R
    try: bt.main()
    finally: dv.ROOT = old
    txt = (R / "docs" / "BREAK_FORCE.csv").read_text(); assert "pb-rib-12-wale-m3" in txt and "pb-jersey-12-course-bc-m3" in txt and "pb-t-rib" not in txt, txt


# S10 22 Dec: a pull whose loops came apart before the first yarn break has no fabric strength, whatever the break site
un = dict(first_gauge_break_N=1.0, first_break_at_jaw=False)
assert st_(False, 0, 1, first_over_strain=5, first_over_strain_at_jaw=3).startswith('lower bound: the yarn was cut inside the gauge, but 3 of the 5') and st_(False, 0, 1, first_over_strain=5, first_over_strain_at_jaw=0) == 'valid'          # S11 23 Dec: seed wale
assert dv.strength_status(dict(un, looped_share_at_break=0.2)).startswith('NOT A FABRIC STRENGTH') and dv.strength_status(dict(un, looped_share_at_break=1.0)) == 'valid' == dv.strength_status(un)
print("ALL OK")
