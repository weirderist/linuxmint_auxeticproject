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
print("ALL OK")
