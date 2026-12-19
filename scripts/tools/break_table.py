"""break_table.py - one force-at-break table across patterns: docs/BREAK_FORCE.csv / .md from every webui/results/pb-* pull folder (deliverables.break_row).
Usage: python scripts/tools/break_table.py        A -nt folder (--no-turns pull) is its own row. A resumed folder (-c, -c2) supersedes its parent of the same name stem: the latest suffix is kept and noted."""
import json, re, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import deliverables as dv

NAME = re.compile(r"pb-t-(?P<pattern>[a-z]+)-(?P<size>\d+)(?:-bar)?-(?P<dir>course|wale)(?P<nt>(?:-nt)?)(?P<c>(?:-c\d*)?)$")


def main():
    R = dv.ROOT / "webui" / "results"; best = {}
    for p in sorted(R.glob("pb-*")):
        m = NAME.match(p.name)
        if not m or not (p / "stretch_summary.json").exists() or not (p / "report_summary.json").exists(): continue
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
