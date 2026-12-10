# Handover for the review (written 2026-12-09 08:10 IST)

For: the reviewing instance. Written by the instance that did the work, so check the claims, do not take them on trust.

**UPDATE 2026-12-09 17:00:** the next work is done by a temporary instance: its instructions are `docs/NEXT_INSTANCE_BRIEF.md`
(the 27 caveats, K's decisions, the Kaggle runs to fetch), its log `docs/WORKLOG_TEMP_INSTANCE.md`. Papers not read: `docs/PAPERS_TO_SOURCE.md`.

**STATE 2026-12-10 ~11:40 (for tonight's audit; details in docs/WORKLOG_TEMP_INSTANCE.md, "ONE LIST FOR K" at the top of "For the audit"):**
- Commits by this instance (K allowed them 12-10 ~09:30): f0dcdee (all work since 4a64fd6, suite 62/62), 066d1d8 (worklog). Audit commit by commit.
- Default changes and K's decisions: the ONE LIST. Highlights: wall off + checks (interior wale/course <= 10 %, edge p95 <= 25 % provisional); capstan
  off; corotation in relax_job/stretch_test; bend 0.06 frozen; contact friction anchors in the fabric frame (bug: global anchors charged rigid turns).
- Re-tests with the corrected friction: friction holds the interior loop shape, not the cut edges (k36); the one-axis roll is friction-held (k37).
- The default model fails the edge check on a cut 8 x 8 (edge p95 67 %); the split set (--ref-inplane 0.95) passes but has no physical basis found.
- Running: Pattern 1 GPU fold with the split set (webui/results/fold-S000001-k10); bend trio k38/k39; then the Pattern 1 stretch (Poisson's ratio).
- Bending friction built, calibrated, NOT adopted (the fit is an upper bound: the model's crossings are barely pressed).

**UPDATE 2026-12-10 (temporary instance; details and the audit list in `docs/WORKLOG_TEMP_INSTANCE.md`, section "For the audit"):**
- NOTHING COMMITTED (K: no commit, push or pull). All changes are in the working tree; full suite 57 of 57 ALL OK at 01:50 on 2026-12-10.
- Default changes in the working tree: `shell_fold` capstan rest-length transfer OFF (`--capstan-slip` restores it; the solver's Coulomb friction
  already lets yarn slide, both together counted the slip twice); `relax_job` / `stretch_test` corotating rest curvature ON (`--no-corotate`).
- New opt-in options: `shell_fold --ref-inplane` (split yarn set: in-plane loop shape vs out-of-plane crossing bends), `--lock-wale-cN` /
  `--lock-course-cN` (Mahadevan's locked-in knitting tension per segment class). Measure tools: Taubin circle fit, rigid turn removed.
- Findings (all runs unconverged at the iteration limit, 0 crossings): friction does not hold a cut edge; the elastic OUT-OF-PLANE loop curvature
  drives the curl; a high in-plane set holds the edge loops without the +-10 % wall; the split set gives two stable one-axis rolls depending on
  the start (Guo 2013 bistability), so the four-edge saddle was likely a symptom of opening loops. The locked-in tension is released by
  loop-shape change (negligible effect at cotton's knitting tensions). K decides: wall off / ref_inplane default.
- 2026-12-10 05:40, K (live): the model must not carry features real fabric lacks; keep the yarn softness; remove the wall if possible; research the
  best value of each constant. DONE: loop-spacing wall OFF by default (`yarn_defaults.LOOP_SPACING_TOL` 0; it was binding, so it had set the loop
  shape); spacing reported against Munden's 10 % band without a force (`summary loop_shape.measured`). Split set stays opt-in; set 0.4 uniform.
- CORRECTION (k30, 06:20): without friction a cut 8 x 8 (split set) takes the four-edge saddle from both starts; the two one-axis rolls are
  friction-held states. The sentence above about the saddle being a symptom of opening loops is NOT supported.
- Fabric-level bending check started: Assefa & Govindan 2024 KES data for a 16 tex cotton jersey; `tile_sim --do kes` (mode x only: mode y of the
  tile is not valid, see the worklog); Kaggle CPU run scratch/assefa_sj1 (auxetic-yarn-1210063114-k) to see which bend_scale matches.

## Read first
1. `docs/REPORT_NOTES.md` - findings and changes since studyv2, newest in section 6.
2. `SOURCES.md` - what each value rests on, and the list of values with no source.
3. `CLAUDE.md` (local, gitignored) - K's rules, task list, dated log.

## Scope
`git log --since=2026-12-07` on `main` (about 40 commits). The main changes:
- Neckar free yarn radius and two-phase soft contact (`build_knit.py`, `yarn_defaults.py`, `relax_solver.py`, `shell_fold.py`).
- Persistent friction anchors (`relax_solver.friction_args`).
- Defaults: mu 0.5, bend_scale 0.11 (since 2026-12-09 14:10, K's decision; was 0.006), ref_scale (yarn set) 0.4, soft stiffness from the measured
  compression modulus, corotating rest curvature ON in shell_fold's final relaxation.
- Since 2026-12-09 16:00 (K): shell_fold stage guard 1 % -> 7 % (breaking strain) and axial yield 1 % (yarn_defaults.YIELD_STRAIN; rest length then moves
  from slack to stretched segments). --table face|back (yarn weight over a table), --warp-kx/ky, --yield-bending are new options; --no-corotate restores the old frame.
- Simulate page reduced to the values in use; Short simulate and Tile panel removed (`webui/main.py`, `index.html`).

## Verified
- 2026-12-09 08:0x, all pass: test_api, shellsim, yarn_defaults, packing, yarn_plastic, yarn_core, yarn_outer_contact, shell_fold, runview, theme, sim_suite,
  parse_scripts, yarn_kaggle_cancel, loop_grade.
- 2026-12-09 10:45, after the corotation change, all 23 pass: yarn_corotate (new), measure_curvature (new), shell_fold, yarn_core, yarn_outer_contact,
  yarn_plastic, yarn_defaults, packing, api, shellsim, sim_suite, parse_scripts, yarn_kaggle_cancel, kaggle_controller, loop_grade, runview, yarn_fire,
  yarn_contact_step, yarn_bend_min, yarn_twist, yarn_ref_smooth, stretch_test, knit_edges.
- 2026-12-09 13:55, FULL suite: all 51 test files pass (tests/test_*.py, incl. test_boot with no local jobs, and the new test_yarn_corotate,
  test_measure_curvature, test_yarn_gravity).
- Measurement tools used for the curl / edge numbers: `scripts/tools/measure_curl.py` (lift in R), `scripts/tools/measure_edges.py` (edge loop growth),
  `scripts/tools/measure_curvature.py` (1/mm, comparable with tile_sim) - run from the repo root on a `scratch/` run folder.

## What is NOT solved (most important first)
1. **Curl is far too small - CAUSE FOUND 09:45, fix under test (details: docs/REPORT_NOTES.md, "CURL CAUSE FOUND").** The stress-free curvature kb0 is
   stored as global vectors, so pre-curved yarn pays bending energy for turning over as a rigid body; a roll turns the edges 1-2 rad, so cut pieces could not
   roll (a piece started rolled unrolled, with or without friction), while the endless tile (small turns) wants kx +0.3..0.4 /mm. Fix: `shell_fold --corotate`
   (relax_solver.corotate_kb0, rest curvature in the fabric's own frame, after Bergou et al. 2008). Tested 10:27 (results table in REPORT_NOTES): the 8 x 8
   now curls at the tile's natural curvature and holds together; ON by default since 3a4a596 (`--no-corotate` = old behaviour; resumed old runs keep it).
   NOT YET SHOWN ON A LARGE PIECE: scratch/k12_g32co (32 x 32, fix, FIRE GPU, mu 0.5, 300 rounds, flat start) stayed flat (kx +0.003 /mm) with the energy
   still falling slowly (1.8086 -> 1.7992): FIRE without the large-scale bending modes crawls. Re-run with L-BFGS + --macro on Kaggle CPU: scratch/k14_c32lb
   (pushed 11:10, may take 8-10 h; fetch `yarn_kaggle.py fetch scratch/k14_c32lb --into c32lb`, then copy <workdir>/output/x_c32lb/run as usual).
   WHAT A CORRECT RESULT IS (docs/REPORT_NOTES.md 6.6, Ucar 2000, Guo 2013): pieces smaller than the curling distance (5-15 cm) roll up fully, in ONE of two
   directions (bistable); only large pieces on a table (gravity) roll at the edges with a flat bulk. All our pieces are below that, and there is no gravity.
   CHECKED (a) 13:10: Pattern 1 with the fix (webui/results/fold-S000001-k9) = k8 within median 0.11 mm, fold 0.50, no crossings: the fix is safe for folds.
   CHECK: (b) k14_c32lb as above; (c) scratch/k13_wide (32 x 8) and k13_tall (8 x 16) with the fix (Kaggle CPU, pushed 10:38).
   (b2) scratch/k18_c32b011: the same 32 x 32 at bend_scale 0.11 (Kaggle CPU, pushed 14:15; fetch with `--into c32b011 --to scratch/k18_c32b011_run`).
   (e) NEW, untested in a run: `--table face|back` (yarn weight over a table, relax_solver.set_gravity; tests/test_yarn_gravity.py), for large pieces.
   (d) a small flat piece picks ONE curl direction (top/bottom from flat, sides from a side roll): bistable, path-dependent; say so when reporting curl type.
   Only shell_fold's FINAL relaxation uses it; stretch_test, relax_job and tile_sim still keep kb0 fixed in the global frame (large turns of loops or fabric,
   e.g. in a stretch test, still pay that energy): review whether they need it. The frame is the best rotation of the 64 nearest BASELINE vertices (radius about
   1 mm, about one stitch): it follows the fabric, so a loop turning relative to its neighbours still costs energy (no material frame / twist in this model).
   Earlier text of this item, kept for the record: Finite pieces lift at the sides (8 x 8: +1.5 R; 32 x 32: about 1 mm on 51 mm) and do not roll. Hasani 2014 implies edge rolls of
   several mm (different measure: only the order of magnitude is compared). The endless tile gives a saddle with 5.5-7 mm radii (computed at E 3700, set 0.5,
   older contact: NOT recomputed under today's defaults).
   Ruled out on the 8 x 8: rounds (600 vs 150), bending x3.3, tension 0, loop-spacing wall off. Friction 0 roughly doubles it (+2.8 R), no more.
   DONE 08:35 (a): tile curvature under today's values = kx +0.295 /mm, ky -0.161 /mm (radii 3.4 / 6.2 mm; stiff contact, no friction; scratch/k9_tnew_run):
   the yarn values DO drive a real roll; the finite piece takes ~1/25 of it. So look at what the finite run has and the tile has not: friction (stick
   anchors, mu 0.5), the soft contact layer, and the quasi-static solver. Pushed for you: scratch/k9_stiffmu0 (finite, stiff contact, mu 0) - fetch with
   `venv\Scripts\python.exe scripts\kaggle\yarn_kaggle.py fetch scratch/k9_stiffmu0 --into stiffmu0`, then measure with scripts/tools/measure_curl.py.
   If it rolls, the soft layer and/or friction block the roll; if not, the solver (try FIRE with many steps, as Tajiri's dynamic relaxation).
   08:52: scratch/k9b_t1mu0_run (finite, soft contact, mu 0, set 0.4, 100 rounds, no creep): sides +2.15 R, edges +25 %, no crossings, "failed" (limit);
   the 150-round s4mu0 reached +2.82 R: WITHOUT friction the curl is still growing when the run stops. With friction (mu 0.5) it stops at +1.5 R.
   Not fetched before 09:00: scratch/k9b_t2set02 (set 0.2, mu 0.5, 100 rounds) and scratch/k9_stiffmu0 (see above): fetch each with
   `yarn_kaggle.py fetch scratch/<folder> --into <job>` (job names t2set02, stiffmu0) and measure with scripts/tools/measure_curl.py and measure_edges.py.
   Still open from the earlier list: (b) the same flat piece relaxed with `relax_job.py` instead of `shell_fold.py --fold-to 0.02`
   (the curl tests go through the fold path, with per-course rest-length conservation); (c) how the stress-free curvature (ref_scale) is defined for the rest shape;
   (d) the soft contact.
   Checked 08:20: the baseline `s4c` ran WITH creep (creep_tau 1 h, hours 0.1, after round 30: 120 "plastic:" lines, energy falls steadily), `s4c600` and all
   Kaggle tests WITHOUT (energies identical to s4c up to round 30, then split). Same curl either way: creep is not the limiter either.
   Friction source: `SOURCES.md` turns Xiong's FIBRE-fibre 0.5 into the YARN-yarn mu at crossings ("-> yarn-yarn 0.5"): an inference. A web search (2026-12-09)
   found measured ring-spun cotton YARN-yarn mu 0.36 (after finishing) to 0.40 (after dyeing), J. Natural Fibers, doi:10.1080/15440478.2021.1875349 (abstract
   snippet only; the page refused automated reading: NOT verified, default NOT changed). Cirio 2015 used 0.3 (graphics, not a measurement).
2. **Many of those runs end in state `failed`** ("the last solve stopped at its step or iteration limit"): s4mu0, kc_bend02, kc_ten0, kc_sp0, j32. Of today's curl
   runs only s4c and s4c600 (the baseline and its 600-round repeat) are `settled`. The comparisons above are between runs that are not all converged by the code's own check.
3. **Loop-spacing wall** (+-10 % on neighbouring loop centres, 10 x EA, unsourced). Spencer's +-10 % is a bulk fabric figure, not a per-loop limit. Without it
   the 8 x 8 still holds (edges +22 % vs +12 %, no yarn crossings) and curls about the same (sides +1.7 vs +1.5 R). Default NOT changed: K to decide.
   UPDATE 14:55 (bend 0.11, fix): without the wall the 8 x 8 curls on all four edges (saddle) but the edge loops open +77 % and yarn ends splay (loop shape
   damaged); with it they hold. So at 0.11 the wall does real work. Needed: a physical mechanism that keeps cut-edge loops (fibre cohesion, yarn flattening).
3b. **Yarn length migration** (REPORT_NOTES 6.7, scripts/tools/measure_migration.py): the yarn slides 1-2 R through crossings and loops trade length, with the
   topology kept; the fold stage guard (1 % strain, "K to choose") stops folds long before the breaking strain. Test with plastic yield at 1 % and the guard
   at 7 %: scratch/k21_f4yield (Kaggle CPU, pushed 14:53).
4. **Two "sourced" values are judgements from indirect evidence**, not measurements: yarn set 0.4 (Nasir 2013 is qualitative; the 1954 data are tensile stress
   relaxation, not curvature set). bend_scale is now 0.11 from Ucar 2000's MEASURED cotton knitting yarn (0.8e-2 gf cm^2, 29.5 tex), scaled to 49.2 tex in
   proportion to the count (tex^2 would give 0.19): the scaling is the judgement. Pattern 1 has NOT been folded at 0.11 (GPU budget): run it first.
5. **Wide pieces disagree with Tajiri 2024**: we keep side curl, they find top/bottom curl, also with elongated loops (CPI 30).
6. **No finished half fold of Pattern 1 with today's defaults.** Running on Kaggle GPU (below).
7. TPI is a placeholder (twist multiplier 3.2) when not given; Neckar builds compute EA/EI on Peirce's radius (assumption); contact flattening is an assumption.
8. FIXED 2026-12-09 11:25: `yarn_kaggle.py fetch <folder> --into B` after `--into A` overwrote A's files in the result folder; now `--to DIR` copies one job's whole folder into a new DIR (refuses an existing one). Checked on scratch/k12_c1mu05: identical to the hand copy. Without --to the old behaviour is kept.
9. The cleaned Simulate page has not been run end to end in a browser. The web service needs a restart to serve the new defaults (CONFIG is read at startup).

## Bug introduced and fixed on 2026-12-09 (check it)
- 3bc8924 (a log-message edit in `shell_fold.py` line 423) passed the core radius into the `%s` slot: every fold with the soft contact crashed with
  `TypeError: must be real number, not str` before relaxing. Fixed in 198534d; all three message variants were executed to check. Affected: only the two
  Kaggle tests pushed at 08:16 (scratch/k9_t1mu0, k9_t2set02, re-run as k9b_*). `tests/test_shell_fold.py` does NOT reach `run_fold`'s messages: a gap.
- `yarn_kaggle.py`: same-second pushes collided (fixed, 68b873d); new `--tile` job type runs `tile_sim.py --folder <job>` on Kaggle (not covered by a test).

## Runs still going (Kaggle)
- 2026-12-10 04:47: `scratch/k30_trap` (auxetic-yarn-1210044637-k, Kaggle CPU; jobs m0, m0w, l400: friction-trap test of the split set) running. Before it: Last kernel `scratch/k28_tall` (tsp0, ts95, ts70: tall 8 x 16, wall off, split set) fetched to `scratch/k_<job>_run`.
  Fetch: `venv\Scripts\python.exe scripts\kaggle\yarn_kaggle.py fetch scratch/k28_tall --into <job> --to scratch/k_<job>_run`.
  All other kernels of 2026-12-09/10 are fetched (folders `scratch/k_<job>_run`, incl. k18 as `scratch/k_c32b011_run` and the k27 lock jobs as `scratch/k_ctl_run` etc.; `scratch/k14_c32lb_run`).
- Entries below are from 2026-12-09 morning: k8 and j32_B have relaxed files here (fetched).
- `webui/results/fold-S000001-k8` (Pattern 1, half fold, FIRE GPU). A local `yarn_kaggle.py run` process downloads it when done; if the laptop restarted:
  `venv\Scripts\python.exe scripts\kaggle\yarn_kaggle.py fetch webui/results/fold-S000001-k8`
- `scratch/j32_B` (32 x 32, straight yarn + stiff contact, comparison): `... yarn_kaggle.py fetch scratch/j32_B --into stiff0`
- Result folders of today: `scratch/s4c`, `s4c600`, `s4mu0`, `kc_bend02`, `kc_ten0`, `kc_sp0_run`, `kc_sp0ten0_run`, `j32_soft05`, `j32_soft03`, `a_wide30_s4`.

## Rules the work was done under
Simulations only on Kaggle (K, 2026-12-09). No invented constants (mark UNSOURCED). No deleting files. Never read or commit keys. Do not edit Study/ or studyv2/.
The laptop has a memory leak in `wlanext.exe` (6.4 GB, 2026-12-09): background shells get stopped until it is rebooted.
