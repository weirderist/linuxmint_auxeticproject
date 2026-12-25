"""Read-only support for viewing campaign runs (campaigns/<name>/runs/<id>) and for per-vertex fields on any result folder.

Nothing here writes into a run folder. Generated files (baseline tube, axis view copies) go to campaigns/<name>/cache/<id>/.
A run is addressed in URLs as  run~<campaign>~<id>  (the viewer link is  /?run=<campaign>/<id>); the usual result ids are unchanged.

Fields (all computed from files the run already has):
  looplen  yarn arc length of each loop divided by the as-built mean loop length   (loop = one stitch of one course; column = floor(x / W) of the as-built vertex, the same rule relax_job.py uses)
  strain   axial strain of the relaxed fabric = segment length / rest length - 1, per segment, shown per vertex (mean of the two adjacent segments)
The saved outputs do NOT contain the rest length of each segment after relaxation (it lives only in checkpoint.npz, which relax_job.py deletes at the end). The rest length is therefore
reconstructed: as-built chord length of the resampled yarn x rest_length_ratio (from length_ratio, tension and the stretch law in meta.json), exactly as relax_job.py sets it at the start.
Rest-length migration during the relaxation is not included (see the notes returned with every field). A file relaxed_l0.csv (course,seg,l0), if a later relax_job.py writes one, is used instead.
"""
import json, math, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
import numpy as np
from fastapi import APIRouter, HTTPException, Response

HERE = Path(__file__).parent
ROOT = HERE.parent
CAMPAIGNS = Path(os.environ.get("CAMPAIGN_DIR") or ROOT / "campaigns")
SCRIPTS = Path(os.environ.get("CAMPAIGN_SCRIPTS") or ROOT / "scripts")
if str(SCRIPTS / "yarn_model") not in sys.path: sys.path.append(str(SCRIPTS / "yarn_model"))
import fabric_strain as fstr     # per-stitch fabric strain from loop centres (field 'fabric', K 2026-12-08)
import loop_grade as lg          # shared with relax_job.py --loop-grade: resample, loop boundaries, loop sums (one loop identity for the viewer and the field)
if str(SCRIPTS / "tools") not in sys.path: sys.path.append(str(SCRIPTS / "tools"))
import measure_migration as mmig  # yarn material per loop: loop boundaries carried by the crossings (field 'migration', 2026-12-10)
RESULTS = HERE / "results"
ID_RE = re.compile(r"^[0-9A-Za-z_-]{1,64}$")
RUN_ID_RE = re.compile(r"^run~([0-9A-Za-z_-]{1,64})~([0-9]{1,6})$")
CLIP_PERCENTILE = 85.0        # 98 until 24 Dec 2026: a few loose edge loops then set a range 1.5 to 15 times that of the inner stitches and the fabric looked white. UNSOURCED: the strain colour range is +-(this percentile of |strain|); a display choice, adjustable with ?clip=
router = APIRouter()


def setup(app, results_dir):
    global RESULTS
    RESULTS = Path(results_dir)
    app.include_router(router)


# ------------------------------------------------------------------ path safety
def is_run(rid): return bool(RUN_ID_RE.match(rid))

def run_dir(rid):
    """The run folder for run~<campaign>~<id>. The resolved path must be exactly campaigns/<campaign>/runs/<id> (a symlink or a name that escapes is refused)."""
    m = RUN_ID_RE.match(rid)
    if not m: raise HTTPException(404, "unknown run")
    name, num = m.groups()
    root = CAMPAIGNS.resolve()
    cdir = (CAMPAIGNS / name).resolve()
    if cdir.parent != root or not cdir.is_dir(): raise HTTPException(404, "unknown campaign")
    rd = (cdir / "runs" / num).resolve()
    if rd.parent != cdir / "runs" or not rd.is_dir(): raise HTTPException(404, "unknown run")
    return rd

def view_dir(rid):
    """Folder a read-only view endpoint may read: a run folder, or webui/results/<id> as before."""
    if is_run(rid): return run_dir(rid)
    if not ID_RE.match(rid) or not (RESULTS / rid).is_dir(): raise HTTPException(404, "unknown result")
    return RESULTS / rid

def cache_dir(rid):
    name, num = RUN_ID_RE.match(rid).groups()
    c = CAMPAIGNS / name / "cache" / num
    c.mkdir(parents=True, exist_ok=True)
    return c

def _rjson(p, default=None):
    try: return json.loads(Path(p).read_text(), parse_constant=lambda c: None)
    except Exception: return default


# ------------------------------------------------------------------ tube on demand (never into the run folder)
_locks, _glock = {}, threading.Lock()

def _progress_path(c, name): return c / ("progress_%s.json" % name)

def kmsh_ok(p):
    """True if the KMSH file p is complete: its size equals 16 + 12 nv + 12 nf from its own header (2026-11-26; a cut-short file was served for good)."""
    try:
        with open(p, "rb") as f: h = f.read(16)
        if len(h) < 16 or h[:4] != b"KMSH": return False
        nv, nf = int.from_bytes(h[8:12], "little"), int.from_bytes(h[12:16], "little")
        return Path(p).stat().st_size == 16 + 12 * nv + 12 * nf
    except OSError: return False

def ensure_tube(rid, d, rel):
    """Folder that holds the tube mesh of this variant. The run keeps the relaxed_tube.bin that relax_job.py wrote; anything else is generated, niced, into the cache folder."""
    if rel and kmsh_ok(d / "relaxed_tube.bin"): return d          # an incomplete one is regenerated into the cache below
    name = ("relaxed" if rel else "fab") + "_tube.bin"
    src = d / ("relaxed_axis.csv" if rel else "fab_axis.csv")
    if not src.exists(): raise HTTPException(404, "no %s to build the tube from" % src.name)
    c = cache_dir(rid); out = c / name
    def fresh(): return kmsh_ok(out) and out.stat().st_mtime >= src.stat().st_mtime
    if fresh(): return c
    with _glock: lk = _locks.setdefault(str(out), threading.Lock())
    with lk:
        if fresh(): return c                                  # another request built it while this one waited
        meta = _rjson(d / "meta.json") or {}
        R = meta.get("R")
        if not R: raise HTTPException(422, "meta.json has no R")
        sides = int(((meta.get("tube") or {}).get("sides")) or 8)      # build_knit.py --sides default is 8; a --no-tube build records no tube entry
        nice = shutil.which("nice")
        cmd = ([nice, "-n", "19"] if nice else []) + [sys.executable, str(HERE / "runview.py"), "gen", str(src), str(out), repr(float(R)), str(sides), str(_progress_path(c, name))]
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode != 0 or not fresh():
            raise HTTPException(500, "tube generation failed: " + (p.stderr or p.stdout).strip()[-300:])
    return c

def _gen(src, out, R, sides, prog):
    """Child process: the same tube writer as build_knit.py (write_obj: decimation, rotation-minimising frames, sweep_tube), progress in a JSON file."""
    sys.path.insert(0, str(SCRIPTS / "yarn_model"))
    import build_knit as bk
    t0 = time.time(); out = Path(out)
    def note(stage, done=0, total=0, finished=False, error=""):
        tmp = prog + ".tmp"
        Path(tmp).write_text(json.dumps(dict(stage=stage, done=done, total=total, pct=(100.0 * done / total if total else 0.0), elapsed_s=round(time.time() - t0, 2), finished=finished, error=error)))
        os.replace(tmp, prog)
    note("reading axis")
    A = np.loadtxt(src, delimiter=",", skiprows=1)
    curves = [A[A[:, 0] == c][:, 1:] for c in np.unique(A[:, 0])]
    total, cnt = len(curves), [0]
    orig = bk.sweep_tube
    def counted(curve, R_, sides_, *rest, **kw):          # session 2: write_obj passes the contact flattening as a 4th argument since 12-13 (the 3-argument wrapper broke tube generation)
        cnt[0] += 1
        if cnt[0] % 4 == 0 or cnt[0] == total: note("sweeping tubes", cnt[0], total)
        return orig(curve, R_, sides_, *rest, **kw)
    bk.sweep_tube = counted
    tmp_obj = out.with_name(".gen_" + out.stem + ".obj")
    nv, nf = bk.write_obj(str(tmp_obj), curves, float(R), int(sides), "tube from %s" % Path(src).name, obj_max=0)      # obj_max=0: binary mesh only
    os.replace(tmp_obj.with_suffix(".bin"), out)
    note("done", total, total, True)
    print("wrote %s: %d vertices, %d triangles, %.1f s" % (out, nv, nf, time.time() - t0))


# ------------------------------------------------------------------ geometry helpers
resample = lg.resample          # same as relax_state.resample (checked equal in tests/test_loop_grade.py)

def decim_idx(P, R, max_step=0.8, max_turn_deg=6.0):
    """Indices that build_knit.decimate_curve keeps (same algorithm; the tests compare it with the original)."""
    P = np.asarray(P, float)
    if len(P) < 3: return np.arange(len(P))
    keep = [0]; cmax = np.cos(np.radians(max_turn_deg)); d0 = None
    for i in range(1, len(P) - 1):
        arc = np.linalg.norm(P[i] - P[keep[-1]])
        if d0 is None: d0 = (P[i] - P[i - 1]); d0 = d0 / (np.linalg.norm(d0) + 1e-30)
        di = P[i + 1] - P[i]; di = di / (np.linalg.norm(di) + 1e-30)
        if arc >= max_step * R or float(d0 @ di) < cmax: keep.append(i); d0 = None
    keep.append(len(P) - 1)
    return np.array(keep)

def read_axis(path):
    A = np.loadtxt(path, delimiter=",", skiprows=1)
    cs = np.unique(A[:, 0]).astype(int)
    return cs, [A[A[:, 0] == c][:, 1:] for c in cs]


# ------------------------------------------------------------------ fields
class Fields:
    pass

def _rest_ratio(meta, R):
    """rest_length_ratio exactly as relax_job.py computes it: length_ratio / (1 + strain under the feeder tension). Returns (ratio, note, exact)."""
    sims = meta.get("simulations") or []
    p = (sims[-1].get("params") if sims else None) or {}
    if not p: return 1.0, "meta.json has no simulation parameters: rest length taken as the as-built length (ratio 1)", False
    lr = float(p.get("length_ratio") or 1.0); T = float(p.get("tension_cN") or 0.0)
    law, ea = p.get("stretch_law") or "", float(p.get("ea") or 0.0)
    if law:
        pts = [(float(a), 0.01 * float(c)) for a, c in (t.split(":") for t in law.split(","))]
        s0 = pts[0][1] / pts[0][0]; K = np.array([0.0] + [a for a, _ in pts]); Tn = np.array([0.0] + [f / s0 for _, f in pts])
        t = 0.01 * T / s0
        slope = (K[-1] - K[-2]) / (Tn[-1] - Tn[-2]) if len(K) > 1 else 1.0
        eps = float(np.interp(t, Tn, K)) if t <= Tn[-1] else float(K[-1] + (t - Tn[-1]) * slope)
    else:
        EA = ea if ea else float(p.get("E") or 0.0) * math.pi * R * R * float(p.get("stretch_scale") or 1.0)
        eps = 0.01 * T / EA if EA else 0.0
    ratio = lr / (1.0 + eps)
    exact = not (p.get("ramp") or 0)
    return ratio, "rest length = as-built chord x %.5f (length_ratio %g, tension %g cN, strain under tension %.5f)%s" % (ratio, lr, T, eps, "" if exact else "; growth stages (ramp) were used, so this is not exact"), exact

_FCACHE = {}
LOOP_HALF_MIN = 0.01     # UNSOURCED display choice: the loop-length colour range is 1 +- h with h = max(clip-th percentile of |ratio - 1|, 0.01), so a field that is flat within 1 % shows one mid colour instead of noise

_cum_at, _loop_sum, _boundaries = lg.cum_at, lg.loop_sum, lg.boundaries

def fields(d):
    """Loop and strain data of one folder, cached while its files do not change."""
    d = Path(d)
    files = [d / n for n in ("meta.json", "fab_axis.csv", "relaxed_axis.csv", "relaxed_l0.csv")]
    key = (str(d), "v3") + tuple((f.stat().st_mtime_ns if f.exists() else 0) for f in files)
    if key in _FCACHE: return _FCACHE[key]
    meta = _rjson(d / "meta.json") or {}
    st = meta.get("structure") or {}; R = meta.get("R"); W = lg.wale_spacing(meta); C = meta.get("C") or st.get("C")          # full-precision W, C first: structure values are rounded to 6 digits and break the exact loop boundaries (loop_grade.wale_spacing)
    M = meta.get("matrix"); tiles = meta.get("tiles")
    if not (R and W and C and M and tiles) or not (d / "fab_axis.csv").exists(): raise HTTPException(409, "this folder has no R, W, C, matrix and fab_axis.csv: no loop data")
    f = Fields(); f.d = d; f.meta = meta; f.R, f.W, f.C = float(R), float(W), float(C)
    f.ncol, f.nrow = len(M[0]) * int(tiles), len(M) * int(tiles); f.units = st.get("units") or ("mm" if meta.get("ne") else "R-units")
    cs, F = read_axis(d / "fab_axis.csv"); f.courses = cs; f.F = F
    f.X0 = [resample(P, f.R) for P in F]
    f.has_relaxed = (d / "relaxed_axis.csv").exists()
    f.Xr = None
    if f.has_relaxed:
        cr, Xr = read_axis(d / "relaxed_axis.csv")
        if list(cr) == list(cs) and all(len(a) == len(b) for a, b in zip(Xr, f.X0)): f.Xr = Xr
    # loop boundaries: exact from the build where possible. beta = boundary position in segment units of the resampled curve (the solver's vertex i of a course is the as-built vertex i).
    f.bidx, f.beta, f.vid0, f.vidF, fallback = [], [], [], [], 0
    for P, X in zip(F, f.X0):
        b, beta = lg.course_boundaries(P, X, f.W, f.ncol); n = len(X)
        if b is not None: vF = np.searchsorted(b, np.arange(len(P)), side="right") - 1
        else: fallback += 1; vF = np.clip((P[:, 0] // f.W).astype(int), 0, f.ncol - 1)          # fallback (older or foreign builds): the first crossing of x = k W along the curve; counted and reported
        f.bidx.append(b); f.beta.append(beta); f.vid0.append(np.clip(np.searchsorted(beta, np.arange(n), side="right") - 1, 0, f.ncol - 1)); f.vidF.append(np.clip(vF, 0, f.ncol - 1))
    f.identity = "loop boundaries from the build (control points on x = k W)" if not fallback else "loop boundaries from the first crossing of x = k W (%d of %d courses had no exact build boundaries)" % (fallback, len(cs))
    f.l_asb = [np.linalg.norm(np.diff(X, axis=0), axis=1) for X in f.X0]
    nc = len(cs)
    arc = lambda L: np.array([_loop_sum(L[i], f.beta[i]) for i in range(nc)])
    f.span = np.array([np.diff(b) for b in f.beta])                        # segments (fractional) per loop
    f.arc_asb = arc(f.l_asb)
    f.mean_asb = float(f.arc_asb[f.arc_asb > 0].mean())
    f.rest_src, f.rest_note, f.rest_exact = "reconstructed", "", False
    f.l_rel = f.arc_rel = f.l0 = f.strain = f.strain_grid = f.rest_sum = f.rest_rel = None
    f.ratio, _n, _e = _rest_ratio(meta, f.R); f.rest0_mean = f.ratio * f.mean_asb      # the as-built rest length of a loop is ratio x its as-built chord length
    if f.Xr is not None:
        f.l_rel = [np.linalg.norm(np.diff(X, axis=0), axis=1) for X in f.Xr]; f.arc_rel = arc(f.l_rel)
        l0file = d / "relaxed_l0.csv"
        if l0file.exists():
            T = np.loadtxt(l0file, delimiter=",", skiprows=1); f.l0 = [T[T[:, 0] == c][:, 2] for c in cs]
            f.rest_src, f.rest_note, f.rest_exact = "saved", "rest lengths read from relaxed_l0.csv", True
            if any(len(a) != len(b) for a, b in zip(f.l0, f.l_rel)): raise HTTPException(409, "relaxed_l0.csv does not match relaxed_axis.csv")
        else:
            f.rest_note = _n; f.l0 = [l * f.ratio for l in f.l_asb]
        f.rest_sum = arc(f.l0)
        f.rest_rel = np.where(f.arc_asb > 0, f.rest_sum / (f.ratio * np.where(f.arc_asb > 0, f.arc_asb, 1.0)), 1.0)          # each loop against its OWN as-built rest length (ratio x its as-built chord sum); 1 where the loop has no length
        f.strain = [lr / l0 - 1.0 for lr, l0 in zip(f.l_rel, f.l0)]
        f.strain_grid = np.array([_loop_sum(f.strain[i], f.beta[i]) / np.maximum(f.span[i], 1e-12) for i in range(nc)])
    f.mig = None          # filled on first use by migration_grid()
    if len(_FCACHE) >= 3: _FCACHE.pop(next(iter(_FCACHE)))
    _FCACHE[key] = f
    return f

def migration_grid(f):
    """(courses x loops array of the relative change of the yarn MATERIAL in each loop, NaN where unknown; number of courses with no matched crossings).
    Same computation as scripts/tools/measure_migration.py: crossings = runs of axis points closer than 2.3 R to a neighbouring course; since 2026-12-11 each BUILT crossing
    is followed on its own (tracked(): still a contact within half a crossing spacing on both courses; folding makes and breaks other contacts), lost ones are skipped
    (loops beyond the outermost followed crossing at a yarn end are NaN); each built loop boundary is carried to the relaxed yarn by those crossings, and the loop's yarn = the relaxed arc between its carried boundaries."""
    if f.mig is not None: return f.mig
    if f.Xr is None: raise HTTPException(404, "no relaxed axis for this folder")
    Cb = {c: X for c, X in zip(f.courses, f.X0)}; Ca = {c: X for c, X in zip(f.courses, f.Xr)}
    bounds = {c: lg.cum_at(np.r_[0.0, np.cumsum(l)], beta) for c, l, beta in zip(f.courses, f.l_asb, f.beta)}
    ch = mmig.loop_material_shape(Cb, Ca, f.ncol) if len(f.courses) > 1 and min(map(len, f.Xr)) >= 8*f.ncol else mmig.loop_material(Cb, Ca, f.R, bounds)          # S10 22 Dec: loop boundaries from the loops' own shape; the crossings only for a polyline too coarse to show its loops
    g = np.full((len(f.courses), f.ncol), np.nan); miss = 0
    for i, c in enumerate(f.courses):
        if ch[c] is None: miss += 1
        else: g[i] = np.where(f.arc_asb[i] > 0, ch[c], np.nan)
    f.mig = (g, miss)
    return f.mig

def _vertex_values(f, field, variant):
    """(values per source vertex in the file order of the variant's axis csv, the field actually used).
    loop    = restlen when the run has saved rest lengths and the relaxed state is asked for, otherwise looplen
    looplen = yarn ARC LENGTH of each loop in the shown geometry / as-built mean loop length (geometric: does not show migration)
    restlen = SUM OF THE REST LENGTHS l0 of each loop / THE SAME LOOP'S OWN as-built rest length (ratio x its as-built chord sum; needs relaxed_l0.csv): 1 = unchanged, so as-built differences between loop types are not shown as migration
    strain  = axial strain of the relaxed fabric, per vertex"""
    if field == "loop": field = "restlen" if (variant == "relaxed" and f.rest_src == "saved") else "looplen"
    if field in ("looplen", "restlen"):
        if variant == "relaxed":
            if f.Xr is None: raise HTTPException(404, "no relaxed axis for this folder")
            if field == "restlen":
                if f.rest_src != "saved": raise HTTPException(404, "the rest lengths after the relaxation are not saved for this run (no relaxed_l0.csv)")
                grid = f.rest_rel
            else: grid = f.arc_rel / f.mean_asb
            ids = f.vid0
        else:
            if field == "restlen": raise HTTPException(404, "the as-built rest length is the as-built loop length times a constant: use the loop length")
            grid, ids = f.arc_asb / f.mean_asb, f.vidF
        return np.concatenate([grid[i][ids[i]] for i in range(len(f.courses))]), field
    if field == "strain":
        if variant != "relaxed" or f.strain is None: raise HTTPException(404, "strain is defined for the relaxed fabric only")
        out = []
        for s_ in f.strain:
            v = np.empty(len(s_) + 1); v[0] = s_[0]; v[-1] = s_[-1]; v[1:-1] = (s_[:-1] + s_[1:]) / 2.0; out.append(v)
        return np.concatenate(out), "strain"
    if field == "fabric":          # in-surface fabric strain per stitch against the build (fabric_strain.py); the baseline is the build itself, so 0
        if variant == "relaxed":
            if f.Xr is None: raise HTTPException(404, "no relaxed axis for this folder")
            area = fstr.grid_strain(fstr.loop_centres(f.X0, f.vid0, f.ncol), fstr.loop_centres(f.Xr, f.vid0, f.ncol))[2]
            return fstr.per_vertex(area, f.vid0), "fabric"
        return fstr.per_vertex(np.zeros((len(f.courses), f.ncol)), f.vidF), "fabric"
    if field == "stitch":          # 1 = front (knit) loop, 2 = back (purl) loop, seen from the technical face: the loop of course c is the entry of matrix row c (checked on the built crossings: how the loop passes through the one below)
        if variant == "relaxed" and f.Xr is None: raise HTTPException(404, "no relaxed axis for this folder")
        M = np.asarray(f.meta["matrix"], int); M = 3 - M if (f.meta.get("structure") or {}).get("swap_types") else M; ids = f.vid0 if variant == "relaxed" else f.vidF
        return np.concatenate([M[c % len(M)][ids[i] % M.shape[1]] for i, c in enumerate(f.courses)]).astype(float), "stitch"
    if field == "migration":          # yarn material per loop against the build (sliding through crossings); the baseline is the build itself, so 0
        if variant == "relaxed":
            grid = migration_grid(f)[0]
            return np.concatenate([grid[i][f.vid0[i]] for i in range(len(f.courses))]), "migration"
        return np.concatenate([np.zeros(len(v)) for v in f.vidF]), "migration"
    raise HTTPException(422, "field must be loop, looplen, restlen, strain, fabric, migration or stitch")


# ------------------------------------------------------------------ colour maps
# loop length: yellow (shortest) to dark blue (longest), a reversed-viridis style ramp. Stops: viridis yellow, light green, teal, blue-green, blue, dark blue.
LOOP_STOPS = np.array([(253, 231, 37), (122, 209, 81), (34, 168, 132), (42, 120, 142), (65, 68, 135), (28, 31, 102)], float)
STRAIN_NEUTRAL, STRAIN_RED, STRAIN_GREEN = np.array((235, 235, 235), float), np.array((200, 40, 40), float), np.array((30, 150, 70), float)

def ramp(stops, t):
    t = np.clip(t, 0.0, 1.0) * (len(stops) - 1); i = np.minimum(t.astype(int), len(stops) - 2); u = (t - i)[:, None]
    return stops[i] * (1 - u) + stops[i + 1] * u

LOOP_NOTES = {"looplen": "geometric arc length - does not show migration", "restlen": "rest length l0 of each loop against its own as-built value - shows migration"}

def colour_values(field, vals, flip, clip):
    """(uint8 RGB per value, legend dict). Loop fields: the range is 1 +- h, h = max(clip-th percentile of |value - 1|, LOOP_HALF_MIN): yellow = shorter than the as-built mean, dark blue = longer,
    so a few outlier loops cannot compress everything else into one colour (the old min-to-max range did). Non-finite values (a failed run) get the centre colour and are left out of the
    range, so the legend stays valid JSON (a NaN in X-Legend broke JSON.parse in the page, 2026-11-26)."""
    vals = np.asarray(vals, float); fin = np.isfinite(vals); fv = vals[fin] if fin.any() else np.zeros(1)
    if field == "stitch":          # two classes, no scale: K's colours (26 Nov 2026: red = knit)
        return np.where(vals[:, None] == 1, STITCH_FRONT, STITCH_BACK).astype(np.uint8), dict(field=field, label="loop type, seen from the technical face", classes=[["front loop (knit)", STITCH_FRONT.tolist()], ["back loop (purl)", STITCH_BACK.tolist()]])
    if field in ("looplen", "restlen"):
        h = max(float(np.percentile(np.abs(fv - 1.0), clip)), LOOP_HALF_MIN); lo, hi = 1.0 - h, 1.0 + h
        t = np.where(fin, (vals - lo) / (2 * h), 0.5)
        lab = "loop yarn length (arc length as drawn)" if field == "looplen" else "loop rest length l0"
        return ramp(LOOP_STOPS, t).round().astype(np.uint8), dict(vmin=lo, vmax=hi, centre=1.0, half_width=h, min_half_width=LOOP_HALF_MIN, data_min=float(fv.min()), data_max=float(fv.max()), clip_percentile=clip, non_finite=int((~fin).sum()),
                                                                  stops=LOOP_STOPS.astype(int).tolist(), label=lab + (" / as-built mean" if field == "looplen" else " / its own as-built rest length"), centre_label=("as-built mean" if field == "looplen" else "own as-built"), note=LOOP_NOTES[field], field=field, ticks=[lo, 1.0, hi], end_labels=["shorter", "longer"])
    if field == "migration":          # diverging: blue = less yarn in the loop than built, grey = as built, orange = more; loops with no matched crossings dark grey
        c = max(float(np.percentile(np.abs(fv), clip)), LOOP_HALF_MIN)
        t = np.clip(np.where(fin, vals, 0.0) / c, -1, 1)[:, None]
        rgb = np.where(t >= 0, STRAIN_NEUTRAL + (MIG_MORE - STRAIN_NEUTRAL) * t, STRAIN_NEUTRAL + (MIG_LESS - STRAIN_NEUTRAL) * (-t))
        rgb[~fin] = MIG_UNKNOWN
        return rgb.round().astype(np.uint8), dict(vmin=-c, vmax=c, centre=0.0, centre_label="as built", half_width=c, min_half_width=LOOP_HALF_MIN, data_min=float(fv.min()), data_max=float(fv.max()),
                                                  clip_percentile=clip, non_finite=int((~fin).sum()), unknown_colour=MIG_UNKNOWN.astype(int).tolist(), field=field,
                                                  stops=[MIG_LESS.astype(int).tolist(), STRAIN_NEUTRAL.astype(int).tolist(), MIG_MORE.astype(int).tolist()], end_labels=["less yarn", "more yarn"],
                                                  label=MIGRATION_LABEL, ticks=[-c, 0.0, c], note=MIGRATION_NOTE + ("; %d vertices in loops with no matched crossings are dark grey" % int((~fin).sum()) if (~fin).any() else ""))
    c = float(np.percentile(np.abs(fv), clip)) or LOOP_HALF_MIN          # all zero (the baseline is the build): a legend of +-1 %, not of +-0.000
    t = np.clip(np.where(fin, vals, 0.0) / c, -1, 1)[:, None]
    pos, neg = (STRAIN_GREEN, STRAIN_RED) if flip else (STRAIN_RED, STRAIN_GREEN)       # default: tension red, compression green
    rgb = np.where(t >= 0, STRAIN_NEUTRAL + (pos - STRAIN_NEUTRAL) * t, STRAIN_NEUTRAL + (neg - STRAIN_NEUTRAL) * (-t))
    return rgb.round().astype(np.uint8), dict(vmin=-c, vmax=c, tension=("green" if flip else "red"), compression=("red" if flip else "green"), neutral=STRAIN_NEUTRAL.astype(int).tolist(),
                                              stops=[neg.astype(int).tolist(), STRAIN_NEUTRAL.astype(int).tolist(), pos.astype(int).tolist()], end_labels=["compression", "tension"],
                                              centre_label="as built" if field == "fabric" else "unstretched", label=FABRIC_LABEL if field == "fabric" else "yarn axial strain (relaxed fabric)", ticks=[-c, 0.0, c], clip_percentile=clip)

STITCH_FRONT, STITCH_BACK = np.array((205, 60, 50)), np.array((55, 155, 85))
FABRIC_LABEL = "fabric strain (area, per stitch, against the build)"
MIGRATION_LABEL = "yarn length change per loop, against the build (yarn slid through the crossings)"
MIGRATION_NOTE = "relative change of the yarn in each loop, loop boundaries carried by the crossings (scripts/tools/measure_migration.py); 0 = as built"
MIG_LESS, MIG_MORE, MIG_UNKNOWN = np.array((40, 90, 200), float), np.array((225, 120, 20), float), np.array((70, 70, 70), float)          # display colours (no physical meaning)

def infinite_colour_bytes(d, field, clip):
    """Colours of the infinite (periodic tile) view: per-vertex values written by sim_suite.py into infinite/colour_values.npz, in the order of infinite/relaxed_axis.csv."""
    q = Path(d) / "infinite"; z = q / "colour_values.npz"; mf = q / "relaxed_tube.bin"
    if not (z.exists() and mf.exists()): raise HTTPException(404, "no infinite (periodic) result yet")
    if field not in ("loop", "fabric"): raise HTTPException(404, "the infinite view has loop length and fabric strain only")
    with np.load(z) as zz: vals = zz[field]
    rgb, legend = colour_values("looplen" if field == "loop" else "fabric", vals, False, clip)
    if field == "loop": legend["label"] = "loop yarn length (periodic tile) / its own as-built length"
    R = float((_rjson(q / "meta.json") or {}).get("R") or 1.0); curves = read_axis(q / "relaxed_axis.csv")[1]
    with open(mf, "rb") as fh: nv = int(np.frombuffer(fh.read(16)[8:12], "<u4")[0])
    try: idx = tube_layout(curves, R, nv)[0]
    except HTTPException: idx = mesh_layout(curves, mf, nv, R)          # S11 23 Dec: a mesh drawn with smoothed yarns (build_knit.smooth_coarse)
    return rgb[idx].tobytes(), legend


# ------------------------------------------------------------------ vertex layout of the served geometry
def _served_mesh_file(rid, d, variant):
    rel = variant == "relaxed"
    if is_run(rid):
        base = d if (rel and (d / "relaxed_tube.bin").exists()) else cache_dir(rid)
        return base / ("relaxed_tube.bin" if rel else "fab_tube.bin")
    hits = sorted(h for h in d.glob("*_tube.bin") if h.name.startswith("relaxed_") == rel)
    if not hits: raise HTTPException(404, "no tube mesh yet; open the view first")
    return hits[0]

def tube_layout(curves, R, nv):
    """Source-vertex index (into the concatenated curves) of every vertex of a mesh written by build_knit.write_obj: per course n rings of `sides` vertices, then the two end-cap vertices.
    `sides` is solved from the vertex count."""
    offs = np.cumsum([0] + [len(c) for c in curves]); kept = []
    for c, o in zip(curves, offs):
        k = decim_idx(c, R); P = c[k]
        k = k[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-9]]
        kept.append(k + o)
    rings = sum(len(k) for k in kept)
    if rings == 0 or (nv - 2 * len(curves)) % rings: raise HTTPException(409, "the mesh vertex count does not fit this axis (%d vertices, %d rings)" % (nv, rings))
    sides = (nv - 2 * len(curves)) // rings
    if sides < 3: raise HTTPException(409, "the mesh vertex count does not fit this axis")
    idx = np.concatenate([np.concatenate([np.repeat(k, sides), [k[0], k[-1]]]) for k in kept])
    return idx, sides

def mesh_layout(curves, mf, nv, R):
    """Source-vertex index of every tube vertex, read from the mesh itself (2026-12-06, K: loop colour failed on large meshes): for meshes whose rings tube_layout cannot
    re-derive (build_knit coarsens large baseline tubes from its own curve; shell_fold draws at the effective radius, which changes the decimation). The faces split the
    mesh into one block per course (no triangle joins two courses); each block is n rings of `sides` vertices + 2 cap vertices (build_knit.sweep_tube); each ring maps to the
    nearest axis point of ITS OWN course, so touching yarns are never confused."""
    from scipy.spatial import cKDTree
    with open(mf, "rb") as fh: nf = int(np.frombuffer(fh.read(16)[12:16], "<u4")[0])
    V = np.memmap(mf, dtype="<f4", mode="r", offset=16, shape=(nv, 3)); F = np.memmap(mf, dtype="<u4", mode="r", offset=16 + 12 * nv, shape=(nf, 3))
    lo, hi = F.min(1).astype(np.int64), F.max(1).astype(np.int64)
    cover = np.cumsum(np.bincount(lo + 1, minlength=nv + 1) - np.bincount(hi + 1, minlength=nv + 1))          # faces spanning the gap between vertex b-1 and b
    cuts = np.r_[0, np.flatnonzero(cover[1:nv] == 0) + 1, nv]
    if len(cuts) - 1 != len(curves): raise HTTPException(409, "the mesh has %d separate yarns, the axis %d courses" % (len(cuts) - 1, len(curves)))
    sides = int((F[(lo < cuts[1]) & (hi >= cuts[1] - 1)] == cuts[1] - 1).any(1).sum())          # triangles of the end-cap fan of the first yarn
    offs = np.cumsum([0] + [len(c) for c in curves]); out, far = [], []
    for k, c in enumerate(curves):
        s, e = cuts[k], cuts[k + 1]
        if sides < 3 or (e - s - 2) % sides: raise HTTPException(409, "the mesh vertex count does not fit a tube layout")
        cen = np.asarray(V[s:e - 2], float).reshape(-1, sides, 3).mean(1)
        dist, j = cKDTree(c).query(cen); far.append(np.median(dist))
        out.append(np.concatenate([np.repeat(j, sides), [j[0], j[-1]]]) + offs[k])
    if float(np.median(far)) > 0.5 * R: raise HTTPException(409, "the mesh does not match this axis (ring centres are far from the yarn centre)")
    return np.concatenate(out)

def _check_layout(V, idx, pts, R):
    """Sanity check: the vertices must lie one yarn radius from their source point (guards against a mesh that was built from another axis)."""
    n = len(idx); sel = np.linspace(0, n - 1, min(n, 400)).astype(int)
    dist = np.linalg.norm(V[sel] - pts[idx[sel]], axis=1)
    if not np.all(np.isfinite(dist)) or float(np.median(np.abs(dist - R))) > 0.25 * R: raise HTTPException(409, "the mesh does not match this axis (vertices are not one yarn radius from the yarn centre)")

_ICACHE = {}          # (axis and mesh with their times) -> source point of every mesh vertex: 1 to 2 s for a large fabric, the same for every colour of one shape (25 Dec)
def colour_bytes(rid, field, variant, kind, flip, clip):
    d = view_dir(rid); f = fields(d); vals, field = _vertex_values(f, field, variant)
    rgb, legend = colour_values(field, vals, flip, clip)
    curves = f.Xr if variant == "relaxed" else f.F
    pts = np.vstack(curves)
    if kind == "tube":
        mf = _served_mesh_file(rid, d, variant)
        if not mf.exists(): raise HTTPException(404, "no tube mesh yet; open the view first")
        key = (str(mf), mf.stat().st_mtime_ns, (d / ("relaxed_axis.csv" if variant == "relaxed" else "fab_axis.csv")).stat().st_mtime_ns); idx = _ICACHE.get(key)
        if idx is None:
            with open(mf, "rb") as fh:
                head = fh.read(16); nv = int(np.frombuffer(head[8:12], "<u4")[0])
            V = np.memmap(mf, dtype="<f4", mode="r", offset=16, shape=(nv, 3))
            try: idx, _ = tube_layout(curves, f.R, nv); _check_layout(V, idx, pts, f.R)
            except HTTPException:
                try: idx = mesh_layout(curves, mf, nv, f.R)          # coarsened or effective-radius tubes: read the layout from the mesh
                except HTTPException:          # shortcut: legacy meshes of another writer (no per-course blocks): nearest axis point per vertex; may bleed between courses exactly where yarns touch
                    from scipy.spatial import cKDTree
                    dist, idx = cKDTree(pts).query(np.asarray(V, float))
                    if float(np.median(dist)) > 1.5 * f.R: raise HTTPException(409, "the mesh does not match this axis")
            while len(_ICACHE) >= 40: _ICACHE.pop(next(iter(_ICACHE)), None)
            _ICACHE[key] = idx
        return rgb[idx].tobytes(), legend
    if kind == "axis":
        keeps, o = [], 0
        for c in curves: keeps.append(decim_idx(c, f.R, 1.0, 8.0) + o); o += len(c)
        return rgb[np.concatenate(keeps)].tobytes(), legend
    raise HTTPException(422, "kind must be tube or axis")


# ------------------------------------------------------------------ endpoints (read only)
def _hist(vals, bins=60):
    v = vals[np.isfinite(vals)]
    if not len(v): return dict(edges=[], counts=[])
    c, e = np.histogram(v, bins=bins)
    return dict(edges=e.tolist(), counts=c.tolist())

def _stats(v):
    v = v[np.isfinite(v)]
    return dict(n=int(len(v)), min=float(v.min()), max=float(v.max()), mean=float(v.mean()), median=float(np.median(v)), p02=float(np.percentile(v, 2)), p98=float(np.percentile(v, 98))) if len(v) else dict(n=0)

def _grid(a): return [[(None if not np.isfinite(x) else float(x)) for x in row] for row in a]

@router.get("/api/results/{rid}/info")
def info(rid: str):
    """A result-like record for a run, so the viewer list and info panel work unchanged."""
    d = view_dir(rid)
    m = _rjson(d / "meta.json") or {}; st = _rjson(d / "state.json") or {}; stat = _rjson(d / "status.json") or {}
    params = stat.get("params") or {}
    has_rel = (d / "relaxed_axis.csv").exists()
    name = "%s run %s" % tuple(RUN_ID_RE.match(rid).groups()) if is_run(rid) else m.get("name", rid)
    lines = ["Run viewer: read-only view of campaign run %s" % name, "Run parameters: %s" % json.dumps(params)] + list(m.get("info") or [])
    return dict(id=rid, created=m.get("created"), name=name, label=name, units=(m.get("structure") or {}).get("units", ""), R=m.get("R"), info=lines, settings=params, report="",
                matrix_text=("%d x %d stitches per unit" % (len(m["matrix"][0]), len(m["matrix"]))) if m.get("matrix") else "", n_sims=len(m.get("simulations") or []),
                sim=dict(state=st.get("state") or "none", has_relaxed=has_rel, relaxed_at=int((d / "relaxed_axis.csv").stat().st_mtime) if has_rel else 0),
                campaign=RUN_ID_RE.match(rid).group(1) if is_run(rid) else None, run=RUN_ID_RE.match(rid).group(2) if is_run(rid) else None)

@router.get("/api/results/{rid}/field-info")
def field_info(rid: str, field: str = "loop", variant: str = "baseline", flip: int = 0, clip: float = CLIP_PERCENTILE):
    d = view_dir(rid); f = fields(d); vals, fu = _vertex_values(f, field, variant)
    _, legend = colour_values(fu, vals, bool(flip), clip)
    notes = []
    if fu in ("looplen", "restlen"):
        notes.append(LOOP_NOTES[fu].capitalize() + ".")
        notes.append("Loop = one stitch of one course; identity: %s. Lengths are chord sums of the solver's resampled yarn, with the two segments at a loop boundary split in proportion; %s." % (f.identity, "divided by the as-built mean over all %d loops (%.4g)" % (int((f.arc_asb > 0).sum()), f.mean_asb) if fu == "looplen" else "each loop's rest length is divided by that loop's own as-built rest length (= its as-built chord sum x %.5f), so 1 = unchanged" % f.ratio))
        notes.append("UNSOURCED display choice: colour range = 1 +- h, h = max(%g-th percentile of |value - 1|, %g); here h = %.4g, data range %.4f to %.4f." % (clip, LOOP_HALF_MIN, legend["half_width"], legend["data_min"], legend["data_max"]))
        if fu == "restlen": notes.append("Per-loop reference: as-built differences between loop types (spread %.1f %% of the mean loop length) are NOT shown. The start is taken as ratio x the as-built chord, i.e. uniform: a starting loop-length grade (--loop-grade) therefore appears as change." % (100 * float(f.arc_asb.max() - f.arc_asb.min()) / f.mean_asb))
        if fu == "looplen" and variant == "relaxed":
            if f.strain is not None: notes.append("The geometric arc length follows the rest length only through l = l0 (1 + strain), so it can show migration larger than the elastic strain (here up to about %.2f %%) and nothing smaller." % (100 * float(np.abs(np.concatenate(f.strain)).max())))
            if f.rest_src != "saved": notes.append("This run has no relaxed_l0.csv (runs made before commit c325e07 did not save it). Its colouring cannot be used as evidence for or against loop-length migration.")
    elif fu == "fabric":
        notes += [fstr.__doc__.splitlines()[1].strip(), "UNSOURCED display choice: colour range = +-%g-th percentile of |strain|." % clip]
    elif fu == "migration":
        notes.append("Yarn material in each loop against the build: the yarn is nearly inextensible, so its arc length is a material coordinate; the crossings with the neighbouring courses fix the loop in the structure, and yarn that slides through a crossing moves from one loop into the next (Poincloux et al. 2018). Each built loop boundary is carried to the relaxed yarn by the crossings around it; the value is the relaxed arc between the carried boundaries / the built arc - 1.")
        notes.append("Crossings are matched in order for each course-neighbour pair (as measure_migration.py); where a pair lost crossings at the yarn ends (cut edges) only those end crossings are trimmed and the interior is still matched. Loops reaching beyond the outermost matched crossing at such an end, and courses with no matched pair, have no value (dark grey)." + (" Here %d of %d courses have no matched crossings and %d of %d loops have no value." % (migration_grid(f)[1], len(f.courses), int(np.isnan(migration_grid(f)[0]).sum()), migration_grid(f)[0].size) if variant == "relaxed" else ""))
        notes.append("Unlike 'restlen', this does not depend on the solver's rest lengths: with the capstan transfer off the rest lengths barely change while the yarn still slides through the crossings.")
        notes.append("UNSOURCED display choice: colour range = +-h, h = max(%g-th percentile of |change|, %g)." % (clip, LOOP_HALF_MIN))
    else:
        notes += ["Axial strain of the relaxed fabric = segment length / rest length - 1. It is not stretch-test strain.", f.rest_note,
                  "Rest-length migration during the relaxation is %s." % ("included (saved rest lengths)" if f.rest_src == "saved" else "NOT included: after relaxation the rest lengths are not saved"),
                  "UNSOURCED display choice: colour range = +-%g-th percentile of |strain|." % clip]
    return dict(field=fu, requested=field, variant=variant, legend=legend, mean_loop_asbuilt=f.mean_asb, n_loops=int((f.arc_asb > 0).sum()), rest_source=f.rest_src, rest_exact=f.rest_exact, identity=f.identity, notes=[n for n in notes if n])

@router.get("/api/results/{rid}/colors")
def colors(rid: str, field: str = "loop", variant: str = "baseline", kind: str = "tube", flip: int = 0, clip: float = CLIP_PERCENTILE, t: int = 0):          # t: as for /mesh
    if variant not in ("baseline", "relaxed", "infinite") or not (50.0 <= clip <= 100.0): raise HTTPException(422, "bad variant or clip")
    if variant == "infinite":
        if is_run(rid) or kind != "tube": raise HTTPException(404, "the infinite view exists for simulator results, as a tube")
        data, legend = infinite_colour_bytes(view_dir(rid), field, clip)
    else: data, legend = colour_bytes(rid, field, variant, kind, bool(flip), clip)
    return Response(data, media_type="application/octet-stream", headers={"X-Count": str(len(data) // 3), "X-Legend": json.dumps(legend)} | ({"Cache-Control": "private, max-age=3600"} if t else {}))          # gzipped by the app: whole loops have one colour, so it shrinks a lot

@router.get("/api/results/{rid}/loops")
def loops(rid: str):
    d = view_dir(rid); f = fields(d)
    out = dict(ncourse=len(f.courses), ncol=f.ncol, mean_loop_asbuilt=f.mean_asb, units=f.units, asbuilt=_grid(np.where(f.arc_asb > 0, f.arc_asb, np.nan)),
               relaxed=_grid(np.where(f.arc_rel > 0, f.arc_rel, np.nan)) if f.arc_rel is not None else None,
               ratio_asbuilt=_grid(np.where(f.arc_asb > 0, f.arc_asb / f.mean_asb, np.nan)), ratio_relaxed=_grid(np.where(f.arc_rel > 0, f.arc_rel / f.mean_asb, np.nan)) if f.arc_rel is not None else None,
               rest_ratio=(_grid(np.where(f.rest_sum > 0, f.rest_sum / f.rest0_mean, np.nan)) if f.rest_sum is not None and f.rest_src == "saved" else None), rest_source=f.rest_src, identity=f.identity,
               note="Loop = one stitch of one course (%s). Lengths are chord sums of the solver's resampled yarn, the two segments at a loop boundary split in proportion." % f.identity)
    return out

@router.get("/api/results/{rid}/strain")
def strain(rid: str, step: int = 0):
    """Axial strain of the relaxed fabric. `step` is reserved for a later stretch-test state (0 = the relaxed fabric); other values are refused."""
    if step != 0: raise HTTPException(400, "stretch-test steps are not available: only the relaxed fabric (step 0)")
    d = view_dir(rid); f = fields(d)
    if f.strain is None: raise HTTPException(404, "no relaxed axis for this folder")
    allv = np.concatenate(f.strain)
    return dict(label="axial strain of the relaxed fabric", step=0, units="dimensionless", stats=_stats(allv), hist=_hist(allv, 80), ncourse=len(f.courses), ncol=f.ncol, grid=_grid(f.strain_grid),
                rest_source=f.rest_src, rest_exact=f.rest_exact, notes=[f.rest_note, "Rest-length migration during the relaxation is %s." % ("included" if f.rest_src == "saved" else "not included (rest lengths after relaxation are not saved)")])

@router.get("/api/results/{rid}/fold")
def fold(rid: str):
    """Height profile of the relaxed fabric along each direction: the cell-mean heights after removing a best-fit plane (campaigns/README.md, fold_amplitude_mm), averaged across the other direction."""
    d = view_dir(rid); f = fields(d)
    if f.Xr is None: raise HTTPException(404, "no relaxed axis for this folder")
    P = np.vstack(f.Xr); P = P[np.isfinite(P).all(1)]          # non-finite rows (a failed run) are left out (they made this route fail with 500, 2026-11-26)
    if len(P) < 20: raise HTTPException(409, "the relaxed axis has too few finite points for a height profile")
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; xc, yc = x - x.mean(), y - y.mean()
    A = np.c_[xc, yc, np.ones_like(xc)]; res = z - A @ np.linalg.lstsq(A, z, rcond=None)[0]
    xe = np.linspace(x.min(), x.max(), f.ncol + 1); ye = np.linspace(y.min(), y.max(), f.nrow + 1)
    cnt, _, _ = np.histogram2d(y, x, bins=[ye, xe])
    if (cnt == 0).mean() > 0.10: raise HTTPException(409, "too many empty cells to form a height profile")
    s, _, _ = np.histogram2d(y, x, bins=[ye, xe], weights=res); g = np.where(cnt > 0, s / np.maximum(cnt, 1), np.nan)
    px, py = np.nanmean(g, axis=0), np.nanmean(g, axis=1)
    cam = d.parent.parent if is_run(rid) else None
    spec = _rjson(cam / "spec.json") if cam else None; met = _rjson(d / "metrics.json") or {}
    return dict(units=f.units, x_mm=((xe[:-1] + xe[1:]) / 2).tolist(), y_mm=((ye[:-1] + ye[1:]) / 2).tolist(), profile_course=[None if not np.isfinite(v) else float(v) for v in px],
                profile_wale=[None if not np.isfinite(v) else float(v) for v in py], direction=met.get("fold_direction"), amplitude=met.get("fold_amplitude_mm"), local_amplitude=met.get("fold_local_amplitude_mm"),
                turn_x_rad=met.get("fold_turn_x_rad"), turn_y_rad=met.get("fold_turn_y_rad"), threshold_rad=((spec or {}).get("thresholds") or {}).get("fold_min_turn_rad"),
                threshold_note="The fold threshold is a classification choice written in the campaign's spec.json, not a physical constant (UNSOURCED).",
                note="profile_course = mean height along x (courses direction), profile_wale = mean height along y (wales direction); heights after removing a best-fit plane.")

@router.get("/api/results/{rid}/tube-status")
def tube_status(rid: str):
    view_dir(rid)                                         # unknown names and paths are refused (404)
    if not is_run(rid): return dict(stages=[])
    c = CAMPAIGNS / RUN_ID_RE.match(rid).group(1) / "cache" / RUN_ID_RE.match(rid).group(2)
    out = []
    for p in sorted(c.glob("progress_*.json")) if c.is_dir() else []:
        j = _rjson(p) or {}; j["file"] = p.stem.replace("progress_", ""); out.append(j)
    sizes = {p.name: p.stat().st_size for p in c.glob("*") if p.is_file() and not p.name.startswith("progress_")} if c.is_dir() else {}
    return dict(stages=out, cache_files=sizes)


# ------------------------------------------------------------------ pages (static files, re-read on every request like index.html)
from fastapi.responses import HTMLResponse

def _static(name, media, cache="no-cache"):
    return Response((HERE / name).read_text(encoding="utf8"), media_type=media, headers={"Cache-Control": cache})

@router.get("/strain", response_class=HTMLResponse)
def page_strain(): return _static("strain.html", "text/html; charset=utf-8")

@router.get("/run", response_class=HTMLResponse)
def page_run(): return _static("run.html", "text/html; charset=utf-8")

@router.get("/strain.js")
def js_strain(): return _static("strain.js", "application/javascript")

@router.get("/run.js")
def js_run(): return _static("run.js", "application/javascript")

@router.get("/vendor/three.module.min.js")
def js_three(): return _static("vendor/three.module.min.js", "application/javascript", "max-age=604800")          # three.js 0.160.0, local copy (S11 22 Dec): the 3D views need no internet
@router.get("/vendor/OrbitControls.js")
def js_orbit(): return _static("vendor/OrbitControls.js", "application/javascript", "max-age=604800")
@router.get("/viewer_core.js")
def js_core(): return _static("viewer_core.js", "application/javascript")


if __name__ == "__main__":
    if len(sys.argv) == 7 and sys.argv[1] == "gen":
        try: _gen(sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
        except Exception as e:
            try: Path(sys.argv[6]).write_text(json.dumps(dict(stage="failed", finished=True, error=str(e))))
            except Exception: pass
            raise
    else: sys.exit("usage: runview.py gen <axis.csv> <out.bin> <R> <sides> <progress.json>")
