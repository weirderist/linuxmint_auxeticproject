"""CPU timing baselines from relax.log files (read-only). Writes cpu_baselines.csv and cpu_baselines.md next to this script."""
import csv, json, re, glob, os, statistics as st
import numpy as np
RES = r"D:\auxetic_project\webui\results"
OUT = os.path.dirname(os.path.abspath(__file__))
RX_R = re.compile(r"outer round (\d+): E ([-\d.eE+]+).*?(?:, t (\d+) s)?\s*$")
RX_P = re.compile(r"^grip ([\d.]+):.*?E ([-\d.eE+]+), converged (True|False).*?(?:, t (\d+) s)?\s*$")

def deltas(ts):
    """ts cumulative wall s; a drop = new process segment. Returns per-item delta (None for first item of a segment: includes set-up)."""
    out, prev = [], None
    for t in ts:
        out.append(None if prev is None or t is None or t < prev else t - prev)
        prev = t
    return out

assert deltas([10, 16, 22, 5, 9, 15]) == [None, 6, 6, None, 4, 6]
assert deltas([None, 3]) == [None, None]

def pct(a, q): return float(np.percentile(a, q)) if len(a) else ""
def find_key(o, key):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key and isinstance(v, (int, float)): return v
            r = find_key(v, key)
            if r is not None: return r
    elif isinstance(o, list):
        for v in o:
            r = find_key(v, key)
            if r is not None: return r
    return None
def jload(p):
    try: return json.load(open(p))
    except Exception: return {}

def run(f):
    d = os.path.join(RES, f); lines = open(os.path.join(d, "relax.log"), errors="replace").read().splitlines()
    kind = "pull" if f.startswith("p") else "relax"
    rx = RX_P if kind == "pull" else RX_R
    items = []
    for ln in lines:
        m = rx.search(ln)
        if m:
            g = m.groups()
            if kind == "pull": items.append((float(g[1]), g[2] == "True", int(g[3]) if g[3] else None))
            else: items.append((float(g[1]), None, int(g[2]) if g[2] else None))
    kj = jload(os.path.join(d, "kaggle.json")); args = (kj.get("jobs") or [{}])[0].get("args", []) if kj else []
    solver = args[args.index("--solver") + 1] if "--solver" in args else jload(os.path.join(d, "fold_source.json")).get("args", {}).get("solver", "lbfgs") if False else None
    if solver is None:
        solver = jload(os.path.join(d, "fold_source.json")).get("args", {}).get("solver") or "lbfgs"
    hw = ("GPU" if kj.get("gpu") else "CPU") if "gpu" in kj else "CPU (assumed)"
    nv = jload(os.path.join(d, "state.json")).get("n_vertices")
    if not nv:
        m = re.search(r"(\d+) axis points", "\n".join(lines[:40]))
        nv = int(m.group(1)) if m else ""
    rounds_arg = args[args.index("--rounds") + 1] if "--rounds" in args else ""
    E = [i[0] for i in items]; ts = [i[2] for i in items]; dl = deltas(ts)
    timed = [(k, x) for k, x in enumerate(dl) if x is not None and x > 0]
    row = dict(folder=f, kind=kind, solver=solver, hardware=hw, n_vertices=nv, items=len(items), timed=len(timed),
               median_s="", p10="", p90="", energy_first=E[0] if E else "", energy_last=E[-1] if E else "",
               rel_drop_per_h="", rate_near_final_per_h="", n_near_final="", median_s_converged="", rounds_arg=rounds_arg, note="")
    if not items: row["note"] = "no round/step lines"; return row
    if timed:
        s = [x for _, x in timed]; row.update(median_s=st.median(s), p10=pct(s, 10), p90=pct(s, 90))
        # drop summed over consecutive timed items so energy and time cover the same intervals
        drop = sum(E[k-1] - E[k] for k, _ in timed); hrs = sum(s) / 3600
        row["rel_drop_per_h"] = drop / abs(E[0]) / hrs if hrs and E[0] else ""
        if kind == "relax":
            near = [(k, x) for k, x in timed if abs(E[k-1] - E[-1]) <= 0.05 * abs(E[-1])]
            row["n_near_final"] = len(near)
            if near:
                h = sum(x for _, x in near) / 3600
                row["rate_near_final_per_h"] = sum(E[k-1] - E[k] for k, _ in near) / abs(E[0]) / h
        else:
            c = [x for k, x in timed if items[k][1]]
            row["median_s_converged"] = st.median(c) if c else ""
        row["note"] = "t cumulative, deltas" + (" (resets: %d)" % sum(1 for x in dl[1:] if x is None and ts[0] is not None) if any(x is None for x in dl[1:]) else "")
    else:
        sec = jload(os.path.join(d, "fold_summary.json")).get("seconds")
        if sec is None: sec = find_key(kj, "seconds")
        if sec is None: sec = find_key(jload(os.path.join(d, "stretch_summary.json")), "seconds")
        if sec and len(items) > 1:
            row.update(median_s=sec / len(items), rel_drop_per_h=(E[0]-E[-1])/abs(E[0])/(sec/3600) if E[0] else "",
                       note="from summary (total seconds / items; includes non-round work)")
        else: row["note"] = "NO TIMING"
    return row

def main():
    fs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(RES, "*")) if re.match(r"(g-|t-|pa-|pb-)", os.path.basename(p)) and os.path.exists(os.path.join(p, "relax.log")))
    rows = [run(f) for f in fs]
    cols = list(rows[0].keys())
    with open(os.path.join(OUT, "cpu_baselines.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(rows)
    # summary: group by kind, solver, hardware, size
    def size(r):
        m = re.search(r"-(12|24)(-|$)", r["folder"]); return (m.group(1) + "x" + m.group(1)) if m else "?"
    grp = {}
    for r in rows:
        if r["median_s"] != "" : grp.setdefault((r["kind"], r["solver"], r["hardware"], size(r), "summary" if "summary" in r["note"] else "log"), []).append(r)
    md = ["# CPU timing baselines (from existing Kaggle logs)", "", "| kind | solver | hardware | size | timing source | runs | median s/item (median of run medians) | rate % E/h (median) | near-final rate % E/h (median) |", "|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda v: "%.3g" % v if v != "" else ""
    for k, g in sorted(grp.items()):
        m = lambda key: [x[key] for x in g if x[key] != ""]
        pc = lambda key: fmt(100 * st.median(m(key))) if m(key) else ""
        md.append("| " + " | ".join(list(k) + [str(len(g)), fmt(st.median(m("median_s"))), pc("rel_drop_per_h"), pc("rate_near_final_per_h")]) + " |")
    notim = [r["folder"] for r in rows if r["median_s"] == ""]
    md += ["", "No timing at all: " + (", ".join(notim) or "none"), "",
           "Caveats: t is cumulative wall seconds per process; deltas are used and the first item after a reset is skipped (includes set-up). 'from summary' rows divide total seconds by rounds (includes shell / fold stages, so overstated). Energy rates use the same intervals as the timed deltas; pull energies are not a convergence measure (the load changes every step). Rates for relaxations depend heavily on stage; compare the near-final column (rounds with E within 5 % of the run's last E). Hardware read from kaggle.json 'gpu'; all Kaggle runs were CPU unless flagged. Sizes taken from folder names; per-run n_vertices are in the CSV. Wall times mix different Kaggle CPU hosts and slot loads."]
    open(os.path.join(OUT, "cpu_baselines.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md)); print(len(rows), "runs")
main()
