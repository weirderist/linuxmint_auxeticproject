import base64, gzip, hashlib, json, logging, math, os, re, shutil, signal, subprocess, sys, threading, time
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse
from fastapi.middleware.gzip import GZipMiddleware
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

app = FastAPI()
app.add_middleware(GZipMiddleware, minimum_size=1000)
@app.exception_handler(RequestValidationError)
async def _plain_422(request, e):          # a judge read raw JSON ([{"type":"greater_than","loc":...) when a box was empty
    return JSONResponse({"detail": "; ".join("%s: %s" % (str(x["loc"][-1]).upper(), x["msg"].lower()) for x in e.errors())}, 422)
HERE = Path(__file__).parent
RESULTS = HERE / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
SCRIPTS = HERE.parent / "scripts"
ID_RE = re.compile(r"^[0-9A-Za-z_-]{1,64}$")
RUNNING = ("loaded", "armed", "released", "relaxing")      # every state a live job can be in; "loaded" and "armed" last only while the tile / shell stages run
STAGE_FILE = "job_stage.json"
CKPT_FILES = ("checkpoint.npz", "checkpoint.prev.npz", "checkpoint.json")          # .prev: the fallback checkpoint of relax_job (task 12)
PRESET_FILE = HERE / "presets.json"
JOBS = {}                                    # result id -> subprocess.Popen (one at a time)

# Sourced inputs offered to the form. Everything else the solver needs (mu) is entered by the user.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts' / 'yarn_model')); import yarn_defaults as YD          # the one set of standard settings (2026-11-28)
import sim_suite                             # munden_only and singal_pattern: the same judgement as the pulls (no solver import)
CONFIG = {
    "yarn_E_MPa": 500.0,          # overridden below by yarn_defaults.STANDARD["E"] (1900 MPa since S10b 22 Dec); see yarn_E_source
    "yarn_E_source": "S10b 22 Dec 2026: 1900 MPa = 13.0 cN/tex (minimum of IS 834:2006 Table 1, carded single hosiery yarn) at the 6.25 % breaking strain of Ne 10 cotton ring yarn (Nagarajan & Ramachandran 2018), yarn_defaults.axial_modulus(); EI unchanged (bending share 0.0158). BEFORE: 2026-12-11 (K: the fold and the stretch test use the same stiffness): E = yarn_defaults.axial_modulus() = 1122.5 MPa on Peirce's section, so that the yarn breaks at its measured load: 8.60 cN/tex (Nagarajan & Ramachandran 2018, Ne 10 carded cotton ring yarn, 10.69 cN/tex, x Assefa & Govindan 2024 twist-factor ratio 3.2/4.4 = 0.804) at the breaking strain 7 % (Xiong et al. 2026 Fig. 7a); a secant modulus (straight line to the break assumed). Bending share rescaled so EI is unchanged (0.06 at 500 MPa -> 0.0267). EARLIER: 500 MPa = EA 26.9 N on the Peirce area of Ne 12 (R 0.1309 mm). Derived, not measured: Xiong et al. 2026, Materials 19, 560, cotton ring-spun yarns ASTM D2256, Fig. 8b p. 9 and Table 1 p. 4: 36.9 tex (the count nearest to Ne 12 = 49.2 tex) has E 594 MPa on its SEM diameter 0.208 mm, i.e. EA 20.2 N = 0.547 N/tex, scaled to 49.2 tex. Xiong range for 14.8-36.9 tex: 0.55-0.96 N/tex, i.e. 500-880 MPa here. Replace by a measured EA (--ea) from K's tensile test (task 17). Previous default: Kharkova, Kononova, Krasnikovs, Eiduks, Machanovskis, Dzelzitis (2011), 'Elastic properties of cotton fabric based "
                     "polymer composites', Engineering for Rural Development, Jelgava, 26-27 May 2011: experimentally obtained cotton yarn "
                     "elastic modulus 3.7 GPa (yarn tension tests; yarn modelled as a homogeneous elastic rod).",
    "tension_cN": 10.0,
    "tension_source": "Input yarn tensions of 10, 20 and 30 cN were used for cotton, polyester and polyamide threads on a circular knitting machine with passive "
                      "yarn feeding (Control of the stability circular knitting process with passive yarn feeding, Mechanika, Kaunas University of Technology). "
                      "Experimental settings in that study, not a certified standard; the lowest is offered as the default.",
    "straight": 0.0,                         # straightening factor, 0 = off. No sourced value: a modelling factor.
    "ramp": 0, "ramp_iter": 200,             # growth stages for runs without the shell (0 = off), L-BFGS iterations per stage. Numerical choices, not sourced.
    "seed_stitch": 0.0,                      # out-of-plane seed by stitch type, x R (0 = off). A modelling choice.
    "stall_tol": 1e-6,                       # early stop on a stalled outer loop (0 = off). Numerical choice; a run stopped this way is reported as settled with the reason in state.json.
    "kc_ratio": 30.0,                        # contact stiffness as a multiple of EA/R. Numerical choice, tested on one fabric only.
    "perturb": 0.02, "outer": 40, "maxiter": 300,
    "shell_w": 1.0,                          # hold on the shell fold, x EA/R per vertex. Numerical choice, not tested on the real solver.
}
CONFIG.update(twist_mult=YD.TWIST_MULT, mu=YD.STANDARD['mu'], yarn_E_MPa=YD.STANDARD["E"], bend_scale=YD.STANDARD["bend_scale"], kc_ratio=YD.STANDARD['kc_ratio'], perturb=YD.STANDARD['perturb'], outer=YD.STANDARD['outer'], maxiter=YD.STANDARD['maxiter'],
              yarn_tenacity=YD.YARN_TENACITY, break_strain_pct=100*YD.BREAK_STRAIN,
              stall_tol=YD.STANDARD['stall_tol'], tension_cN=YD.STANDARD['tension_cN'], ref_scale=YD.STANDARD['ref_scale'])          # one source: scripts/yarn_model/yarn_defaults.py

def _orphan(d):
    """The job recorded in d/job.json if that process is still alive although this web service did not start it (the service was restarted while the job ran:
    KillMode=process and start_new_session keep the job alive, but JOBS lives in memory only). Same test as the campaign runner: pid, boot id and start ticks (2026-11-26)."""
    j = _read_json(Path(d) / "job.json") or {}
    if not j.get("pid") or not j.get("start_ticks"): return None
    try: return j if campaign_api._cm().alive(j) else None
    except Exception: return None

def _alive(rid):
    p = JOBS.get(rid)
    if p is not None: return p.poll() is None
    return _orphan(RESULTS / rid) is not None

def _any_running():
    if any(p.poll() is None for p in JOBS.values()): return True
    try: return any(_orphan(j.parent) for j in RESULTS.glob("*/job.json") if j.parent.name not in JOBS)
    except OSError: return False

sys.path.insert(0, str(HERE.parent / "scripts" / "campaigns"))
sys.path.insert(0, str(HERE)); import campaign_api          # Campaigns page and its API (webui/campaign_api.py)
campaign_api.setup(app, _any_running)
import shellsim                                              # single shell runs from the Simulator page (webui/shellsim.py, 2026-11-28)
shellsim.setup(app, campaign_api, _any_running)
import runview                                              # read-only run viewer: path-safe run lookup, loop / strain colours, tube on demand (webui/runview.py)
runview.setup(app, RESULTS)

def _no_fold(d, what):
    """Folders written by shell_fold.py (command line) must not be re-simulated or resumed here: that deletes their result files. A fold made by this page (suite.json: Simulate, earlier Short simulate
    since 2026-12-08) is the page's own and may be simulated again (the old run is moved to history/ first)."""
    if (d / "fold_source.json").exists() and not (d / "suite.json").exists(): raise HTTPException(409, "this is a shell-fold run made from the command line: %s would destroy its results" % what)

def _heavy_job():
    """Campaign runners AND any solver process started outside this page (for example a command-line shell fold)."""
    why = campaign_api.runner_busy()
    if why: return why
    import campaign
    why = campaign.busy_reason()
    return "another solver job is running on this PC (%s): wait for it to finish" % why if why else ""

def _read_json(path):
    try:
        return json.loads(path.read_text(), parse_constant=lambda c: None)      # Infinity / NaN (e.g. min axis distance of a loop with no neighbours) -> null; JSON responses reject them and /state returned 500
    except Exception:
        return None

def _sim_summary(d, matrix=None):
    s = _read_json(d / "state.json")
    if not s:
        return None
    st = s.get("state")
    if st in RUNNING and not _alive(d.name):
        st = "fold" if (d / "fold_source.json").exists() else "interrupted"          # interrupted: the job process is gone but never reached a final state
    failures = ((s.get("summary") or {}).get("checks") or {}).get("failures") or []; note = ""
    if st == "failed" and sim_suite.singal_pattern(matrix or []) != "stockinette" and sim_suite.munden_only(d):          # S10 22 Dec: settled and intact, only the plain-jersey spacing yardstick is missed: a judge read "not settled"
        st, note, failures = "settled", "; ".join(str(f).split(", beyond")[0] for f in failures) + ". The 10 % band (Munden, Spencer p. 281) is measured on plain jersey: a comparison for this pattern, not a failure", []
    t = next((p for p in (d / "relaxed_tube.bin", d / "relaxed_tube.obj") if p.exists()), None)      # the .bin is the one the viewer reads; the text OBJ is optional
    return {"state": st, "failures": failures, "note": note, "has_relaxed": t is not None and (d / "relaxed_axis.csv").exists(),
            "relaxed_at": int(t.stat().st_mtime) if t is not None else 0}

def _matrix_text(m):
    M = m.get("matrix")
    return ("%d x %d stitches per unit" % (len(M[0]), len(M))) if M and M[0] else ""

@app.get("/api/config")
def config():
    return CONFIG

PATTERN = {"stockinette": "Plain jersey", "garter": "Garter", "rib": "1 x 1 rib", "seed": "Seed stitch"}
def _fabric_name(m):
    """meta.json name; a shell fold carries only its shell folder's name ("shell target of shellrun" for every Kaggle fold), so the fabric itself is described instead (display only, nothing is written)."""
    name = m.get("name") or m.get("label", ""); M, st = m.get("matrix"), m.get("structure") or {}
    if m.get("renamed") or not str(name).startswith("shell target of ") or not (M and M[0]): return name
    t = m.get("tiles") or 1; val = [(k, st.get(q) or m.get(q)) for k, q in (("Ne", "ne"), ("CPI", "cpi"), ("WPI", "wpi"))]
    return "%s, %d x %d stitches%s" % (PATTERN.get(sim_suite.singal_pattern(M), "Knit / purl pattern"), len(M[0]) * t, len(M) * t, "".join(", %s %g" % (k, v) for k, v in val if v))

def _physics(d):
    """Yarn values a fold ran with (fold_summary.json) and whether they are the production values of today's form; None = not recorded."""
    s = (_read_json(d / "fold_summary.json") or {}).get("settings") or {}; now = SimBody()
    if s.get("E") is None or s.get("mu") is None: return None
    v = {k: s.get(k) or 0.0 for k in ("E", "mu", "ref_scale")}
    return dict(v, current=all(abs(x - getattr(now, k)) <= (0.05 if k == "E" else 1e-3) * max(1.0, getattr(now, k)) for k, x in v.items()))          # E: 5 %: the relaxed yarn is strained by about 0.01 % and a pull sets its own E, so the folds of 22 Dec (E 1973, now 1900) are production folds

LEDGER = HERE.parent / "docs" / "run_verdicts.csv"
_LEDGER = {}          # what _ledger() returned last, and for which file times
FOLD_RE = re.compile(r"t-(.+?)(-b[cw])?-m(\d+)(?:-c)*"); PULL_RE = re.compile(r"pb-(.+?)-(wale|course)(?:-b[cw])?-m(\d+)(?:-r(\d+))?(?:-c)*"); BX_RE = re.compile(r"bx-(.+?)-m(\d+)-strip\d+-x-h")          # -x-h: the folder with the judged Biaxial Test (biaxial_strips.py)
REPORT = {"wale": "report_summary.json", "course": "report_summary.json", "biaxial": "biaxial_strips.json"}          # the file that a judged pull has
def _ledger():
    """The project's judged runs, by the rule of final_tables.py (docs/run_verdicts.csv, the LAST matching pattern wins): {fabric folder: dict(pulls, state, folds)} for the newest KEEP relaxation of every
    fabric (t-<fabric>-m<N>, no flat ends). pulls = {direction: folder of its final (KEEP) pull}, also when that pull was made from the flat-ended relaxation of the fabric (-bc / -bw); state = {direction: uses of
    its pull folders}; folds = every relaxation of the fabric. {} without the file: the page then works from the folders alone. (S11 23 Dec: jersey and garter stood twice in the list, each with one of its two pulls)"""
    key = (str(RESULTS), _mtime(LEDGER), _mtime(RESULTS))
    if _LEDGER.get("key") == key: return _LEDGER["out"]
    import csv, fnmatch
    try:
        with open(LEDGER, encoding="utf8", newline="") as fh: V = [(r["pattern"], r["use"]) for r in csv.DictReader(fh)][::-1]
    except (OSError, csv.Error, KeyError, UnicodeDecodeError): V = []
    use = lambda n: next((u for q, u in V if fnmatch.fnmatch(n, q)), ""); names = os.listdir(RESULTS) if V else []; out, folds = {}, {}
    F = [(m, use(m[0])) for m in map(FOLD_RE.fullmatch, names) if m]; P = [(m, use(m[0])) for m in map(PULL_RE.fullmatch, names) if m]
    for m, u in F:
        if u == "KEEP" and not m[2] and int(m[3]) >= folds.get(m[1], (0,))[0]: folds[m[1]] = (int(m[3]), m[0])
    for k, (n, name) in folds.items():
        mine = [(m, u) for m, u in P if m[1] == k and int(m[3]) >= n]          # a pull of an older relaxation is not this fabric's result
        keep = sorted((m[2], int(m[3]), int(m[4] or 0), m[0]) for m, u in mine if u == "KEEP")          # -r300 (more solver rounds) after the plain run
        out[name] = dict(pulls={dr: q for dr, _, _, q in keep} | {"biaxial": b[0] for b in map(BX_RE.fullmatch, names) if b and b[1] == k and int(b[2]) >= n and use(b[0]) == "KEEP"}, state={dr: {m[0]: u for m, u in mine if m[2] == dr} for dr in ("wale", "course")}, folds=sorted(m[0] for m, u in F if m[1] == k and u != "DEAD"))
    _LEDGER.update(key=key, out=out); return out

def _pull_note(d, dr):
    """One plain line for a project fabric without a result of this pull: why there is none. None = not a project fabric."""
    L = _ledger().get(d.name)
    if not L: return None
    U = L["state"][dr]; ref = any((_read_json(RESULTS / q / "stretch_summary.json") or {}).get("refused") for q in U); open_ = set(U.values()) & {"RUNNING", "READY"}
    if not U: return "no %s pull was made for this fabric." % dr
    if "KEEP" in U.values(): return "finished, but its report is not written yet."
    if ref: return "the clamps would overlap on this curled piece, so " + ("the pull is being repeated from a piece relaxed with its ends held flat; no result yet." if open_ or any("-b%s-" % dr[0] in f for f in L["folds"]) else "it could not be pulled.")
    return "still being computed; no result yet." if open_ else "computed, but the run was judged not usable, so no result is shown."

def _pull_dir(d, dr):
    """Folder with the saved result of one test: strain/<dr>/ made by this page, else the fabric's final pull in the ledger, else strain/<dr>/ (a linked copy), or the folder itself when it IS that test's run (pb-..., bx-... fetched from Kaggle)."""
    p = d / "strain" / dr; q = (_ledger().get(d.name) or {}).get("pulls", {}).get(dr)
    if q and (RESULTS / q / REPORT[dr]).is_file() and ((p / "SOURCE_PULL.txt").is_file() or not (p / REPORT[dr]).is_file()): return RESULTS / q          # a new pull made here replaces it once it has a report
    own = (d / "biaxial_summary.json").is_file() if dr == "biaxial" else (_read_json(d / "stretch_summary.json") or {}).get("direction") == dr
    return d if own and not p.is_dir() else p

_ROWS = {}          # folder -> (file times, list row). Every open page polls the list every 5 s; reading ~1300 JSON files took 1.5 s each time (22 Dec)
ROW_FILES = ("meta.json", "state.json", "job.json", "fold_summary.json", "fold_source.json", "stretch_summary.json", "biaxial_summary.json", "kaggle.json", "relaxed_axis.csv", "relaxed_tube.bin", "relaxed_tube.obj",
             "strain/wale/report_summary.json", "strain/course/report_summary.json", "strain/biaxial/biaxial_strips.json")

def _mtime(p):
    try: return os.stat(p).st_mtime_ns
    except OSError: return 0

LIBRARY = HERE / "library.json"
def _library():
    """({folder: (place, title)}, own_since): the example of every pattern that the page shows (webui/library.json). ({}, "") without the file or when none of its folders is here: then everything is listed."""
    j = _read_json(LIBRARY) or {}; out = {}
    for f in j.get("fabrics", []):
        run = next((r for r in f["runs"] if (RESULTS / r / "relaxed_axis.csv").is_file()), None)
        if run: out[run] = (len(out), f["title"])
    return out, str(j.get("own_since", "")) if out else ""

@app.get("/api/results")
def list_results(all: bool = False):
    out = []; L = _ledger(); lib, since = _library()
    for d in sorted((p for p in RESULTS.iterdir() if p.is_dir() and not p.name.startswith(".")),
                    key=lambda p: p.name, reverse=True):
        if lib and not all and d.name not in lib and not (re.match(r"\d{8}-\d{6}", d.name) and d.name[:8] >= since): continue          # K 24 Dec 2026: one example per pattern, and the models built here from then on; the rest stays on disk (?all=1)
        base = str(d) + os.sep; stamp = tuple(_mtime(base + f) for f in ROW_FILES) + (bool(L), str(L.get(d.name)), lib.get(d.name))
        if _ROWS.get(base, (None,))[0] == stamp: out.append(_ROWS[base][1]); continue
        m = _read_json(d / "meta.json")
        if m is None:
            continue                         # no meta.json yet = still being written
        st = m.get("structure") or {}
        name = _fabric_name(m)
        ss = _read_json(d / "stretch_summary.json")
        if ss is not None and not m.get("renamed"):          # stretch folders carry the fold's meta.json name; show what they are (K could not find them, 2026-12-12)
            name = "Stretch test to break (%s pull): %s" % (ss.get("direction", "?"), d.name)
        elif (d / "biaxial_summary.json").is_file() and not m.get("renamed"):
            name = "Biaxial test: %s" % d.name
        elif ss is None and not m.get("renamed") and any(j.get("script") == "stretch" for j in (_read_json(d / "kaggle.json") or {}).get("jobs", [])):
            name = "Stretch test sent to Kaggle (input copy; results in %s-s1, -s2 ...): %s" % (d.name, d.name)          # was shown with the fold's name
        row = {"id": d.name, "created": m.get("created"), "name": name, "library": lib.get(d.name, (None,))[0], "title": lib.get(d.name, (None, None))[1],
                    "label": m.get("label", ""), "units": st.get("units", ""), "R": m.get("R"), "tpi": st.get("tpi"), "diameter_model": st.get("diameter_model", "peirce"),
                    "info": ["Name: %s" % name, "Id: %s" % d.name] + [x for x in m.get("info") or [] if not str(x).startswith(("Name: ", "Id: "))], "settings": m.get("settings", {}), "report": m.get("report", ""),
                    "matrix_text": _matrix_text(m), "n_sims": len(m.get("simulations") or []), "sim": _sim_summary(d, m.get("matrix")), "physics": _physics(d),
                    "final": d.name in L if L and not re.match(r"\d{8}-\d{6}", d.name) else None,          # project run: is it a final fabric? None = a model built on this page
                    "tests": [dr for dr, f in REPORT.items() if (d / "strain" / dr / f).is_file() or d.name in L and (_pull_dir(d, dr) / f).is_file()]}
        if (row["sim"] or {}).get("state") not in RUNNING + ("fold", "interrupted") or not (d.name in JOBS or (d / "job.json").exists()): _ROWS[base] = (stamp, row)          # with a job on record these states depend on a live process, not only on the files
        out.append(row)
    return out

def _file(rid, pattern, media, variant="baseline"):
    if variant not in ("baseline", "relaxed"):
        raise HTTPException(404)
    hits = sorted(h for h in runview.view_dir(rid).glob(pattern) if h.name.startswith("relaxed_") == (variant == "relaxed") and ".view." not in h.name)
    if not hits:
        raise HTTPException(404)
    return FileResponse(hits[0], media_type=media)

_TUBE_LOCK = threading.Lock()          # two first-time /mesh requests (two tabs) built the same fab_tmp.obj at once (2026-11-26)

def _ensure_relaxed_tube(d):
    """A relaxed_tube.bin cut short (power cut while relax_job wrote it, before the 2026-11-26 atomic write) is rebuilt from relaxed_axis.csv instead of being served for good."""
    b, ax = d / "relaxed_tube.bin", d / "relaxed_axis.csv"
    if not b.exists() or runview.kmsh_ok(b) or not ax.exists(): return
    meta = _read_json(d / "meta.json") or {}
    if not meta.get("R"): return
    import numpy as np
    if str(SCRIPTS / "yarn_model") not in sys.path: sys.path.insert(0, str(SCRIPTS / "yarn_model"))
    from build_knit import write_obj
    with _TUBE_LOCK:
        if runview.kmsh_ok(b): return
        A = np.loadtxt(ax, delimiter=",", skiprows=1)
        write_obj(str(d / "relaxed_tube.obj"), [A[A[:, 0] == c][:, 1:] for c in np.unique(A[:, 0])], meta["R"], 8, "relaxed state of %s (rebuilt: the saved mesh was incomplete)" % d.name)

def _ensure_baseline_tube(d):
    """Results built with build_knit --no-tube have no baseline tube mesh. Build it once from fab_axis.csv (same tube writer as the pipeline, 8 sides) and cache it as fab_tube.obj."""
    if any(h for h in list(d.glob("*_tube.obj")) + list(d.glob("*_tube.bin")) if not h.name.startswith("relaxed_") and (h.suffix != ".bin" or runview.kmsh_ok(h))):
        return
    with _TUBE_LOCK: _build_baseline_tube(d)

def _build_baseline_tube(d):
    if any(h for h in d.glob("fab_tube.bin") if runview.kmsh_ok(h)): return          # built by another request while this one waited
    meta, ax = _read_json(d / "meta.json") or {}, d / "fab_axis.csv"
    if not meta.get("R") or not ax.exists():
        raise HTTPException(404, "no baseline mesh and no fab_axis.csv to build one from")
    import numpy as np
    if str(SCRIPTS / "yarn_model") not in sys.path:
        sys.path.insert(0, str(SCRIPTS / "yarn_model"))
    from build_knit import write_obj
    A = np.loadtxt(ax, delimiter=",", skiprows=1)
    lines = [A[A[:, 0] == c][:, 1:] for c in np.unique(A[:, 0])]
    tmp = d / ("fab_tmp_%d.obj" % os.getpid())
    write_obj(str(tmp), lines, meta["R"], 8, "baseline tube of %s" % d.name, obj_max=0)          # the binary mesh only (what the viewer reads): the text copy took 1.8 s of the 4 s of a first view; /tube makes it from the .bin
    os.replace(tmp.with_suffix(".bin"), d / "fab_tube.bin")

def _bin_to_obj_lines(binp):
    """Stream a KMSH binary mesh as OBJ text, 100000 vertices at a time (large meshes never sit in memory as text)."""
    import numpy as np
    with open(binp, "rb") as f:
        head = f.read(16); nv, nf = (int(x) for x in np.frombuffer(head[8:16], "<u4"))
        V = np.fromfile(f, "<f4", nv * 3).reshape(-1, 3); F = np.fromfile(f, "<u4", nf * 3).reshape(-1, 3) + 1
    yield "# %s (from the binary mesh)\n" % binp.name
    for a in range(0, nv, 100000):
        yield "".join("v %.5f %.5f %.5f\n" % tuple(r) for r in V[a:a + 100000])
    for a in range(0, nf, 100000):
        yield "".join("f %d %d %d\n" % tuple(r) for r in F[a:a + 100000])

@app.get("/api/results/{rid}/tube")
def tube(rid: str, v: str = "baseline"):
    """OBJ text of the tube. Large meshes have no stored OBJ; it is streamed from the .bin on request (the web viewer itself uses /mesh)."""
    if v not in ("baseline", "relaxed"):
        raise HTTPException(404)
    d = runview.view_dir(rid); rel = (v == "relaxed")
    if runview.is_run(rid):
        d = runview.ensure_tube(rid, d, rel)            # a campaign run: its own relaxed_tube.bin, anything else generated into campaigns/<name>/cache/<id>/
    elif v == "baseline" and d.is_dir():
        _ensure_baseline_tube(d)
    objs = sorted(h for h in d.glob("*_tube.obj") if h.name.startswith("relaxed_") == rel)
    if objs:
        return FileResponse(objs[0], media_type="text/plain")
    bins = sorted(h for h in d.glob("*_tube.bin") if h.name.startswith("relaxed_") == rel)
    if not bins:
        raise HTTPException(404)
    return StreamingResponse(_bin_to_obj_lines(bins[0]), media_type="text/plain")

@app.get("/api/results/{rid}/axis")
def axis(rid: str, v: str = "baseline", view: int = 0):
    """Axis CSV. view=1: a thinned copy for drawing (cached as <name>.view.csv): the files are sampled about 0.2 R apart, which a line drawing does not need."""
    if not view:
        return _file(rid, "*_axis.csv", "text/plain", v)
    if v not in ("baseline", "relaxed"):
        raise HTTPException(404)
    d = runview.view_dir(rid)
    hits = sorted(h for h in d.glob("*_axis.csv") if h.name.startswith("relaxed_") == (v == "relaxed") and not h.name.endswith(".view.csv"))
    if not hits:
        raise HTTPException(404)
    src = hits[0]; out = (runview.cache_dir(rid) if runview.is_run(rid) else src.parent) / (src.stem + ".view.csv")      # a run folder is never written to
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        import numpy as np
        if str(SCRIPTS / "yarn_model") not in sys.path:
            sys.path.insert(0, str(SCRIPTS / "yarn_model"))
        from build_knit import decimate_curve
        R = (_read_json(d / "meta.json") or {}).get("R") or 1.0
        A = np.loadtxt(src, delimiter=",", skiprows=1)
        rows = [np.c_[np.full(len(c), k), c] for k in np.unique(A[:, 0]) for c in [decimate_curve(A[A[:, 0] == k][:, 1:], R, 1.0, 8.0)]]
        tmp = out.with_suffix(".tmp"); np.savetxt(tmp, np.vstack(rows), delimiter=",", header="course,x,y,z", comments="", fmt=["%d", "%.5f", "%.5f", "%.5f"]); os.replace(tmp, out)
    return FileResponse(out, media_type="text/plain")

_COUNTS = {}          # path -> (mtime, rows): the large axis files are counted once per change
def _rows(p):
    try: mt = p.stat().st_mtime
    except OSError: return None
    if _COUNTS.get(p, (None,))[0] != mt:
        with open(p, "rb") as f: n = sum(b.count(b"\n") for b in iter(lambda: f.read(1 << 20), b""))
        _COUNTS[p] = (mt, n - 1)          # minus the header line
    return _COUNTS[p][1]

def _mesh_nv(p):
    with open(p, "rb") as f: return int.from_bytes(f.read(12)[8:12], "little")

@app.get("/api/results/{rid}/counts")
def counts(rid: str):
    """Vertex counts shown on top of the viewer (K 2026-12-06): yarn axis points (what the solver moves) and tube-mesh vertices, baseline and relaxed. null = no such file yet."""
    d = runview.view_dir(rid); out = {}
    for v in ("baseline", "relaxed"):
        rel = v == "relaxed"
        ax = next((h for h in sorted(d.glob("*_axis.csv")) if h.name.startswith("relaxed_") == rel and ".view." not in h.name), None)
        tb = next((h for h in sorted(d.glob("*_tube.bin")) if h.name.startswith("relaxed_") == rel and runview.kmsh_ok(h)), None)
        out[v] = {"axis": _rows(ax) if ax else None, "tube": _mesh_nv(tb) if tb else None}
    q = d / "infinite"; tb = q / "relaxed_tube.bin"
    out["infinite"] = {"axis": _rows(q / "relaxed_axis.csv") if (q / "relaxed_axis.csv").exists() else None, "tube": _mesh_nv(tb) if runview.kmsh_ok(tb) else None}
    return out

# ---------------------------------------------------------------- simulation
class SimBody(BaseModel):
    """Simulate (K 2026-12-09: only the values the fold uses). Each is a yarn property or a run choice; the source of every default is in yarn_defaults.py / SOURCES.md.
    Old presets and job_request.json files carry many more keys (the relax_job form before 2026-12-09): they are ignored."""
    model_config = ConfigDict(allow_inf_nan=False, extra="ignore")          # pydantic v2 accepts inf/nan by default; an Infinity in job_request.json once broke every resume (2026-11-26)
    E: float = Field(YD.STANDARD['E'], gt=0, le=20000, description="yarn axial modulus on Peirce's section, MPa (default 1900 = yarn_defaults.axial_modulus(): 13.0 cN/tex, IS 834:2006 hosiery yarn, at 6.25 %); follows from tenacity and break_strain_pct when one of them is given")
    tenacity: float | None = Field(None, gt=0, le=100, description="optional: yarn breaking strength, cN/tex (None = by count and twist, yarn_defaults.yarn_tenacity, IS 834:2006 Table 1)")
    break_strain_pct: float | None = Field(None, gt=0, le=50, description="optional: yarn breaking strain, % (None = 6.25, Nagarajan & Ramachandran 2018)")
    bend_scale: float = Field(YD.STANDARD['bend_scale'], gt=0, le=1, description="yarn bending stiffness as a share of a solid rod of modulus E (spun yarn: fibres slide)")
    mu: float = Field(YD.STANDARD['mu'], ge=0, le=2, description="yarn-yarn friction coefficient")
    tension_cN: float = Field(YD.STANDARD['tension_cN'], ge=0, le=200, description="feeder tension during knitting, cN")
    ref_scale: float = Field(0.0, ge=0, le=1, description="(production 0 = straight rest yarn, S6 2026-12-17) yarn set: share of the knitted loop shape the yarn keeps as its stress-free shape (0 = straight yarn)")
    fold_to: float = Field(1.0, gt=0, le=1, description="how far along the shell's fold path the yarn is taken (1.0 = full fold, production S6 2026-12-17; smaller UNSOURCED)")
    ref_smooth: float = Field(0.0, ge=0, le=10, description="smoothing of the remembered loop curvature along the yarn, x R (0 = off; shell_fold --ref-smooth; UNSOURCED)")
    bar_ends: str = Field("off", pattern="^(off|wale|course)$", description="rigid bars (K 2026-12-14, Liu 2010 Fig. 5): the end rows across the future pull are held flat at their as-knit width through the fold (shell_fold --bar-ends); course = bars on the course ends for a course pull, as Liu")
    bar_rows: float = Field(1.4, gt=0, le=30, description="rows / columns in each bar (shell_fold --bar-rows; Liu share 1.4 of 24, Anas 4); pull with the same Rows in each jaw and Flat-jaw stages 0")
    where: str = Field("kaggle_cpu", pattern="^(thinkpad|kaggle_cpu|kaggle_gpu)$", description="where it runs (S6 2026-12-17: K runs simulations on Kaggle only): kaggle_cpu (Kaggle CPU, projected Newton pn; default), kaggle_gpu (Kaggle GPU, FIRE) or thinkpad (this PC, not for production)")

    @field_validator("where", mode="before")
    @classmethod
    def _old_where(cls, v):          # saved presets and job_request.json from before 2026-12-05 say server / workstation: both mean "the machine running this page"
        return "thinkpad" if v in ("server", "workstation") else "kaggle_gpu" if v == "kaggle" else v          # 'kaggle' (before 2026-12-13) was the GPU

    @model_validator(mode="after")
    def _modulus(self):          # S10b 22 Dec (K: optional strength): the yarn is linear to its break, so strength and breaking strain fix E; EI is kept unless the bending share is given too
        if (self.tenacity or self.break_strain_pct) and "E" not in self.model_fields_set:
            self.E = YD.axial_modulus(self.tenacity or YD.YARN_TENACITY, self.break_strain_pct / 100 if self.break_strain_pct else YD.BREAK_STRAIN)
            if "bend_scale" not in self.model_fields_set: self.bend_scale = min(YD.BEND_E_MPA / self.E, 1.0)
        return self

    def pull_args(self):
        """the optional yarn strength for the pulls (sim_suite -> stretch_test); nothing when the defaults apply"""
        return (["--yarn-tenacity", repr(self.tenacity)] if self.tenacity else []) + (["--break-strain", repr(self.break_strain_pct / 100)] if self.break_strain_pct else [])

    def fold_args(self):
        """shell_fold arguments for these values (short_fold puts them after its fixed settings, so they win)."""
        return ["--E", repr(self.E), "--bend-scale", repr(self.bend_scale), "--mu", repr(self.mu), "--tension", repr(self.tension_cN), "--ref-scale", repr(self.ref_scale), "--fold-to", repr(self.fold_to)] + (["--ref-smooth", repr(self.ref_smooth)] if self.ref_smooth else []) + (["--bar-ends", self.bar_ends, "--bar-rows", repr(self.bar_rows)] if self.bar_ends != "off" else []) + (["--strain-limit", repr(self.break_strain_pct / 100), "--stage-strain-max", repr(self.break_strain_pct / 100)] if self.break_strain_pct else [])

class TileBody(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    E: float = Field(gt=0); kc_ratio: float = Field(30.0, gt=0, le=10000)
    ref_scale: float = Field(0.5, ge=0, le=1, description="initial rest curvature = ref_scale x baseline loop curvature")
    reset: float = Field(0.0, ge=0, le=1, description="fraction of the way the rest shape moves to the current state per reset (Sperl et al. 7.2)")
    rounds: int = Field(3, ge=1, le=12); maxiter: int = Field(1500, ge=50, le=6000)
    perturb: float = Field(0.02, ge=0, le=0.2); delta: float = Field(0.05, gt=0, le=0.5)
    strain: str = Field("0.05,0.1,0.2", pattern=r"^[0-9.]+(,[0-9.]+){0,7}$")
    do: str = Field("rest,curl,poisson", pattern=r"^(rest|curl|poisson)(,(rest|curl|poisson))*$")

def _folder(rid):
    if runview.is_run(rid):
        raise HTTPException(403, "campaign runs are read-only in the viewer: simulate, rename, delete, resume and cancel are not available for them")
    if not ID_RE.match(rid) or not (RESULTS / rid / "meta.json").exists():
        raise HTTPException(404, "unknown result")
    return RESULTS / rid

def _law_points(s):
    """'strain:cN,...' -> [(strain, N)]; ValueError unless both columns are positive and strictly increasing (same rule as relax_state.build_law)."""
    p = [(float(a), 0.01*float(c)) for a, c in (t.split(':') for t in s.split(','))]
    if p[0][0] <= 0 or p[0][1] <= 0 or any(q[0] <= o[0] or q[1] <= o[1] for o, q in zip(p, p[1:])): raise ValueError('strain and force must be positive and strictly increasing')
    return p

def _fold_cmd(d, b, sd, ne):
    """The finite piece: a shell run of the model's pattern into sd, then the yarn fold into the model folder d (scripts/shell_derived_target/short_fold.py)."""
    cmd = [sys.executable, "-u", str(SCRIPTS / "shell_derived_target" / "short_fold.py"), "--settings", str(sd / "settings.json"), "--shell-out", str(sd), "--out", str(d), "--ne", repr(float(ne)),
           "--in-model", "--fold-args", " ".join(b.fold_args())]
    return cmd + {"kaggle_gpu": ["--kaggle"], "kaggle_cpu": ["--kaggle-cpu"]}.get(b.where, [])

SUITE = SCRIPTS / "yarn_model" / "sim_suite.py"
def _suite_cmd(d, finite_cmd, b):
    """Every Simulate press runs the suite (K 2026-12-08; endless repeat dropped 2026-12-12, task 77): the finite piece (finite_cmd), then the stretch test to break, wale and course (sim_suite.py),
    all three with the same yarn values."""
    return [sys.executable, "-u", str(SUITE), "--folder", str(d), "--finite", json.dumps(finite_cmd), "--ref-scale", repr(b.ref_scale), "--E", repr(b.E), "--mu", repr(b.mu), "--bend-scale", repr(b.bend_scale), "--only", "finite"]          # K 2026-12-13: Simulate = the fold; the pulls are the 'Induce force to break' button

RUN_OUTPUTS = ("relaxed_*", "state.json", "job.json", "job.log", STAGE_FILE, "shell.npz", "shell_path.npz", "diagnostics.csv", "kaggle.json", "fold_*", "suite.json", "infinite", "strain") + CKPT_FILES
def _archive_previous(d):
    """Move the previous run's outputs into history/<time>/ before a new run (never next to a new one, and never deleted: K's rule). Returns the archive folder or None."""
    old = sorted({p for pat in RUN_OUTPUTS for p in d.glob(pat)})
    if not old: return None
    h = d / "history" / time.strftime("%Y%m%d-%H%M%S"); k = 1
    while h.exists(): h = h.with_name(h.name.split("_")[0] + "_%d" % k); k += 1
    h.mkdir(parents=True)
    for p in old: shutil.move(str(p), str(h / p.name))
    return h

def _boot_id():
    return campaign_api._cm().boot_id()          # Linux /proc boot id (as before) or the Windows last boot time (platform_compat, 2026-11-27)

_START = threading.Lock()
def _one_start(fn):
    """Simulate, Resume and Tile check 'nothing is running' and then start a job; FastAPI runs these handlers in a thread pool, so two requests (two tabs) could both pass the check.
    The lock makes check and start one step (2026-11-26)."""
    import functools
    @functools.wraps(fn)
    def wrapped(*a, **kw):
        with _START: return fn(*a, **kw)
    return wrapped

def _launch(rid, d, cmd, resume=False):
    log = open(d / "job.log", "a" if resume else "w")
    job = {"started": time.time(), "boot_id": _boot_id(), "pull": cmd[cmd.index("--directions") + 1] if "--directions" in cmd else ""}          # pull: the directions of a Uniaxial / Biaxial Test ("" = a fold): Cancel must not mark the FABRIC cancelled
    (d / "job.json").write_text(json.dumps(job))          # before the job starts, so it can always read it; boot_id as in campaign runner.lock
    if resume:
        if "--job" in cmd: i = cmd.index("--job") + 2; cmd = cmd[:i] + [cmd[i] + " --resume"] + cmd[i + 1:]          # Kaggle: --resume belongs inside the job's relax_job arguments
        else: cmd = cmd + ["--resume"]
    p = JOBS[rid] = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=str(SCRIPTS), **campaign_api._cm().pc.child_group_kwargs())
    try:          # pid and start ticks: a later web service (after a restart) still recognises the job as running (2026-11-26)
        pi = campaign_api._cm().proc_info(p.pid)
        (d / "job.json").write_text(json.dumps(dict(job, pid=p.pid, start_ticks=pi[0] if pi else "")))
    except Exception: pass

@app.post("/api/results/{rid}/simulate")
@_one_start
def simulate(rid: str, b: SimBody):
    """Simulate (K 2026-12-09; replaces the relax_job form and Short simulate): a new shell run of this model's pattern (as New -> Shell), then the yarn fold INTO THIS MODEL'S
    FOLDER with the given yarn values, inside the suite (finite piece, stretch to break). The previous run of this folder is moved to history/ first."""
    d = _folder(rid); meta = _read_json(d / "meta.json") or {}; st = meta.get("structure") or {}
    if _any_running(): raise HTTPException(409, "a simulation is already running")
    busy = _heavy_job() or (shellsim._running() and "a shell run is running")
    if busy: raise HTTPException(409, busy)
    cpi, wpi, ne = (st.get(k) or meta.get(k) for k in ("cpi", "wpi", "ne"))
    if st.get("units") != "mm" or not (meta.get("matrix") and meta.get("tiles") and cpi and wpi and ne):
        raise HTTPException(422, "Simulate needs a model built in mm from Ne, CPI and WPI with its stitch matrix in meta.json")
    if st.get("swap_types"): raise HTTPException(422, "this model was built with the loop types swapped; the shell run is made from the matrix and would not match it")
    try: s, n = shellsim._settings(shellsim.ShellBody(name=(meta.get("name") or rid)[:80], matrix="/".join(" ".join(str(int(v)) for v in r) for r in meta["matrix"]), cpi=cpi, wpi=wpi, tiles=meta["tiles"]))
    except ValidationError as e: raise HTTPException(422, "this model is outside the shell run limits: %s" % "; ".join("%s %s (%s)" % (x["loc"][0], x["msg"].lower(), x.get("input")) for x in e.errors()))
    _no_fold(d, "Simulate"); _fold_size(n)
    sid = time.strftime("%Y%m%d-%H%M%S"); sd = shellsim.DIR / sid
    if sd.exists(): raise HTTPException(409, "pressed twice within a second: try again")
    sd.mkdir(parents=True); _archive_previous(d)
    (sd / "request.json").write_text(json.dumps(dict(name="shell of %s" % (meta.get("name") or rid), created=time.strftime("%Y-%m-%dT%H:%M:%S"), stitches=n, settings=s), indent=1), encoding="utf8")
    (sd / "settings.json").write_text(json.dumps(s), encoding="utf8")
    (d / "job_request.json").write_text(json.dumps(dict(b.model_dump(), shell_dir=str(sd), ne=float(ne))))          # Resume repeats exactly this run
    _preset_write("_last", dict(b.model_dump(), defaults=SimBody().model_dump()))          # stamped with the defaults it was chosen under (see presets_list)
    sl = d / "settings_log.json"; hist = _read_json(sl) or []
    hist.append({"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "settings": b.model_dump()}); sl.write_text(json.dumps(hist, indent=1))
    _launch(rid, d, _suite_cmd(d, _fold_cmd(d, b, sd, ne), b))
    return {"started": rid, "shell": sid, "stitches": n}

class StretchBody(BaseModel):
    """Uniaxial Test (K 2026-12-13, renamed S8 19 Dec; was 'Induce force to break'): the stretch test of the relaxed fold to the first yarn break, per direction, where the user chooses."""
    model_config = ConfigDict(allow_inf_nan=False, extra="ignore")
    where: str = Field("kaggle_cpu", pattern="^(thinkpad|kaggle_cpu|kaggle_gpu)$")          # S6 2026-12-17: Kaggle only
    directions: str = Field("wale,course", pattern="^(biaxial|(wale|course)(,(wale|course))?)$")          # K S8 19 Dec: 'biaxial' alone = the Biaxial Test (clip test, stretch_test --direction biaxial)
    clamp_flat: int = Field(0, ge=0, le=40, description="flat jaws: stages that press the clamped rows flat (stretch_test --clamp-flat; 0 = clamps held as folded)")          # K S8 19 Dec: default 0 = clamps held as folded, the production pull judged against Singal 2024 (REPORT_NOTES 6.63); 10 presses the ends flat
    probe_every: int = Field(0, ge=0, le=50, description="tangent probe (incremental nu_t and stiffness, with / without friction) at step 0 and every N-th step (stretch_test --probe-every; 0 = off)")
    grip: float = Field(1.0, ge=0.5, le=30.0, description="rows (wale pull) or columns (course pull) held in each jaw (stretch_test --grip); Liu 2010 1.4, Anas 2022 4 on a 24-row piece (REPORT_NOTES 6.24)")

@app.post("/api/results/{rid}/stretch")
@_one_start
def stretch(rid: str, b: StretchBody):
    """The pulls of a finished fold, to the first yarn break (sim_suite.py --only strain): a finished earlier test is moved to history/ first, an unfinished one continues."""
    d = _folder(rid)
    if _any_running(): raise HTTPException(409, "a simulation is already running")
    busy = _heavy_job() or (shellsim._running() and "a shell run is running")
    if busy: raise HTTPException(409, busy)
    if not (d / "relaxed_axis.csv").exists(): raise HTTPException(422, "no folded fabric yet: press Simulate first")
    jr = _read_json(d / "job_request.json") or {}
    if not jr:          # review 2026-12-13: a fold made outside the page (command line, Kaggle push) has no job_request.json: take the yarn values it was folded with
        fs = (_read_json(d / "fold_summary.json") or {}).get("settings") or {}; jr = {k: fs[k] for k in ("E", "mu", "ref_scale") if fs.get(k) is not None}
        bs = ((_read_json(d / "fold_source.json") or {}).get("args") or {}).get("bend_scale")          # S10: EI = bend_scale x E: today's default share with an older fold's E made the yarn 43 % too soft in bending
        if bs is not None: jr["bend_scale"] = bs
    y = SimBody(**{k: v for k, v in jr.items() if k in SimBody.model_fields and k != "where"})
    dirs = b.directions.split(",")
    done = [dr for dr in dirs if (_read_json(d / "strain" / dr / ("biaxial_strips.json" if dr == "biaxial" else "stretch_summary.json")) or {}).get("finished") or dr == "biaxial" and (d / "strain" / dr / "biaxial_summary.json").is_file()]          # S11: a result of the older probe method is moved to history/ too
    if done:
        h = d / "history" / time.strftime("%Y%m%d-%H%M%S") / "strain"; h.mkdir(parents=True, exist_ok=True)
        for dr in done:
            for p in [d / "strain" / dr, d / "strain" / (dr + ".log")]:
                if p.exists(): shutil.move(str(p), str(h / p.name))
    (d / "stretch_request.json").write_text(json.dumps(b.model_dump()))
    cmd = [sys.executable, "-u", str(SUITE), "--folder", str(d), "--only", "strain", "--resume", "--ref-scale", repr(y.ref_scale), "--E", repr(y.E), "--mu", repr(y.mu), "--bend-scale", repr(y.bend_scale),
           "--directions", b.directions, "--clamp-flat", str(b.clamp_flat), "--grip", repr(b.grip), "--probe-every", str(b.probe_every), "--pull-where", {"thinkpad": "local"}.get(b.where, b.where)] + y.pull_args()
    sh = Path(jr.get("shell_dir") or "")          # S10b 22 Dec: a pull refused for overlapping jaws is folded again with flat ends by itself (sim_suite --rescue); needs the shell run of this page's fold
    if jr.get("shell_dir") and y.bar_ends == "off" and (sh / "metrics.json").is_file():
        fb = y.model_copy(update=dict(bar_ends="course", bar_rows=max(b.grip, 2.0), where=b.where)); rc_ = _fold_cmd(d, fb, sh, jr["ne"])
        rc_ = ["{out}" if x == str(d) else x.replace("--bar-ends course", "--bar-ends {dir}") for x in rc_ if x != "--in-model"] + ["--reuse-shell"]
        cmd += ["--rescue", json.dumps(rc_)]
    _launch(rid, d, cmd)
    return {"started": rid, "directions": dirs, "where": b.where, "clamp_flat": b.clamp_flat, "grip": b.grip, "probe_every": b.probe_every}

def _strength_status(d, pd):
    """Where the first yarn broke, as judged by deliverables.py (break_force.csv strength_status: 'jaw break: not a fabric strength ...'); None = not judged. The row is the pull named in SOURCE_PULL.txt, or the
    final pull itself; its table may lie with the flat-ended relaxation of the fabric."""
    import csv
    try: src = (pd / "SOURCE_PULL.txt").read_text().strip()
    except (OSError, UnicodeDecodeError): src = pd.name
    for f in [d] + [RESULTS / n for n in (_ledger().get(d.name) or {}).get("folds", [])]:
        try:
            with open(f / "deliverables" / "break_force.csv", newline="") as fh: s = next((r.get("strength_status") or None for r in csv.DictReader(fh) if r.get("folder") == src), None)
        except (OSError, csv.Error, UnicodeDecodeError): continue
        if s: return s
    return None

def _source_note(pd):
    """One plain line when the pull was made from a relaxed fabric that had missed a check (source_gate.json of stretch_test, S10 22 Dec); None = it passed or was not recorded."""
    g = _read_json(pd / "source_gate.json")
    if not isinstance(g, dict) or g.get("ok") is not False: return None
    why = [re.sub(r", beyond[^;]*", "", str(r).replace("state.json says failed: ", "")) for r in g.get("reasons") or []]
    return "Note: this fabric %s (%s); the pull was %s." % ("missed the spacing check for plain jersey" if why and all("spacing" in x for w in why for x in w.split("; ")) else "failed a check of its relaxation", "; ".join(why) or "no reason recorded",
                                                            "accepted on record" if g.get("accepted") else "not accepted")

TESTED = ((10.0, 22.0, 16.0), (36.91, 34.0, 19.0))          # (Ne, CPI, WPI) of the judged production runs; add a setting only when its runs are judged (docs/run_verdicts.csv)
FINAL_MD = HERE.parent / "docs" / "RESULTS_FINAL.md"          # generated by scripts/tools/final_tables.py
def _final_facts(rid):
    """(row of this fabric in the table 'Relaxed state per pattern' or {}, the score sentence as numbers or None) of docs/RESULTS_FINAL.md, so that the page says what the report says."""
    try: t = FINAL_MD.read_text(encoding="utf8")
    except (OSError, UnicodeDecodeError): return {}, None
    T = [[c.strip() for c in x.strip().strip("|").split("|")] for x in t.splitlines() if x.startswith("|")]; head = next((h for h in T if h[:3] == ["Pattern", "Run", "Converged"]), [])
    m = re.search(r"Score over the (\d+) cells.*?: (\d+) inside the band; RMS difference ([\d.]+).*? scores (\d+) inside the band and an RMS difference of ([\d.]+)", t)
    return next((dict(zip(head, r)) for r in T if len(r) == len(head) and r[1:2] == ["`%s`" % rid]), {}), m and m.groups()

def _trust(d, meta):
    """S10b 22 Dec (K: any setting): plain lines on how far this result can be trusted: [(level, text)], level ok / check / bad. Facts of the run only; the one limit used is the model's own
    (the yarn's stiff core); 10 % around a tested setting and the 5 % jaw zone are UNSOURCED judgements. Never raises."""
    out = []; add = lambda lv, t: out.append([lv, t]); st = meta.get("structure") or {}
    try:
        gap, core = meta.get("min_axis_distance_over_2R"), st.get("core_over_R")
        if gap is not None and core and gap < core: add("bad", "Too dense for this yarn: at this CPI and WPI the loops start %.0f %% of a yarn thickness apart, and the yarn cannot be pressed below %.0f %%. Use a finer yarn or lower CPI / WPI." % (100 * gap, 100 * core))
        s = [meta.get("ne") or st.get("ne"), meta.get("cpi") or st.get("cpi"), meta.get("wpi") or st.get("wpi")]
        if None not in s:
            if any(all(abs(a / b - 1) <= 0.1 for a, b in zip(s, t)) for t in TESTED): add("ok", "Yarn count, CPI and WPI are within 10 % of a setting that was tested.")
            else: add("check", "Untested setting: the checked runs used " + " and ".join("Ne %g, %g CPI, %g WPI" % t for t in TESTED) + ".")
        if s[0] and st.get("tpi") and not 3.15 <= st["tpi"] / s[0] ** 0.5 <= 4.45: add("check", "Twist multiplier %.1f: the effect of twist on yarn strength was measured only from 3.2 to 4.4, so the force at break is extrapolated." % (st["tpi"] / s[0] ** 0.5))
        n = (meta.get("courses") or 0) * (meta.get("stitches_per_course") or 0); folded = (d / "relaxed_axis.csv").exists()
        if n > 300 and not folded: add("check", "%d stitches: the relaxation takes many hours (576 stitches took 7 to 13 h, 144 stitches under 1 h)." % n)
        if folded:
            fs = _read_json(d / "fold_summary.json") or {}; u = ((fs.get("unravel") or {}).get("strict") or {}).get("mean")
            if fs.get("state"): add("ok" if fs["state"] == "settled" else "bad", "The relaxed shape came to rest." if fs["state"] == "settled" else "The relaxation stopped before the fabric came to rest.")
            if u is not None and u > 1: add("bad", "The fabric unravelled at its cut sides (%.1f loops on average)." % u)
        from final_tables import references          # scripts/tools (on the path since runview): published values and the project's own bands
        ref, pat, shown = references(), sim_suite.singal_pattern(meta.get("matrix") or []), 0; far = lambda x, y, lim: ("ok", "agrees within %g" % lim) if abs(x - y) <= lim else ("bad", "does not agree (limit %g)" % lim)
        area, score = _final_facts(d.name)
        try: a, b = float(area["A/L\u00b2 over jersey"]), float(area["Singal et al., cotton"])
        except (KeyError, ValueError): a = None
        if a is not None and pat != "stockinette": lv, w = far(a, b, ref["band_area_ratio", "", ""]); add(lv, "Relaxed area of a stitch, for the same yarn length: %.2f of plain jersey; measured on cotton %.2f (Singal et al. 2024): %s." % (a, b, w))
        tens = None
        for dr in ("wale", "course"):
            S = _read_json(_pull_dir(d, dr) / "stretch_summary.json") or {}; R = S.get("rows") or []; b = next((i for i, r in enumerate(R) if r.get("breaks")), len(R)); R = [r for r in R[:b] if r.get("eps_grip") != 0]          # step 0 = the clamps closed, no pull yet: judged by s0 below
            if S.get("refused"): add("bad", "%s pull: not possible, the clamps would overlap." % dr.capitalize())
            if len(R) < 2: continue
            c, q = sum(not r.get("converged") and not r.get("stalled") for r in R), sum(r.get("balanced") is False for r in R); tens = (S.get("yarn") or {}).get("tenacity_cN_tex") or tens
            s0 = S.get("settle"); s0 = isinstance(s0, dict) and not s0.get("converged") and not s0.get("stalled"); half = abs(R[-1].get("force_imbalance_N") or 0) / 2
            add("bad" if 2*c > len(R) else "check" if c or q or s0 else "ok", "%s pull: %s." % (dr.capitalize(), "; ".join(x for x in ("the fabric had not settled in the clamps before the pull" if s0 else "", "%d of %d steps stopped before they fully settled, so the force may be too high" % (c, len(R)) + (" and this pull does not decide whether the fabric is auxetic" if 2*c > len(R) else "") if c else "", "the two clamps pulled unequally in %d of %d steps" % (q, len(R)) if q else "") if x) or "every step before the break settled and both clamps pulled equally") + (" The force at the last step before the break is known to +-%.1f N (half the difference between the clamps)." % half if half >= 0.05 else ""))
            rs = _read_json(_pull_dir(d, dr) / "report_summary.json") or {}; nu, known = (rs.get("singal_preconditioned") or {}).get("nu"), ref.get(("nu", pat, dr))
            if None not in (nu, known): lv, w = far(nu, known, ref["band_nu", "", ""]); shown += 1; chance = pat == "stockinette" and dr == "wale" and lv == "ok"; add("check" if chance else lv, "%s pull: Poisson's ratio %.3f; measured on another cotton fabric%s %.3f (Singal et al. 2024): %s%s." % (dr.capitalize(), nu, " with a yarn %.1f times as heavy" % (meta["ne"] / 1.5) if meta.get("ne") else "", known, w, ", but by chance: this small piece starts the pull rolled up, the measured one lay nearly flat" if chance else ""))          # REPORT_NOTES 23 Dec 07:15; their yarn: Ne 1.5
            lp = (rs.get("looped_share") or {}).get("last_before_break")
            if lp is not None and lp < 0.95: add("bad", "%s pull: only %.0f %% of the stitches were still looped at the first break, so the force is not a fabric strength." % (dr.capitalize(), 100 * lp))
            gf = (S.get("first_break") or {}).get("gauge_frac") or []; k = sum(x <= 0.05 or x >= 0.95 for x in (gf if isinstance(gf, list) else [gf]))
            if k: add("check", "%s pull: the yarn broke at or beside a clamp, %s." % (dr.capitalize(), "so the force is not a clean fabric strength" if c else "so the fabric itself is at least this strong"))
            if any(x <= -1000 for x in (S.get("first_break") or {}).get("course") or []): add("check", "%s pull: the yarn that closes the edge of the piece broke before any loop of the fabric, so the force is that of the edge; the fabric itself holds more." % dr.capitalize())          # S11 23 Dec: cast-on / bind-off yarns are courses -1001 / -1002
        if not pat: add("check", "No published cotton measurement of this pattern is held: the Poisson's ratio and the force are predictions, not validated.")
        elif not shown: add("ok", "Published cotton measurements exist for this pattern, so it can be compared.")
        if folded and score: add("check", "Accuracy so far, plain jersey, garter, rib and seed stitch: the Poisson's ratio agrees with the measurements in %s of %s pulls. The mean of the measured values, used for every pull, would agree in %s." % (score[1], score[0], score[3]))
        if tens: add("check", "The force at break follows from the yarn strength put in (%.1f cN/tex; the default is the minimum of a standard, not a measured yarn). The model failed the strength test that was fixed in advance: its strength along the wales, compared with the courses, is too low against Sitotaw and Adamu (2017)." % tens)          # docs/WRITEUP.md section 8, items 5 and 12
        if tens: add("check", "Each result is one run of a small piece (%d stitches). A second wale pull of garter differed by 0.13 in Poisson's ratio, so small differences between fabrics mean little." % n)          # WRITEUP section 8, items 1 and 2
        B = _biaxial_view(d)
        if B: add("check" if B["passed"] else "bad", "Biaxial Test: " + ("%d of %d extensions can be used; the ratio is known to about +-%.2f. No published biaxial test of this pattern is held, so its value is not validated; its sign is what the test shows." % (B["usable"], B["extensions"], B["error"]) if B["passed"] else "do not use its ratios: only %d of %d extensions can be used." % (B["usable"], B["extensions"])))
    except Exception as e: add("check", "The checks could not be completed (%s)." % type(e).__name__)
    return sorted(out, key=lambda x: ("bad", "check", "ok").index(x[0]))          # the worst first

def _biaxial_view(d):
    """The judged Biaxial Test (scripts/tools/biaxial_strips.py: biaxial_strips.json / .csv): side ratios R_x, R_y, R_mean per extension, which extensions can be used, medians over those; None without one. Never raises."""
    import csv, statistics
    try:
        pd = _pull_dir(d, "biaxial"); s = _read_json(pd / "biaxial_strips.json")
        if not s: return None
        with open(pd / "biaxial_strips.csv", newline="") as fh: R = [{k: (float(r[k]) if r[k] else None) for k in ("e", "R_x", "R_y", "R_mean", "error", "ok")} for r in csv.DictReader(fh)]
        C = [r for r in R if r["e"] > 0.0199]; U = [r for r in C if r["ok"]]; v = lambda k: dict(median=statistics.median(r[k] for r in U), low=min(r[k] for r in U), high=max(r[k] for r in U))
        return dict(finished=s.get("finished"), passed=bool(C) and 2 * len(U) >= len(C), usable=len(U), extensions=len(C), rows=C, broke=bool(s.get("broke_x") or s.get("broke_y")), end_x=s.get("end_x"), end_y=s.get("end_y"), source_note=_source_note(pd),
                    error=statistics.median(r["error"] for r in U) if U else None, **({k: v(k) for k in ("R_x", "R_y", "R_mean")} if U else {}))
    except Exception: return None

def _tests_view(d):
    """Saved results of the two tests for the fabric details: the Uniaxial Test pulls (strain/<dir>/report_summary.json) and the Biaxial Test (strain/biaxial; S9 20 Dec: the Unfolding Test and the two-phase NPR are shelved).
    Biaxial: _biaxial_view. A missing or unreadable file skips its entry; never raises."""
    uni = {}
    for dr in ("wale", "course"):
        try:
            pd = _pull_dir(d, dr); rs = _read_json(pd / "report_summary.json"); ss = _read_json(pd / "stretch_summary.json") or {}
            if not isinstance(rs, dict): continue
            sg = rs.get("strength") or {}; w = sg.get("width_nominal_mm"); n = lambda k: sg.get(k)          # N/cm: from the report, else force / width_nominal_mm * 10
            cm = lambda k, f: sg.get(k) if sg.get(k) is not None else (sg[f] / w * 10 if sg.get(f) is not None and w else None)
            uni[dr] = dict(finished=ss.get("finished"), break_strain=ss.get("break_strain"), strength_status=_strength_status(d, pd), source_note=" ".join(x for x in (_source_note(pd), "Note: this fabric curls so much that the clamps would overlap, so it was relaxed again with its ends held flat before this pull." if (d / "strain" / (dr + "-flat")).is_dir() or d.name in _ledger() and (_read_json(pd / "fold_summary.json") or {}).get("bars") else None) if x) or None, nu_singal=rs.get("nu_singal_fit"), nu_singal_pre=(rs.get("singal_preconditioned") or {}).get("nu"), nu_centre=(rs.get("centre_line") or {}).get("nu"),
                           first_break_N=n("first_break_force_N"), first_break_N_per_cm=cm("first_break_force_N_per_cm", "first_break_force_N"), peak_N=n("peak_force_N"), peak_N_per_cm=cm("peak_force_N_per_cm", "peak_force_N"),
                           width_nominal_mm=w, grip_strain_at_break=(rs.get("first_break") or {}).get("eps_grip"),
                           two_phase={k: (rs.get("two_phase") or {}).get(k) for k in ("nu_phase1_work", "nu_phase2_work", "nu_phase2_work_centre", "nu_overall_work_from_step0", "phase2_ill_conditioned", "phase2_points_under_cap", "boundary_grip_strain", "force_at_boundary_N")})          # S10: stretch_report two_phase (A37 flag)
        except Exception: continue
    return {"uniaxial": uni, "biaxial": _biaxial_view(d)}

def _resumable(d):
    s = _read_json(d / "state.json") or {}
    jr = _read_json(d / "job_request.json") or {}
    return (s.get("state") in RUNNING and not _alive(d.name) and (d / "fold_checkpoint.npz").exists() and bool(jr.get("shell_dir")))          # a fold of the Simulate pipeline (2026-12-09)

def _auto_block(d):
    """Why a resumable folder must NOT be resumed by itself at startup ('' = it may). Only a job that was running when the machine rebooted qualifies: the boot id recorded in job.json
    must exist and differ from the current one. A job killed while the machine stayed up, a cancelled job and a job without a recorded boot id are left for the Resume button."""
    s = _read_json(d / "state.json") or {}
    sims = (_read_json(d / "meta.json") or {}).get("simulations") or []
    if s.get("state") == "cancelled" or (sims and sims[-1].get("status") == "cancelled"): return "it was cancelled"
    rec, now = (_read_json(d / "job.json") or {}).get("boot_id"), _boot_id()
    if not rec: return "no boot id recorded for the job"
    if not now: return "the current boot id cannot be read"
    if rec == now: return "the job was started in the current boot, so the machine did not reboot"
    return ""

def _resume(rid):
    d = _folder(rid); meta = _read_json(d / "meta.json") or {}
    jr = _read_json(d / "job_request.json") or {}; b = SimBody(**jr)
    _launch(rid, d, _suite_cmd(d, _fold_cmd(d, b, Path(jr["shell_dir"]), jr["ne"]), b), resume=True)

@app.post("/api/results/{rid}/resume")
@_one_start
def resume(rid: str):
    d = _folder(rid)
    _no_fold(d, "Resume")
    if _any_running():
        raise HTTPException(409, "a simulation is already running")
    busy = _heavy_job()
    if busy:
        raise HTTPException(409, busy)
    if not _resumable(d):
        raise HTTPException(409, "nothing to resume: no checkpoint for an interrupted run")
    try: _resume(rid)
    except ValidationError as e: raise HTTPException(409, "job_request.json of this run is outside the current limits, so it cannot be resumed: %s" % e.errors()[:3])
    return {"resumed": rid}

@app.on_event("startup")
def warm_list(): threading.Thread(target=list_results, daemon=True).start()          # the first reading of about 2000 small files takes 9 s (Windows checks each one): done before a judge opens the page

@app.on_event("startup")
def auto_resume():
    """After a power cut or reboot: continue the most recent interrupted run from its checkpoint (AUX_AUTORESUME=0 turns this off)."""
    if os.environ.get("AUX_AUTORESUME", "1") == "0":
        return
    busy = _heavy_job()
    if busy:
        logging.getLogger("uvicorn.error").warning("auto-resume skipped: %s", busy)      # a second solver job next to a campaign run must not start by itself; resume by hand later
        return
    for d in sorted((p for p in RESULTS.iterdir() if p.is_dir() and not p.name.startswith(".")), key=lambda p: p.name, reverse=True):
        if not _resumable(d):
            continue
        why = _auto_block(d)          # only the MOST RECENT resumable folder is considered (2026-11-26): an older interrupted run is never revived by itself on every restart
        if why:
            logging.getLogger("uvicorn.error").warning("auto-resume: %s left alone (%s); the Resume button still works", d.name, why)
            break
        try: _resume(d.name)
        except Exception as e:          # one unreadable or out-of-range job_request.json must not stop the web service from starting (it is needed most after a power cut)
            logging.getLogger("uvicorn.error").warning("auto-resume: %s skipped, its job request could not be used (%s); the Resume button reports why", d.name, e)
        break

def _tile_alive(rid):
    p = JOBS.get(rid + "#tile")
    return p is not None and p.poll() is None

@app.post("/api/results/{rid}/tile")
@_one_start
def tile_start(rid: str, b: TileBody):
    d = _folder(rid)
    if _any_running():
        raise HTTPException(409, "a job is already running")
    busy = _heavy_job()
    if busy:
        raise HTTPException(409, busy)
    meta = _read_json(d / "meta.json") or {}
    if not (meta.get("matrix") and meta.get("W") and meta.get("C") and meta.get("R")):
        raise HTTPException(422, "meta.json has no matrix, W, C and R (result built by an older pipeline)")
    for f in ("tile_result.json", "tile_axis.csv", "tile_state.npz", "tile.log"):
        (d / f).unlink(missing_ok=True)
    cmd = [sys.executable, str(SCRIPTS / "yarn_model" / "tile_sim.py"), "--folder", str(d), "--E", repr(b.E), "--kc-ratio", repr(b.kc_ratio), "--ref-scale", repr(b.ref_scale),
           "--reset", repr(b.reset), "--rounds", str(b.rounds), "--maxiter", str(b.maxiter), "--perturb", repr(b.perturb), "--delta", repr(b.delta),
           "--strain", b.strain, "--do", b.do]
    log = open(d / "tile.log", "w")
    (d / "tile_job.json").write_text(json.dumps({"started": time.time()}))
    JOBS[rid + "#tile"] = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=str(SCRIPTS), **campaign_api._cm().pc.child_group_kwargs())
    return {"started": rid}

@app.get("/api/results/{rid}/tile")
def tile_state(rid: str):
    d = _folder(rid)
    res = _read_json(d / "tile_result.json")
    jj = _read_json(d / "tile_job.json") or {}
    alive = _tile_alive(rid)
    try:
        log = "\n".join((d / "tile.log").read_text().splitlines()[-14:])
    except Exception:
        log = ""
    status = (res or {}).get("status")
    if status == "running" and not alive:
        status = "interrupted"
    if res is None and not alive and (d / "tile_job.json").exists():
        status = "failed"                    # the job ended before writing anything: the log tail says why
    elapsed = (res or {}).get("seconds") if not alive else ((time.time() - jj["started"]) if jj.get("started") else None)
    return {"running": alive, "busy": _any_running(), "status": status, "elapsed": elapsed, "log": log, "result": res}

@app.get("/api/results/{rid}/strain-image")
def strain_image(rid: str, p: str):
    """A graph or strain map of the quick stretch (strain/<wale|course>/<name>.png)."""
    d = _folder(rid)
    if not re.fullmatch(r"(wale|course)/[A-Za-z0-9_.-]{1,80}\.png", p): raise HTTPException(404)
    f = d / "strain" / p
    if not f.is_file(): raise HTTPException(404)
    return FileResponse(f, media_type="image/png")

@app.get("/api/results/{rid}/state")
def state(rid: str):
    d = _folder(rid)
    s = _read_json(d / "state.json") or {}
    meta = _read_json(d / "meta.json") or {}; sim = _sim_summary(d, meta.get("matrix"))
    log = ""
    try:
        log = "\n".join((d / "job.log").read_text().splitlines()[-12:])
    except Exception:
        pass
    el = s.get("energy_log") or []
    outer = (s.get("params") or {}).get("outer_max")
    jj = _read_json(d / "job.json") or {}
    sims = meta.get("simulations") or []
    seconds = sims[-1].get("seconds") if sims else None
    elapsed = (time.time() - jj["started"]) if (_alive(rid) and jj.get("started")) else seconds
    return {"elapsed": elapsed, "seconds": seconds, "state": sim["state"] if sim else "none", "failures": sim["failures"] if sim else [], "note": sim["note"] if sim else "", "physics": _physics(d), "running": _alive(rid), "busy": _any_running(), "pull": jj.get("pull") or "",
            "iter": (el[-1]["iter"] + 1) if el else 0, "outer": outer, "last": el[-1] if el else None,
            "summary": s.get("summary"), "has_relaxed": bool(sim and sim["has_relaxed"]),
            "relaxed_at": sim["relaxed_at"] if sim else 0, "log": log,
            "checkpoint": _read_json(d / "checkpoint.json"), "resumable": _resumable(d),
            "stage": (_read_json(d / STAGE_FILE) or {}).get("stage") if _alive(rid) else None, "kaggle": _kaggle_state(d, _alive(rid)), "suite": _suite_view(d), "stretch": _stretch_view(d),
            "stretch_sub": [v | {"sub": sub} for sub in STRETCH_SUBS[1:] for p in [_pull_dir(d, sub[7:])] if p != d for v in [_stretch_view(p)] if v], "tests": (tv := _tests_view(d)), "missing": {dr: _pull_note(d, dr) for dr in ("wale", "course") if dr not in tv["uniaxial"]}, "trust": _trust(d, meta)}

def _stretch_view(d):
    """The stretch test to the first yarn break (scripts/yarn_model/stretch_test.py + stretch_report.py, task 77 step 6; 2026-12-12): the three graphs against
    force (graphs_vs_force.png / .csv), the Poisson curve, the strain maps per grip step and the report summary. None = no stretch report in this folder."""
    if not (d / "graphs_vs_force.csv").is_file(): return None
    import csv
    import math
    def num(v):
        try: x = float(v)
        except (TypeError, ValueError): return None
        return x if math.isfinite(x) else None          # NaN / inf are not valid JSON
    try:
        with open(d / "graphs_vs_force.csv", newline="") as fh: rows = list(csv.DictReader(fh))
    except (OSError, csv.Error, UnicodeDecodeError): rows = []
    tf = {"True": True, "False": False}          # an empty cell (the interpolated break row) stays None
    keep = [{k: num(r.get(k)) for k in ("eps_grip", "force_N", "force_tared_N", "force_imbalance_N", "imbalance_ratio", "eps_long", "eps_trans", "eps_trans_3d", "eps_trans_extent", "nu", "z_range", "max_yarn_strain")}
            | {"converged": tf.get(r.get("converged")), "stalled": tf.get(r.get("stalled")), "kind": r.get("kind")} for r in rows]
    rs = _read_json(d / "report_summary.json") or {}
    maps = sorted(p.name for p in d.glob("map_grip*.png"))
    graphs = [n for n in ("graphs_vs_force.png", "nu_curve.png", "waist.png") if (d / n).is_file()]
    return dict(rows=keep, graphs=graphs, maps=maps, notes=rs.get("notes") or [], first_break=rs.get("first_break"), unfold=rs.get("unfold"),
                direction=(_read_json(d / "stretch_summary.json") or {}).get("direction"),
                version=int((d / "graphs_vs_force.csv").stat().st_mtime))          # 2026-12-12: image URLs carry it, so a regenerated report is not shown from the browser cache

STRETCH_SUBS = ("", "strain/wale", "strain/course")          # a stretch-test folder itself, or the two pulls of a Simulate run (sim_suite.py, 2026-12-12)

@app.get("/api/results/{rid}/stretch-image")
def stretch_image(rid: str, p: str, s: str = ""):
    """A graph or strain map of the stretch test to break (PNGs written by stretch_report.py, at the top of the folder or in strain/<direction>/ of a Simulate run)."""
    if s not in STRETCH_SUBS: raise HTTPException(404)
    own = _folder(rid); d = _pull_dir(own, s[7:]) if s else own
    if s and d == own: raise HTTPException(404)          # a pull folder is not its own sub-folder
    if not re.fullmatch(r"(graphs_vs_force|nu_curve|waist|map_grip[0-9.]{1,12})\.png", p): raise HTTPException(404)
    f = d / p
    if not f.is_file(): raise HTTPException(404)
    return FileResponse(f, media_type="image/png")

def _suite_view(d):
    """The three parts of the last Simulate press (sim_suite.py) and their strain results, for the comparison window. None = no suite run in this folder."""
    s = _read_json(d / "suite.json")
    if not s: return None
    tr = _read_json(d / "infinite" / "tile_result.json") or {}
    inf = {k: [dict(strain=r["strain"], eps_perp=r["eps_perp"], nu=r["nu"]) for r in tr.get(k) or []] for k in ("poisson_x", "poisson_y")}
    fin = {}
    for dr in ("wale", "course"):
        ss = _read_json(d / "strain" / dr / "stretch_summary.json")
        if ss: fin[dr] = [{k: r.get(k) for k in ("eps_grip", "eps_long", "eps_trans", "nu", "force_N", "max_yarn_strain", "converged")} for r in ss.get("rows") or []]
    imgs = sorted(str(p.relative_to(d)).replace("\\", "/") for p in (d / "strain").glob("*/*.png")) if (d / "strain").is_dir() else []
    return dict(parts=s.get("parts"), finished=s.get("finished"), infinite=inf, infinite_size_change=(_read_json(d / "infinite" / "meta.json") or {}).get("tile_size_change"),
                finite=fin, images=imgs, has_infinite=(d / "infinite" / "relaxed_tube.bin").exists())

def _kaggle_state(d, alive):
    """What the last Simulate press is doing on Kaggle (None = it was not a Kaggle run). state: uploading (no kaggle.json yet), then what yarn_kaggle.py last saw
    (pushed, queued, running, complete, fetched, error, cancelled, push failed). watching = the local process that polls and fetches is alive."""
    if not str((_read_json(d / "job_request.json") or {}).get("where", "")).startswith("kaggle"): return None
    k = _read_json(d / "kaggle.json")
    if not k: return {"state": "uploading" if alive else "not pushed", "watching": alive}
    st = "fetched" if k.get("state") == "job failed (exit 2)" and sim_suite.munden_only(d) else k.get("state")          # S13: the run came back complete, only the plain-jersey spacing yardstick is missed (the page says "settled" beside it)
    return {"state": st, "watching": alive, "pushed": k.get("pushed"), "checked": k.get("checked"), "slug": k.get("slug"), "user": k.get("user")}

@app.get("/api/results/{rid}/log")
def sim_log(rid: str):
    """All runs of this result, oldest first. A run still marked running whose job is gone (power cut, killed) is reported as interrupted."""
    d = _folder(rid); sims = (_read_json(d / "meta.json") or {}).get("simulations") or []
    for i, r in enumerate(sims):
        if r.get("status") not in ("settled", "failed", "cancelled", "interrupted") and not (i == len(sims) - 1 and _alive(rid)):
            r["status"] = "interrupted"
    hist = _read_json(d / "settings_log.json") or []
    for r in sims:
        prev = [h for h in hist if h["t"] <= (r.get("started") or "")]          # the latest Simulate press at or before this run started
        if prev: r["ui_settings"] = prev[-1]["settings"]
    return sims

def _obj_to_bin(obj, binp):
    """Legacy results only: convert fab_tube.obj to the compact binary mesh once and cache it."""
    import numpy as np
    V, F = [], []
    with open(obj) as f:
        for line in f:
            if line.startswith("v "): V.append(line[2:].split())
            elif line.startswith("f "): F.append([int(x.split("/")[0]) - 1 for x in line[2:].split()[:3]])
    V = np.asarray(V, dtype="<f4"); F = np.asarray(F, dtype="<u4"); tmp = str(binp) + ".tmp"
    with open(tmp, "wb") as o:
        o.write(b"KMSH"); np.array([1, len(V), len(F)], dtype="<u4").tofile(o); V.tofile(o); F.tofile(o)
    os.replace(tmp, binp)

@app.get("/api/results/{rid}/mesh")
def mesh(rid: str, request: Request, v: str = "baseline", q: int = 0, t: int = 0):
    """The tube mesh. q=1: the small copy for the viewer (_small_mesh). t = the time of the relaxed shape as the page knows it: a new shape has a new address, so the browser may keep this one."""
    if v == "infinite":          # the periodic tile repeated (sim_suite.py)
        f = runview.view_dir(rid) / "infinite" / "relaxed_tube.bin"
        if runview.is_run(rid) or not runview.kmsh_ok(f): raise HTTPException(404, "no infinite (periodic) result yet")
        return _mesh_response(f, request)
    if v not in ("baseline", "relaxed"):
        raise HTTPException(404)
    d = runview.view_dir(rid); rel = (v == "relaxed")
    if runview.is_run(rid):
        d = runview.ensure_tube(rid, d, rel)            # a campaign run: its own relaxed_tube.bin, anything else generated into campaigns/<name>/cache/<id>/
    elif not rel and d.is_dir():
        _ensure_baseline_tube(d)
    elif rel and d.is_dir():
        _ensure_relaxed_tube(d)
    cand = sorted(h for h in d.glob("*_tube.bin") if h.name.startswith("relaxed_") == rel)
    if not cand:
        objs = sorted(h for h in d.glob("*_tube.obj") if h.name.startswith("relaxed_") == rel)
        if not objs: raise HTTPException(404)
        _obj_to_bin(objs[0], objs[0].with_suffix(".bin")); cand = [objs[0].with_suffix(".bin")]
    return _mesh_response(cand[0], request, small=bool(q), keep=t > 0)

GZ_CACHE = HERE / "cache" / "mesh_gz"          # gzipped copies of the meshes (2026-11-28): never inside results/, keyed by the source path, size and modification time; safe to delete at any time

def _small_mesh(b):
    """KMSH bytes -> KMQ1, about 5 times smaller after gzip (25 Dec: jersey 2.4 -> 0.45 MB): positions as uint16 steps of (largest side / 65535), under 1/500 of a yarn radius, stored as differences to the vertex before,
    low bytes first and then high bytes, x, y, z after one another; triangle indices as differences to the triangle before. Header: magic, nv, nf, 0, origin (3 float32), step (float32). Read by unpackMesh in index.html."""
    import numpy as np
    nv, nf = (int(x) for x in np.frombuffer(b, "<u4", 2, 8)); V = np.frombuffer(b, "<f4", 3 * nv, 16).reshape(-1, 3); F = np.frombuffer(b, "<u4", 3 * nf, 16 + 12 * nv).reshape(-1, 3)
    lo = V.min(0); step = np.float32((V.max(0) - lo).max() / 65535 or 1); Q = np.clip(np.round((V - lo) / step), 0, 65535).astype("<u2")
    D = np.diff(Q, axis=0, prepend=np.zeros((1, 3), "<u2")).T.copy().view("u1").reshape(3, nv, 2).transpose(0, 2, 1); G = np.diff(F, axis=0, prepend=np.zeros((1, 3), "<u4"))
    return b"KMQ1" + np.array([nv, nf, 0], "<u4").tobytes() + lo.astype("<f4").tobytes() + step.astype("<f4").tobytes() + D.tobytes() + G.astype("<u4").tobytes()

def _gz_copy(src, small=False):
    """Path of a gzip (level 6) copy of src (small: of its _small_mesh), made once per version of src. Measured 2026-11-28: a KMSH tube mesh shrinks to about 33 % (the triangle indices compress well, the float
    positions less), 0.11 s per 11 MB on the workstation; the 130 MB meshes took about 2 min to download over the server's 1 MB/s Wi-Fi."""
    st = src.stat(); key = hashlib.sha1(("%s|%d|%d" % (src.resolve(), st.st_size, st.st_mtime_ns)).encode()).hexdigest()[:24]
    out = GZ_CACHE / (key + (".q1.gz" if small else ".gz"))
    if out.is_file(): return out
    GZ_CACHE.mkdir(parents=True, exist_ok=True); tmp = out.with_suffix(".tmp%d-%d" % (os.getpid(), threading.get_ident()))          # per thread: a preload and a click may ask for the same mesh together
    with open(src, "rb") as fi, gzip.open(tmp, "wb", compresslevel=6) as fo:
        if small: fo.write(_small_mesh(fi.read()))
        else: shutil.copyfileobj(fi, fo, 1 << 20)
    os.replace(tmp, out); return out

def _mesh_response(src, request, small=False, keep=False):
    """The mesh gzipped when the browser accepts it (it unpacks it itself); X-Raw-Length = the size before gzip, for the progress readout and the single-buffer read."""
    raw = src.stat().st_size; hd = {"X-Raw-Length": str(raw), "Access-Control-Expose-Headers": "X-Raw-Length"} | ({"Cache-Control": "private, max-age=604800"} if keep else {})
    if small and "gzip" in (request.headers.get("accept-encoding") or ""):
        try:
            with open(src, "rb") as f: h = f.read(16)
            nv, nf = int.from_bytes(h[8:12], "little"), int.from_bytes(h[12:16], "little"); return FileResponse(_gz_copy(src, True), media_type="application/octet-stream", headers=dict(hd, **{"X-Raw-Length": str(32 + 6 * nv + 12 * nf), "Content-Encoding": "gzip"}))
        except OSError: pass
    if raw > 1 << 20 and "gzip" in (request.headers.get("accept-encoding") or ""):
        try: return FileResponse(_gz_copy(src), media_type="application/octet-stream", headers=dict(hd, **{"Content-Encoding": "gzip"}))
        except OSError: pass                      # no room for the cache: send it as it is
    return FileResponse(src, media_type="application/octet-stream", headers=dict(hd, **{"Content-Encoding": "identity"}))

def _kill_group(pid, hard=False, start_ticks=None):
    """Stop a job's process group. Linux: os.killpg exactly as before. Windows (workstation, 2026-11-27): the process tree (taskkill /T /F), and for a job this service did not start only if
    the pid still belongs to that job (same creation time), so a reused pid is never hit."""
    if os.name == "posix": os.killpg(int(pid), signal.SIGKILL if hard else signal.SIGTERM); return
    pc = campaign_api._cm().pc
    if start_ticks is not None:
        pi = pc.proc_info(int(pid))
        if not pi or str(pi[0]) != str(start_ticks): raise ProcessLookupError("pid %s is no longer the recorded job" % pid)
    pc.kill_tree(int(pid))

@app.post("/api/results/{rid}/cancel")
def cancel(rid: str):
    d = _folder(rid)
    p = JOBS.get(rid); o = _orphan(d) if p is None or p.poll() is not None else None
    if o:          # a job this service did not start (it was restarted): stop its process group by the recorded pid, then the Kaggle sessions and the record below as for any other job
        try: _kill_group(int(o["pid"]), start_ticks=o.get("start_ticks"))
        except Exception as e: raise HTTPException(409, "could not stop the job: %s" % e)
    elif p is None or p.poll() is not None:
        p = JOBS.get(rid + "#tile")
        if p is None or p.poll() is not None:
            raise HTTPException(409, "no running simulation for this result")
        try:
            _kill_group(p.pid); p.wait(timeout=10)
        except Exception:
            try: _kill_group(p.pid, hard=True)
            except Exception: pass
        return {"cancelled": rid}
    else:
        try:
            _kill_group(p.pid)
            p.wait(timeout=10)
        except Exception:
            try: _kill_group(p.pid, hard=True)
            except Exception: pass
    s = _read_json(d / "state.json") or {}; job = _read_json(d / "job.json") or {}
    for kd in ([] if job.get("pull") else [d]) + [d / "strain" / dr for dr in ("wale", "course", "biaxial/x-h", "biaxial/y-h", "biaxial/x", "biaxial/y")]:          # the fold's and the pulls' Kaggle sessions (2026-12-13): delete the kernel too, or it keeps its slot (task 74)
        if (kd / "kaggle.json").exists() and (_read_json(kd / "kaggle.json") or {}).get("state") not in ("fetched", "complete", "cancelled"):
            try:
                sys.path.insert(0, str(SCRIPTS / "kaggle")); import yarn_kaggle; yarn_kaggle.cancel(str(kd), log=lambda *a: None)
            except BaseException as e: print("cancel: Kaggle kernel not deleted: %s" % e, flush=True)
    (d / "job.json").write_text(json.dumps(dict(job, cancelled=time.strftime("%Y-%m-%dT%H:%M:%S"))))
    if job.get("pull") or s.get("state") in ("settled", "failed"): return {"cancelled": rid}          # a pull, or a fold that had already ended: the fabric keeps its own state and failed checks (stretch_test.source_gate reads them)
    mp = d / "meta.json"; m = _read_json(mp) or {}
    if m.get("simulations") and m["simulations"][-1].get("status") not in ("settled", "failed", "cancelled"):
        m["simulations"][-1].update(status="cancelled", finished=time.strftime("%Y-%m-%dT%H:%M:%S")); tmpm = d / "meta.json.tmp"; tmpm.write_text(json.dumps(m, indent=1)); os.replace(tmpm, mp)
    (d / STAGE_FILE).unlink(missing_ok=True)
    s["state"] = "cancelled"
    s.setdefault("history", []).append({"state": "cancelled", "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "note": "cancelled from the UI"})
    tmp = d / "state.json.tmp"; tmp.write_text(json.dumps(s, indent=1)); os.replace(tmp, d / "state.json")
    return {"cancelled": rid}

@app.delete("/api/results/{rid}")
def delete_result(rid: str):
    d = _folder(rid)
    if _alive(rid) or _tile_alive(rid):
        raise HTTPException(409, "cannot delete while a job is running on this result")
    if (d / "fold_source.json").exists():
        import campaign
        if "shell_fold.py" in campaign.busy_reason(): raise HTTPException(409, "a command-line shell fold is running: delete this fold after it has finished")
    for k in range(10):          # Windows (2026-12-08, WinError 32 -> 500): a mesh the viewer is still streaming or gzipping stays open for a few seconds and cannot be removed yet
        try: shutil.rmtree(d); break
        except PermissionError:
            if k == 9: raise HTTPException(409, "a file of this result is still in use (the viewer may be loading its mesh): try Delete again in a few seconds")
            time.sleep(0.5)
    JOBS.pop(rid, None); JOBS.pop(rid + "#tile", None)
    return {"deleted": rid}

# ---------------------------------------------------------------- presets (saved settings)
def _presets():
    return _read_json(PRESET_FILE) or {}

def _preset_write(name, data):
    P = _presets(); P[name] = data
    tmp = PRESET_FILE.with_suffix(".tmp"); tmp.write_text(json.dumps(P, indent=1)); os.replace(tmp, PRESET_FILE)

PRESET_RE = re.compile(r"^[\w .()+-]{1,60}$")

@app.get("/api/presets")
def presets_list():
    P = _presets()                            # "_last" = settings of the most recent Simulate press
    if (P.get("_last") or {}).get("defaults") != SimBody().model_dump(): P.pop("_last", None)          # S10 22 Dec: saved under OTHER model defaults: the form filled itself with old physics (E 1122, yarn set 0.4, fold 0.5)
    return P

@app.put("/api/presets/{name}")
def presets_save(name: str, b: SimBody):
    if not PRESET_RE.match(name) or name.startswith("_"):
        raise HTTPException(422, "preset name: letters, digits, space . ( ) + - _ , max 60, not starting with _")
    _preset_write(name, b.model_dump()); return {"saved": name}

@app.delete("/api/presets/{name}")
def presets_delete(name: str):
    P = _presets()
    if name not in P or name.startswith("_"):
        raise HTTPException(404)
    del P[name]; tmp = PRESET_FILE.with_suffix(".tmp"); tmp.write_text(json.dumps(P, indent=1)); os.replace(tmp, PRESET_FILE); return {"deleted": name}

# ---------------------------------------------------------------- naming
class RenameBody(BaseModel):
    name: str = Field(min_length=1, max_length=80)

@app.post("/api/results/{rid}/rename")
def rename(rid: str, b: RenameBody):
    d = _folder(rid)
    if _alive(rid):
        raise HTTPException(409, "cannot rename while its simulation is running")
    mp = d / "meta.json"; m = _read_json(mp) or {}
    m["name"] = b.name.strip(); m["renamed"] = True; tmp = d / "meta.json.tmp"; tmp.write_text(json.dumps(m, indent=1)); os.replace(tmp, mp)
    return {"id": rid, "name": m["name"]}

# ---------------------------------------------------------------- new fabric: photo -> matrix, build
RED_BGR = (87.0, 87.0, 255.0); GREEN_BGR = (87.0, 217.0, 126.0)      # measured reference colours of the grid editor export (from crop_classify.py)

def _decode(data):
    import numpy as np
    try:
        import cv2
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if img is not None: return img.astype(float)
    except ImportError:
        pass
    try:
        from PIL import Image; import io
        return np.asarray(Image.open(io.BytesIO(data)).convert("RGB"), dtype=float)[:, :, ::-1]      # to BGR
    except Exception:
        return None

@app.post("/api/classify")
async def classify(request: Request, rows: int, cols: int):
    """Body = raw image bytes. Same method as crop_classify.py: coloured-cell bounding box (saturation > 30), equal cells, mean colour of the inner 70% of each cell,
    nearest of the two reference colours (1 = red = front, 2 = green = back). Returns the matrix, the grid box and how sure each cell is."""
    import numpy as np
    if not (1 <= rows <= 200 and 1 <= cols <= 200):
        raise HTTPException(422, "rows and columns must be 1 to 200")
    data = await request.body()
    if len(data) > 25_000_000: raise HTTPException(413, "image too large (25 MB max)")
    img = _decode(data)
    if img is None: raise HTTPException(422, "could not read the image")
    mx, mn = img.max(2), img.min(2); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9) * 255.0, 0.0)
    ys, xs = np.where(sat > 30)
    if ys.size == 0: raise HTTPException(422, "no coloured grid found in the image")
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    ch, cw = (y1 - y0) / rows, (x1 - x0) / cols
    if ch <= 1 or cw <= 1: raise HTTPException(422, "image too small for that many rows and columns")
    red, green = np.array(RED_BGR), np.array(GREEN_BGR); M, conf = [], []
    for r in range(rows):
        row, crow = [], []
        for c in range(cols):
            ya, yb = int(y0 + r*ch + 0.15*ch), int(y0 + (r+1)*ch - 0.15*ch); xa, xb = int(x0 + c*cw + 0.15*cw), int(x0 + (c+1)*cw - 0.15*cw)
            cell = img[max(0, ya):max(ya+1, yb), max(0, xa):max(xa+1, xb)]
            m = cell.reshape(-1, 3).mean(0); dr, dg = np.linalg.norm(m - red), np.linalg.norm(m - green)
            row.append(1 if dr < dg else 2); crow.append(round(float(abs(dr - dg) / max(dr + dg, 1e-9)), 3))      # 0 = ambiguous, 1 = clear
        M.append(row); conf.append(crow)
    low = [[r, c] for r in range(rows) for c in range(cols) if conf[r][c] < 0.25]
    return {"rows": rows, "cols": cols, "matrix": M, "confidence": conf, "low_confidence": low, "box": [x0, y0, x1, y1], "size": [int(img.shape[1]), int(img.shape[0])]}

MAX_FOLD_STITCHES = 576          # 24 x 24: the largest piece folded with the present settings (one fold took 7 to 13 h on Kaggle, REPORT_NOTES S10b 22 Dec 18:10); the shell alone takes up to shellsim.MAX_STITCHES
def _fold_size(n):
    if n > MAX_FOLD_STITCHES: raise HTTPException(422, "%d stitches: the limit of a yarn fold is %d, for example 24 x 24 (a smaller matrix or fewer repeats)" % (n, MAX_FOLD_STITCHES))

class BuildBody(BaseModel):
    name: str = Field(min_length=1, max_length=80, description="model name, chosen by the user")
    matrix: str = Field(pattern=r"^[12 ]+(/[12 ]+)*$", description="rows separated by /, digits 1 front, 2 back; first row = bottom course")
    tiles: int = Field(0, ge=0, le=40, description="repeats each way; 0 = automatic: each direction as often as needed for at least 12 stitches")
    ne: float = Field(10.0, ge=1, le=200); cpi: float = Field(gt=4, le=80); wpi: float = Field(gt=4, le=80)          # CPI and WPI: the limits of the shell run (shellsim.ShellBody)
    tpi: float = Field(0.0, ge=0, le=60, description="yarn twist, turns per inch: sets the yarn's free diameter (Neckar, build_knit --tpi); 0 = yarn_defaults.TWIST_MULT x sqrt(Ne)")

BUILD = {"proc": None, "id": None, "name": None, "tmp": None, "done": None, "error": ""}

def _unique_id():
    base = datetime.now().strftime("%Y%m%d-%H%M%S"); rid, n = base, 1
    while (RESULTS / rid).exists() or (RESULTS / (".build-" + rid)).exists():
        n += 1; rid = "%s-%d" % (base, n)
    return rid

def _build_watch(p, tmp, rid):
    p.wait()
    if p.returncode == 0 and (tmp / "meta.json").exists():
        for k in range(10):          # Windows: a status request reading build.log at this moment blocks the rename (WinError 5 / 32); an exception here left the page on "building" for good
            try: os.rename(tmp, RESULTS / rid); BUILD["done"] = True; return      # atomic: the list never shows a half-built result
            except OSError as e: err = e; time.sleep(0.5)
        BUILD["error"] = "built, but its folder could not be moved into the results (%s)" % err; BUILD["done"] = False
    else:
        BUILD["error"] = "build failed (exit %s); see the log below" % p.returncode; BUILD["done"] = False

@app.post("/api/build")
def build(b: BuildBody):
    if BUILD["proc"] is not None and BUILD["done"] is None:
        raise HTTPException(409, "a build is already running")
    rows = [r.replace(" ", "") for r in b.matrix.split("/")]; tm = b.tpi / b.ne ** 0.5
    if b.tpi and not 1 <= tm <= 10: raise HTTPException(422, "%g turns per inch is not a yarn at Ne %g: the twist multiplier TPI / sqrt(Ne) would be %.1f. Knitting yarn is near 3.2 (%.1f TPI at this count); leave the box empty for that" % (b.tpi, b.ne, tm, YD.default_tpi(b.ne)))          # 1 and 10: UNSOURCED, wide on purpose, only against typing errors
    if len({len(r) for r in rows}) != 1 or not rows[0]:
        raise HTTPException(422, "the matrix rows must all have the same length")
    rows = [r * (b.tiles or -(-12 // len(r))) for r in rows] * (b.tiles or -(-12 // len(rows)))          # S10b 22 Dec: 0 = each direction to at least 12 stitches; the whole piece is ONE matrix: the shell run takes at most 8 tiles, and the clearance check of build_knit finds no interior point on a 1-stitch repeat
    _fold_size(len(rows)*len(rows[0]))
    try: shellsim._settings(shellsim.ShellBody(name="x", matrix="/".join(" ".join(r) for r in rows), cpi=b.cpi, wpi=b.wpi, tiles=1))          # refuse now what Simulate would refuse after the build
    except ValidationError as e: raise HTTPException(422, "; ".join("%s: %s" % (x["loc"][0].upper(), x["msg"].lower()) for x in e.errors()))
    rid = _unique_id(); tmp = RESULTS / (".build-" + rid)
    cmd = [sys.executable, str(SCRIPTS / "yarn_model" / "build_knit.py"), "--matrix", "/".join(" ".join(r) for r in rows), "--tiles", "1", "--ne", repr(b.ne), "--cpi", repr(b.cpi), "--wpi", repr(b.wpi), "--tpi", repr(b.tpi),
           "--out", str(tmp), "--no-tube", "--name", b.name.strip(), "--id", rid]       # id = creation date and time; the folder carries the same id; the name is the user's
    tmp.mkdir(parents=True, exist_ok=True)
    log = open(tmp / "build.log", "w")
    p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=str(SCRIPTS), start_new_session=True)
    BUILD.update(proc=p, id=rid, name=b.name.strip(), tmp=tmp, done=None, error="")
    threading.Thread(target=_build_watch, args=(p, tmp, rid), daemon=True).start()
    return {"id": rid}

@app.get("/api/build/status")
def build_status():
    p = BUILD["proc"]
    if p is None: return {"running": False, "id": None}
    d = RESULTS / BUILD["id"] if BUILD["done"] else BUILD["tmp"]
    try: log = "\n".join((d / "build.log").read_text().splitlines()[-8:])
    except Exception: log = ""
    return {"running": BUILD["done"] is None, "id": BUILD["id"], "name": BUILD["name"], "done": BUILD["done"], "error": BUILD["error"], "log": log}

# ---------------------------------------------------------------- machine status strip
@app.get("/api/status")
def sys_status():
    out = {"load": os.getloadavg()[0] if hasattr(os, "getloadavg") else None, "sim_running": _any_running(), "classify": True}
    try:
        import psutil
        v = psutil.virtual_memory(); du = psutil.disk_usage(str(HERE))
        out.update(cpu=psutil.cpu_percent(interval=None), ram_pct=v.percent, disk_free_gb=round(du.free / 2**30, 1), uptime_h=round((time.time() - psutil.boot_time()) / 3600, 1))
        t = psutil.sensors_temperatures() if hasattr(psutil, "sensors_temperatures") else {}
        for k in ("coretemp", "k10temp"):
            if t.get(k): out["temp_c"] = round(t[k][0].current, 1); break
    except Exception:
        pass
    return out


@app.get("/", response_class=HTMLResponse)
def home():
    """Home (K 2026-11-28: localhost opens here): boxes for the simulator, each shell campaign and the older campaigns. /campaigns serves the same page."""
    return (HERE / "home.html").read_text(encoding="utf8")

@app.get("/sim", response_class=HTMLResponse)
def index():
    return (HERE / "index.html").read_text(encoding="utf8")      # the simulator and 3D viewer; re-read each time: editing index.html needs no restart