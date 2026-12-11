"""Yarn-migration colour field (runview field 'migration', 2026-12-10): yarn material per loop against the build, loop boundaries carried by the crossings
(scripts/tools/measure_migration.py loop_material). Checks: (1) a synthetic course with one crossing slid by a known amount gives the expected per-loop signs and values,
course total conserved; (2) the colour map puts less yarn on the blue side and more on the orange side; (3) the endpoint on a copy of a real result returns one colour per
tube / axis vertex, 0 on the baseline, and the existing restlen field still works. Run from the repo root:  venv/Scripts/python.exe tests/test_migration_map.py"""
import os, sys, json, shutil, pathlib
P = pathlib.Path(__file__).resolve().parent.parent; SM = P / "smoke_test"
os.environ["AUX_AUTORESUME"] = "0"
sys.path.insert(0, str(P / "webui")); sys.path.insert(0, str(P / "scripts")); sys.path.insert(0, str(P / "scripts" / "tools"))
import numpy as np
import measure_migration as mm
ok = True
def check(label, cond, extra=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + label, "" if cond else extra)

# ---- (1) synthetic: course 0 straight along x (0..10, unit R); course 1 touches it at x = 2, 4, 6, 8 (far elsewhere); in the relaxed state the touch at x = 4 sits at x = 3.5
R = 0.1
def course0(): x = np.linspace(0, 10, 1001); return np.c_[x, np.zeros_like(x), np.zeros_like(x)]
def course1(touch):
    x = np.linspace(0, 10, 1001); y = np.full_like(x, 1.0)
    for t in touch: y = np.minimum(y, 2 * R + 10 * np.abs(x - t))          # close (2R) only near each touch point
    return np.c_[x, y, np.zeros_like(x)]
Cb = {0: course0(), 1: course1([2, 4, 6, 8])}; Ca = {0: course0(), 1: course1([2, 3.5, 6, 8])}
ch = mm.loop_material(Cb, Ca, R, {0: np.array([0.0, 3.0, 5.0, 10.0])}, method='order')[0]
want = np.array([2.75 / 3 - 1, 2.0 / 2 - 1, 5.25 / 5 - 1])          # boundary 3 -> 2 + 1.5/2 = 2.75, boundary 5 -> 3.5 + 2.5/2 = 4.75
check("synthetic sliding: per-loop change as expected (less yarn before the slid crossing, more after)", ch is not None and np.allclose(ch, want, atol=2e-3), (ch, want))
check("synthetic sliding: total yarn of the course conserved", ch is not None and abs(float(np.dot(ch, [3, 2, 5]))) < 2e-2, ch)
same = mm.loop_material(Cb, Cb, R, {0: np.array([0.0, 3.0, 5.0, 10.0])})[0]          # default (tracked) match
check("no sliding: zero change", same is not None and np.allclose(same, 0, atol=1e-9), same)
# cut ends (2026-12-10, K): a course that loses crossings at its ENDS keeps its interior matches; only loops beyond the outermost matched crossing at that end are unknown
B5 = {0: np.array([0.0, 3.0, 5.0, 7.0, 10.0])}
Ce = {0: course0(), 1: course1([2, 3.5, 6])}          # the crossing at x = 8 is lost at the end, the one at x = 4 slid to 3.5
ce = mm.loop_material(Cb, Ce, R, B5, method='order')[0]
check("end crossing lost: interior matches kept, loops before the outermost matched crossing valued", ce is not None and np.allclose(ce[:2], [2.75 / 3 - 1, 0.0], atol=2e-3), ce)
check("end crossing lost: loops beyond the outermost matched crossing (x = 6) unknown", ce is not None and np.isnan(ce[2:]).all(), ce)
Cs = {0: course0(), 1: course1([4, 6, 8])}            # the crossing at x = 2 is lost at the start
cs_ = mm.loop_material(Cb, Cs, R, B5, method='order')[0]
check("start crossing lost: loops before x = 4 unknown, the rest valued (no sliding: 0)", cs_ is not None and np.isnan(cs_[:2]).all() and np.allclose(cs_[2:], 0, atol=2e-3), cs_)
m3 = mm.matched(mm.crossings(Cb, R)[0], mm.crossings(Ce, R)[0])
check("matched(): pair with a changed count counted and reported as trimmed at the end", m3[1] == 2 and m3[2] == 2 and m3[0][(0, 1)][3] == 1 and m3[0][(0, 1)][2] == 0, m3[1:])
Cx = {0: course0(), 1: course1([2, 6, 8])}            # an INTERIOR crossing (x = 4) lost: no end trim fits, so no value, as before
check("interior crossing lost: no value (None)", mm.loop_material(Cb, Cx, R, {0: np.array([0.0, 5.0, 10.0])}, method='order')[0] is None)
# the synthetic cases above (method 'order') drop touches by reshaping the NEIGHBOUR, which changes its length: the tracked match assumes a near-inextensible yarn
# (arc = material coordinate), so they test the in-order method. TRACKED match (2026-12-11, folded fabric): course 0 bulges toward course 1 between x 4.2 and 5.8
# and makes a NEW contact at x = 5 (as a fold does); the bulge uses 0.66 of course 0's yarn, so the crossings at 6 and 8 sit 0.66 further along course 0 (slid).
def course0_bump():
    x = np.linspace(0, 10, 2001); y = np.clip(0.8 - np.abs(x - 5.0), 0.0, None); P = np.c_[x, y, np.zeros_like(x)]
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return P, s
Pb0, sb0 = course0_bump()
Cn = {0: Pb0, 1: course1([2, 4, 6, 8])}; Cb2 = {0: np.c_[np.linspace(0, 10, 2001), np.zeros(2001), np.zeros(2001)], 1: course1([2, 4, 6, 8])}
kt, nall, nlost = mm.tracked(Cb2, Cn, R); d_ = float(sb0[-1] - 10.0)
k01 = kt.get((0, 1))
check("tracked: the four built crossings are all followed through a new interior contact (none lost)", k01 is not None and len(k01[0]) == 4 and nlost == 0, (k01, nlost))
check("tracked: slide 0 before the bulge, + the bulge's extra yarn (%.2f) after it" % d_, k01 is not None and np.allclose(k01[1] - k01[0], [0, 0, d_, d_], atol=0.03), None if k01 is None else k01[1] - k01[0])
po = mm.matched(mm.crossings(Cb2, R)[0], mm.crossings(Cn, R)[0])[0]
check("in-order match fails on the same case (the reason for the tracked match)", (0, 1) not in po or not np.allclose(po[(0, 1)][1] - po[(0, 1)][0], [0, 0, d_, d_], atol=0.03), po.get((0, 1)))
CUT = P / "webui" / "results" / "20261210-new-8x8-cut-mu05"
if CUT.exists():
    mc = mm.migration(str(CUT), 'order')
    check("real cut piece (cut-mu05): pairs with lost end crossings are kept after trimming", mc["used"] == 14 and mc["trimmed"] == mc["changed"] > 0, {k: mc[k] for k in ("used", "changed", "trimmed")})
    mt = mm.migration(str(CUT))
    check("real cut piece: tracked match keeps the same pairs and the same median slide as the in-order match (flat piece)", mt["used"] == mc["used"] and abs(mt["slid_med"] - mc["slid_med"]) < 1e-6, (mt["used"], mt["slid_med"], mc["slid_med"]))

# ---- (2) colour map
import runview as rv
rgb, lg = rv.colour_values("migration", np.array([-0.05, 0.0, 0.05, np.nan]), False, 98.0)
check("colour map: less yarn blue side, as-built grey, more yarn orange side, unknown dark grey",
      rgb[0][2] > rgb[0][0] and rgb[2][0] > rgb[2][2] and tuple(rgb[1]) == tuple(rv.STRAIN_NEUTRAL.astype(int)) and tuple(rgb[3]) == tuple(rv.MIG_UNKNOWN.astype(int)), rgb)
check("legend label and end labels", lg["label"] == "yarn material per loop vs built (sliding through crossings)" and lg["end_labels"] == ["less yarn", "more yarn"] and json.dumps(lg))

# ---- (3) endpoint on a copy of a real result (read-only use of the source)
SRC = P / "webui" / "results" / "20261210-new-8x8-knitted-mu05"
if not SRC.exists():
    print("SKIP endpoint checks: %s not here" % SRC)
else:
    import main
    from fastapi.testclient import TestClient
    RES = SM / "results_mig"; RID = "mig8x8"; D = RES / RID; D.mkdir(parents=True, exist_ok=True)
    for n in ("meta.json", "fab_axis.csv", "relaxed_axis.csv", "relaxed_l0.csv", "relaxed_tube.bin", "fab_tube.bin", "state.json"):
        if not (D / n).exists() or (D / n).stat().st_size != (SRC / n).stat().st_size: shutil.copy(SRC / n, D / n)
    main.RESULTS = RES; rv.RESULTS = RES; c = TestClient(main.app)
    nv = lambda f: int(np.frombuffer(open(f, "rb").read(16)[8:12], "<u4")[0])
    r = c.get(f"/api/results/{RID}/colors?field=migration&variant=relaxed&kind=tube")
    lgd = json.loads(r.headers.get("X-Legend", "{}")) if r.status_code == 200 else {}
    check("endpoint relaxed tube: 200, one colour per tube vertex", r.status_code == 200 and len(r.content) == 3 * nv(D / "relaxed_tube.bin") and int(r.headers["X-Count"]) == nv(D / "relaxed_tube.bin"), (r.status_code, r.text[:200]))
    check("endpoint relaxed: some loops gained and some lost yarn", lgd.get("data_min", 0) < 0 < lgd.get("data_max", 0), lgd)
    r = c.get(f"/api/results/{RID}/colors?field=migration&variant=baseline&kind=tube")
    check("endpoint baseline tube: 200, one colour per vertex, all as built", r.status_code == 200 and len(r.content) == 3 * nv(D / "fab_tube.bin") and json.loads(r.headers["X-Legend"])["data_max"] == 0.0, (r.status_code, r.text[:200]))
    r = c.get(f"/api/results/{RID}/colors?field=migration&variant=relaxed&kind=axis")
    check("endpoint relaxed axis: 200", r.status_code == 200 and len(r.content) % 3 == 0 and len(r.content) > 0, (r.status_code, r.text[:200]))
    r = c.get(f"/api/results/{RID}/field-info?field=migration&variant=relaxed")
    check("field-info for migration", r.status_code == 200 and r.json()["field"] == "migration" and len(r.json()["notes"]) >= 3, r.text[:200])
    r = c.get(f"/api/results/{RID}/colors?field=restlen&variant=relaxed&kind=tube")
    check("restlen field still served unchanged", r.status_code == 200 and json.loads(r.headers["X-Legend"])["label"] == "loop rest length l0 / its own as-built rest length", (r.status_code, r.text[:200]))
    f = rv.fields(D); g = rv.migration_grid(f)[0]; via = mm.loop_material({k: X for k, X in zip(f.courses, f.X0)}, {k: X for k, X in zip(f.courses, f.Xr)}, f.R,
                                                                          {k: rv.lg.cum_at(np.r_[0.0, np.cumsum(l)], b) for k, l, b in zip(f.courses, f.l_asb, f.beta)})
    check("grid = measure_migration.loop_material", all(np.allclose(g[i], via[k]) for i, k in enumerate(f.courses) if via[k] is not None))
print("ALL OK" if ok else "FAILURES")
