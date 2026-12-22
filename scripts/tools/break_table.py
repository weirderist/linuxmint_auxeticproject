"""break_table.py - one force-at-break table across patterns: docs/BREAK_FORCE.csv / .md from the webui/results/pb-* pull folders made with TODAY'S yarn (deliverables.break_row).
S10 22 Dec: only pulls whose breaking strain and friction equal yarn_defaults are listed (a table that mixes 7 % and 6.25 % yarns compares nothing), and the -m3 names are read (they were skipped).
Usage: python scripts/tools/break_table.py        A -nt folder (--no-turns pull) is its own row. A resumed folder (-c, -c2) supersedes its parent of the same name stem: the latest suffix is kept and noted."""
import json, re, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import deliverables as dv
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "yarn_model")); import yarn_defaults as YD

NAME = re.compile(r"pb-(?:t-)?(?P<pattern>[a-z]+)-(?P<size>\d+)(?:-bar)?(?:-[wo])?-(?P<dir>course|wale)(?:-b[cw])?(?P<nt>(?:-nt)?)(?:-m\d+)?(?P<c>(?:-c\d*)?)$")


def current(p):
    """True when the pull was made with today's yarn: breaking strain and friction as in yarn_defaults."""
    S = json.loads((p / "stretch_summary.json").read_text()); return all(abs(float(S.get(k) or 0) - v) < 1e-9 for k, v in (("break_strain", YD.BREAK_STRAIN), ("mu", YD.STANDARD["mu"])))


def main():
    R = dv.ROOT / "webui" / "results"; best = {}
    for p in sorted(R.glob("pb-*")):
        m = NAME.match(p.name)
        if not m or not (p / "stretch_summary.json").exists() or not (p / "report_summary.json").exists() or not current(p): continue
        kj = p / "kaggle.json"
        if kj.exists() and json.load(open(kj)).get("state") in ("pushed", "queued", "running"): continue          # a running resume still holds its parent's copied reports
        stem = p.name[:m.start("c")]; k = int(m["c"].replace("-c", "") or 1) if m["c"] else 0          # -c = 1, -c2 = 2
        best.setdefault(stem, []).append((k, p, m))
    rows = []
    for stem, L in best.items():
        k, p, m = max(L, key=lambda t: t[0]); r = dv.break_row(p)
        rows.append(dict(pattern=m["pattern"], **r, note=("no selvedge turn yarns (--no-turns, cut sides); " if m["nt"] else "") + ("resume of %s supersedes %s" % (p.name, ", ".join(q.name for _, q, _ in L if q != p)) if len(L) > 1 else "")))
    rows.sort(key=lambda r: (r["pattern"], r["direction"] or "", r["folder"])); out = dv.ROOT / "docs"
    with tempfile.TemporaryDirectory() as t:          # write_table names its files break_force.*; the docs copies are upper case
        dv.write_table(rows, Path(t))
        for ext in ("csv", "md"): shutil.copy(Path(t) / ("break_force." + ext), out / ("BREAK_FORCE." + ext))
    print("wrote %s (%d rows)" % (out / "BREAK_FORCE.csv", len(rows)))


if __name__ == "__main__": main()
