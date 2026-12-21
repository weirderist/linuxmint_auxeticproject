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
    """link_pull copies a wale / course pull's report files into <relaxed>/strain/<direction>/ and names the source; other directions are skipped."""
    d, pf = tmp_path / "relaxed", tmp_path / "pb-x-wale"; d.mkdir(); pf.mkdir()
    (pf / "stretch_summary.json").write_text(json.dumps(dict(direction="wale"))); (pf / "report_summary.json").write_text("{}"); (pf / "map_grip0.100.png").write_text("png")
    dv.link_pull(d, pf); s = d / "strain" / "wale"
    assert (s / "report_summary.json").exists() and (s / "stretch_summary.json").exists() and (s / "map_grip0.100.png").exists() and not (s / "nu_curve.png").exists()
    assert (s / "SOURCE_PULL.txt").read_text() == "pb-x-wale"
    (pf / "stretch_summary.json").write_text(json.dumps(dict(direction="biaxial"))); b = tmp_path / "r2"; dv.link_pull(b, pf); assert not (b / "strain").exists()


print("ALL OK")
