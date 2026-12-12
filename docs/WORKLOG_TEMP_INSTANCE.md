## MORNING REPORT FOR K (2026-12-11 06:40, updated 17:10: strip finished; stretch test reworked; corrected stretch w3 running)
WHAT RAN
- 2026-12-12 06:45 UPDATE: laptop restarted by Windows Update at 04:40 (Claude Code closed). w4 (strip, wale) ended at 11.5 h WITHOUT a yarn break:
  tape +216 %, force 25.5 N, yarn strain 5.2 % (breaks at 7 %); model nu +0.02..+0.07 (the strip NARROWS: not auxetic; measured Pattern 1 -0.4..-0.7).
  Interim graphs: webui/results/stretch-P1strip-w4-s1/graphs_vs_force.png, nu_curve.png. Continued as w4b (auxetic-yarn-1212064452-k, code 9e89cde).
- 08:20 LITERATURE (K's pointer): Hu 2011 (Pattern 1 family, rectangle blocks) and Liu 2010 found these fabrics auxetic ONLY along the COURSES
  (Hu Fig. 2d: min -0.13 at ~120 %). w4 (wale) not auxetic agrees with that. Course pull c1 pushed (auxetic-yarn-1212082021-k). QUESTION: which way was
  your Pattern 1 sample pulled? data/pattern1_npr says wale.
- Pattern 1 strip (48 courses x 20 wales, single Ne 10, Z recorded, CPI/WPI 22/16 from shell2 S000001, cut edges, uniform set 0.4, bend 0.06,
  mu 0.5, L-BFGS, Kaggle CPU): first push 20:48 FAILED at start (kernel input bug: Kaggle unpacked input.tar). Fixed with two more chain faults
  found by a new local chain test; re-pushed 21:31 (kernel auxetic-yarn-1210213042-k, code fc08c7a), running 9 h at 06:40, stops at 11.5 h
  (~09:00) and is packed; session 2 = --fold ... --resume (procedure in the OVERNIGHT LOG, 21:55).
- k10 (Pattern 1, split set, Ne 12, GPU): timed out at 11.5 h after all 10 stages to fold 1.0 + 8 of 40 settle rounds (not settled; no
  relaxed fabric). Labelled 'split set, not production'.
NUMBERS (so far)
- Unravel at the cut sides, k36 cut 8 x 8 (default model, mu 0.5; corrected 14:30): 0.43 loop lengths (loose) / 0.50 (strict = persistent
  built interlooping), max 0.66 / 1.02; mu 0: 0.30 / 0.62. Your estimate ~1 loop (not tuned toward it).
- STRIP session 1 (ended 09:00, fetched): fold reached 0.80 of the shell path (stage 9 undone by the 7 % yarn-break guard), then 97/150 settle
  rounds; 0 pass-throughs, yarn strain 0.05 %. Yarn lags the shell at stages 7-8 (shell rms 0.9-1.4 R).
- STRIP FINISHED (session 2, 12:19; webui/results/fold-P1strip-48x20-s2, on the page): 150/150 settle rounds, 0 pass-throughs, strain 0.05 %,
  interior spacing wale 9.7 % / course 3.3 % (inside Munden 10 %). UNRAVEL at the cut sides (CORRECTED 14:30, sampling bias found by review):
  strict median 0.03, mean 0.16, 90th 0.52, max 0.90 loop lengths; loose max 0.53: LESS than your ~1 loop. Marked "failed" only by the old edge p95 check (47.9 % > 25 %)
  and the iteration limit.
- STRETCH TO BREAK: the first two runs (w1 12:23, w2 15:40) are NOT valid: on the folded strip their clamps held two end TIPS (39 points each).
  Reworked and committed (1c89c68): material clamps (the end rows), tape rectangle of stitches, the yarn breaks at its measured load (5.08 N at
  7 %, Nagarajan 2018 x Assefa 2024; E 500 MPa broke it at 2.3 N), tared force, break point interpolated to the breaking strain, stall rule.
  w3 / v1 INVALID (start guess by current position made a false break, fixed in ebd82b3). v1 still showed the method end to end: the 8 x 8
  unfolds (tape +102 %), stretches, first yarn break at 21.2 N, nu -0.07 -> +0.385 (a jaw break at the far clamp). Running: w4 (strip,
  auxetic-yarn-1211182208-k) and v2 (8 x 8 check, auxetic-yarn-1211182344-k), code ebd82b3. nu curve of the strip: when w4 reaches the break (several sessions).
FIRE CAUSE (parity)
- Not a FIRE defect: the lagged corotation. kb0 is frozen during a solve and re-turned after it; FIRE converges inside a solve, moves further,
  and the re-turn raises its elastic energy ~+0.02 per round (L-BFGS, which stops at its cap, ~0). Plastic set: 0 effect. Options are in
  QUESTIONS FOR K; code left alone; the parity test stays uncommitted.
CONSTANTS CHANGED: one ADDED, none changed: yarn_defaults.YARN_TENACITY 8.60 cN/tex (stretch test only; sources above and in SOURCES.md);
  the fold's E 500 MPa unchanged (question for you). Earlier: Checked: local sources (Sperl, Hasani, Ravandi, Liu, Mohmmed, Spencer, Xiong, all PDFs for friction / set / recovery)
  and the web (Uster SE 586: qualitative only; Roy 2022 ring-yarn mu 0.36-0.40: no legal free copy). Breaking strain 7 % is now extrapolated
  from 36.9 tex to 59 tex (noted).
COMMITS: e6a912e (task 77 work, suite 64/64), fc08c7a (shellfold fixes + stretch --resume, suite 66/66), 70f0f0e (strip session 1
  results, fold_inputs fallback test, suite 66/66), 09f747e (unravel criterion in every fold, migration map on folded fabric, suite 66/66),
  25d4944 (Z/S removed, review fixes), 4d5d0da (stretch markers / friction in the force), 1c89c68 (stretch test rework; suite 67/67), ebd82b3 (start guess from the material position; snag warning; suite 67/67), 9e89cde (ONE yarn stiffness E 1122.5 MPa for every run, EI
  unchanged, K's request; presets updated locally; narrower snag warning; suite 67/67).
OPEN QUESTIONS: shell hold during the fold stages now 2.2 x stronger relative to bending (defined x EA): keep or hold at the old strength?; FIRE scheme option (a/b/c); Z/S option REMOVED 12-11 (K); sliding field: shown as a picture; web restart for the twist
  field and Simulate changes (K's command in the worklog); preset "x" was overwritten by my test suites (fixed; re-enter yours).

## OVERNIGHT QUEUE 2026-12-10/11 (K away; resume from here, never start over)
- 1. Ne 10 rebuild (strip + full P1 folder), Z/S recorded, docs, fresh suite, commit + push ......... done (2026-12-10 20:47): e6a912e, suite_k 64/64
- 2. Strip session 1 push ........................................................................ done (ended 2026-12-11 ~09:00 at 11.5 h, fetched 09:02 -> webui/results/fold-P1strip-48x20-s1)
- 3. FIRE parity diagnosis ........................................................................ done (2026-12-10 20:30): cause = lagged corotation re-turn; code left alone; question for K
- 4. Stretch-to-break prepared ........................................................................ done (2026-12-10 21:30): --resume committed in fc08c7a
- 5. Session 1 end (~11.5 h): fetch, checks, unravel; session 2 as --fold ... --resume; then stretch ..... done: strip finished 12:19 (webui/results/fold-P1strip-48x20-s2); w1 / w2 INVALID (tip clamps), w3 / v1 INVALID (start-guess snag, 18:16); w4 RUNNING (strip, pushed 18:22, auxetic-yarn-1211182208-k) + v2 (8 x 8 check, auxetic-yarn-1211182344-k)
- 6. Fetch stretch, graphs, strip + graphs + maps on the simulator page ................................ in progress: w4 session 1 fetched 06:44 (no break at grip 2.34, model nu +0.02..+0.07, NOT auxetic); w4b RUNNING (auxetic-yarn-1212064452-k); c1 COURSE pull RUNNING (auxetic-yarn-1212082021-k; Hu 2011 / Liu 2010: auxetic only along the courses)
- 7. Research constants ................................................................................ partly done (2026-12-10 21:05): local + web rounds; no constant changed (no legal free source with a value); see OVERNIGHT LOG
- 4a. stretch_report writes graphs_vs_force.png (nu, eps_long, eps_trans vs grip force, 0 to first break); test extended ................ done (2026-12-10 20:00)

## QUESTIONS FOR K
- (12-11) The stretch test's yarn now breaks at its measured load (axial modulus 1122 MPa, EI unchanged). The fold still uses E 500 MPa (its yarn barely
  stretches, so EA hardly matters there). Carry the same axial modulus into the fold and the page (bend share 0.06 -> 0.0267, same EI), or keep the fold as is?
- (12-11, ANSWERED: done 12:45) migration on folded fabric: tracked crossing match; strip map docs/img/P1strip_maps.png.
- (12-11, ANSWERED by K "do whatever is best": done 12:45) edge p95 no longer fails a run; unravel recorded in fold_summary.
- FIRE parity (before the GPU runs): cause = lagged corotation (kb0 frozen during a solve, re-turned after); FIRE converges inside a solve, moves further, and the re-turn raises its energy ~+0.02 per round (L-BFGS ~0). Options: (a) rotate kb0 with the frame inside the energy (consistent for both solvers; changes every run's physics path -> your sign-off), (b) bound FIRE's travel per solve so the lag stays small (FIRE-only, slower), (c) keep the scheme and compare solvers only at the lagged fixed point. No-change option taken; parity test left uncommitted.
- Z/S: Hasani et al. 2014 (local folder; pp. 1, 4, Table 5; 27 Ne cotton/polyester ring yarn) measured MORE curl for Z-twist than S-twist single jersey (twist torque adds to the curling moment). The model records Z/S with no effect (your decision: no twist drive). Want a twist drive later, or keep 'recorded, no effect' and state the gap in the report? (No-change option taken.)

## OVERNIGHT LOG (newest last)
- 20:00 Step 7 research, round 1 (BEFORE K's rule "local sources first", 20:02): web searches for cotton ring-yarn elastic recovery at 1-2 % and
  Ne 10 elongation at break gave no usable value. Downloaded Uster SE 586 (free): qualitative curves only (pp. 21-23), no constant changed; saved to
  the claude folder, row in SOURCES.md. A 2024 Serbian cotton-yarn relaxation paper (scindeks 2406-2979/2024) failed to download (empty): not read.
  From 20:02 on: local sources (SOURCES.md, Auxetic Work + claude folder) first, web only if they do not answer; each check logged here.
- 20:05 Step 7, local sources checked (text search for tension / friction / bending / recovery / cotton): Sperl 'Estimation of yarn-level models'
  (fitted bending range, no cotton value), Hasani 2014 (Z curls more than S -> QUESTIONS FOR K; no constant), Ravandi 'Uncertainty ... natural'
  (no hit), Liu NPR weft-knitted (no hit), Mohmmed NPR (no hit). No constant changed.
- 20:10 Step 7: Spencer 'Knitting Technology' (413 pp., text search for tension values in cN / g): no feeder-tension value; 10 cN source note unchanged.
- 20:10 Step 3: first parity run (tests/test_solver_parity_corot.py, tiny 4 x 4, 30 outer rounds) FINISHED: L-BFGS E 0.1777 (319 s), FIRE E 0.1578
  (3407 s): FIRE 11 % LOWER; crossings 0 / 0; interior wale 13.3 / 14.5 %, course 0.7 / 4.6 %. Both fail the run checks on this tiny piece (edge
  p95 433 %). Reading: FIRE went further down; L-BFGS hit its cap in every inner round (diag: every inner round CAP), so the two end states are
  two different unconverged points, not a FIRE defect shown yet. The per-round FIRE diagnosis (elastic energy, conv / steps) is still running.
- 20:15 Step 3, per-call diagnosis (scratchpad fire_diag.py; elastic energy = energy_parts, friction excluded): INSIDE every relax call the energy
  falls for both solvers. BETWEEN calls (end of one -> start of the next) L-BFGS changes by -0.0006 / -0.0001 / +0.0003, FIRE jumps UP by +0.0216 /
  +0.0206 / +0.0187 / +0.0177. FIRE converges inside the calls (calls 2-4 end 'conv'; call 1 at the 20000-step cap per inner round); L-BFGS never
  converges (every inner round at its cap). Between calls shell_fold applies the plastic set (sv.permanent, yield 0.01; active from round 1 here,
  settle 0) and the kb0 re-turn (corotation). Separating the two (fire_diag2.py, plastic-set energy logged) is running.
- 20:30 Step 3 CAUSE FOUND (fire_diag2.py): the plastic set changes the elastic energy by 0 (no segment beyond yield 1 % on this piece); the whole
  between-call jump (FIRE 0.17999 -> 0.20155) is the kb0 RE-TURN (corotation, shell_fold relax_final: sv.corotate_kb0 after each solve). During a solve
  kb0 is frozen in the frame of the solve's START (lagged corotation); FIRE converges inside the solve and moves the yarn further, so the local frames
  turn more and the re-turn raises the energy; L-BFGS stops at its cap each solve, moves less, and its re-turn jump is ~0. So the per-round energies
  of the two solvers are not comparable mid-run, and the parity test compared two different unconverged points of a lagged fixed-point iteration.
  NOT a FIRE defect; the fix (kb0 rotated with the frame INSIDE the energy, or smaller moves per solve) is not local to FIRE -> code left alone (K's
  rule). Question for K added. The parity test (tests/test_solver_parity_corot.py) stays uncommitted: as written it cannot pass until the scheme is
  settled or the comparison is made at the lagged fixed point (many rounds, small moves).
- 20:26 suite_i (old code, 19:29) ended 62/64: test_solver_parity_corot timeout (expected), test_kaggle_controller rc 127 cut off mid-run with no
  traceback while 3 suites ran at once; it passes in suite_j and suite_k (ALL OK). Recorded as transient.
- 21:00 Step 7, local sources, round 2 (all PDFs in Auxetic Work + claude, Spencer excluded; text search): (a) mu: no numeric cotton yarn-on-yarn
  friction value in any local PDF -> mu 0.5 unchanged; (b) yarn set / yield: 'stress relaxation / permanent set / elastic recovery' + cotton + a
  number: only Haile (elastomeric-polyester staple yarns; no 100 % cotton yarn) -> set 0.4 and yield 1 % unchanged. Web search allowed next only
  for these (local sources do not answer).
- 21:05 Step 7, web (local sources did not answer): (a) mu: Roy et al. 2022 J. Nat. Fibers (doi 10.1080/15440478.2021.1875349) reports yarn-on-yarn
  mu of RING yarns 0.36 (finished) / 0.40 (dyed) (search snippet only); Unpaywall: is_oa false, no repository copy (the journal is in DOAJ, the
  article is not free) -> no legal free copy, mu 0.5 NOT changed; already item 1 in docs/PAPERS_TO_SOURCE.md. (b) bend: the Ghane et al. FTEE
  paper of PAPERS_TO_SOURCE item 21 was not found by search; no change. Research paused (low yield); bend 0.06, mu 0.5, set 0.4, yield 1 %,
  breaking strain 7 %, tension 10 cN all unchanged.
- 20:53 STRIP SESSION 1 FAILED after 5 min (kernel auxetic-yarn-1210204655-k): 'no input.tar and no fab_axis.csv under /kaggle/input'. Kaggle unpacks
  input.tar, and the kernel's fallback looked only for fab_axis.csv; a shellfold input holds only shell_settings.json. My bug (the tests did not run
  the unpacked path). No result lost (nothing ran). The code_sha256.txt line for that kernel belongs to a run that never started.
- 21:00 FIXES (yarn_kaggle kernel + shell_fold), found by building tests/test_shellfold_chain.py (the kernel's three commands, run locally on a 2 x 2
  piece): (1) the kernel finds an unpacked shellfold input (shell_settings.json); (2) shell_run writes no settings.json, shell_fold reads
  <run>/settings.json: the kernel copies it into shellrun/ first; (3) shell_fold refused the build folder holding shell_settings.json, shellrun/ and
  the kernel's relax.log ('not empty'): those three are now allowed (inputs and log, never results). test_yarn_kaggle_tile runs the kernel's input
  lines against an unpacked layout (Linux-style paths). Chain test ALL OK (shell -> build at Ne 10 -> fold, twist S recorded).
- 21:30 COMMIT fc08c7a pushed (e6a912e..fc08c7a): shellfold kernel fixes + stretch_test --resume. Suite: suite_l 65/65 (before the fixes), suite_m
  66 on the final code: 65 + test_boot (failed in the suite only by the busy guard while suite_l ran a shell solve; ALL OK alone).
- 21:31 RE-PUSH strip session 1: kernel auxetic-yarn-1210213042-k, Kaggle CPU, code.tar sha256 a6f627658b4553ce975a3844bd7af8be4efa5c15f0ae3a63ccf5889e1b5a1e5e
  (= scripts of fc08c7a), same job s1 and arguments as 20:48. Polled every 2 min for the first 10 min to catch an early failure.
- 21:55 SESSION 2 PROCEDURE (step 5): a normal fetch copies only result files (no fab_*, no fold_source.json, no shellrun/), so session 1 is fetched
  WHOLE with --to into a NEW folder: yarn_kaggle.py fetch webui/results/fold-P1strip-48x20-c1 --into s1 --to webui/results/fold-P1strip-48x20-s1;
  then checks there (measure_unravel loose + strict, crossings, strain, interior spacing from relax.log / fold_summary.json); if the fold is not
  finished (killed at 11.5 h, fold_checkpoint.npz present): push_logged.sh webui/results/fold-P1strip-48x20-s1 --fold --cpu --job s2 "<same args>
  --resume" (fold_inputs takes the fetched shellrun/ because fold_source.json holds a Kaggle path: tested in test_yarn_kaggle_tile, 21:55).
  Session 2 fetched --to webui/results/fold-P1strip-48x20-s2. Stretch: push_logged.sh <finished fold folder copy> --stretch --cpu --job w1
  "--direction wale --solver lbfgs --settle 40 --settle-tries 25 --contact-law neckar" from a COPY folder (stretch writes into its input folder).
- 22:47 k10 (Pattern 1, SPLIT SET, Ne 12, FIRE GPU) ended: TIMEOUT at 11.5 h (41375 s), fetched into webui/results/fold-S000001-k10. All 10
  stages to fold 1.0 (no frozen cells; stage 10: largest yarn strain 4.98 %, closest axes 0.691 x 2R, E 88.7; stages 1-9 strain <= 0.43 %), then
  8 of 40 settle rounds (E 18.54 -> 15.04, still falling; strain 0.33 %). No relaxed_axis.csv (killed mid-settle); fold_checkpoint.npz holds the
  positions. LABELLED 'split set, not production' (meta.json name/info + NOTE file). Not resumed (GPU quota out; not production).
- 22:55 Step 7, local: Xiong 2026 (folder) re-read for breaking strain by count: values only in Fig. 7a (already used), yarns up to 36.9 tex;
  Ne 10 = 59 tex is a further extrapolation. 7 % unchanged; PARAMETER_TABLE row updated.
- 20:47 COMMIT e6a912e pushed (c2c6934..e6a912e). Full suite 64/64 (suite_k, final code; parity test left out). suite_j 63/64 (test_shell_campaign
  timing check 8.3 s under 3 parallel suites; passes in suite_k).
- 20:48 PUSH strip session 1: webui/results/fold-P1strip-48x20-c1, kernel auxetic-yarn-1210204655-k, Kaggle CPU, code.tar sha256
  73350760ed2b137a3bfc234537185f4672e4b0058144687e87f4ee83712f5e51 (= scripts/ of e6a912e). Job s1 (--shellfold): shell_run on shell_settings.json
  (S000001 repeat x 3 along the wales = 48 courses x 20 wales, tiles 1, Ne 10, CPI 22 / WPI 16 from shell2 S000001, shell2 settings) -> build
  -> fold: --solver lbfgs --ne 10.0 --outer 150 --settle-rounds 150 --macro --maxiter 300 --sides 16 --contact-outer auto --corotate --twist-dir Z
  (as k36's cut 8 x 8 for comparability; cut edges, uniform set 0.4, bend 0.06, mu 0.5, all other defaults). Estimate ~13 h: the kernel stops
  the job at 11.5 h and packs it; session 2 = --fold ... --resume.
- 20:50 Step 4 BUILT: stretch_test --resume. stretch_state.pkl (pickled sim incl. cut yarn pieces, kb0, friction memory, corotation reference + loop
  variables) written atomically after every settle try and every strain step; --resume continues from it (settle tries counted; steps continue at
  the saved grip strain); without --resume a folder with a curve is refused. yarn_kaggle uploads stretch_state.pkl (fetched by the 'stretch_'
  prefix). tests/test_stretch_resume.py: straight 0 -> 0.10 vs 0 -> 0.05 + resume -> 0.10 on a tiny fold: identical rows (energies and widths to
  1e-9), RESUMED printed, refusal works. Push plan for the strip: --stretch --cpu --job w1 "--direction wale --solver lbfgs --settle 40
  --settle-tries 25 --contact-law neckar" (settle in 40-round chunks = save points); next sessions add --resume. Graphs: stretch_report writes
  graphs_vs_force.png (K's three) + nu_curve.png + map_grip*.png (strain maps); migration map: K's Loop-length button on the page (sliding field
  off the page; PNG made offline if needed).
- 20:10 Step 4 PLANNING: stretch_test has NO resume. CPU estimate from the fold rate (~0.33 s per stitch per L-BFGS round of 300 its, k39): 960
  stitches ~5 min per round; step-0 settle up to 200 rounds (~17 h) and up to 20 rounds per strain step (~1.7 h; to break at ~1.2 strain with
  0.05 steps: ~24 steps, ~40 h): days of CPU unless rounds end early by convergence. Needs a resume (save positions + grip strain per step; before
  the first yarn cut the state is positions only). To build tonight after the strip push; the stretch cannot start before the fold ends (~24 h).
- 20:00 Step 3 FIRE diagnosis, L-BFGS half (tiny 4 x 4 piece, 5 final rounds, elastic energy = energy_parts, no friction): falls in every inner round
  0.2402 -> 0.2176; every inner round stops at its cap (maxiter 300 / step bound). FIRE half running.
- 09:02 STRIP SESSION 1 ENDED (11.5 h stop, packed; "complete"), fetched whole --to webui/results/fold-P1strip-48x20-s1. Stages 1-8 done
  (fold 0.10-0.80; 0 cells frozen; stage strain <= 3.2 %, closest axes 0.68-0.73 x 2R; 0 pass-throughs). Stage 9 UNDONE by the 7 % guard
  (largest yarn strain 7.31 %): the fold stops at 0.80 of the shell path. NOTE: at stages 7-8 the yarn LAGS the shell (shell rms 0.93 R / 1.36 R,
  E 433 / 882 against ~25 at stages 1-6; stages took 4182 s / 5046 s against ~640 s): the shell's own path there (z-range peaks 23.3 mm at growth
  0.73, then falls to 16.2 mm) is not followed closely by the yarn. Then 97 of 150 settle rounds (all elastic: --settle-rounds 150 = --outer 150):
  E 21.85 -> 20.627, still falling ~3e-4 per round; largest yarn strain 0.05 %; 0 pass-throughs (checkpoint crossings 0).
  UNRAVEL at the cut sides (scripts/tools/measure_unravel.py on the round-97 checkpoint positions, written to a scratch copy; the run folder was
  only read): loop length median 6.21 mm; LOOSE (touches any course): median -0.03, mean 0.07, 90th 0.39, max 0.55 loop lengths; STRICT
  (persistent built interlooping): median 0.49, mean 0.69, 90th 1.62, max 3.49. K's estimate ~1 loop: the strict mean (0.69) is the same order;
  the loose rule says the side yarns stay in contact (so they lie against other courses but not at their built interlooping points). Snapshot
  (not settled). Interior spacing: not computed on the checkpoint (needs the solver object; it comes with fold_summary at the end of session 2).
- 09:03 PUSH strip session 2: push_logged.sh webui/results/fold-P1strip-48x20-s1 --fold --cpu --job s2 "--solver lbfgs --ne 10.0 --outer 150
  --settle-rounds 150 --macro --maxiter 300 --sides 16 --contact-outer auto --corotate --twist-dir Z --resume" -> kernel auxetic-yarn-1211090323-k,
  code.tar sha256 a6f627658b4553ce975a3844bd7af8be4efa5c15f0ae3a63ccf5889e1b5a1e5e (= session 1). 53 settle rounds left (~4-5 h at session 1's rate).
- 09:36-11:58 the session 2 poll ended on a network error (api.kaggle.com not resolved) and was NOT restarted until 11:58 (my miss against your
  polling rule); the kernel kept running. The poll now retries through network errors instead of exiting.
- 12:00 COMMIT 70f0f0e pushed (fc08c7a..70f0f0e): worklog, PARAMETER_TABLE, fold_inputs fallback test. Full suite 66/66 (suite_n).
- 12:19 STRIP SESSION 2 COMPLETE, fetched whole --to webui/results/fold-P1strip-48x20-s2 (the FINISHED strip; on the simulator page, the page builds
  the baseline tube on first open). 150/150 settle rounds; E 20.627 (round 97) -> 20.620 (round 143) -> 20.623 (round 150: rose 3e-4 over the last
  6 rounds, the lagged re-turn / friction re-anchoring; not settled to a minimum). Yarn strain largest 0.052 % (T/EA 0.31 %); 0 pass-throughs.
  INTERIOR spacing (loop centres): wale 9.7 %, course 3.3 % (Munden band 10 % each: both inside). Spacing over all pairs: median 7.9 %, 95th 27 %.
  shell_fold marks the run "failed" on two OLD criteria: edge p95 47.9 % > 25 % (the criterion you replaced with the unravel measure; the check
  itself NOT changed by me: not allowed alone; QUESTION FOR K below) and the last solve at its iteration limit.
  UNRAVEL (final relaxed_axis.csv): loose median -0.01, mean 0.08, 90th 0.47, max 0.55 loop lengths; STRICT median 0.49, mean 0.62, 90th 1.50,
  max 2.70 (loop length 6.21 mm). Against your ~1 loop: strict mean 0.62, 90th 1.5: same order, somewhat below on average, a few courses above.
- 12:23 PUSH stretch test w1 (wale, to break): folder webui/results/stretch-P1strip-w1 = a COPY of fold-P1strip-48x20-s2; push_logged.sh ...
  --stretch --cpu --job w1 "--direction wale --solver lbfgs --settle 40 --settle-tries 25 --contact-law neckar" -> kernel auxetic-yarn-1211122306-k,
  code.tar sha256 a6f62765... (scripts unchanged since fc08c7a). Checked first: the fold's soft layer (tpi 0 -> radius 1.0 R, Neckar law) is what
  stretch_test computes with the same defaults. Later sessions: same args + --resume from a --to copy.
- 12:35 MIGRATION (sliding) field on the finished strip: scripts/tools/measure_migration.py matched only 2 of 95 course-neighbour pairs (93 changed
  their crossing count: folding makes and breaks contacts between courses, which the in-order crossing match cannot follow; on the flat 8 x 8 cut
  piece 48/64 loops were matched). So NO material migration map for the strip yet: a GAP, reported, not patched overnight (a new matching method
  would be a design choice). Course length -0.30 %. The page's Loop-length button (rest length) and the strain map work on the strip as before.
- 12:45 K (live): "do whatever is best. i just want my goals accomplished" -> both open questions answered by doing them:
  (1) The edge p95 check no longer FAILS a run (yarn_defaults.run_checks; value still printed and stored); shell_fold now computes K's cut-side
      criterion itself and stores it in fold_summary.json 'unravel' (loose + strict: median, mean, p90, max in loop lengths; measure_unravel.stats).
      test_shellfold_chain checks it (ALL OK).
  (2) MIGRATION on folded fabric: measure_migration.tracked() follows each BUILT crossing on its own (still a contact within +-0.5 x the pair's median
      crossing spacing on both courses; arc = material coordinate since the yarn strain is ~0.05 %); new contacts made by the fold are ignored, lost ones
      skipped. Default for the tool and the runview field ('order' kept as --order / method='order'). Checks: flat cut-mu05 gives the same pairs (14) and
      the same median slide as the in-order match; a synthetic bulge that makes a new interior contact gives the expected slide (in-order fails it).
      STRIP RESULT: 94 of 94 course pairs followed, 123 of 4196 built crossings lost (mostly at the cut ends); slide through a crossing median 0.26 mm
      (1.4 R), 95th 0.77, max 1.55. Per-loop yarn material vs built: 909 of 960 loops valued; |change| median 4.6 %, 5th -12.1 %, 95th +10.8 %,
      range -23.7..+20.4 %, course length -0.30 %. Pattern seen: alternating wales gain / lose (per-wale means -8.9..+6.3 %), strongest at the
      knit/purl block borders (wales 8-10) and the cut sides. NOTE: on the flat 8 x 8 the same tool gave |change| median 4.2 %: the size is similar.
      Picture: docs/img/P1strip_maps.png (pattern | material per loop | axial strain per loop; axial strain is tiny, max ~0.01 %).
      The field stays OFF the page (K 12-10); the picture is how it is shown.
- 13:08 COMMIT 09f747e pushed (70f0f0e..09f747e): edge p95 reported only, unravel in fold_summary, tracked migration. Suite 66/66 (suite_o).
  The running stretch kernel uses the earlier code (a6f62765...): these changes do not touch the stretch test.
- 14:00 K: "if z and s twist dont matter, then remove that option". REMOVED: Simulate form field fTwist, SimBody.twist_dir and --twist-dir in the
  fold command, shell_fold's material.twist_dir record, stretch_test's twist record. shell_fold still ACCEPTS --twist-dir (hidden, ignored) so the
  stored commands of the 12-10/11 runs (strip c1/s1, k12) resume. relax_job's older twist drive (task 58/65, off unless TPI and liveliness > 0) is
  untouched. Tests updated (test_shellsim, test_shellfold_chain): ALL OK. Needs a web restart to vanish from the open page.
- 14:05 REPORT_NOTES 6.9 written (target pipeline, measures, FIRE cause, strip results, limits).
- 14:10 RESEARCH (queue 7), breaking strain at Ne 10 (weakest: extrapolated from Xiong's 36.9 tex). Local sources: none with a Ne 10 cotton value
  (earlier rounds, 12-10). Web: Nagarajan & Ramachandran 2018, IJCRT IJPUB1802070 (open access), Table 6 p. 400: 100 % cotton CARDED RING Ne 10,
  TM 4.4, Uster Tensorapid 4, ASTM D2256, 500 mm gauge: elongation 6.25 % (Ne 16 5.99 %). PDF saved: Auxetic Work\claude\"Nagarajan's Influence
  of Yarn quality of Ring and Rotor spinning systems for bamboo and bamboo-cotton denim fabrics.pdf" (text read from the PDF's own text layer).
  DEFAULT NOT CHANGED: Xiong's 7 % is at a 50 mm gauge, this at 500 mm (weakest-link: longer gauge, lower elongation) and the yarn pieces in a
  fabric are mm long; so the paper CONFIRMS the order at our count (6.25-7.0 % for 500-50 mm) rather than replacing it. Also: changing it now would
  change the running stretch test between sessions. SOURCES.md row, PARAMETER_TABLE row, yarn_defaults comment added.
- 14:20 RESEARCH, yield strain 0.01 (secondary cotton-FIBRE source): web search for plain cotton ring yarn permanent set at 1-2 % found only
  elastane / core-spun studies; the nearest, Haile et al. 2024 (IJFTR 49, 426-433; already in the claude folder), tests PEE/cotton blends
  (YG065C, 250 mm, fixed extensions) and its cotton row is tensile only, taken from another paper: no cotton recovery value. Not changed.
- 14:15-14:45 REVIEW (one read-only opus agent, K allowed one) of every change since 12-10 evening: 4 real bugs + 3 lesser, all fixed:
  (1) measure_unravel strict rule BIASED at the finish end: built file ~7 x finer than relaxed, arc drift ~1 % along the course. Fix: built courses
      resampled to the relaxed resolution (as measure_migration). STRIP CORRECTED: strict median 0.49 -> 0.03, mean 0.62 -> 0.16, max 2.70 -> 0.90
      (loose max 0.53). The strip unravels LESS than K's ~1 loop. 8 x 8 cut mu 0.5: 0.52 -> 0.50 median (small pieces barely affected). The 09:00
      and 12:19 numbers above were wrong; the morning report is corrected. Test added (same yarn fine vs coarse: 0; old code: 40-63 mm false tails).
      Also 44 x faster (4 s on the strip; it runs at the end of every fold).
  (2) yarn_kaggle fetch without --to of a shellfold job left no built fabric: now copies fab_axis/fab_nodes/fold_source/shell_path/shellrun when
      missing locally (never overwrites). Test added.
  (3) a stretch RESUME push did not upload the earlier axis_grip*.csv / stretch_curve.csv: a --to fetch of session 2 had no step-0 file. Now
      uploaded. Test added.
  (4) stretch_test --resume after the last (or a converged) settle try: crash on E0 = None or one extra settle. c0 / E0 now in the checkpoint; old
      checkpoints fall back to the restored state's energy. Test added (resume from a settle checkpoint without E0).
  Lesser: stretch_report graphs vs force now start below 0 when step 0's force is slightly negative; a resume after a tear stops at once
  (tear saved in the checkpoint). Noted, not changed: the grip force can be non-monotonic between steps (data, not a plotting bug).
  Checked correct by the reviewer: Z/S removal, fold_inputs fallback, kernel sequencing, tracked migration match, runview grid, run_checks.
- 15:00 COMMIT 25d4944 pushed (09f747e..25d4944): Z/S removed, review fixes 1-4, Nagarajan check. Suite 66/66 (suite_q).
- 15:00-15:15 SECOND REVIEW (K: "run more reviews with a parallel agent"; one read-only opus agent) of the stretch PHYSICS and MEASUREMENT:
  (1) SEVERE: eps_long WAS the grip strain. stretch_test.marks put the marker bands at fixed SPATIAL positions (1/4, 3/4 of the current span) and
      averaged whatever points lay there, so b - a followed the grip; the width band was a spatial slab too. Every nu so far used the nominal grip
      strain, not tape marks. FIX: stretch_report.marker_sets picks the marker and width points ONCE at step 0 and follows those same points
      (cuts keep vertex order); stretch_test uses it and records rec['material_markers']; stretch_report RECOMPUTES the strains of older runs from
      their saved axis_grip*.csv, so the running w1 (old code) is corrected at report time. On scratch/jq_wale (old 8 x 8 wale run): grip 0.06 ->
      old eps_long 0.0555, material 0.0387 (~0.65 x): earlier nu values were too small in magnitude by ~1.5 x. Test test_stretch_markers.py
      (non-uniform stretch: material markers give the middle strain, the old bands the grip strain).
  (2) The grip force left out contact FRICTION (energy_parts has no friction term). FIX: relax_solver.energy_function (energy incl. lagged friction;
      the friction memory is snapshotted and restored); tested (= energy_parts without friction, memory unchanged).
  (3) The force is a true reaction only at equilibrium (step 0 read -0.08 N with no pull). FIX: force at BOTH grips; force_N = their mean,
      force_imbalance_N = their sum (0 at equilibrium) recorded per step as the honesty measure. Not a cure: unconverged steps stay approximate.
  (4) The break row was recorded after cut + re-relax. FIX: force / strains just before the cut recorded (force_N_precut, ...); the graphs use them
      for the first-break point. For w1 (old code) the break point stays post-cut (noted when reported).
  Definition gaps vs the tape-mark data (not code errors), to state with the result: the tape rectangle sat inside the edges, the model width spans
  the whole strip incl. cut sides; plan-view width can read uncurling of a rolled strip as widening (report the z extent too); the measured strain
  range (0.2-1.37) may extend past the model's first yarn break; hand clamps vs one-row grips; sample CPI/WPI unknown.
- 16:12 COMMIT 4d5d0da pushed (25d4944..4d5d0da): stretch measurement fixes; suite_s 67/67 ALL OK.
- 16:15-17:00 K: "go over the code again, make sure the poissons ratio calculation is perfect, values from 0 to force at break, enough literature to
  calculate force at break" and (mid-turn) "make sure the fabric unfolds, stretches before break; if the yarn is at fault fix it, fabric, yarn and loop".
  FOUND, on the real folded strip (webui/results/fold-P1strip-48x20-s2: plan 20 x 38 mm, height range 23 mm; each END course curls over 13 mm along the pull):
  (A) SEVERE: the clamps were the points within one row of the piece's EXTREME CURRENT coordinates = 39 points at each end TIP. w1 and w2 therefore pull the
      strip by two corner tips: NOT a valid test (they keep running; their checkpoints are now refused on resume). FIX: MATERIAL clamps = the points whose
      BUILT position lies within one row of the built ends (the end rows wherever the fold carried them): 389 + 408 points on the strip.
  (B) The step-0 settle ended only on strict convergence (25 tries x 40 rounds, ~4 min per round on the strip = up to ~60 h before the first pull): w1/w2
      would likely never pull in a session. FIX: the project stall rule (yarn_defaults stall_tol / stall_move) per 4-round chunk, at step 0 and every step.
  (C) YARN AT FAULT for the force at break: E 500 MPa (Xiong, whose yarns break at ~50 MPa = 3-4 cN/tex; Y4 over-twisted) broke an Ne 10 yarn at 2.26 N.
      Measured: Nagarajan 2018 Table 6 p. 400 carded ring Ne 10 10.69 cN/tex (TM 4.4); Assefa 2024 Table 1 p. 65 strength ratio TF 3.2 / 4.4 = 0.804 ->
      8.60 cN/tex = 5.08 N (elongation 6.25 x 1.21 = 7.6 %, bracketing BREAK_STRAIN 7 %). FIX (yarn_defaults.YARN_TENACITY, stretch_test --yarn-tenacity,
      default on): the axial modulus is set so the yarn breaks at 5.08 N at 7 % (E 1122 MPa on the Peirce section), the bending share rescaled 0.06 -> 0.0267
      so EI is unchanged (EI is calibrated on fabric bending). The fold keeps E 500 MPa (yarn strain there 0.05 %; EA hardly matters). Defaults of the fold
      and the page NOT changed (bend 0.06 frozen by K): QUESTION FOR K whether to carry the axial modulus to the fold too.
  (D) Strains: a TAPE RECTANGLE of stitches (material coordinates): bands at 1/4 and 3/4 of the material gauge inside the middle half of the width, and at
      1/4 and 3/4 of the width inside the middle half of the gauge; plan-view centroid distances (the camera view of the Tracker data); clear of clamps
      and cut sides (the full-width extent includes unravelled ends and edge curl). 3-D width, extent and the height range of the tape region recorded
      (folded -> flat = the fabric unfolding). On the strip at rest: tape 15.0 x 6.5 mm (built 26.1 x 15.5), height range 15.5 mm.
  (E) Force: TARED at step 0 (dry run on the strip: 0.009 N, imbalance -0.05 N); the last point of the graphs = the state AT the first break, interpolated
      in the largest yarn strain to 7 % between the last unbroken step and the pre-cut state (saved as precut_grip*.csv); where the first yarn breaks is
      recorded (material position along the gauge; outside 0..1 = at a clamp). graphs_vs_force.csv holds the plotted values; report_summary.json the
      unfold check (tape length / width / height range before the break).
  (F) Grip-strain gauge = distance between the clamp centroids (26.2 mm on the strip; the curled clamped rows span 13 mm, their inner edges are 10.7 mm
      apart): bookkeeping of the step size only. Resume refuses a checkpoint made with other settings (cfg). Tests rewritten / extended:
      test_stretch_markers (rolled specimen, clamps, non-uniform stretch with cut-side curl, course direction), test_stretch_test (affine incl. auxetic),
      test_stretch_report (tare, interpolated break, recompute), test_stretch_rupture (Hooke over the free length, break located), test_stretch_resume
      (cfg refusal, yarn record). Dry run on the strip (no relaxation): clamps, tape, yarn E, step-0 force, report: OK.
- 17:02 COMMIT 1c89c68 pushed (4d5d0da..1c89c68): stretch test rework; suite_t 67/67 ALL OK (test_stretch_resume ran its 12 checks, not skipped).
- 17:02 PUSH w3 (Pattern 1 strip, wale, to break): folder webui/results/stretch-P1strip-w3 = COPY of fold-P1strip-48x20-s2; args "--direction wale --solver
  lbfgs --settle 20 --settle-tries 1 --contact-law neckar" (yarn tenacity 8.60 cN/tex, stall rule, 20 rounds per step: defaults) -> kernel
  auxetic-yarn-1211170217-k, code.tar sha256 129424d0dc695bbd720443e097adead236a75b707ce66d1792f53db4b2a54ebf (= scripts of 1c89c68).
- 17:03 PUSH v1 (CHECK, not Pattern 1: the 8 x 8 cut piece fully folded at the current defaults, webui/results/20261210-new-8x8-bend006-fold, Ne 12;
  same args) -> kernel auxetic-yarn-1211170319-k, same code. Purpose: an end-to-end run small enough to reach the first yarn break in one session,
  to see the piece unfold and stretch before it breaks with the corrected code. w1 / w2 keep running (invalid: tip clamps; not resumable).
- 17:12-18:06 network outage (api.kaggle.com not resolved; the polls retried; the review agent stopped on the outage, no result).
- 18:16 w3 COMPLETE after 2 steps, fetched --to webui/results/stretch-P1strip-w3-s1: step 0 force 0.008 N, tape 15.0 x 6.5 mm; grip 0.05 force 0.043 N,
  tape eps_long 0.050 eps_trans -0.0004; grip 0.10: ONE segment (course 1, 2 % along the gauge, next to the clamped row) at 128 % -> "break", pre-cut force
  7.2 N, post-cut 0.06 N < 5 % of 7.2 -> TORN. CAUSE (found): the step's start guess moved each point by its CURRENT position along the pull, clamped
  points forced to 0; on the folded strip the curled clamped course 0 lies next to free course-1 points at the same height, which were jumped 0.31 mm
  (1.7 R) past the clamped yarn they touch; the contact penalty then stretched one segment. Not a yarn break: a set-up fault. FIX: the start guess uses
  the MATERIAL position along the gauge (stretch_report.pull_fraction): touching points get almost the same share (test: material rule 0.06, old 0.55
  on an over-rolled specimen). Also recorded per step and at the pre-cut state: the closest axis distance / 2R; the report WARNS when a break comes with
  yarns closer than the stiff core (a snag, not the yarn's strength). Stretch tests ALL OK. v1 was pushed with the same guess (likely the same snag).
- 18:22 PUSH w4 (strip, same args as w3) -> auxetic-yarn-1211182208-k; 18:23 PUSH v2 (8 x 8 check) -> auxetic-yarn-1211182344-k; code.tar sha256
  2ad8fd57185228550c7b6bcae45a8182ee2c996e0e75ad01b77c41d3e99825f4 (working tree; the commit follows suite_u). Five CPU kernels now (w1 w2 v1 invalid).
- 18:52 v1 COMPLETE (8 x 8 single jersey, fully folded, Ne 12; old start guess but NO snag), fetched --to webui/results/stretch-8x8-v1-out, report run:
  END-TO-END WORKS: the piece unfolds and stretches before it breaks: tape length +102 %, plan width -39 %, height range 2.92 -> 2.20 mm before the first
  break; grip force from 0 to 21.2 N (tared) at the break (interpolated to 7 % between grip 0.82 and the pre-cut state of 0.83); nu -0.07 at first (slight
  widening) then positive, rising to +0.385 at the break (plain jersey narrows: expected sign). First break: 5 segments of course 7 at 0.93-1.00 of the
  gauge = AT THE FAR CLAMP (a jaw break; standards discard those: noted for the strip). Recomputed tape strains = the run's own (3.8e-8). Steps not
  strictly converged: clamp imbalance up to ~2 N near the break (~10 %); the force curve folds back once (14.3 -> 13.8 N at the coarse -> fine step switch).
  Pictures: webui/results/stretch-8x8-v1-out/graphs_vs_force.png, nu_curve.png, map_grip*.png.
- 19:05 COMMIT ebd82b3 pushed (1c89c68..ebd82b3): step start guess from the material position (pull_fraction; the false break of w3), closest yarn
  distance per step and snag warning in stretch_report; suite_u 67/67 ALL OK. Its scripts = code.tar 2ad8fd57 of w4 / v2.
- 19:55 poll: w4, v2 (and invalid w1, w2) still running; poll restarted (retries network errors). w4 hits 11.5 h at ~05:50.
- 20:11 v2 COMPLETE (8 x 8 check, code ebd82b3 = material start guess), fetched --to webui/results/stretch-8x8-v2-out, report run. REPEATS v1:
  unfolds and stretches before the break (tape length +98.9 %, plan width -36.0 %, height range 2.92 -> 2.44 mm); force rises MONOTONICALLY from 0 to the
  first yarn break at 21.30 N tared (v1 21.16 N; v1's fold-back is gone); nu -0.105 at 5 % grip, crosses 0 near 20 % grip, +0.364 at the break (v1 +0.385).
  Largest yarn strain rises smoothly 6.48 % -> 7.01 % (no jump): a real tensile break. Again a JAW BREAK: 5 segments of course 7 at 0.93-1.00 of the gauge
  (far clamp). Clamp imbalance up to ~2 N (~10 %) near the break; steps not strictly converged (iteration cap), as before.
  Snag warning was TOO BROAD: from 40 % grip on the closest yarn axes sit AT the stiff core (0.6913 vs 0.6917 x 2R) at every step = yarns pressed onto the
  core under load, normal. Rule changed in stretch_report (uncommitted until suite_v): WARNING only if the largest yarn strain jumps past 1.5 x the breaking
  strain in the breaking step (w3: 128 %) or yarns are pushed through the core (< 0.97 x core); pressed onto the core = a note. Thresholds UNSOURCED
  screening values. test_stretch_report extended (no warning on a smooth break; note at the core; warning on a w3-like jump). Graphs:
  webui/results/stretch-8x8-v2-out/graphs_vs_force.png.
- 20:40 K (remote): "where did you get 1122 MPa, and check if change in stiffness causes change in looping". 1122 MPa is DERIVED, not read from a paper:
  E = F_break / (Peirce section x breaking strain) = (8.60 cN/tex x tex) / (pi Rs^2 x 0.07); Ne 10: 5.08 N / (0.0646 mm^2 x 0.07) = 1123 MPa (Ne 12: 4.23 N /
  (0.0539 x 0.07), same E). Tenacity 10.69 cN/tex Nagarajan 2018 (Ne 10 carded ring) x twist ratio 0.804 (Assefa 2024 TF 3.2/4.4); breaking strain 7 % (Xiong
  2026 Fig. 7a, checked against Nagarajan 6.25 %). ASSUMES a straight-line load-elongation curve to break (real cotton yarn curves are not straight: Uster SE 586,
  qualitative). Bending share rescaled 0.06 -> 0.0267 so EI is unchanged; contact stiffness (30 x EA/R) rises with EA.
  LOOPING CHECK (no new simulation: the stretch test's step 0 IS the fold re-settled 20 rounds with E 1122, clamps on, no pull; scratchpad stiff_cmp.py):
  strip (w3-s1 step 0 vs fold s2): points moved median 0.08 R (0.014 mm), 95th 0.19 R, max 0.57 R; 0 of 3718 crossings lost; course length max 0.005 %;
  size 20.06 x 38.41 x 23.21 -> 20.09 x 38.41 x 23.21 mm; 2 of 138 touching course pairs dropped out of the 2.3 R contact band (non-neighbour courses across the
  fold at 2.175 -> 2.355 R and 2.300 -> 2.301 R: threshold effects, not interlooping). 8 x 8 (v2): median 0.03 R, max 0.52 R, 0 of 234 crossings lost, size
  unchanged. Yarn between crossings changed median 0.5-0.7 % (94 % of stretches within 10 %; the largest at the clamped last course); the crossing-slide figure
  (median 0.22 mm on the strip) is larger than the point movement, so it is measurement noise of the crossing locator on a dense 3-D fold, not sliding.
  Not separated: stiffness effect vs 20 more settle rounds (no E 500 control); both are small. Pictures sent to K.
- 21:00 K: "sure ... both should have the same stiffness because both are technically the same thing, match it to 1122 MPa". DONE in the working tree:
  yarn_defaults STANDARD E = axial_modulus() = 1122.48 MPa (count-independent), bend_scale = BEND_E_MPA 30 / E = 0.02673 (EI unchanged); webui CONFIG source
  text + page tooltips (E, bending); tile_sim and sim_suite --E default = STANDARD (was a hard 500; sim_suite with the new bend share would have doubled EI);
  RESUME SAFETY: shell_fold --resume takes / checks E from the run (was not in its key list), relax_job stores E in the checkpoint and resume_E takes / refuses
  (old checkpoints: --E is required, the page repeats the run's own command). Stretch w4 resume: E_eff and bend identical to 1e-12 (cfg check passes).
  Contact stiffness 30 x EA/R rises 2.2 x with EA in new runs (as in the stretch tests already). Tests added (test_yarn_defaults: E 1122.5, same for every
  count, breaks at 5.08 N, E x share = 30; test_relax_job_resume_spacing: resume_E). PARAMETER_TABLE, SOURCES, REPORT_NOTES 6.9 updated. Commit after suite_w.
  Web restart needed for the page default (main.py changed). K's saved presets keep their own E / bend (500 / 0.06: same EI, lower EA).
- 21:10 K: "quick review of the code ... change the presets to the new values". PRESETS (webui/presets.json, untracked; K asked, so the no-edit rule is lifted
  for this change; copy kept as webui/presets.json.bak-20261211): every preset E -> 1122.48 MPa with its OWN EI kept: x 500 / 0.06 -> 1122.48 / 0.026727 (the
  standard); _last (an old form, rod bending 1.0) 500 / 1.0 -> 1122.48 / 0.4454. Both load in SimBody. Tests use temporary preset files (not K's file).
  REVIEW of the uncommitted diff (stiffness + snag check): no defect found in the code paths; checked: stretch w4 resume cfg identical to 1e-12; shell_fold resume takes
  E with bend_scale from the run (consistent EI); relax_job old checkpoints: --E required, page repeats the run's command; the soft contact layer uses the measured
  compression modulus (El Messiry), not EA: unchanged; friction normal force = kc x overlap: kc 2.2 x, overlap ~1/2.2, force about the same. FOUND (reported, not
  changed): terms defined as multiples of EA rise 2.2 x against the bending: the fold's shell hold during the stages (0.005 x EA/R, UNSOURCED guide) now pulls the
  yarn 2.2 x harder relative to bending, and the spacing wall (off by default). A new fold may therefore track the shell more closely than the strip did: K to
  decide (keep, or hold expressed at the old absolute strength). Fixed: SimBody E description (still quoted Xiong 480-880 MPa).
- 21:34 COMMIT 9e89cde pushed (ebd82b3..9e89cde): one yarn stiffness (E 1122.5 MPa, EI unchanged) + narrower snag warning; suite_w 67/67 and suite_x 67/67
  (suite_x on the final tree, after the SimBody description edit). presets.json is untracked (changed locally only). Web restart for K (main.py changed).
- 23:49 Poll of w4 / w1 / w2 STOPPED by Claude Code (system critically low on memory while idle; not a fault of the poll). Not restarted (rule: only when K asks). w4 still runs on Kaggle; its 11.5 h stop is ~05:50 12-12; fetch + resume w4b then (needs K's go-ahead to restart polling if memory is short).
- 23:52 / 00:52 One-shot status checks (no background loop, memory): w4 running, w2 running; w1 COMPLETE at 00:52 (invalid tip-clamp run, not fetched; K may fetch for the record). Free memory 5.1 GB. Next check ~01:52; w4 fetch + w4b resume at its 11.5 h stop (~05:50).
- 01:52 One-shot check: w4 running, w2 running. Free memory 5.1 GB. Next ~02:52.
- 02:52 One-shot check: w4 running, w2 running. Free memory 5.0 GB. Next ~03:52.
- 03:51 One-shot check: w4 running; w2 COMPLETE (invalid tip-clamp run, not fetched). Free memory 5.0 GB. Next ~04:51.
--- 2026-12-12 (Saturday) ---
- 04:40 LAPTOP RESTARTED by Windows Update (System log event 1074: MoUsoCoreWorker.exe, "Operating System: Service pack (Planned)"); this closed Claude Code.
  Boot 04:41. The 04:50 check did not happen. Scratchpad push_logged.sh was gone; code hash logged by hand (same format) below.
- 06:42 w4 COMPLETE (job timeout at 11.5 h, no break). Fetched --to webui/results/stretch-P1strip-w4-s1. Last step grip 2.34: tape length +216 %,
  plan width -16.1 %, height range 15.48 -> 9.23 mm, force 25.5 N (above step 0), largest yarn strain 5.17 % (break at 7 %), 0 breaks,
  closest yarns fine. Fine steps 0.01 from grip 2.20. LOAD DROP 25.4 -> 20.1 N at grip 2.20-2.25 with NO yarn break (rearrangement; not yet looked at).
  nu (tape rectangle) +0.02 at the start, +0.06 at 1.5 N, +0.074 at the last step: the model strip NARROWS while it unfolds = NOT AUXETIC.
  Measured Pattern 1 (data/pattern1_npr): nu -0.4 to -0.7, width +15 to +60 % over long strain 0.2-1.36. Interim report (stretch_report, local,
  no simulation): graphs_vs_force.png, nu_curve.png, 47 strain maps, report_summary.json in the -s1 folder. Nothing changed in code or constants.
- 06:45 PUSH w4b (Kaggle CPU): folder webui/results/stretch-P1strip-w4-s1, --stretch --cpu --job w4b "--direction wale --solver lbfgs --settle 20
  --settle-tries 1 --contact-law neckar --resume" -> kernel auxetic-yarn-1212064452-k, code.tar sha256 b35a4005e6ba... (git 9e89cde; w4 was
  ebd82b3: the stretch test already used E 1122.5 then, so the resume is consistent). Running at 06:47. 11.5 h stop ~18:15.
- 07:47 One-shot check: w4b running. Free memory 7.9 GB. Next ~08:47.
- 08:10 K (remote): "those samples and their structures are from literature with proven auxeticity ... go through our resources folder ... liu et al".
  READ (whole PDFs, sources folder): Hu, Wang, Liu 2011 TRJ (file "Liu's Development of Auxetic Fabrics ...") Fig. 2 = face/reverse loops in RECTANGLE
  blocks, brick-offset (Pattern 1 is this family: 10-course blocks, 6-8 wales, offset), 15/1 Nm lambs wool, Stoll E7.2, KES + microscope marks.
  p. 3 (PDF p. 4): "As the auxetic effect of the fabric was only found in one fabric principal direction, only the Poisson's ratio-strain curve of
  the fabric when stretched in the COURSE direction is shown". Fig. 2d: nu 0 -> min about -0.13 at about 120 % -> 0 at about 240 % -> +0.04 at 260 %
  (graph estimate); auxetic up to 240 % "because high strain is needed to totally open this folded fabric". Liu, Hu, Lam, Liu 2010 TRJ (Miura zigzag):
  p. 860 "extended along the course direction, since the fabric only exhibited NPR in this direction"; Fig. 6 (p. 862, read from the rendered page,
  estimate): C12-W12 about -0.50 at 0.3 falling to about -0.33 at 2.4; C12-W6 -0.2 -> -0.03; C6-W12 about -0.02..0. [corrected 12-12 11:57: C12-W12 -0.27 at 2.33, -0.25 at 2.67; see below]
  => Both papers: these block / zigzag fabrics are auxetic ONLY when pulled along the COURSES. w4 pulls along the WALES; its nu +0.02..+0.07 agrees
  with the papers' "only one direction". K's measured curve (data/pattern1_npr, meta direction "wale", from the report) contradicts this:
  QUESTION FOR K: which way was your sample pulled (is "wale" in data/pattern1_npr/meta.json right?). Note magnitude: Hu 2011 min -0.13 for this family;
  K's -0.4..-0.7 is larger (closer to Liu 2010 C12-W12).
- 08:20 PUSH c1 = COURSE pull of the finished strip: folder webui/results/stretch-P1strip-c1 (copy of fold-P1strip-48x20-s2), --stretch --cpu --job c1
  "--direction course --solver lbfgs --settle 20 --settle-tries 1 --contact-law neckar" -> kernel auxetic-yarn-1212082021-k, code.tar sha256
  b35a4005e6ba... (git 9e89cde). Gauge across 20 wales, width 48 courses (wide piece, like a KES strip). 2 Kaggle CPU sessions running (w4b, c1).
- 08:30 K: "my testing was incredibly crude ... abandon that. use already available results as a benchmark ... replicate their tested results".
  K's Pattern 1 measurement (data/pattern1_npr) is DROPPED as a target. BENCHMARK SEARCH (sources folder + web):
  READ IN FULL: Liu 2010 (Miura zigzag knit/purl, 2/28 Nm WOOL, Stoll 14 gg, NP 12.5; Table 1 unit cells + relaxed a,b,gamma,theta0; 170x150 mm, gauge 150,
  course pull, 5 marker pairs centre; Fig. 6 nu-strain, C12-W12 -0.50 -> -0.33); Hu 2011 (rectangle blocks = Pattern 1 family, 15/1 Nm lambswool, KES; Fig. 2d [corrected 12-12 11:57: C12-W12 -0.27 at 2.33, -0.25 at 2.67; see below]
  course min -0.13 @ ~120 %; stripes 30/2 Nm wool Fig. 3d); Glazzard 2013 (transfers + Lycra: not buildable); Luan 2023 (Nomex/modacrylic, single values,
  incl. tucks); Mahadevan 2026 arXiv (rib/garter checkerboards, knit/purl only, nylon/Lycra 2 ends, nu-strain measured + simulated, data on GitHub);
  Goncalves 2018 IOP (PA6.6/aramid, max nu only). Zulifqar 2019 PolyU thesis: WOVEN, not used. NOT OBTAINED (publisher blocks bots): Anas & Awais 2022
  (COTTON auxetic weft knits), Abbas 2024 (cotton, nu -0.3..-0.4 snippet), Rant & Pavko-Cuden 2013 -> docs/PAPERS_TO_SOURCE.md #24-26 for K.
  A browser-style curl was refused by the auto-mode classifier; not retried. PDFs saved: claude folder (Goncalves; Mahadevan duplicate copy).
  CONFLICT FOR K: every fully documented benchmark uses WOOL or elastomeric yarn; K's rule 7 says cotton ring-spun inputs only. Question sent to K.
- 08:40 K answered: benchmarks are a COMPARABLE EXAMPLE, the project stays cotton (memory saved). Liu 2010 C12-W12 unit cell decoded from the PDF image
  (img06: 24 x 24, each course 12 reverse + 12 face, shift 1 wale per course; C12-W6 = 12 x 24, C6-W12 = 24 x 12 also decoded).
- 08:34 PUSH Liu C12-W12 benchmark fold: webui/results/fold-LiuC12W12-48x48-c1 (shell_settings.json: unit cell tiled 2 x 2 = 48 courses x 48 wales,
  CPI/WPI 22/16, Ne 10, tiles 1), --shellfold --cpu --job s1 "--solver lbfgs --ne 10.0 --outer 150 --settle-rounds 150 --macro --maxiter 300 --sides 16
  --contact-outer auto --corotate" -> kernel auxetic-yarn-1212083421-k, code.tar b35a4005e6ba... (git 9e89cde, E 1122.5). 2304 stitches: ~31 h at 49 s/stitch
  = ~3 sessions. Then the course pull (Liu p. 860) and comparison with Liu Fig. 6 (C12-W12 about -0.50 at course strain 0.3 to -0.33 at 2.4). [corrected 12-12 11:57: C12-W12 -0.27 at 2.33, -0.25 at 2.67; see below]
- 08:45 K: "read more papers source more". More found and read (text extraction, scratchpad pdfgrep2.py with pypdf in scratchpad/pypdf_lib):
  du Pasquier 2025 arXiv 2501.07567 (COTTON 20/2 jersey/garter/rib/seed, FE validated by tests, yarn tension+compression) = cotton force-strain benchmark;
  Singal 2023 (already in folder; PEARL COTTON 3/2 stockinette/garter/rib/seed stress-strain x,y) = second cotton benchmark; Chang & Hu review (PolyU IRA):
  the weft-knit knit/purl auxetic canon is Liu 2010, Hu 2011, Boakye 2018 (tubular). Ding 2023 arXiv 2307.12360 = already in folder (acrylic 16/2).
  Searches for cotton auxetic knit nu curves: only Anas 2022 / Abbas 2024 (blocked) -> PAPERS_TO_SOURCE #24-26. Kaggle CPU now: w4b, c1, Liu s1 (3 of 5).
- 08:40 (12-12) K: "the gpu usage is reset again. start using it". PUSHED Pattern 1 full fold on GPU with L-BFGS (webui/results/fold-S000001-k12, kernel
  auxetic-yarn-1212083954-k). K: "do not run l bfgs on the gpu, fix the mismatch and run fire, do not ruin my usage". K approved the delete; kernel
  CANCELLED (deleted) ~2 min after the push (kaggle.json state cancelled). k12 kept as the record; the FIRE run goes into a new folder k13.
- 08:50-09:40 FIRE MISMATCH FIXED (option a of the 12-10 diagnosis): the corotated rest curvature is now INSIDE the energy (relax_solver.COROT_INSIDE,
  _corot_inside, _polar with a closed-form custom derivative; set_corot / corot_args; relax_job / shell_fold / stretch_test --corot-inside, default ON;
  resumes of older checkpoints keep the lagged turn). Before: kb0 turned between solves and frozen inside one, so FIRE (converged inside a solve) jumped
  UP at each re-turn while L-BFGS (capped) did not: not the same function. Now the energy value at fixed X is identical to the old one; only the
  gradient gains the frame-turn term. Source of the iteration: Higham 1986 (SOURCES.md; not read, not downloaded; derivative derived and tested).
  Tests: tests/test_yarn_corot_inside.py ALL OK (polar = Kabsch 1e-14; rigid turn costs 3.8e-32; gradient = central differences 1.5e-10; FIRE = L-BFGS
  on a clamped corotating sheet to 1.3e-5 of the minimum). corotate, fire, corotate_drivers, friction_frame, stretch_resume, shell_fold_resume_adopt,
  bend_friction, relax_job_resume_spacing ALL OK.
  Shell-fold parity (tests/test_solver_parity_corot.py, 4 x 4 piece, 30 outer rounds each): end energy FIRE 0.17499 vs L-BFGS 0.18206 (-3.9 %; 12-10:
  -11 %); FIRE energy now falls every round (12-10: +0.02 per round at each re-turn); 0 crossings both. Interior wale spacing median 16.9 % vs 14.2 %
  (check FAILS at 1 point): L-BFGS still falling 0.33 %/round at its cap, FIRE 0.03 %/round. Check of that reading: L-BFGS 120 rounds (running).
  COST (measured on the laptop CPU): one energy+gradient on the real strip (32 691 vertices) 0.084 s vs 0.015 s lagged (5.6x); first version
  back-propagated 12 Newton steps (0.44 s on 40 000 vertices), replaced by the closed-form derivative. GPU cost not measured: read it from k13's round times.
- 09:10-09:30 CORRECTION + checks. (a) L-BFGS at 120 rounds on the parity piece: E 0.1584 (below FIRE's 0.175 at 30), wale 16.2 % / course 1.9 % (FIRE
  16.9 / 1.0): the spacing gap closes with convergence; neither solver settles this piece (gap (d)). (b) CORRECTION of my earlier note: the per-round
  logged energy of FIRE on the OLD lagged scheme ALSO falls every round (control run, 9 rounds 0.220 -> 0.169): the 12-10 jump was at the re-turn inside a
  round, not in the logged series, so "energy never rises" does NOT discriminate the fix. What does: tests/test_yarn_corot_inside.py (5) (clamped sheet,
  converges) on the OLD scheme: FIRE vs L-BFGS 3.1e-4 of the minimum (FAIL at 1e-4) and both stop ABOVE the true minimum (4.742e-6 vs 4.703e-6); with the
  fix 1.3e-5. tests/test_solver_parity_corot.py rewritten (monotone energy, FIRE not worse at equal rounds, 0 crossings; spacing printed only); its
  docstring corrected. (c) MEMORY: Claude Code stopped the full suite (47 of 69 files
  done, all OK so far) and the revised parity run for low memory; not restarted (K decides). Orphan test processes of the stopped suite still run
  (tests/test_stretch_rupture.py + its stretch_test.py, 2.6 GB); Claude may not stop processes.
  (d) FOUND two more L-BFGS paths that a GPU fold would take: relax_solver.relax with --macro ALWAYS uses L-BFGS (macro modes), and shell_fold.shell_path
  recomputed the shell fold path with shell_sim's default L-BFGS although the run used FIRE. Fixed shell_path (passes the run's solver, as shell_run.py;
  also removes the 0.016 mm path difference open since task 52); --macro left as is and NOT used on the GPU. test_shell_fold, test_shellfold_chain,
  test_shell_fold_e2e ALL OK.
- 09:28 PUSH k13 (GPU, FIRE only): webui/results/fold-S000001-k13 (shell_settings.json = k12's: Pattern 1 full, 48 courses x 60 wales, Ne 10, CPI/WPI
  22/16, shell FIRE plate), --shellfold --job s1 "--solver fire --fire-stage-steps 1000 --ne 10.0 --outer 150 --settle-rounds 150 --sides 16
  --contact-outer auto --corotate" (no --macro: it would run L-BFGS) -> kernel auxetic-yarn-1212092839-k, code.tar sha256 28a7ad4f... (working tree on
  9e89cde + both fixes, UNCOMMITTED at push; checked inside the tar). Kaggle now: k13 GPU, w4b, c1, Liu s1 CPU (4 of 5). Watch k13's round times.
- 10:20 K: wrap up this session within 6 h (new chat this evening), no idle time, one parallel agent at all times. Agent 1: cotton benchmark extraction
  (du Pasquier 2025, Singal 2023, Anas 2022 file check) -> docs/research/benchmark_cotton.md. Full suite rerun started (suite_1212b; K's "complete all
  your work" taken as the go-ahead; 7.7 GB free; the orphan test processes had ended).
- 10:30 w4 LOAD DROP looked at (read-only, fetched files): grip 2.20 -> 2.21 the energy FELL 96.45 -> 92.76 (jammed state released); the 200 largest
  non-affine moves: 120 in courses 0-1, 49 in courses 45-47 = the clamped end rows; largest yarn strain 4.21 -> 4.01 %. A CLAMP effect (jaw slippage),
  not fabric. No w4 step converged (round cap every step), grip force imbalance 15-25 % of the force. REPORT_NOTES 6.10 written.
- 10:40-11:00 Agent 1 done: docs/research/benchmark_cotton.md (du Pasquier 2025, Singal 2023). No yarn count (tex / Ne) and no CPI / WPI split in either
  paper; Singal's cotton samples were MACHINE knit (Taitexma; SOURCES.md row corrected); Singal Supp. Table 12 p. 43 stockinette nu_yx 0.420 +- 0.003,
  nu_xy 0.412 +- 0.020 and Supp. Table 3 p. 25 yarn per stitch 12.28 mm CHECKED against the PDF by me; Table 7 p. 30 swaps rib / seed (checked).
  scratchpad anas2022.pdf = Cloudflare page, not the paper. Agent 2 started: independent review of the uncommitted diff.
  Page: stretch test to break shown in the comparison window (main.py _stretch_view, /stretch-image; index.html renderStretch; tests/test_stretch_view.py
  ALL OK; needs K's web restart). docs/HANDOVER_2026-12-12.md written. PARAMETER_TABLE corotation row updated.
- 11:00-11:20 Agent 2 (independent review of the uncommitted diff) found, and I fixed: (1) relax_job resume of a checkpoint WITHOUT corotation left the in-energy
  reference set (old runs would switch model silently): cleared; (2) page read first_break.grip_strain, the report writes eps_grip: fixed; (3) where a
  neighbourhood is turned inside out (det H < 0) the polar factor is a REFLECTION, not the proper Kabsch rotation the lagged scheme used, and NaN at det 0.
  First guard (fall back to the lagged row) broke the parity test (FIRE vs L-BFGS 1.4e-3: 3 of 70 neighbourhoods of the clamped test sheet invert during the
  solve). FINAL: rotation = polar(Hn + cof(Hn)) (Hn = H / |H|): identical to polar(H) for det H > 0 and EQUAL to the Kabsch rotation for inverted thin
  neighbourhoods (signed SVD: s3 -> s3 + s1 s2), smooth through det 0; lagged fallback only where even that has det <= 1e-9. Tests: inverted thin
  neighbourhoods = Kabsch to 1e-14; mirrored sheet energy = Kabsch energy; parity 1.25e-5. MEASURED (read-only, strip): inverted neighbourhoods built ->
  relaxed 83 of 32 595 (0.25 %), built -> stretch w4 end 422 (1.3 %); none beyond the fix. (4) resumes adopt the checkpoint's own scheme (my earlier
  code refused a second stretch resume and could switch a --no-corot-inside run on). (5) L-BFGS converts the arguments to JAX once per solve, not per
  iteration. (6) page: malformed / non-finite CSV cells give None, not a 500. Noted, not changed: shell_fold relax_final discards a plastic change of kb0
  (pre-existing; bending yield is off by default); COROT_INSIDE is module-global (each driver sets it).
- 11:19 k13 CANCELLED (K: "Cancel and repush"): it ran the version with the reflection defect (~2 h of GPU used). Repush after the suite + commit.
- 11:20-11:40 Agent 3 (doc audit, read-only) found 12 issues in the handover / CLAUDE.md / REPORT_NOTES / SOURCES (stale k13 lines, a false "pushed again",
  Git-Bash-unsafe commands, Singal row "no Poisson ratio found" vs Supp. Table 12, du Pasquier "uniaxial" -> equibiaxial, Higham row without the cofactor
  construction, worklog date labels): all applied. Its claim that hu2011_fig2d_course.csv holds one point is wrong (three points).
  Agent 4 (fabric break literature, sources folder, 87 PDFs) -> docs/research/fabric_break_literature.md: one cotton jersey breaking value, Behera 2001
  Table 9 p. 285 (checked against the PDF: 67.6 "kg/m", 196 %); SOURCES rows Behera (extended) and Brackenbury 1992 (new). Agent 5: second review of the fixes.
  SUITE suite_1212b: 69 / 69 ALL OK (10:25-11:32; the first 43 files ran before the review fixes of 11:10-11:17); of those, the 26 files that touch the later-edited code
  rerun on the final code (suite_1212c): 26 / 26 ALL OK; the parity test on the final code: running.
- 11:40 Agent 5 (second review of the fixes): maths of polar(Hn + cof(Hn)) verified (with |Hn| = 1 only the third entry can turn negative, so det > 1e-9 is the
  right test; fallback exactly when s3 < 0 and |s3| >= s1 s2); resume adoption, L-BFGS conversion, page fixes verified. Acted on: test (7) now uses a random
  reference curvature and shows the plain polar(H) differs by 4.06 (in-energy = Kabsch to 4e-14); stretch_state.pkl no longer pickles the in-energy reference.
  Not acted on (noted): energy jump where a row crosses into the fallback (only strongly inverted neighbourhoods; none in the strip measurements);
  shell_fold discards a plastic change of kb0 (pre-existing). Parity test on the final code ALL OK (FIRE 0.174985 vs L-BFGS 0.182106, both monotone, 0 crossings).
- 11:41 COMMIT 5bfa6d3 + PUSH (9e89cde..5bfa6d3): in-energy corotation (cofactor form), resume adoption, shell_path solver, stretch graphs on the page,
  stretch_report --benchmark, tests, docs. Suite 69/69 + 26 rerun + parity, all OK.
- 11:41 PUSH k14 (GPU, FIRE only): webui/results/fold-S000001-k14, --shellfold --job s1 "--solver fire --fire-stage-steps 1000 --ne 10.0 --outer 150
  --settle-rounds 150 --sides 16 --contact-outer auto --corotate" (no --macro) -> kernel auxetic-yarn-1212114116-k, code.tar sha256
  9ab54f91cd8cc70d8e8923a49c152ca3f28a347b2404d43a86bca2a9cc5d54b0 (git 5bfa6d3; cofactor fix checked inside the tar). 11.5 h stop ~23:10.
- 11:44 Agent 6 (TO DO review, read-only) -> applied to CLAUDE.md: NOTES block marked closed; task 77 Z/S and step-(5) wording corrected; 76(a) marked done
  (TPI field; checked main.py:779) and the tile_sim R_section note corrected (checked tile_sim.py:68-72); task 56 moved to Done; a "TO DO REVIEW 2026-12-12"
  block lists DONE / SUPERSEDED (K to agree: 73, 75, 66, 67) / false statements in older tasks / K's close questions. Nothing removed.
  k14 still "queued" at 11:44 (pushed 11:41). Agent 7: digitising Liu 2010 Fig. 6 and Hu 2011 Fig. 2d into more points (scratchpad, for review).
- 11:50-11:57 Agent 7: Hu 2011 Fig. 2d DIGITISED (embedded JPEG; 14 points, nu +-0.004; min -0.135 at 1.22, zero at 2.43, +0.038 at 2.61; I checked the
  crop): replaces data/benchmarks/hu2011_fig2d_course.csv. Liu 2010 Fig. 6 is VECTOR graphics -> Agent 8 extracted all six series from the PDF content
  stream (calibration residual 0.0005; I checked a render of the parsed paths): measured C12-W12 -0.498 (0.33), -0.451, -0.411, -0.372, -0.345, -0.303,
  -0.272 (2.33), -0.246 (2.67). CORRECTION: my earlier eye reading "-0.33 at 2.4" was WRONG (-0.27 at 2.33); fixed in SOURCES, REPORT_NOTES 6.10,
  HANDOVER. New files data/benchmarks/liu2010_fig6_c12w12 / c12w6 / c6w12_course.csv (measured points only; Liu's theory curves stay in the scratchpad).
- 11:58 final docs QA (agent 9) applied: control characters, worklog Liu annotations, SOURCES rows 34/37 pipes, wording; commit 00df453 pushed.
- 14:48 k14 STILL QUEUED at 14:48 (Kaggle: KernelWorkerStatus.QUEUED since the 11:41 push; same metadata and accelerator as k13, which started at once): cause not found (Kaggle-side: GPU availability or quota; check kaggle.com Settings > Quotas). K decides: keep waiting, or cancel (yarn_kaggle.py cancel webui/results/fold-S000001-k14) and push again. w4b, c1, Liu s1 running. Session ended at K's request.
- After 14:48: K CANCELLED k14 himself (webui/results/fold-S000001-k14, kernel auxetic-yarn-1212114116-k; it never started). No GPU run is active; re-push only on K's word, into a new folder. Docs committed and pushed at K's request.
- (2026-12-11, placed here by mistake) 15:40 suite_r 66/67: test_stretch_rupture FAILED on my pre-cut change (curve CSV columns taken from row 0; the break row adds *_precut): fixed
  (columns = union of all rows), rupture / report / resume / markers / kaggle tests ALL OK. Full suite rerun (suite_s) before the commit.
- (2026-12-11, placed here by mistake) 15:40 PUSH stretch test w2 (corrected code: material markers, two-grip force with friction, pre-cut break point): folder
  webui/results/stretch-P1strip-w2 = COPY of fold-P1strip-48x20-s2, same args as w1 -> kernel auxetic-yarn-1211154035-k, code.tar sha256
  00dcf8793c6f110eaf9550d645b0034842a6c65d4993ea2b3fd0fcd8521510d6 (working tree = the commit that follows suite_s; logged here). w1 keeps
  running (old code; its strains are recomputed by stretch_report, its force has no friction): the two are compared.

# Worklog of the temporary instance (started 2026-12-09 20:45 IST)

Written for an auditor with no context. Instructions followed: `docs/NEXT_INSTANCE_BRIEF.md` (tasks T0-T5, 27 caveats) plus K's message of
2026-12-09 evening: split research and independent code work across parallel agents; widen the source base (start with the 14 uncited papers in the
sources folder, add a SOURCES.md row for Mahadevan's "Knitting Multistability", aim to source every UNSOURCED constant).

Audit baseline: commit 3709cdf added the brief (`git log --diff-filter=A -- docs/NEXT_INSTANCE_BRIEF.md`). HEAD at start: 4a64fd6.
Times are IST. "Kaggle CPU" = `yarn_kaggle.py push ... --cpu`. No simulation runs on the laptop.

## Entries

### 2026-12-09 20:45 - start, reading
- Read in full: docs/NEXT_INSTANCE_BRIEF.md, CLAUDE.md (rules, 12-08 and 12-09 log), docs/REVIEW_HANDOVER.md, docs/REPORT_NOTES.md, SOURCES.md,
  docs/PAPERS_TO_SOURCE.md, scripts/yarn_model/relax_solver.py, scripts/shell_derived_target/shell_fold.py, scripts/yarn_model/yarn_defaults.py,
  scripts/kaggle/yarn_kaggle.py, scripts/tools/measure_edges.py, measure_curvature.py.
- Git state at start: main, HEAD 4a64fd6; untracked only CLAUDE.md.bak-20261205, HANDOVER_yarn.md, campaigns/fidelity/{manifest.json,results.csv} (left alone).

### 2026-12-09 21:05 - K's rules for this session (override the brief where they differ)
- K: NO commit, push or pull (the brief's rule 10 "commit after every change" does NOT apply): every change stays uncommitted in the working tree
  for K's review. Code editing and bug fixing are allowed.
- K: no stopping or killing processes, nothing dangerous, no admin commands, no deleting anything Claude did not create (Claude deletes nothing).
- K: parallel agents run on a lower model (Sonnet) to protect the usage cap; the main agent is Opus (xhigh).
- Tooling: no PDF library in the project venv; a separate scratch venv with pypdf 7.3.1 was made in the session scratchpad (project venv untouched)
  for text extraction of PDFs (tools/pdf2txt.py there). Research notes go to docs/research/<id>.md (one file per agent).

### 2026-12-09 20:55-21:10 - agents
- Launched (Sonnet, background): R1 edge holding (T1), R3 Mahadevan (T3), R2 table friction + gravity size (T2), R4a bending/yield/flattening
  (caveats 9, 12, 14), R4b set/friction/twist (10, 11, 13), R5 migration (16-18), S1 + S2 the 14 uncited papers, U1 UNSOURCED inventory,
  C1 tests for caveats 24/25 (new files only), C2 measure tools (19/20), C3 corotation in stretch_test/relax_job (6).
- 21:05 K: "limit at maximum 5; get info from running models and stop without waste". Kept running: R1, R3, R2, R4a, C3. Asked R4b, R5, S1,
  S2, U1, C1, C2 to write what they have to their note (docs/research/*.md, with a "NOT DONE" list) and finish; no agent was force-stopped.
  Their remaining work is relaunched later, never more than 5 agents at once.
- Kaggle pushes use a clean snapshot of HEAD's scripts/ (git archive 4a64fd6 into the session scratchpad, snap_4a64fd6), because code agents
  edit files in scripts/ and yarn_kaggle uploads the live scripts/ folder. Pushes made with my own later changes will name their snapshot.

### 2026-12-09 20:48 - T0 Kaggle status
- k23_tbmface (auxetic-yarn-1209154643-k): complete -> fetch next.
- k14_c32lb (auxetic-yarn-1209110851-k): running (hard stop 23:10).
- k18_c32b011 (auxetic-yarn-1209140912-k): running (hard stop 02:10 on 12-10).
- k23_tbmback: already fetched by the outgoing instance (scratch/k23_tbmback_run, numbers in REPORT_NOTES 6.7). Skipped.

### 2026-12-09 21:15 - T0: k23_tbmface fetched and measured; fetch bug fixed
- BUG (fixed, scripts/kaggle/yarn_kaggle.py fetch): `kaggle kernels output` downloaded the kernel's whole output, which includes the unpacked
  code/ tree (thousands of files); over this laptop's link (27 kB/s) it broke off twice ('Connection broken', 'RemoteDisconnected') before
  out_<job>.tar arrived, and the old code then said "no output of job". Now fetch passes `--file-pattern (out_[^/]*\.tar|yarn_manifest\.json)$`
  (option of the installed kaggle CLI, checked with --help): the refetch took seconds. Uncommitted.
- scratch/k23_tbmface_run (tall 8 x 16, bend 0.11, corotate, --macro, --table face; 150 rounds, 4305 s on Kaggle CPU): NOT converged
  (last solve at its iteration limit; state "failed" only for that check). 0 crossings, closest axes 0.81 x 2R, largest yarn strain 0.074 %.
  measure_curvature: kx +0.059 /mm (sides toward the BACK = away from the table), ky +0.005 /mm (top/bottom roll suppressed), edge stitches
  kx +0.083; rigid turn 2 deg. measure_edges: edge columns 1.13 / 1.13, interior 1.08 (wall on, max spacing change 10.0 %). measure_curl:
  top +3.87 R, bottom -0.47 R, sides +5.00 R. Migration: median slide 0.172 mm, course length -0.36 %, 0 changed crossing counts.
  Compare (same piece): no table k16_b011_tall_run ky -0.126, kx +0.005; table under the back k23_tbmback_run ky -0.119, kx 0.000.
  Reading: with the face on the table the top/bottom roll toward the face goes INTO the table and is blocked; the piece then curls its sides
  toward the back (away from the table). The table acts as a contact constraint; the yarn weight (4.8e-7 N/mm) is negligible at 1.3 x 1.8 cm.
  So the table side decides which curl a small piece can show. Ucar's samples lay on a table: which side up is a question for R2.

### 2026-12-09 21:13 - T1 diagnostics pushed (Kaggle CPU, snapshot snap_4a64fd6 = HEAD 4a64fd6 code)
B = --fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --ref-scale 0.4 --mu 0.5 --bend-scale 0.11 --corotate
    --spacing-tol 0  (wall OFF; the reference is k19_b011sp0_run: kx +0.291, ky -0.124, edges +77 %, interior +22 %). Built piece: scratch/s4 (8 x 8).
- scratch/k24_sp0a, auxetic-yarn-1209211239-k: jobs sp0stiff ($B --contact-outer off: stiff contact only) and sp0ref07 ($B --ref-scale 0.7).
- scratch/k25_sp0b, auxetic-yarn-1209211319-k: jobs sp0mu1 ($B --mu 1.0, a DIAGNOSTIC value, not physical) and sp0knit ($B --edges knitted).
  Purpose: which lever holds the edge loops once the wall is off (contact stiffness, set, friction strength, bound edges). ~40 min per job.
  Fetch: yarn_kaggle.py fetch scratch/k24_sp0a --into sp0stiff --to scratch/k24_sp0stiff_run (and sp0ref07, sp0mu1, sp0knit likewise).
- Kaggle CPU sessions now: k14_c32lb, k18_c32b011, k24_sp0a, k25_sp0b (4 of 5).

### 2026-12-09 21:10-21:20 - agent results (notes in docs/research/; none ran a simulation; none edited files outside its scope)
- R1 edge holding (docs/research/R1_edge_holding.md; downloaded Michel arXiv 2610.07372 "Mechanics of a model frictional knitted fabric" and
  Kaldor 2008 into the claude folder). Main finding: Faulconnier et al. 2026 (laddering, arXiv 2604.20580, pp. 3, 5, App. D pp. 9-10): the force
  that pins a free loop is f = B kappa_bar^2 from the yarn's NATURAL (set) curvature, zero in their DER without it, "not due to fibre-fibre
  friction". In k19 (wall off) the loops open by straightening, not sliding: course-neighbour spacing [= WALE spacing: neighbours along a course, Munden kw] x1.14-1.16 in the interior, 1.55 at the
  edges, wale spacing ~1.0, loop arc length unchanged. The flat build at the measured CPI/WPI (a real relaxed fabric) is NOT a rest state of
  our model at set 0.4. Friction/capstan judged secondary (Crassous p. 4, Michel p. 4). Proposal: split the set into in-plane (loop shape,
  kb parallel to the fabric normal) and out-of-plane (interlooping crimp) parts, ref_in calibrated so the flat piece keeps its measured
  spacing (+-3 %), ref_out = 0.4. The split's physical attribution is an INFERENCE (R1 flags it). Spencer pp. 60-62: cut plain edges tend
  to unrove/fray unless secured; no source gives a measured edge-loop growth, so +12 % / +77 % have no experimental target.
- R3 Mahadevan (docs/research/R3_mahadevan.md): read in full (arXiv 2410.14810v2, SI = pp. 13-35). Locked-in quantity = axial yarn strain
  (machine stretches the ELASTOMERIC nylon/Lycra yarn ~105 %, Table S1 pp. 13-14), retained by the interlocked loops (p. 2); fabric treated as a
  bilayer, face yarns ~along wales, back yarns ~along courses, perpendicular prestress -> saddle (p. 2, Fig S11 p. 22). FE prestrains are FITTED
  per pattern (2-16 %, Table S2 p. 18). Argument (R3, a judgement): a UNIFORM prestrain is released by an affine shrink (no sliding), which is
  exactly what we measure (course length -0.36 % = the whole 0.37 % tension strain); only a face/back (leg/head) DIFFERENCE can drive curl.
  Spencer p. 279: take-down ~15-25 gf per needle (-> ~7-12 cN per leg). Proposed implementation: per-class locked tension (legs vs heads).
- R2 table (docs/research/R2_table.md; downloaded Tajiri arXiv 2410.13307 copy): no sourced friction for cotton knit on a table (Assefa &
  Govindan 2024 KES MIU is on a steel sensor and only in a figure) -> table stays frictionless. Ucar Part 2: 100 x 100 cm samples on a flat
  surface (material not stated) for a week, corners cut 45 deg, side edges CLAMPED for the top/bottom curl; no gravity balance is given (Im is
  a regression term). Our fabric 158 g/m^2 (5.887 mm yarn per stitch). Smallest piece for a gravity-limited top/bottom roll ~75-135 courses
  (R2's scaling assumption, not a measurement); ~0.0117 Kaggle-CPU h per stitch -> 12 h ~ 1000 stitches.
- R4a (docs/research/R4a_bending_yield.md; downloaded Alshukur 2020 two-support bending, Behera 2001 PP-cotton, Haile 2024 recovery):
  bend 0.11 = Ucar as measured, linear in tex; two-support reads >= 1.6 x KES pure bending (Alshukur p. 45) -> elastic-consistent ~0.07,
  range 0.03-0.19. Yield: secondary recovery table 91/74/66/45 % at 1/2/3/5 % -> a plastic yield ~1.5 % fits better than 1 % (range 1-2 %).
  EA/EI on Peirce's radius justified (stiffness follows fibre content; Xiong's E is on an apparent diameter close to Peirce's).
  Flattening: El Messiry contradicts itself (p. 8 vs p. 12); Baser favours constant perimeter; ours (width kept) widens least.
- R4b partial (twist multiplier alpha_e 3.5 recommended as a judgement, range 3.2-4.0; Sitotaw 2016 tested 3.6/4.2/4.8; friction 0.32-0.52
  from an abstract only; set: no direct source). R5 partial (capstan migrate double-counts with solver friction; stages should stay elastic;
  better migration measure spec; material coordinate raises the median slide from 0.236 to 0.321 mm on k16). S1, S2: all 13 papers read;
  draft SOURCES rows; nothing sources a model constant; Liu's "Development of Auxetic Fabrics" PDF is actually Hu, Wang & Liu 2011 TRJ 81(14).
  U1 partial: 137 UNSOURCED hits; FIRE constants match Bitzek 2006 p. 2; Guenole 2020 Table 1 recommends different FIRE 2.0 defaults.
- C1 (new tests): tests/test_shell_fold_e2e.py (caveat 24: a 4 x 4 synthetic shell, three run_fold variants covering soft contact, macro,
  yield, creep, table, corotate, knitted edges, FIRE; ~25 s; ALL OK) and tests/test_yarn_kaggle_tile.py (caveat 25; mocked, ALL OK).
- C2/C2b (caveats 19, 20): measure_curvature uses Taubin's circle fit (no switch), IQRs and point counts appended; measure_curl removes the
  rigid turn (old line kept, labelled). Both tests ALL OK. Old vs new: curvature nearly unchanged except tall ky -0.126 -> -0.105; curl of
  k16_b011_8x8 was dominated by its 91 deg turn: old top +27.85 / bottom -14.88 R -> new -7.82 / -7.99 R (both edges roll to the face).
  Cited pages of Taubin / Chernov & Lesort are UNCHECKED.
- C3 (caveat 6): --corotate (default ON) in stretch_test.py and relax_job.py, reference = start state; relax_job supersedes rotate_kb0 with
  it (same turn, applied once), switches it off for --ramp/--fold-search, carries plastic/creep kb0 changes back to the flat frame,
  checkpoint stores corotate + kb0_flat (older checkpoints keep the fixed frame). tile_sim: docstring only (home block never turns rigidly).
  tests/test_corotate_drivers.py ALL OK; stretch/sim_suite/corotate/side/defaults tests ALL OK.
- test_boot FAILED (found by C3): not caused by C3. main._resumable has required fold_checkpoint.npz + job_request shell_dir since 3c71c4a
  (2026-12-08); the test fixture still wrote the old relax_job files. Fixed the fixture (tests/test_boot.py: fold_checkpoint.npz, shell_dir,
  ne as main.py writes them): ALL OK.

### 2026-12-09 21:15-21:25 - T1 + T3 code (uncommitted), tests, k26 pushed
- T1 (R1's proposal, a physical hypothesis to test, NOT adopted as a default): split yarn set. relax_state.Params.ref_inplane (None = one set,
  exactly as before); relax_solver.baseline_curvature: in the flat build the in-plane loop curvature is the z component of the curvature
  binormal (outline seen from the face, formed round needle and sinker) and takes ref_inplane; the x-y components (yarn passing over/under
  the crossing yarn: interlooping crimp) take ref_scale. Source of the principle: Faulconnier et al. 2026 (arXiv 2604.20580, pp. 3, 5,
  App. D): a free loop is pinned by B kappa_bar^2 of its natural curvature, not by friction. Which part of the curvature is set more is an
  INFERENCE. shell_fold --ref-inplane (default None); resume check refuses a changed value.
- T3 (K: "use Mahadevan's idea, implement the necessary"): shell_fold --lock-wale-cN / --lock-course-cN: per-class locked-in tension
  instead of the one uniform feeder prestrain. Segment class from the FLAT build's tangent (wale-direction |t_y| > |t_x|: loop legs; else
  course-direction: heads and sinker loops; a judgement, recorded as such). l0 = built length x length_ratio / (1 + eps_class),
  eps = strain_at(T/EA). Default (both None) = --tension for both = today's runs exactly. Sources: Mahadevan et al. 2026 p. 2 (tension retained
  by the interlocked loops; face yarns ~wales, back yarns ~courses), Spencer p. 279 (take-down 15-25 gf per needle -> ~7-12 cN per leg,
  R3's arithmetic). The summary now records, for EVERY run, the end mean strain of wale and course segments (class_strain) and, with a lock,
  the share of the locked prestrain kept at the end (lock.kept_wale / kept_course): R3's test T4.
- Tests: NEW tests/test_yarn_set_split.py ALL OK (None = single set exactly; z part x ref_inplane, x-y part x ref_scale). tests/test_shell_fold_e2e.py
  extended with variant d (--ref-inplane 0.9 --lock-wale-cN 12 --lock-course-cN 5): ALL OK in 28.1 s (lock and class strains recorded).
- Kaggle push code: snapshot snap_wt1 of the working tree's scripts/ (after the tests above; md5 of all .py = 1cf2cb7c...).
- scratch/k26_split, auxetic-yarn-1209212214-k (pushed 21:22, CPU, 8 x 8 from scratch/s4, wall OFF):
  B = --fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --ref-scale 0.4 --mu 0.5 --bend-scale 0.11 --corotate --spacing-tol 0
  jobs s95 ($B --ref-inplane 0.95), s85 ($B --ref-inplane 0.85), rev ($B --ref-inplane 0.4 --ref-scale 0.95 = R1's reverse-split control).
  Expected if R1 is right: s95 interior WALE spacing (neighbours along a course) within +-3 % of built, edges <= +10 %, curl kx/ky >= half of k19's (+0.291 / -0.124);
  rev: loops open (as k19) and curl weak.
- Kaggle CPU sessions now: k14, k18, k24, k25, k26 (5 of 5).
- Agents now: A1 (SOURCES.md + PAPERS_TO_SOURCE.md merge; owns those two files), A2 (U1 continuation, note only), A3 (R4b continuation, note only).

### 2026-12-09 ~21:35 - caveat 16 code; PAUSE (K: 90 % of the 5-hour usage cap; "work slow")
- Caveat 16 (uncommitted): relax_state.Params.capstan_slip (default True = relax_job's old behaviour); relax_state.run calls migrate() only when
  it is True. shell_fold --capstan-slip (default OFF): with the solver's Coulomb friction the vertices already slide through crossings, so the
  capstan transfer (Shiryaev's stand-in for sliding at fixed nodes) counted the same slip twice (R5 note). Resumed older runs keep it on.
  Recorded in fold_summary material.capstan_slip. NEW tests/test_capstan_gate.py ALL OK. DEFAULT CHANGE for new shell_fold runs: list in the audit.
  NOTE: k24/k25/k26 were pushed BEFORE this change (capstan transfer on, ~1e-5 mm per round).
- A3 (R4b continuation): Ute 2016 (Tekstil ve Konfeksiyon 26(1) 55-63, downloaded) dynamic yarn-yarn mu of ring cotton ~0.18 (Tables 6-7,
  pp. 60-61, text layer partly garbled) -> suggested range 0.2-0.5, no change made; twist multiplier: no primary number (alpha_e 3.5 judgement);
  yarn set: no source.
- Paused: agents A1 (SOURCES merge) and A2 asked to stop with what they have. Kaggle runs continue on their own (k14, k18, k24, k25, k26).
  Next when resuming: fetch k24/k25/k26, measure, decide T1; T3 lock runs; REPORT_NOTES / REVIEW_HANDOVER / CLAUDE.md updates; full test suite.
- A1 stopped (PARTIAL): SOURCES.md 55 -> ~76 rows (17 new, ~20 extended; Behera and Polymers rows corrected; "NOT yet read" section replaced;
  a PARTIAL note at its end). NOT done: background-only rows, "Values with no source" updates, docs/PAPERS_TO_SOURCE.md. Unverified details:
  Michel's year, Kaldor's volume, Mahadevan author list. Still missing rows: Ute 2016 (friction), Müller 2005 (downloaded, unread).
  A2 stopped: Müller 2005 saved in the claude folder (opens, unread); the Li 2020 IPC download is INVALID (left in place, not deleted).

### 2026-12-09 21:30 - K: work on without agents, stop at 97 % of the cap. T0: k14_c32lb fetched
- scratch/k14_c32lb_run (32 x 32 cut jersey, bend 0.006, corotate, --macro, wall on; pushed 11:10 with the then 1 % stage guard): 34216 s on
  Kaggle CPU, NOT converged (last solve at its iteration limit), 0 crossings. The 1 % guard undid stage 3 (fold stays at 0.00; irrelevant for
  this free-relaxation test). measure_curvature (new Taubin tool): kx +0.001, ky -0.003 /mm (bulk flat), edge stitches kx +0.038;
  edges 1.10 / 1.10 vs interior 1.05; curl (rigid turn removed, 0 deg): top -0.22, bottom -7.48, sides +1.48 R.
  Reading: at bend 0.006 the 32 x 32 does not roll up; only the bottom edge curls toward the face (~1.2 mm). k18_c32b011 (bend 0.11) still running.
- 21:30 T3 pushed: scratch/k27_lock, auxetic-yarn-1209212938-k (CPU, 8 x 8 from scratch/s4, wall ON, code snapshot snap_wt2 = working tree
  incl. capstan slip OFF). B = --fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --ref-scale 0.4 --mu 0.5
  --bend-scale 0.11 --corotate. Jobs: ctl ($B: control, same code), lsrc (--lock-wale-cN 12 --lock-course-cN 10: sourced, Spencer p. 279 /
  feeder), lwamp (wale 150 cN = ~5.6 %: DIAGNOSTIC, not a knitting condition), lcamp (course 150 cN: DIAGNOSTIC). ~40 min per job.
  Fetch: yarn_kaggle.py fetch scratch/k27_lock --into <job> --to scratch/k27_<job>_run. Kaggle CPU: k18, k24, k25, k26, k27 (5 of 5).

### 2026-12-10 01:20-01:35 - resumed after the cap reset; all five kernels fetched and measured (folders scratch/k_<job>_run)
Tools: measure_curvature (Taubin), measure_edges (loop size ratio vs built, edge columns L/R and interior), measure_curl rot-robust line (x R,
- = toward the face). ALL runs end "failed" ONLY because the last solve hit its iteration limit (not converged); 0 crossings in every run.
T1, wall OFF, 8 x 8, bend 0.11 (k24/k25 snap_4a64fd6; k26 snap_wt1; capstan slip ON in all of these). Reference k19 (old tool): kx +0.291,
ky -0.124, edges 1.77, interior 1.22.
  job        kx      ky      edge kx  edge ky  turn | edges L/R  int | curl top/bottom/sides (R)
  sp0stiff  +0.025  -0.061  +0.038  -0.044    1  | 1.16/1.16 1.06 | -1.0 / -3.4 / +1.5     (no soft layer: holds, weak curl)
  sp0ref07  +0.042  -0.103  +0.019  -0.057   80  | 1.07/1.07 1.10 | -1.1 / -5.5 / +2.9     (uniform set 0.7: holds, weak curl)
  sp0mu1    +0.189  -0.143  +0.430  -0.059   26  | 1.60/1.60 1.15 | -4.5 / -0.1 / +11.0    (mu 1.0 DIAGNOSTIC: still opens)
  sp0knit   -0.036  -0.381  -0.124  -0.464  111  | 1.36/1.34 1.13 | -14.8 / -13.4 / -6.1   (knitted edges: strong roll, sides wrong sign)
  s95       +0.031  -0.315  +0.055  -0.275   54  | 1.16/1.16 1.10 | -11.1 / -10.6 / +0.4   (split: in-plane 0.95, out 0.4)
  s85       +0.042  -0.295  +0.078  -0.243   59  | 1.20/1.20 1.12 | -10.2 / -9.8 / +1.6    (split: in-plane 0.85)
  rev       -0.027  +0.019  -0.240  +0.069    7  | 1.05/1.05 1.04 | -1.5 / +0.1 / -2.0     (reverse: in 0.4, out 0.95)
  Reading: (1) friction is not what holds the edge (mu 1.0 still +60 %), as R1 concluded; (2) the elastic OUT-OF-PLANE part of the loop
  curvature drives the curl (rev: no curl; s95: strong top/bottom roll); (3) a high in-plane set (s95/s85) holds the edge loops without the
  wall (1.16-1.20, like wall-on ctl 1.21) and rolls top/bottom toward the face at about the endless tile's wale curvature (ky -0.30 vs tile
  -0.16..-0.28), BUT the sides hardly curl (kx +0.03..0.04): one-directional, not the four-edge saddle of k19 (whose loops opened).
  (4) The soft layer also matters: without it (sp0stiff) loops hold with the uniform set 0.4, curl weak.
T3, wall ON, 8 x 8, bend 0.11, snap_wt2 (capstan OFF); end strain per class (%), kept share of the locked prestrain:
  ctl   kx +0.007 ky -0.257 edges 1.21/1.22 int 1.12 curl -10.0/-10.2/-1.6 | wale +0.0122 course -0.0087
  lsrc  kx +0.007 ky -0.254 edges 1.21/1.22 int 1.12 curl  -9.9/-10.1/-1.5 | +0.0123 / -0.0085 | kept wale 0.028, course -0.023
  lwamp kx +0.009 ky -0.296 edges 1.18/1.19 int 1.08 curl  -9.7/-11.0/-1.1 | +0.0144 / -0.0076 | kept wale 0.003 (of 5.6 %)
  lcamp kx +0.014 ky -0.264 edges 1.16/1.18 int 1.10 curl  -8.9/-10.7/-0.8 | +0.0133 / -0.0065 | kept course -0.001
  Reading: the sourced lock (legs 12 cN, heads 10 cN) changes nothing (ky -0.254 vs -0.257); even a 5.6 % DIAGNOSTIC leg prestrain is released
  (0.3 % of it kept) and changes ky by -0.04. In the yarn model the interlocked loops do NOT keep a locked-in tension: it is released by loop
  shape change, as R3 predicted (Spencer p. 279: relaxation changes loop shape, not loop length). Mahadevan's mechanism is implemented and
  tested; for cotton's knitting tensions its effect is negligible here. Option kept, default off.
k18 (32 x 32, bend 0.11, wall on, capstan on): kx -0.001, ky -0.020 (bulk flat), curl top -2.3 / bottom -29.2 / sides +0.6 R (bottom edge rolls
  ~4.8 mm toward the face), edges 1.12/1.13 int 1.08.
- 01:29 pushed (snap_wt2, capstan OFF, wall OFF, B as above + --spacing-tol 0):
  scratch/k28_tall, auxetic-yarn-1210012658-k (tall 8 x 16 from a_tall_s4): tsp0 ($B: wall-off reference for the tall piece), ts95 (--ref-inplane 0.95), ts70 (0.7).
  scratch/k29_split, auxetic-yarn-1210012811-k (8 x 8 from s4): s70 (--ref-inplane 0.7), s95w (--ref-inplane 0.95 --warp-kx 0.3: side-roll start; can the
  split set keep the side curl?). Fetch: yarn_kaggle.py fetch scratch/k28_tall --into <job> --to scratch/k_<job>_run.
- 01:50 FULL TEST SUITE (tests/test_*.py, 57 files incl. the 6 new ones): 57 of 57 ALL OK (log scratch/full_suite_1210.log). Working tree as
  of 01:30 (all changes of this session, uncommitted). REPORT_NOTES section 6.8 added (tonight's findings).

### 2026-12-10 02:50-03:00 - k29_split fetched and measured (scratch/k_s70_run, scratch/k_s95w_run; snap_wt2, capstan OFF, wall OFF, 8 x 8, bend 0.11)
Both end "failed" ONLY for the iteration limit (not converged); 0 crossings; spacing check off (wall off).
  job    kx      ky      edge kx  edge ky  turn | edges L/R  int | curl top/bottom/sides (R, rot-robust)
  s70   +0.061  -0.244  +0.115  -0.167    63  | 1.25/1.25 1.13 | -7.9 / -7.9 / +3.6    (split: in-plane 0.7, flat start)
  s95w  +0.281  -0.088  +0.220  -0.032    15  | 1.23/1.23 1.15 | -5.2 / -0.1 / +11.4   (split: in-plane 0.95, start warped kx +0.3)
  (compare s95, same settings, flat start: kx +0.031 ky -0.315, edges 1.16, curl -11.1/-10.6/+0.4)
  Reading: (1) the end state depends on the START: with the same split set 0.95, a flat start ends in the top/bottom roll (s95), a start
  bent about the other axis keeps the side roll (s95w, kx +0.28 = k19's +0.29) with the edge loops held (1.23 vs k19 1.77). So the split set
  gives TWO stable rolls, one axis each: the bistability Guo et al. 2013 describe for saddle-curved strips, and Ucar 2000's observation that
  one edge's curl prevents the other's at the corners. The "four-edge saddle" of k19 was therefore probably not an equilibrium of a held
  piece but a sign of its opening loops (edges 1.77). INFERENCE from two unconverged 8 x 8 runs, not proven.
  (2) A lower in-plane set (0.7) shares the curl between both axes (kx +0.06, ky -0.24) at the cost of more edge growth (1.25 vs 1.16).
  Which roll a real piece takes depends on its history (cutting, handling) and on its aspect ratio (Guo: wide strips roll about one axis).
  Default NOT changed (ref_inplane stays None = single set); K to decide. k28_tall (tsp0, ts95, ts70) still running.

### 2026-12-10 03:00-03:40 - docs (no agents, slow pace)
- REVIEW_HANDOVER.md: an "UPDATE 2026-12-10" block (nothing committed, default changes, new options, findings) and the k28 run under "Runs still going".
- CLAUDE.md: dated log entry for this instance (local file, not in git).
- SOURCES.md: Müller 2005 READ (Eqs. 5-7 pp. 3-4: optimal rotation = polar part of A_pq, same R as Kabsch; Sec. 4.4 p. 5 overlapping clusters;
  Fig. 7 p. 6 "the number of clusters is user defined") -> its row replaces the "candidates" row; the corotation frame size 64 stays our choice
  (the method leaves it to the user). Li 2020 IPC marked NOT obtained (invalid download). Ute 2016 row added (Yarn properties). Five
  "Values with no source" items (split set, lock classes, frictionless table, yield 1 % vs 1.5 %, capstan off). Checked from the PDFs:
  Mahadevan 2410.14810 authors (Mahadevan, Yuen, Farrell, Walsh, Sanchez, Wood, Bertoldi), Michel 2610.07372v1 = 5 Oct 2026; Kaldor's
  journal volume is not in our copy. Still not merged: the background-only rows of S1/S2.
- PAPERS_TO_SOURCE.md: items 18-23 from the research notes' "could not get" lists (IPC, Crassous 2023 PRE, Ajayi 1992, Gupta/Ghane bending,
  Sitotaw 2016, Shimamoto 2025).
- SOURCES.md: the six background-only rows of S1/S2 entered (new table under 'Downloaded 2026-12-09 17:00'); the merge of the research notes is complete.

### 2026-12-10 04:42-04:44 - k28_tall fetched and measured (scratch/k_<job>_run; tall 8 x 16, snap_wt2, capstan OFF, wall OFF, bend 0.11, ~3830 s each on Kaggle CPU)
All end "failed" ONLY for the iteration limit; 0 crossings.
  job    kx      ky      edge kx  edge ky  turn | edges L/R  int | curl top/bottom/sides (R, rot-robust)
  tsp0  +0.320  -0.051  +0.426  -0.058    15  | 1.69/1.69 1.15 | -5.3 / -9.1 / +5.6    (uniform set 0.4: side roll, edge loops OPEN)
  ts95  +0.013  -0.097  +0.026  -0.087    16  | 1.11/1.11 1.07 | -9.6 / -20.3 / -0.7   (split, in-plane 0.95)
  ts70  +0.029  -0.094  +0.061  -0.077    18  | 1.17/1.17 1.09 | -8.6 / -19.6 / +0.8   (split, in-plane 0.7)
  Reading: the tall piece repeats the 8 x 8 result. Without the wall the uniform set lets the side edges open (1.69, like k19's 1.77) and the
  piece rolls about the sides; with the split set the edge loops hold (1.11-1.17) and the bottom edge rolls toward the face (-20 R, about
  3 mm), sides flat. The bottom roll is about twice the top one in every tall run (start-of-knitting vs end edge is not modelled: the
  asymmetry comes from the built loop shape at the two ends; not investigated). Roll length ~2-3 courses after ~1 h: still far from the
  55-114 courses of Ucar 2000 on a table (caveat 4 stays open; all runs unconverged).
  T2 cost estimate: a gravity-limited roll needs a piece of ~75-135 courses (R2). The 8 x 16 piece took ~3830 s for this budget; vertex count
  scales with courses, so 8 x 100 is ~6x the vertices, and the roll needs many more rounds: beyond one 12 h Kaggle CPU session unless resumed
  in pieces (checkpoint resume works). Not pushed (K decides the budget; the remaining weekly quota is K's).

### 2026-12-10 04:44 - which roll is lower in energy (from the logs, no new run)
  Final elastic energy (outer round 150, built units): s95 (flat start, top/bottom roll) 0.3762; s95w (warped start, side roll) 0.3334: the side
  roll is ~11 % LOWER, yet the flat start ends in the higher top/bottom roll. Both have levelled off (rounds 100-150 change < 0.4 %, slightly
  rising: friction anchors re-set each round). Caveat: s95 ran with capstan transfer ON (snap_wt1), s95w OFF; its rest-length changes are
  ~1e-5 per round, too small to explain 11 %. So caveat 3 holds for the split set too: the end state is path dependent, the flat start is
  trapped in a metastable roll (friction-held rest states: Crassous et al. 2024). Which roll a real cut piece shows then depends on handling;
  the lower-energy state is the side roll at this loop shape. Inference from two unconverged runs.

### 2026-12-10 04:45 - caveat 22 fixed (shell_fold --resume)
  shell_fold.parse records the options written on the command line (module GIVEN: a second parse with every default suppressed). On --resume an
  option NOT given takes the run's own value from fold_source.json (printed: "settings taken from the run"); an option given with a DIFFERENT
  value still refuses, as before. The older-run compatibility rules (corotate, contact_law, tpi, outer_k, capstan_slip absent) are unchanged.
  NEW tests/test_shell_fold_resume_adopt.py ALL OK (no solver); test_shell_fold, test_shell_fold_e2e, test_boot, test_capstan_gate ALL OK.
  relax_job / stretch_test resume rules not touched.

### 2026-12-10 04:47 - pushed k30_trap (does friction trap the flat start in the higher-energy roll?)
  scratch/k30_trap, auxetic-yarn-1210044637-k, Kaggle CPU, pushed from the WORKING TREE (no agents editing; = snap_wt2 + the caveat 22 resume
  change), 8 x 8 from scratch/s4. Common: --fold-to 0.02 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --ref-scale 0.4
  --bend-scale 0.11 --corotate --spacing-tol 0 --ref-inplane 0.95 (capstan OFF by default).
  m0: --outer 150 --mu 0 (flat start, NO friction: DIAGNOSTIC). m0w: the same + --warp-kx 0.3 (side-roll start, no friction).
  l400: --outer 400 --settle-rounds 400 --mu 0.5 (flat start, 2.7x longer: does the top/bottom roll go over to the side roll by itself?).
  Prediction written before the run: if friction traps the flat start, m0 ends in the side roll (kx > 0.2) at about m0w's energy; if m0 stays in
  the top/bottom roll, the trap is elastic (an energy barrier), not friction. ~3 h in all (sequential jobs).
  Fetch: yarn_kaggle.py fetch scratch/k30_trap --into <job> --to scratch/k_<job>_run.

### 2026-12-10 05:40-06:00 - K's ruling on realism; spacing wall OFF by default
- K (05:40): "dont remove that softness of the yarn. remember: our simulation should mimic the real fabric, and shouldn't have characters which
  are not present in real fabric. the spacing wall is such. you should remove it if possible, to get real effects ... make sure it doesn't fake
  our results. for anything else like constants and such, research and find the best values." Asked which softness; K: "do the best thing".
- Claude's reading (recorded as a judgement): keep the sourced softness everywhere: set 0.4 for ALL curvature (no in-plane 0.95 split as a
  default: raising it would remove the in-plane softness, and no source shows cotton sets in-plane curvature more than out-of-plane; R1 flagged
  the split as an inference), bend 0.11 (Ucar), the soft contact layer (Neckar / El Messiry). --ref-inplane stays an opt-in diagnostic.
- The wall WAS faking results: in the wall-on runs it was binding (k16 ended at exactly 10.0 %; k27 ctl 1.21 edges at the limit), so it set
  the loop shape. yarn_defaults.LOOP_SPACING_TOL 0.10 -> 0.0 (shell_fold and relax_job default; --spacing-tol 0.10 restores it; resumed runs keep
  their own value through the caveat 22 adoption). The Munden band (Spencer p. 281, 10 %, plain wool) is now a REPORTED yardstick:
  relax_solver.spacing_report (no force) printed at the end and stored as summary loop_shape.measured (before, with the wall off, the summary
  showed a spacing change of 0, because spacing_state returns zeros when the wall is off).
- Consequence to report honestly: with set 0.4 and no wall, cut edge loops open (8 x 8: edge column loop size 1.60-1.77, interior 1.15-1.22;
  tall: 1.69). No source measures edge-loop growth of a cut cotton jersey (R1); Spencer pp. 61-62 says cut plain edges tend to unrove and fray.
  So the opening is a model prediction without a measured target, not a known error. The interior WALE-spacing drift (neighbours along a course; +14-16 % as R1's mean over all courses incl. the top/bottom ones) is larger
  than Munden's 10 % dry -> fully relaxed band: that IS a comparison against data, flagged for research (what holds the interior loop shape).
- Tests after the change: test_yarn_defaults, test_shell_fold, test_shell_fold_resume_adopt, test_shell_fold_e2e (prints the new line),
  test_corotate_drivers, test_capstan_gate, test_loop_grade, test_parse_scripts, test_shell_yarn_side, test_slip_ext: ALL OK.
- Agents: the two general-purpose agents (C2, C3) finished at ~21:10 on 12-09; nothing to close (K asked 05:45).

### 2026-12-10 06:20-06:30 - k30_trap fetched and measured (scratch/k_m0_run, k_m0w_run, k_l400_run; split set 0.95/0.4, wall off, 8 x 8, bend 0.11)
  job    mu   start      rounds  kx      ky      edge kx  turn | edges L/R  int | curl top/bottom/sides (R) | E end
  m0     0    flat       150    +0.111  -0.189  +0.143  136  | 1.27/1.27 1.15 | -6.0 / -4.2 / +6.7      | 0.3389
  m0w    0    side roll  150    +0.120  -0.196  +0.156   98  | 1.18/1.18 1.14 | -6.5 / -3.4 / +6.9      | 0.3368
  l400   0.5  flat       312    +0.045  -0.346  +0.062  107  | 1.19/1.19 1.11 | -11.3 / -10.5 / +1.3    | 0.3747
  (references with mu 0.5, 150 rounds: s95 flat -> top/bottom roll, E 0.3762; s95w side-roll start -> side roll, E 0.3334)
  All end "failed" only for the last-solve iteration limit; 0 crossings. m0w's energy is not monotonic (0.3357 at round 50, 0.3418 at 100).
- Against the prediction written at 04:47: PARTLY WRONG. Without friction the flat start did NOT go to the side roll; BOTH starts went to the same
  state, a saddle that curls all four edges (top/bottom to the face, sides to the back = Spencer p. 62 / Ucar 2000 for real jersey), with energy
  between the two rolls' (0.337-0.339). With friction the flat start stays in the top/bottom roll for 312 rounds (E falls only 0.3759 -> 0.3747).
- Reading: the two one-axis rolls are FRICTION-HELD rest states (Crassous et al. 2024: friction makes a continuum of rest states; Michel 2026),
  not two elastic minima; the frictionless equilibrium of this piece is the four-edge saddle. So in the model the curl a piece shows depends on
  its path when friction acts. That is real-fabric behaviour in kind (Crassous), but which state a real cut piece reaches depends on handling,
  which the model does not represent. Limits: unconverged, one 8 x 8 piece, split set (no longer the default, K 05:40).

### 2026-12-10 06:00-06:32 - fabric-level bending: KES data found, virtual KES test built, Kaggle push k31_kes
- K's ruling asks for the best value of every constant from research. bend_scale 0.11 rests on ONE yarn measurement (Ucar 2000, two-support,
  29.5 tex) scaled to 49.2 tex; R4a's elastic estimate 0.07 (range 0.03-0.19). New: a FABRIC-level target, measured as we simulate.
- Sources (both PDFs saved in the claude folder; SOURCES.md rows): Assefa & Govindan 2024 (IJFTR 49, 63-71): 100 % cotton single jersey, 16 tex,
  24 gauge, twist factor 3.2-4.4, stitch length 3.36-3.08 mm, stitch density 162-270 /cm^2; KES-FB2 pure bending to +-2.5 /cm, Fig. 3 p. 68
  [graph]: B wale 0.03-0.15, course 0.02-0.12 gf cm^2/cm; 2HB wale 0.09-0.04, course ~0.02 gf cm/cm. Ramaiah et al. (fibre2fashion, trade
  article): cotton jersey innerwear B 0.0066, 2HB 0.0081 (count not given). A patent (US 5427156) gives B 0.002-0.050 for knit cotton of 40-250 Ne.
  Note 2HB: the hysteresis half-width per width equals the elastic moment B kappa at kappa = HB/B = 0.15 /mm for Sj1 wale: the real fabric's
  bending friction is as large as the elastic moment at our curl curvatures (0.1-0.3 /mm). Our model has friction only at yarn crossings, no
  fibre friction inside the yarn (Grosberg's "frictional restraint couple"): a candidate missing real mechanism; not yet tested.
- Code (uncommitted): tile_sim.kes_bending + --do kes: virtual KES-FB2 on the endless tile, curvature ramped in steps of 0.0125 /mm to +-0.15 /mm
  (one jump let loops pass each other: the tile solve has no step bound), B = slope of moment per width between 0.05 and 0.15 /mm averaged over both
  signs (Kawabata's definition), contact-loss flag, B in gf cm^2/cm (1 N mm = 10.197 gf cm). MODE X ONLY: in mode y no yarn crosses the tile's
  y boundary, so only contacts with the images resist and they open on one side (E -> 0); the same defect explains k11_tref1's y stiffness 0, so
  EARLIER TILE ky VALUES are contact-mediated and their stiffness is not reliable. Bug fixed: Tile.stress()['m'] was dE/dq2 / (A L), must be
  dE/dq2 x L / A (stored 'm' of older tile_result.json files off by L^2; nothing decided on it). tests/test_tile_kes.py (2 x 2 Peirce tile, rod
  bending, set 1): B 2.74 gf cm^2/cm, gradient moment = energy difference (0.02357 vs 0.02353), ALL OK (~95 s; my first version had a wrong
  unit constant and a wrong sign on the - side: both caught by the test).
- Build of Assefa's Sj1 (scratch/assefa_sj1: Ne 36.9, TPI 19.4 = alpha_e 3.2, CPC 14.5 x WPC 11.2 = 162 /cm^2 with the course/wale ratio 1.3
  ASSUMED (Spencer p. 281 kc/kw ~ 1.3); Neckar diameter): yarn per stitch 3.313 mm against the measured 3.36 mm (-1.4 %): the geometry fits.
- PUSHED 06:31 scratch/assefa_sj1, auxetic-yarn-1210063114-k (Kaggle CPU, working tree): tile_sim --do kes --contact-outer auto;
  jobs b011 (set 0.4, bend 0.11), b003 (0.4, 0.03), b0006 (0.4, 0.006), b011r1 (set 1.0, bend 0.11).
  PREDICTION written before the run (from the 2 x 2 test scaled by EI ~ R_section^4 and wale density, a rough estimate): B_x(0.11) ~ 0.05-0.08,
  B_x(0.03) ~ 0.015-0.02, B_x(0.006) ~ 0.003-0.005 gf cm^2/cm, against the measured 0.02 (course) / 0.03 (wale) for Sj1. If so, the fabric data
  point to bend_scale ~ 0.03-0.05, inside R4a's elastic range and below 0.11. Mode x = curvature along the courses; which KES direction label
  ("wale"/"course") that is depends on the convention (not stated in the paper): compare with both.
  Fetch: yarn_kaggle.py fetch scratch/assefa_sj1 --into <job> --to scratch/k_kes_<job>.

### 2026-12-10 06:40-07:20 - K passed on an external code review (8 items); each checked against the code, fixed where real
1. CONFIRMED, my bug (05:55 edit): relax_job's `if sv.SPACING is None: loop_shape = dict(off=True)` overwrote the new measurement. Fixed: off=True keeps measured=.
2. CONFIRMED, my bug (same edit): my replacement split the original line, so `summary['interlooping']` landed inside `if sp_rep:`. Fixed: own line, always set.
3. CONFIRMED: relax_job resume would have dropped the wall mid-run (default 0.10 -> 0; the web page resumes with the original command, which has no
   --spacing-tol). Fixed: relax_job.resume_spacing_tol: checkpoints store spacing_tol; omitted option -> the run's value (printed); explicit different
   value -> refusal; checkpoint without the key -> 0.10 (the default when it was made) unless --spacing-tol is given (then the repeated original
   command is trusted). NEW tests/test_relax_job_resume_spacing.py (7 cases) ALL OK.
4. NOT A BUG: the installed kaggle CLI has --file-pattern (checked with --help), and today's real fetches (k30, 06:20) used it.
5. CONFIRMED inconsistency: relax_job kept the capstan transfer on while shell_fold had it off; relax_job runs the same Coulomb friction, so it
   double-counted the slip too. Fixed (K's realism rule): relax_job --capstan-slip, DEFAULT OFF; on automatically with --slip-friction-load /
   --slip-drive (they extend that rule; printed); stored in the checkpoint; a checkpoint without the key resumes with it ON; recorded in the run
   entry params (capstan_slip, spacing_tol; corotate was already there). stretch_test never calls migrate (checked). test_capstan_gate extended.
6. PARTLY: rules_weight was adopted on resume but the rules file was not, so a resume without --rules still refused. Fixed: the run's rules file is
   adopted when it still exists, else a clear refusal. Test extended (adopted / missing). The adoption itself is intended (caveat 22) and printed,
   not silent; the second argparse pass with suppressed defaults is a standard idiom and covered by the test. Misplaced comment moved.
7. Fixed: interior_index and corotate_chunked now live once in relax_solver; relax_job and stretch_test call them through thin wrapper functions
   (an alias at import broke test_shell_fold, which stubs relax_solver). On the way my refactor deleted relax_job.LEGACY_SPACING_TOL; caught by
   rereading, restored. pyflakes (installed in the scratchpad only) on all 10 edited script files: no undefined names.
8. CONFIRMED (rare): lock share divided None when a piece has no wale (or course) segments. Guarded.
- Citations: Taubin 1991, Chernov & Lesort 2005, Kabsch 1976 bibliographic details checked against catalog records (DOIs in SOURCES.md);
  full texts still not read (pages cited in code unchecked).
- Tests after the fixes: test_relax_job_resume_spacing, capstan_gate, slip_ext, loop_grade, corotate_drivers, yarn_defaults, parse_scripts,
  shellsim, boot, shell_fold, shell_fold_e2e, shell_fold_resume_adopt, stretch_test, yarn_corotate, tile_kes: ALL OK. Full suite rerun pending.

### 2026-12-10 07:13-07:20 - k31_kes fetched (scratch/k_kes_<job>; Assefa Sj1 tile 2 x 2, 152 vertices, soft contact, no friction; 5-10 min each)
  job     bend   set  | B+        B-        B (N mm)   B (gf cm^2/cm) | moments at +-0.05 / +-0.15 /mm (N mm/mm)
  b011r1  0.11   1.0  | +0.00437  +0.00445  +0.00441   +0.045          | +0.00022 / +0.00066, -0.00022 / -0.00067 (linear, symmetric)
  b011    0.11   0.4  | -0.00906  -0.00511  -0.00709   -0.072          | -0.0014 / -0.0023, -0.0008 / -0.0003
  b003    0.03   0.4  | -0.00127  -0.00117  -0.00122   -0.012
  b0006   0.006  0.4  | -0.00012  +0.00006  -0.00003   -0.0003
  Measured, Assefa Sj1 (alpha_e 3.2, the same twist factor as our default): B course 0.02, wale 0.03 gf cm^2/cm [graph]. Contacts never lost.
- Against the prediction (06:31): WRONG for set 0.4 (I predicted positive B; it is negative); for set 1 the value 0.045 at bend 0.11 is near the
  low end of my 0.05-0.08 guess.
- Finding 1 (elastic stiffness): without a set (set 1.0, no prestress) bend 0.11 gives B 0.045, i.e. 1.5x (wale) - 2.3x (course) the measured
  fabric. If B is linear in bend_scale, the fabric data point to bend ~0.05 (course) - 0.07 (wale): the same as R4a's yarn-level elastic estimate
  0.07 (Ucar / 1.6, Alshukur & Macintyre 2020), reached independently. Linearity is being checked (k32: set 1.0 at bend 0.06 and 0.03).
- Finding 2 (prestress): with set 0.4 the FLAT tile is an energy MAXIMUM in course bending: bending either way to 0.05-0.15 /mm lowers E
  (b011: E 0.02309 at +0.05 -> 0.02211 at +0.15; 0.02336 at -0.05 -> 0.02302 at -0.15), so the KES slope is negative; the real fabric gives a
  positive slope. The model's curl-driving moment there, 0.003-0.024 gf cm/cm, is of the order of the real fabric's measured bending friction
  HB = 2HB/2 = 0.011 (course) - 0.045 (wale) gf cm/cm (Sj1). Our yarn has friction only at crossings, none between its own fibres (Grosberg's
  frictional restraint couple). So intra-yarn bending friction is a QUANTITATIVELY plausible real mechanism that keeps a real jersey's bulk flat
  while its free edges roll (an inference from magnitudes, not a test). Not built.

### 2026-12-10 07:30-07:35 - k32 (linearity) fetched; bend_scale default 0.11 -> 0.06; k33_std pushed
- k32 (scratch/k_kes_b006r1, k_kes_b003r1; set 1.0): B = 0.0124 / 0.0247 / 0.0450 gf cm^2/cm at bend 0.03 / 0.06 / 0.11: B/bend 0.412 / 0.411 / 0.409,
  linear to 1 %. Measured Sj1 B course 0.02 / wale 0.03 -> bend 0.049 / 0.073 (graph +-0.005 -> 0.04-0.085). With R4a's independent 0.07.
- DEFAULT CHANGED (K 05:40: "research and find the best values"; no stand-ins): yarn_defaults bend_scale 0.11 -> 0.06 (the elastic value; 0.11 was
  Ucar's total two-support reading, which includes frictional bending, a mechanism the model does not have). Reverse with --bend-scale 0.11 or
  the default. The web page takes it from yarn_defaults (needs a web restart to show). Limits in the yarn_defaults comment.
- relax_job resume: checkpoints now also store bend_scale (resume_bend_scale: omitted -> the run's value; explicit different -> refusal;
  checkpoint without the key -> WARNING, unchanged: the old default is not knowable). shell_fold already adopts it (caveat 22).
  tests/test_relax_job_resume_spacing.py extended (4 bend cases); yarn_defaults, shellsim, api, sim_suite, shell_fold_e2e, stretch_test,
  corotate_drivers ALL OK at the new default.
- [GLOBAL FRICTION ANCHORS: pushed before the 09:00 fix; mu > 0 jobs carry the rigid-turn artefact; compare only with runs of the same code] PUSHED 07:34 scratch/k33_std, auxetic-yarn-1210073323-k (Kaggle CPU, working tree), 8 x 8 from scratch/s4, ALL NEW DEFAULTS (set 0.4 uniform,
  wall off, bend 0.06, capstan off, mu 0.5): B = --fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --corotate;
  jobs std ($B), stdw ($B --warp-kx 0.3), stdmu0 ($B --mu 0). ~3 h sequential.
  PREDICTION: edge loops open less than at bend 0.11 (k19 1.77, tsp0 1.69): ~1.3-1.5; without friction both starts' kind of state = the saddle
  (kx > 0, ky < 0); with friction the flat start rolls top/bottom (ky < 0) and the warped start keeps a side roll (kx > 0.2).
  Fetch: yarn_kaggle.py fetch scratch/k33_std --into <job> --to scratch/k_<job>_run.

### 2026-12-10 07:40-08:00 - second review (K relayed) and K's fold suggestion; fixes; bend comparison pushed (k34, k35)
- Review 1 (wall off -> loops can distort unchecked): K ruled the wall off as a FORCE; a CHECK is kept: yarn_defaults.run_checks fails a run when
  the MEDIAN loop-spacing change exceeds the Munden band 10 % (Spencer p. 281: relaxation changes a real knit's spacing by about that much).
  Passed from shell_fold and relax_job (spacing_report median). r2-type runs (38 %, 52 % of pairs beyond 10 %) fail again.
- Review 2 (bend support weaker than stated): ACCEPTED. yarn_defaults comment rewritten: Ucar / Alshukur is an UPPER BOUND (<= 0.07 with EI ~ tex,
  <= 0.12 with EI ~ tex^2); the Assefa fit is at 16 tex and moves to 49.2 tex only through an assumed scaling: 0.06 assumes EI ~ tex^2, EI ~ tex
  gives ~0.02; the wale value was converted with the mode-x factor. bend_scale FROZEN at 0.06; any change needs K's sign-off; not to be tuned on
  curl or edge results.
- Review 3 (capstan off removes migration): the argument that holds is the size: the capstan transfer moved only ~1e-5 mm of rest length per
  round, while the Coulomb friction of the solve lets vertices slide through crossings (k19, transfer ON, measured median slide 0.31 mm).
  CORRECTED 08:50 (K): my comparison "slides more with it off" (k_s70 / k_l400 / k_m0 0.45-0.50 mm vs k19 0.31 mm) is CONFOUNDED (k_m0 has mu 0;
  k_s70 and k19 differ in set and bend) and the tool's identical maximum 1.111 suggests it saturates: claim withdrawn; a controlled on/off pair
  would be needed. relax_state.Params default now False
  (only shell_fold, relax_job and stretch_test build Params; stretch_test never calls migrate); tests/test_slip_ext passes capstan_slip=True
  (its slip extensions need it), test_capstan_gate updated.
- Review 4 / --file-pattern / lock None: already fixed or verified at 06:40-07:20 (the review read an older diff).
- stretch_test reference: shell_fold now re-turns kb0 to the END positions after each final round (the next round recomputes the same value), so
  the checkpoint, the logged energy and stretch_test's reference agree with X. Open (opt-in only): with --yield-bending, a bending set written by
  permanent() is overwritten by the corotation from kb0_flat (shell_fold does not carry it back, unlike relax_job).
- GIVEN trick: parse now restores every default after the suppressed pass (try/finally).
- K's suggestion (the fabric follows the shell stage by stage and stops where physics forbids): that is shell_fold's design: --fold-to 1.0
  (default), a stage that stretches yarn beyond the breaking strain is undone and the fold stops (--stage-strain-max 7 %), cells blocked by contact
  freeze at their last clear stage. The curl tests used --fold-to 0.02 on purpose; the comparison below also runs the full shell fold.
- Tests: capstan_gate, slip_ext, loop_grade, shell_fold, shell_fold_e2e, shell_fold_resume_adopt ALL OK.
- [GLOBAL FRICTION ANCHORS: pushed before the 09:00 fix; all jobs here have mu 0.5 and carry the rigid-turn artefact] PUSHED 07:54-07:58 (Kaggle CPU, working tree; all current defaults except bend; 8 x 8 from scratch/s4; C = --outer 150 --settle-rounds 150
  --macro --contact-outer auto --ne 12.0 --corotate):
  scratch/k34_bend auxetic-yarn-1210075427-k: c002 / c006 / c012 = --fold-to 0.02 $C --bend-scale 0.02 / 0.06 / 0.12 (free curl).
  scratch/k35_f002 (-1210075544-k), k35_f006 (-1210075654-k), k35_f012 (-1210075821-k): $C --bend-scale 0.02 / 0.06 / 0.12, full shell-guided fold
  (--fold-to 1.0 default, stage guard 7 %). To report for each: edge opening, kx / ky, crossings, fold fraction reached. K decides afterwards.
  Kaggle CPU sessions: k33_std, k34_bend, k35_f002, k35_f006, k35_f012 (5 of 5).

### 2026-12-10 ~07:58-08:15 (re-timed from file times) - BUILT: bending friction of the yarn fibres (K: "build the thing you said"), opt-in
- Physics: a spun yarn's bending moment has an elastic part B kappa and a frictional part, the fibres' frictional restraint couple (Grosberg; KES-FB2
  2HB is its fabric-level trace). The model had only the elastic part. Measured scale: Assefa Sj1 HB = 2HB/2 = 0.011 (course) - 0.045 (wale)
  gf cm/cm, comparable to the curl moments of our set-0.4 tile (worklog 07:13).
- relax_solver: set_bend_friction(M_c, eps 1e-3 rad; eps numerical UNSOURCED); _energy(..., bfr): + sum M_c (sqrt(|kb - kb_anchor|^2 + eps^2) - eps)
  over interior vertices (work of a constant couple against the change of the turning vector); bend_friction_args: lagged, anchors persist across
  solves (stuck: kept; slipping: dragged eps behind), stored in the FABRIC FRAME (sim.bf_frame = flat build + 64-neighbour Kabsch, the corotation's)
  so a rigid turn of curved yarn does no frictional work; turning_vectors (numpy kb; the name _kb_np was taken). Both solver paths pass it.
- shell_fold --bend-friction M_c (N mm per radian; 0 = off, default; needs --corotate; active in all phases; resume adopts / compares it; summary
  material.bend_friction). relax_job --bend-friction (needs the corotation; checkpoint + run record).
- tests/test_bend_friction.py ALL OK: free arc with a straight rest shape: M_c 0 straightens (curvature 1 -> 1e-5); M_c 20 x EI kappa keeps it
  (0.999); M_c = EI kappa / 2 stops at 0.36 (Coulomb ideal 0.5; the lagged anchors overshoot a little); a 1 rad rigid turn with fabric-frame
  anchors gives 8e-15 bending change; global anchors slip (dragged eps behind).
- tile_sim --do kescycle --bend-friction M_c: virtual KES-FB2 CYCLE 0 -> +0.25 -> -0.25 -> +0.25 /mm, anchors in the image-stacked fabric frame,
  2HB = ascending - descending moment averaged at |kappa| 0.05 / 0.10 / 0.15 /mm, B = branch slope. Small-tile check (2 x 2 Peirce, rod bending,
  coarse path): 2HB 0.0010 / 0.0057 / 0.0146 N mm/mm at M_c 0 / 2e-3 / 6e-3: about linear in M_c; the frictionless 0.0010 is path dependence of
  the solve (contact list rebuilt per step) and must be measured (M_c 0 job) and subtracted on the real tile.
- NEXT (needs a free Kaggle CPU slot): calibrate M_c on the Assefa Sj1 tile (bend 0.06, set 1.0) WITH the crossing friction mu 0.5 (corrected
  08:50, K: on a frictionless tile the crossing friction's own hysteresis would be counted into M_c twice), M_c 0 / 3e-5 / 1e-4 / 3e-4 N mm, one
  cycle repeated at eps 1e-4; against the COURSE 2HB only (0.022 gf cm/cm, twist factor 3.2): the tile's mode x is the curvature along the
  courses, its wale mode is not valid, so the wale 2HB (0.09) is not fitted. Then one set-0.4 cycle at the fitted M_c. The per-yarn M_c then transfers to Ne 12 only under an assumed tex scaling (as the bend).
  Default stays OFF until K decides.

### 2026-12-10 ~08:15-08:20 (all headings from here re-timed at 09:30 from file modification times; they had been written up to ~2 h ahead of the clock) - K's three corrections; FOUND: contact friction resisted rigid rotation (fixed); checks
- K: (1) capstan sliding comparison confounded: withdrawn (entry 07:40 corrected). (2) M_c must be fitted WITH crossing friction, mode x fits only the
  course 2HB, repeat at eps 1e-4: plan corrected; tile_sim kes_cycle now takes --kes-mu (crossing friction, anchors in the image-stacked fabric frame,
  soft-layer normal force, rebuilt per contact list and anchored at the step start) and --bend-friction-eps. (3) relax_job now re-turns kb0 also at
  the END of each round when there is no yield / creep (with them it already did).
- FOUND while doing (2): relax_solver.friction_args kept contact anchors as GLOBAL relative vectors X_i - X_j, so two touching yarns that turn TOGETHER
  rigidly were charged sliding friction: rigid turn 0.3 rad -> work 0.0083 of the full sliding value 0.0086 (scratchpad test, now
  tests/test_friction_frame.py). Real yarns that turn together do not slide. FIXED: anchors in the fabric frame (frame_rotations: the Kabsch rotation of
  each pair's first-vertex neighbourhood, flat build -> now; sim.fric_frame set by shell_fold (all phases) and relax_job whenever the corotation is on,
  i.e. by default); without a frame (other vertex set, e.g. stretch_test after a cut) the old global anchors. Test: frame anchors after the rigid turn
  equal the turned pairs (1e-16), no friction work; a real 0.3 R slide still slips; the global version reproduces the artefact.
  CONSEQUENCE: every friction run so far (all folds and curl runs with mu > 0, incl. k30's "friction-held rolls" and "friction limits how far the
  roll runs") was made with this artefact, which resists rolling. The k30 reading (one-axis rolls held by friction) must be re-tested with the fix.
  The 5 kernels now on Kaggle (k33, k34, k35) use the OLD anchors: their mu > 0 results carry the artefact (k33 stdmu0 does not).
- Checks: yarn_defaults.run_checks also fails a run whose 95th percentile of loop-spacing change exceeds EDGE_SPACING_LIMIT 0.25 (UNSOURCED, K to
  set: no source measures cut-edge loop opening; 25 % fails k19's +55 % edge wale spacing (neighbours along a course) and passes the wall-on runs, <= +21 %); spacing_report
  gives p95. relax_state capstan comment rewritten (no stale "relax_job keeps the old behaviour").
- Tests: test_friction_frame (new) ALL OK; corotate_drivers ALL OK; tile_kes (with a mu 0.5 cycle) running; full suite after it.

### 2026-12-10 ~08:20-08:25 - K's seven follow-ups to the friction-anchor fix
1. DEFAULT CHANGE recorded (audit item 8) and made resume-safe: shell_fold --friction-frame / --no-friction-frame (default on, with --corotate),
   recorded in fold_source args and summary material.friction_frame; a run whose args lack the key (before 09:00) resumes with GLOBAL anchors
   (adopted, printed), an explicit --friction-frame on it refuses. relax_job: same option, checkpoint key fric_frame, resume_friction_frame()
   (no key -> global kept; explicit different -> refused). Tests: test_relax_job_resume_spacing (4 frame cases), test_shell_fold_resume_adopt
   (legacy keeps global; explicit switch refused) ALL OK. The frame is never switched mid-run.
2. k33, k34, k35 labelled in their push entries and in RUNS ON KAGGLE: GLOBAL anchors (pushed before the fix); compared only with each other.
3. Friction findings re-checked (REPORT_NOTES 6.8 "FRICTION FINDINGS RE-CHECKED"): "friction does not hold a cut edge" STANDS (the artefact only
   adds friction work; removing it cannot raise what friction holds); "mu 0 rolls further" and "the one-axis rolls are friction-held" are SUSPECT.
   Proposed, NOT pushed (K approves): P1 at the current defaults, P2 at k30's settings, each mu 0 vs mu 0.5, current code, all else equal.
4. Bending-friction calibration plan (not pushed; Kaggle full): Assefa Sj1 tile, bend 0.06, set 1.0, tile_sim --do kescycle --kes-mu 0.5 with
   --bend-friction 0 (BASELINE: the crossing friction's own 2HB) and 3e-5 / 1e-4 / 3e-4 N mm, plus one at --bend-friction-eps 1e-4. Fitted: the
   COURSE value only, 2HB = 0.022 gf cm/cm (mode x = curvature along the courses; the tile's wale mode is not valid, so wale 0.09 is not fitted).
   M_c = the value at which the cycle's 2HB reaches 0.022 WITH mu 0.5; if the baseline already reaches 0.022, M_c = 0 (no fibre friction needed).
5. New checks on old runs (scratchpad old_checks.py: the code's loop_spacing grid on the flat build vs the relaxed state, no state.json touched):
     run                median   p95    max     verdict
     k19 (wall off)      7.9 %  74.2 %  147.8 %  FAILS p95
     r3 (half fold)      1.1 %   6.2 %    7.4 %  passes
     r6c (K accepted)    4.5 %   9.2 %   11.7 %  passes
     k16 (wall on)       8.9 %  10.0 %   10.0 %  passes
     k30 m0              3.4 %  27.0 %   44.5 %  FAILS p95
     k28 tsp0 (tall)     6.2 %  57.1 %  164.1 %  FAILS p95
   Threshold: p95 > EDGE_SPACING_LIMIT 0.25, UNSOURCED (mine; no source measures cut-edge loop opening; K to set). LIMIT OF THE MEDIAN CHECK: it does
   not catch k19 (interior WALE spacing +14-16 % by R1's statistic, but the median over all neighbour pairs, wale pairs included, is 7.9 %); the p95 check does.
6. Code of every run pushed today (local copies kept in D:/auxetic_ws/kaggle_yarn/<stamp>/dataset/code.tar; code_sha256.txt written into each push
   folder and its fetched result folders):
     1210012658 k28_tall, 1210012811 k29_split   6723666b3cff289a9e87333049c9f36ef44d1e8c51ebb5b7a4bbedf8b94b6130
     1210044637 k30_trap                         4234cb00c272edbc1be1cd149c6c5e884c69be8b1ef40c46750ff60b815c235c
     1210063114 assefa_sj1 (kes, first)          f336287a013cd8b3f37d14906c58ca654de6a65aa6256dacfccc5b089d69d1f3
     1210071439 assefa_sj1 (kes, second)         b25db1b1e21795dd66279059b6cca755fd666cc351e4eea074857f1807ba9dba
     1210073323 k33_std                          231ec0b35f772eac71e090ed0cccbed76f222e6ed8ba6654e8d8288dc8efed2c
     1210075427/544/654/821 k34_bend, k35_f002/f006/f012  6f35f90421a24e3c1a6bedc1be64798ed93f29331d60f2501d485b7f32201911
   All with GLOBAL friction anchors (the tile runs have no contact friction at all).
7. Stale lines fixed (audit: capstan_slip default, K DECIDES line; relax_state comment). Full suite: see the next entry.

### 2026-12-10 ~08:25-08:30 - K's new points: pair-frame symmetry, edge statistic, rerun queue
1. Pair-frame asymmetry FIXED: friction anchors now turn with the MEAN rotation of both vertices' frames (nearest rotation to Q_i + Q_j by SVD), so
   contacts between parts far apart in the build (rolled edge on itself, folded layers) do not depend on the pair order. Test (test_friction_frame):
   two layers built apart, one turned 0.8 rad and laid on the other, then slid 0.2 R: friction 0.0028372846973487 for (i, j) and (j, i), equal.
2. Edge statistic: relax_solver.spacing_edge_pairs (pairs touching an edge row / column of the loop grid; same grid as loop_spacing) and spacing_report
   (..., edge) -> interior / edge median and p95. run_checks now takes the INTERIOR median (Munden band 10 %) and the EDGE p95 (EDGE_SPACING_LIMIT 0.25,
   UNSOURCED, K to set). Old runs (edge pairs: 56 of 127 on 8 x 8, 184 of 1151 on S000617):
     run         interior median / p95   edge median / p95   verdict
     k19          4.4 / 29.3 %            36.0 / 85.0 %        FAILS (edge)
     r3           1.2 /  6.2 %             0.9 /  6.2 %        passes
     r6c          4.7 /  9.4 %             3.5 /  6.5 %        passes
     k16 (wall)   7.5 / 10.0 %             9.4 / 10.0 %        passes
     k30 m0       3.0 / 13.8 %             6.0 / 37.7 %        FAILS (edge)
     k28 tsp0     3.5 / 17.5 %            27.5 / 70.9 %        FAILS (edge)
   Note: the interior median still mixes course and wale pairs; k19's interior WALE spacing (+14-16 %, R1's statistic) shows only as a 4.4 % median.
3. k34 / k35 (bend trio) carry the artefact: rerun queued before K reviews the bend freeze.
4. RERUN QUEUE (K's order; pushed only as Kaggle CPU slots free, max 5; all five slots are held by k33/k34/k35 now; each push appends its code.tar
   sha256 to the folder's code_sha256.txt via scratchpad push_logged.sh; inputs prepared in scratch/k36_std ... k40_mc):
   (a) k36_std: 8 x 8 (scratch/s4 inputs), new defaults, flat start: jobs std (mu 0.5) and stdmu0 (mu 0) = the default-model pair P1.
   (b) k37_pair: k30 settings (--ref-inplane 0.95 --bend-scale 0.11), flat start, mu 0 vs mu 0.5 = P2, re-tests "rolls are friction-held".
   (c) k38_bend (free curl, --fold-to 0.02, bend 0.02 / 0.06 / 0.12, one kernel), then k39_f002 / f006 / f012 (full shell fold, one kernel each).
   (d) k40_mc: Assefa Sj1 tile, bend 0.06, set 1.0, --do kescycle --kes-mu 0.5, --bend-friction 0 (baseline) / 3e-5 / 1e-4 / 3e-4, and 1e-4 at
       --bend-friction-eps 1e-4; fit the COURSE 2HB 0.022. NOTE: scratch/k40_mc holds a copied kaggle.json of the old assefa kernel until the push
       overwrites it (no status / fetch on it before; not deleted, CLAUDE.md).
- Tile test with crossing friction: mu 0.5, M_c 0 gives 2HB 0.0022 vs 0.0010 frictionless (small 2 x 2 tile): the calibration baseline is real.
- Full suite started ~08:30 (scratch/full_suite_1210d.log, ended 08:56; it overlapped later edits: 62/62 but does not count).

### 2026-12-10 ~08:30-08:40 - interior check per direction (K)
- relax_solver.spacing_pair_direction (along x = neighbours in one course = WALE spacing, Munden kw; along y = neighbouring courses = COURSE spacing,
  kc), spacing_report(..., along_x) -> interior_wale_spacing_median / interior_course_spacing_median; run_checks fails if EITHER exceeds 10 %
  (Spencer p. 281 gives kc 5.0 -> 5.5 and kw 3.8 -> 4.2 separately). shell_fold and relax_job pass both; the pooled median is kept only as a fallback.
  Re-scored (scratchpad old_checks.py, the code's stitch-cell grid):
     run        interior wale sp.  interior course sp.  edge p95   verdict
     k19          9.0 %              3.1 %                85.0 %    FAILS (edge)
     r3           4.7 %              0.7 %                 6.2 %    passes
     r6c          3.0 %              5.2 %                 6.5 %    passes
     k16 (wall)   9.8 %              1.9 %                10.0 %    passes
     k30 m0       3.3 %              2.9 %                37.7 %    FAILS (edge)
     k28 tsp0     6.6 %              1.4 %                70.9 %    FAILS (edge)
  Measurement caveat: on the cell grid k19's interior wale spacing is +9.0 %; R1 measured +14-16 % from loop centres (fabric_strain.loop_centres).
  A grid cell is a W x C box, not exactly one loop, so the grid reads lower; near the 10 % band the verdict depends on that definition.

### 2026-12-10 ~08:40-08:45 - spacing between ACTUAL loop centres (K: the W x C cell holds yarn of two courses)
- The build records loop identity: fab_axis.csv has each course's fine as-built curve with control points on x = k W, and
  loop_grade.course_boundaries turns them into exact loop boundaries on the solver's vertices (as webui/runview.py does; fallback: the first crossing
  of x = k W). NEW fabric_strain.loop_ids + loop_spacing_report: loop centre = mean of that loop's own vertices (course i, loop j); WALE spacing =
  (i, j)-(i, j+1) (neighbours along a course, Munden kw), COURSE spacing = (i, j)-(i+1, j) (across courses, kc); edge pairs touch the first / last
  course or loop column. shell_fold and relax_job now check with it; the cell-grid report is kept as summary loop_shape.measured_cells and used only
  when the build has no loop identity (printed). test_shell_fold_e2e takes the loop-identity path, ALL OK.
- Re-scored (interior wale / interior course / edge p95; verdict by loop centres):
     run        LOOP CENTRES                 CELL GRID                    verdict
     k19          8.7 / 3.0 / 89.7 %           9.0 / 3.1 / 85.0 %          FAILS (edge)
     r3           4.5 / 0.7 /  6.3 %           4.7 / 0.7 /  6.2 %          passes
     r6c          3.0 / 5.2 /  8.3 %           3.0 / 5.2 /  6.5 %          passes
     k16 (wall)   9.7 / 2.4 / 15.6 %           9.8 / 1.9 / 10.0 %          passes
     k30 m0       2.7 / 2.9 / 24.0 %           3.3 / 2.9 / 37.7 %          passes (edge 24.0 % just under the UNSOURCED 25 %)
     k28 tsp0     6.5 / 1.4 / 81.3 %           6.6 / 1.4 / 70.9 %          FAILS (edge)
- Why k19 read 9 % and not R1's 14-16 %: NOT the cell smoothing (loop centres give 8.7 %). R1's numbers are reproduced exactly from loop centres as the
  MEAN per column pair over ALL courses (1.56 1.16 1.14 1.16 1.14 1.16 1.55), which includes the first and last courses; per course the interior wale
  spacing grows 1.40 / 1.24 / 1.14 / 1.09 / 1.06 / 1.05 / 1.07 / 1.16 (graded from the top and bottom edges inward); interior courses only: 1.09-1.13;
  interior median 8.7 %. So k19's interior distortion is near, not beyond, the Munden band; its edges are far beyond the 25 % limit.
- Naming fixed in the earlier entries: R1's "course-neighbour spacing" = WALE spacing (neighbours along a course); the yarn_defaults comment too.

### 2026-12-10 09:01-09:15 - k34 / k35 fetched: OLD GLOBAL FRICTION ANCHORS (labelled; not for decisions)
- Folders scratch/k_old_<job> with LABEL_old_global_friction_anchors.txt and code_sha256.txt (code 6f35f904..., pushed 07:54-07:58, before the
  09:00 fix). All mu 0.5, current defaults except bend, 8 x 8; all end "failed" only for the last-solve iteration limit; 0 crossings.
     job    bend   fold reached   kx / ky (/mm)      interior wale / course   edge p95 (loop centres)   max strain
     c002   0.02   0.02 (curl)    +0.070 / -0.135     3.7 / 0.2 %               37.6 %                  0.01 %
     c006   0.06   0.02 (curl)    +0.204 / -0.115     8.0 / 1.8 %               89.6 %                  0.03 %
     c012   0.12   0.02 (curl)    +0.295 / -0.121     9.1 / 3.2 %               91.2 %                  0.06 %
     f002   0.02   1.00 (full)    -0.748 / +0.058     6.9 / 5.1 %               51.9 %                  0.07 %
     f006   0.06   1.00 (full)    -0.837 / +0.024     8.0 / 7.1 %               54.0 %                  0.33 %
     f012   0.12   1.00 (full)    -0.650 / +0.083     6.6 / 5.1 %               43.5 %                  0.11 %
  Among themselves only: free curl grows with the bend value; every run opens its edge loops beyond the UNSOURCED 25 % edge limit; the full shell fold
  of the 8 x 8 jersey (a tight tube, kx ~ -0.7 /mm) is reached at every bend value without the stage guard acting. The rerun with the fabric-frame
  anchors (k38 / k39) decides; these do not.

### 2026-12-10 09:18-09:23 - FINAL FULL SUITE; reruns pushed (fabric-frame anchors); clock note
- FULL SUITE on the final code: 62 of 62 ALL OK (scratch/full_suite_1210e.log, ~08:57-09:22; the last code edit was 08:44, none during the run). New since 07:40: test_bend_friction,
  test_friction_frame, test_tile_kes (kes cycle + mu 0.5), test_relax_job_resume_spacing (spacing / bend / frame cases).
- CLOCK: the worklog headings after ~08:00 had invented times up to 11:20; corrected to the file times (the friction-frame fix landed ~08:15; the code
  and log messages say "before 2026-12-10 09:00": no run was made between 08:15 and 09:00, so that boundary separates the same runs).
- PUSHED (Kaggle CPU, working tree code.tar sha256 5a8286d64d26b0f69287201c40418bdf531b8ee7c9d08345cce25074a2bd37fe for all four; recorded in each folder's
  code_sha256.txt; FABRIC-FRAME friction anchors; B = --fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --corotate):
  09:18 scratch/k36_std   auxetic-yarn-1210091810-k: std ($B), stdmu0 ($B --mu 0)                                  = (a) + pair P1 at the defaults
  09:19 scratch/k37_pair  auxetic-yarn-1210091931-k: p2mu05 / p2mu0 ($B --ref-inplane 0.95 --bend-scale 0.11, mu 0.5 / 0) = (b) pair P2 (k30 settings)
  09:20 scratch/k38_bend  auxetic-yarn-1210092039-k: c002 / c006 / c012 ($B --bend-scale 0.02 / 0.06 / 0.12)          = (c) free curl
  09:21 scratch/k39_folds auxetic-yarn-1210092152-k: f002 / f006 / f012 (full shell fold, same C as k35)              = (c) folds (one kernel: k35 took ~1 h per fold)
  (d) k40_mc waits for k33's slot. K asked for everything today (09:20).

### 2026-12-10 09:24-09:30 - k40_mc pushed; k33 fetched (OLD code, labelled)
- PUSHED 09:24 scratch/k40_mc auxetic-yarn-1210092359-k (code 5a8286d6..., fabric-frame anchors): Assefa Sj1 tile, tile_sim --do kescycle --kes-mu 0.5
  --contact-outer auto --ref-scale 1.0 --bend-scale 0.06, jobs m0 (--bend-friction 0: BASELINE, crossing friction only), m3e5, m1e4, m3e4, and m1e4e4
  (1e-4 at --bend-friction-eps 1e-4). Fit: the COURSE 2HB 0.022 gf cm/cm only.
- k33 fetched into scratch/k_old_std, k_old_stdw (mu 0.5: OLD GLOBAL ANCHORS, labelled, not for decisions) and k_old_stdmu0 (mu 0: the anchor artefact
  does not apply; other later changes do; labelled "old code"). 0 crossings each.
     job      mu   start      kx / ky (/mm)       interior wale / course   edge p95 (loop centres)   checks (new)
     std      0.5  flat       +0.204 / -0.115      8.0 / 1.8 %               89.6 %                  fails edge  (= k_old_c006: same settings, same result)
     stdw     0.5  side roll  +0.380 / -0.065      6.3 / 0.6 %              104.7 %                  fails edge
     stdmu0   0    flat       +0.239 / -0.073     13.2 / 5.3 %               68.1 %                  fails INTERIOR wale (13.2 % > 10 %) and edge
  Note (mu 0, artefact-free): at the new defaults without friction the interior wale spacing widens beyond the Munden band; with friction (old anchors)
  it stays at 8.0 %. Whether real (fabric-frame) friction keeps it inside is what k36 (std vs stdmu0, new code) answers.

### 2026-12-10 ~09:30 - K's decisions and COMMIT PERMISSION
- K decided: edge limit 25 % accepted as PROVISIONAL; capstan off ACCEPTED; corotation on in relax_job / stretch_test ACCEPTED; fabric-frame friction
  ACCEPTED; bend 0.06 stays FROZEN until k38 / k39 are back (recorded in the ONE LIST).
- COMMIT / PUSH: K now allows this instance to commit and push to origin main itself at vital points today (OVERRIDES the earlier no-commit rule):
  (a) right after full_suite_1210e passes (checkpoint of all current work); (b) before each Kaggle push of Pattern 1; (c) after Pattern 1 results and
  their REPORT_NOTES section; (d) end of session. Rules: full suite green on the committed code (fix causes, never tests); never commit
  CLAUDE.md.bak-*, campaigns/fidelity/*, __pycache__, HANDOVER_yarn.md, .env / tokens / keys, scratch/, result folders; stage by name; check git status
  and git diff --cached --stat; clear message incl. defaults moved; SOURCES.md with the code using new sources; plain git push only (no force, rebase,
  amend of pushed commits, pull); every hash and push logged here.
- Goal today: a Pattern 1 run at the new defaults that passes the checks (plan: k36 first; then commit (b) and Pattern 1).

### 2026-12-10 ~09:35 - COMMIT (a) f0dcdee pushed (4a64fd6..f0dcdee, origin main)
- Checkpoint of all work since 4a64fd6: 39 files staged by name (scripts, tests, docs, docs/research, SOURCES.md); NOT committed: CLAUDE.md.bak-20261205,
  HANDOVER_yarn.md, campaigns/fidelity/*, scratch/ (ignored), result folders. Full suite on this code: 62 of 62 ALL OK (full_suite_1210e).
- The Kaggle reruns k36, k37, k38, k39, k40 (code.tar sha256 5a8286d6..., built from scripts/ at 09:18-09:24) map to f0dcdee: no script changed after
  08:44 and scripts/ has no untracked files.
- This worklog entry itself goes into the next commit.

### 2026-12-10 ~09:40 - K's answers for Pattern 1; folder prepared
- K: Pattern 1 on a Kaggle GPU with FIRE (CPU cannot fit: ~2880 stitches x ~0.012 CPU h ~ 34 h > 12 h); fold to the PHYSICAL LIMIT (--fold-to 1.0,
  stage guard at the breaking strain 7 %); PASS = physical checks (0 crossings, strain within limits, interior wale / course spacing <= 10 %, edge
  p95 <= 25 %), the last-solve iteration limit is reported honestly as "not converged" (nearly every run so far ends at that limit).
- webui/results/fold-S000001-k10 created with BUILD FILES ONLY copied from fold-S000001-k9 (fab_axis.csv, fab_nodes.csv, meta.json, fold_source.json,
  fab_tube.bin, fab_axis.view.csv; no relaxed_*, checkpoint or state.json, so nothing resumes). Shell source campaigns/shell_runs/shell2/runs/S000001.
- Waiting for k36 (the default model's own check) before commit (b) and the Pattern 1 push, as K's plan says.

### 2026-12-10 11:10-11:20 - k36 fetched (NEW code f0dcdee, fabric-frame anchors): the default model FAILS the edge check; Pattern 1 gets the split set
- scratch/k_new_std (mu 0.5) and k_new_stdmu0 (mu 0); 8 x 8 from scratch/s4, new defaults, flat start, 150 rounds; both "failed" also for the iteration limit.
     job      kx / ky (/mm)       interior wale / course   edge p95   crossings   max strain   checks
     std      +0.220 / -0.036      6.6 / 0.3 %             67.3 %     0           0.04 %       FAILS edge
     stdmu0   +0.239 / -0.073     13.2 / 5.3 %             68.1 %     0           0.07 %       FAILS interior wale and edge
  (old-anchor k_old_std: +0.204 / -0.115, 8.0 / 1.8 %, edge 89.6 %; k_old_stdmu0 is identical to k_new_stdmu0, as it must be with mu 0.)
  Pair P1 read: with real (fabric-frame) friction the INTERIOR loop shape stays within Munden's band (6.6 % vs 13.2 % without friction), the side curl
  is about the same (kx +0.22 vs +0.24), the top/bottom curl is weaker than with the old anchors (ky -0.036 vs -0.115), and friction does NOT hold the
  cut edges (67 % vs 68 %): "friction does not hold a cut edge" STANDS with the corrected friction.
- K's rule (plan point 3): mu 0.5 fails (edge p95 67 % > 25 %) -> Pattern 1 is pushed WITH --ref-inplane 0.95 (the split set that held edges), and K
  decides the default afterwards. Prediction from the earlier split-set runs (old code, bend 0.11, scored with the new checks): s95 flat edge p95 14.0 %,
  s85 18.5 %, s70 24.4 %, tall ts95 10.7 %: all pass; only the warped-start s95w (26.7 %) fails.

### 2026-12-10 11:13-11:30 - Pattern 1 pushed (GPU, split set); k40 bending-friction calibration fetched
- PUSHED 11:11 webui/results/fold-S000001-k10, kernel auxetic-yarn-1210111123-k, Kaggle GPU (K: yes), code.tar sha256 5a8286d6... = the scripts of
  f0dcdee (and of 066d1d8, which changed no code). Job p1split: --solver fire --ne 12.0 --outer 40 --settle-rounds 20 --maxiter 300 --sides 16
  --contact-outer auto --corotate --ref-inplane 0.95; everything else the new defaults (fold to the physical limit --fold-to 1.0 with the 7 % stage
  guard, set 0.4 out of plane, bend 0.06, mu 0.5, wall off, capstan off, fabric-frame friction). Reason for the split set: k36 (K's plan point 3).
- k40 (scratch/k_mc_<job>, code 5a8286d6 = f0dcdee): Assefa Sj1 tile, bend 0.06, set 1.0, crossing friction mu 0.5, KES cycle +-0.25 /mm, mode x
  (course curvature); contacts never lost:
     M_c (N mm)  eps     2HB (gf cm/cm)   B (gf cm^2/cm)
     0           1e-3    0.0001           0.0255      <- baseline: crossing friction alone
     3e-5        1e-3    0.0010           0.0255
     1e-4        1e-3    0.0030           0.0254
     3e-4        1e-3    0.0084           0.0266
     1e-4        1e-4    0.0036           0.0258      <- eps 10x smaller: +20 %
  Measured COURSE 2HB (Sj1): 0.022. 2HB is linear in M_c (~28 gf cm/cm per N mm); 0.022 needs M_c ~ 8e-4 N mm (EXTRAPOLATED beyond 3e-4; 6.5e-4 with
  eps 1e-4). That is ~11 x the 16-tex yarn's elastic moment at 0.1 /mm (EI kappa ~ 7e-5 N mm), which would nearly freeze the yarn's curvature.
  READING: the crossing friction alone gives almost no hysteresis on this tile (0.0001; the 2 x 2 rigid-contact test tile gave 0.0022): with the soft
  contact the built crossings sit at the free radius, so the contact pressure and the friction are small, while real crossings are pressed and
  flattened (an inference, not tested). Fitting M_c to the whole 2HB would therefore put the missing crossing friction into the fibres: M_c ~ 8e-4
  N mm is an UPPER BOUND, NOT adopted. Bending friction stays OFF (opt-in); K decides. The branch slope B is unchanged by friction (0.0255 vs measured
  course 0.02), consistent with bend 0.06 at 16 tex. Open: how much crossing pressure the real fabric has (yarn flattening at crossings).

### 2026-12-10 11:20-11:30 - caveat work while Pattern 1 runs; k37 (pair P2) fetched
- Caveat 13: TWIST_MULT 3.2 now SOURCED (Assefa & Govindan 2024 knitted cotton jersey from 16 tex yarns at alpha_e 3.2 / 3.6 / 4.0 / 4.4: 3.2 = the low
  end of a measured knitting range; the 12-08 note "found, not read" was this paper). yarn_defaults comment + SOURCES row.
- Caveat 11 (yarn-on-yarn friction): the 0.36-0.40 source is Roy, Ghosh, Sivasamy 2022, J. Nat. Fibers, doi:10.1080/15440478.2021.1875349 (yarn
  unravelled from fabrics; ring-combed after finishing ~0.36). No legal free copy (publisher blocks scripted download; Unpaywall: closed): stays
  "abstract only". Evidence range unchanged: Ute 2016 dynamic 0.18 (read) ... 0.36 (abstract) ... 0.5 (fibre-fibre, Xiong): mu 0.5 is the upper end.
- Caveat 10 (set 0.4): no measurement of the curvature kept by unravelled cotton knitting yarn found (searched); only Faulconnier's nylon (about the full
  loop curvature). Stays indirectly sourced.
- Caveat 5 (convergence): the runs are genuinely unsettled, not just strict: energy still falling over the last 50 of 150 rounds 1.1 % (k_new_std),
  2.2 % (k_new_stdmu0); 312 rounds (k_l400) still 0.3 % per 50 rounds. Every curvature is a snapshot of a slowly moving run; say so with each number.
- stretch_test: contact friction anchors in the fabric frame too (--friction-frame, default on with --corotate); after the first yarn cut the vertex set
  changes and they fall back to global anchors (printed). stretch / rupture / corotate / defaults tests ALL OK. Full suite running (full_suite_1210f).
- k37 (scratch/k_new_p2mu05, k_new_p2mu0; code 5a8286d6 = f0dcdee; fabric-frame anchors), pair P2 at k30's settings (split 0.95, bend 0.11, flat):
     mu    kx / ky (/mm)     curl top / bottom / sides (R)   E (round 150)   interior wale / course   edge p95   crossings
     0.5   +0.050 / -0.261    -9.7 / -9.2 / +1.8             0.3712          2.1 / 0.6 %              12.7 %     0      passes the physical checks
     0     +0.111 / -0.189    -6.0 / -4.2 / +6.7             0.3422          2.7 / 2.9 %              24.0 %     0      (= k30 m0 exactly)
  RESULT: "the one-axis rolls are friction-held" STANDS with the corrected friction: with mu 0.5 the flat start stays in the top/bottom roll at a HIGHER
  energy than the frictionless four-edge saddle. (With the old anchors ky was -0.315: slightly stronger, same state.) Both unconverged (iteration limit).

### 2026-12-10 ~11:35 - is the split set physical? fibre-yield test on the built loop curvatures: NOT supported
- Idea tested: the in-plane loop outline is formed round the needle at a small radius, so its fibres would yield (permanent set) while the gentler
  out-of-plane crimp stays elastic -> a split set from physics. Built 8 x 8 (scratch/s4, Neckar, resampled 0.02 mm), cotton fibre radius 7.5 um
  (Xiong et al. 2026): in-plane curvature median 0.89 /mm (95th 3.00), out-of-plane median 1.20 /mm (95th 4.12); fibre surface strain r_f kappa
  in-plane 0.67 % (95th 2.25 %), out-of-plane 0.90 % (95th 3.09 %). In the relaxed built geometry the CRIMP is the tighter bend, so fibre yield would
  set the out-of-plane part MORE, the opposite of --ref-inplane 0.95 / --ref-scale 0.4. The idea could only hold if loops on the needle are much
  tighter than in the relaxed fabric (needle / sinker geometry not sourced). CONCLUSION: the split set has NO physical basis found so far; it is used
  for Pattern 1 because K's plan says so (it held the edges), and must be presented as such.

### 2026-12-10 11:50 - COMMIT 1875521 pushed (066d1d8..1875521): stretch_test fabric-frame friction, TWIST_MULT sourced, k36/k37/k40 notes
- Full suite on this code: 62 of 62 ALL OK (full_suite_1210f; last code edit 11:21, before the run). No default value moved.
- Code map for runs: k36-k40 and the Pattern 1 fold (5a8286d6) = scripts of f0dcdee (stretch_test.py differs in 1875521 only; the fold does not use it).
  The coming Pattern 1 stretch push will use the scripts of 1875521.

### 2026-12-10 11:55-12:05 - k38 / k39 (bend trio, NEW code f0dcdee, fabric-frame anchors) fetched: for K's bend-freeze review
- scratch/k_new_c002/c006/c012 (free curl, --fold-to 0.02) and k_new_f002/f006/f012 (full shell fold to the physical limit); 8 x 8, new defaults except
  bend, mu 0.5, 150 rounds; all unconverged (iteration limit), 0 crossings:
     run    bend   fold reached       kx / ky (/mm)               interior wale / course   edge p95   end max strain
     c002   0.02   0.02 (curl)        +0.091 / -0.104              3.2 / 0.8 %             39.9 %     0.01 %
     c006   0.06   0.02 (curl)        +0.220 / -0.036              6.6 / 0.3 %             67.3 %     0.04 %   (= k36 std, same settings)
     c012   0.12   0.02 (curl)        +0.262 / -0.046              9.2 / 0.3 %             74.9 %     0.07 %
     f002   0.02   0.70 (STAGE GUARD) 0.440 / 0.016 (sign unreliable) 2.8 / 1.6 %          39.7 %     0.01 %
     f006   0.06   1.00               0.646 / 0.124                8.1 / 6.4 %             43.0 %     0.21 %
     f012   0.12   1.00               0.365 / 0.034                8.5 / 3.4 %             83.8 %     0.07 %
  f002: stage 8 would have stretched yarn to 7.02 % > 7 %: undone, the fold stops at 0.70 (K's "stop where physics forbids"; the old-anchor f002 went to
  1.00 at exactly 7.00 %). The full folds roll the 8 x 8 into tubes of radius ~1.2-1.6 mm: the 12.7 mm piece wraps more than once, so the circle fit's
  SIGN is not reliable for the folds (old-anchor folds read -0.65..-0.84); magnitudes only. Shell rms at stage 7 of f002: 4.4 R (the yarn lags the shell).
- FOR THE FREEZE REVIEW: no bend value in 0.02-0.12 passes the edge check at the uniform set; a softer yarn opens the edges less (40 % at 0.02) but still
  fails and curls less. The bend value cannot be chosen to fix the edges; it should rest on the measured bending (0.06 with EI ~ tex^2, ~0.02 with EI ~
  tex; yarn_defaults comment). K decides.

### 2026-12-10 11:59 - k41_knit pushed: the default model with KNITTED edges (the real samples are flat-knitted)
- Reason: K's Batch A samples were knitted on a 14-gauge Longxing LXU FLAT machine (CLAUDE.md task 8), so the real pieces have selvedges at the sides and
  cast-on / bind-off rows, not cut edges (Spencer pp. 61-62: cut plain edges unrove and fray unless secured). The failing edge check is on CUT edges,
  which may be the wrong boundary for comparing with the samples. shell_fold --edges knitted (relax_solver.knit_edges: tension-only yarn links for
  selvedges, cast-on and bind-off) exists since 12-08.
- PUSHED scratch/k41_knit auxetic-yarn-1210115759-k (Kaggle CPU, code.tar sha256 ba20ebad... = scripts of 1875521), 8 x 8 from scratch/s4, new defaults:
  B = --fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --corotate --edges knitted; jobs knit05 (mu 0.5), knit0 (mu 0).
  Compare with k36 (same, cut edges): edge p95 67 % / 68 %.

### 2026-12-10 13:20-13:40 - k41 fetched: with KNITTED edges the default model PASSES every physical check (mu 0.5); yarn_kaggle carries edge_ties.csv
- Fetched with --to into scratch/k_new_knit05 (mu 0.5) and scratch/k_new_knit0 (mu 0); code ba20ebad = scripts of 1875521. Both "failed" only for the
  iteration limit (knit05: energy 0.9715 -> 0.9693 over rounds 100-150, -0.2 %); 0 crossings; largest yarn strain 0.04 % / 0.05 %.
     job      edges    kx / ky (/mm)      interior wale / course   edge p95   checks
     knit05   knitted  -0.032 / -0.267    5.5 / 1.2 %              8.5 %      PASS (only the iteration limit)
     knit0    knitted  -0.026 / -0.450    9.4 / 7.6 %              37.8 %     FAIL edge
     (k36 std   cut    +0.220 / -0.036    6.6 / 0.3 %              67.3 %     FAIL edge;  stdmu0 cut  13.2 / 5.3 %, 68.1 %)
  Loop-centre scoring (scratchpad old_checks2.py) agrees with relax.log; cell-grid fallback knit05 5.3 / 2.2 / 10.0 %.
  READING: the failing edge check of k36 was the CUT boundary: free yarn ends unrove. With the real (flat-knitted) boundary and friction, the default
  model holds without the split set. Friction is needed as well (knit0 37.8 %). The knitted piece rolls top/bottom toward the face (ky -0.267 /mm).
- FIX (found while preparing the Pattern 1 rerun): scripts/kaggle/yarn_kaggle.py did not upload edge_ties.csv (INPUT_FILES) nor fetch it (FETCH_PREFIX),
  so a stretch test (or a resume) pushed from a knitted fold would have run with free cut edges (stretch_test reads <src>/edge_ties.csv). Both lists
  now carry it; tests/test_shellsim.py checks it (ALL OK). No default moved.
- Pattern 1 build check (no solve): knit_edges on fold-S000001-k11's build gives 166 ties (47 selvedge, median 1.814 mm; 119 cast-on / bind-off,
  median 1.587 mm = one wale spacing W).
- NEXT (recommended in the session reply 13:0x): Pattern 1 rerun with --edges knitted and the UNIFORM set (no --ref-inplane), otherwise k10's
  arguments: webui/results/fold-S000001-k11 (build files copied from k10, sha256 equal). Pushed only after k10 has finished (one GPU session at a time,
  so a quota stop cannot take k10 with it) and after commit (b).
- 13:50 full suite 62 of 62 ALL OK (scratch/full_suite_1210g.log; the runner first flagged test_shell_fold_e2e because the solver's own log line
  "FAILED CHECKS:" matched its pattern ^FAIL; that test exited 0 with ALL OK; the pattern is now ^FAIL( |$) and all logs were re-scored).
- 13:55 COMMIT 871b731 pushed (1875521..871b731): yarn_kaggle.py, tests/test_shellsim.py, REPORT_NOTES, this worklog. No default moved.
- 14:00 FIX 2 (found preparing the stretch push): yarn_kaggle INPUT_FILES lacked fold_summary.json, which stretch_test --contact-law source reads for the
  fold's contact law and stiffness rule; without it the kernel fell back to Neckar + modulus rule, which is what current folds record (k_new_knit05:
  law neckar, stiffness_rule modulus), so no earlier result is affected, but by luck. Now uploaded; test line in tests/test_shellsim.py. Committed
  before the k11 push so the run maps to a commit; the stretch push also passes --contact-law neckar explicitly.
- CAVEAT FOR THE nu COMPARISON (data/pattern1_npr/meta.json): the measured marker region was 3.625 x 2.207 (length x width, unit not stated) = aspect
  1.64; the model's Pattern 1 piece is 48 courses (~55 mm along the wales) x 60 wales (~95 mm before the fold's shrink), and stretch_test measures between
  markers at 1/4 and 3/4 of the gauge: aspect ~0.5. Grips restrain the transverse strain over a short gauge, so the model's |nu| is expected to be
  biased LOW against the measurement (the size of the bias is not known). The real sample was Ne 10 (simulation Ne 12), CPI / WPI unknown.

### 2026-12-10 14:00-18:45 - network outage (~14:05-18:35); fix 2 committed; GPU quota reached; new runs on the simulator page
- 18:38 COMMIT c2c6934 pushed (871b731..c2c6934): yarn_kaggle uploads fold_summary.json (fix 2); suite 62 of 62 ALL OK (scratch/full_suite_1210h.log).
- k10 (Pattern 1, split set, GPU) still RUNNING at 18:38 (pushed 11:11; the 13:xx poll ended on a network error, not on the kernel). The kernel stops
  the job at 11.5 h (~22:45) and packs it, so its result is safe; fetch with yarn_kaggle.py fetch webui/results/fold-S000001-k10.
- 18:38 k11 PUSH FAILED: "Maximum weekly GPU quota of 30.00 hours reached". webui/results/fold-S000001-k11 is ready (build = k10's, sha256 equal);
  its kaggle.json records the failed push (kernel auxetic-yarn-1210183813-k never ran; push_logged.sh appended a code hash line for it anyway: that
  line belongs to no run). Re-push after the weekly reset (Saturday) with the same command:
    push_logged.sh webui/results/fold-S000001-k11 --fold --job p1knit "--solver fire --ne 12.0 --outer 40 --settle-rounds 20 --maxiter 300 --sides 16
    --contact-outer auto --corotate --edges knitted"
  The Pattern 1 stretch test (nu) also needs the GPU: not run today.
- K asked to see the new models on the simulator page: the 12 new-code 8 x 8 runs were COPIED (not moved) from scratch/k_new_* into
  webui/results/20261210-new-8x8-* with labels in their meta.json (knitted mu 0.5 / 0; cut mu 0.5 / 0; split set mu 0.5 / 0; bend trio curl and
  fold). /api/results lists them, both meshes are served (checked on :8080). They show "failed" = the iteration limit (honest; not converged).

### 2026-12-10 19:00-19:40 - K's TARGET PIPELINE (CLAUDE.md top, task 77): steps 0-4
- K's backtrack: split set not for production; knitted edges an option only (K's Pattern 1 sample is CUT); pass criterion = unravelled side length vs
  ONE loop length (K's visual estimate), replacing edge p95 <= 25 %. Kaggle CPU only (GPU quota), --solver lbfgs.
- Step 0 (parity): tests/test_solver_parity_corot.py (tiny synthetic piece, corotation on, mu 0.5 fabric-frame friction, FIRE vs L-BFGS; compares end
  energy within 5 %, crossings, interior spacing medians within 1 point). L-BFGS: E 0.1777, 0 crossings, wale 13.3 % / course 0.7 %, 316 s; FIRE running.
- Step 1: docs/PARAMETER_TABLE.md (25 inputs: value, source, page field, cotton ring-spun yes/no; UNSOURCED list).
- Step 2: scripts/tools/measure_unravel.py (free tail from the yarn end to the last vertex touching another course, relaxed minus built, in loop
  lengths). k36 cut 8 x 8 default model: mu 0.5 median 0.45 loops (max 0.68), mu 0 0.31 (0.60); knitted k41 ~0. Insensitive to the touch threshold
  (1.02-1.4). So the default model unravels about HALF of K's ~1 loop (same order); unconverged 8 x 8. No default changed.
- Step 3 (helper agent): runview colour field `migration` = material loop-length change per loop (measure_migration.py functions matched / landmarks /
  loop_material, CLI output unchanged); page button "Migration"; tests/test_migration_map.py. cut-mu05: 16 of 64 loops matched (strict crossing
  matching: 6 of 8 courses lost crossings at the cut sides -> "unknown"), median 3.0 %, max 6.1 %; knitted-mu05 64 of 64, median 2.6 %, max 6.1 %.
  Live service needs a web restart for the new field (K). The helper left a copy of a run in smoke_test/results_mig/ (not committed).
- Step 4: Pattern 1 repeat (S000001) is 16 courses x 20 wales; K chose 3 repeats along the wales = 48 x 20 = 960 stitches (L/W ~1.75).
  Rate from Kaggle CPU L-BFGS: k39 full 8 x 8 shell folds (outer 150, macro) 3126 s = 49 s/stitch; k14 32 x 32 flat 34 s/stitch (linear) ->
  ~13 h: two chained sessions (checkpoint + --resume). yarn_kaggle --shellfold (new): shell_run.py on <folder>/shell_settings.json -> shell_fold
  --build-only -> the fold, one job; fold_inputs falls back to the fetched shellrun/ for a Kaggle-built fold (resume). tests/test_yarn_kaggle_tile.py
  extended (chain order, kernel template parses). Folder webui/results/fold-P1strip-48x20-c1 (shell_settings.json: S000001 x 3, tiles 1).

### 2026-12-10 19:40-19:50 - K's review of steps 0-4 (items 1-6); strip push WAITS for K's answer on the yarn identity
- Item 6: webui/presets.json (gitignored) was rewritten at 19:31:22 by MY full suite (suite_i): tests/test_runview.py:59 PUT /api/presets/x with {}
  wrote K's REAL presets file (it redirected RESULTS but not PRESET_FILE), so preset "x" was overwritten with the page defaults (now E 500, bend 0.06,
  mu 0.5, tension 10, set 0.4, fold 0.5, thinkpad). The same happened on every earlier full suite run (also the 2026-12-10 suites a-h). No copy of
  K's earlier "x" exists (scratch/uitest and _from_server_conflicts copies have only _last); the only record: it said bend 0.006. FIX: test_runview
  sets main.PRESET_FILE to its smoke folder. Parity test now requires material.friction_frame is True and settings.mu == 0.5 in both runs.
- Item 5: shellfold refuses (push and kernel) a folder with fold_checkpoint.npz or --resume; session 2 = --fold ... --resume. Test in test_yarn_kaggle_tile.
- Item 4: measure_unravel strict rule = held only at a PERSISTENT built interlooping (touching material points that touched in the built fabric; arc
  positions within MATCH 1.0 x 2R). A first try (iterate down from the full span; then grow from the middle) was wrong: free tails held each other /
  the growth stalled. Synthetic test tests/test_measure_unravel.py. k36 cut 8 x 8: mu 0.5 loose 0.45 / strict 0.52 loops (max 0.68 / 1.04); mu 0
  0.31 / 0.54 (0.60 / 1.70); knitted ~0. MATCH 0.5-4.0: mu 0.5 median 0.50-0.52, mu 0 0.39-0.61. Not tuned toward K's ~1 loop.
- Item 3: PARAMETER_TABLE: yield 0.01 is ON in the fold default (secondary cotton-FIBRE source); twist direction (no effect); stretch-test settings.
- Item 1 (yarn identity; K decides): 3/30s = three Ne 30 ends = Ne 10 resultant (59 tex). Ne 30 end: Peirce 0.0828, Neckar free 0.0978 mm (TPI 17.5,
  packing 0.431). Equal-area circle of 3 ends 0.169 mm (Ne 12 model 0.164; one Ne 10 yarn 0.182); side by side 0.59 x 0.20 mm. Tension EA = one Ne 10.
  Bending of 3 free ends = 3 x (1/3)^2 = 1/3 of one Ne 10 under EI ~ tex^2 (the assumption behind bend 0.06), = 1 under EI ~ tex. Proposal with the
  existing code: one equivalent yarn --ne 10 with --tpi 13.3 (gives the ends' packing -> R 0.169 mm) and bend_scale 0.02 (= 0.06 / 3), which needs
  K's sign-off (bend is frozen). Not representable: ends separating / flattening into a ribbon, friction between ends. data/pattern1_npr/meta.json
  says "2/20s or 3/30s ... not recorded"; 2/20s would give R 0.174 mm and bending 1/2.

### 2026-12-10 19:50-20:00 - K's answers; item 2 back; parity open
- K (item 1): no ply modelling; the sample yarn = one single yarn, Z or S (as the user states on the form), Ne 10, simulated as usual (default twist
  alpha 3.2 -> TPI 10.1, Neckar free R 0.182 mm, bend 0.06 unchanged). Strip shell_settings.json ne 10.0; fold args --ne 10.0.
- Item 2 (helper): measure_migration align(): when a pair's crossing count changed, only END crossings are trimmed (split chosen by the smallest mean
  |slid|; accepted only if mean |slid| < END_TRIM_SLIP 0.25 x the pair's median built crossing spacing, UNSOURCED). cut-mu05: 48 of 64 loops have
  values (was 16); knitted 64/64 unchanged. Median |change| 4.2 %, max 9.1 % (edge wales +, centre -). Picture docs/img/cutmu05_loop_vs_sliding.png
  (left: K's Loop-length button = restlen, 0.994-1.000; right: sliding field). No page button (K chooses).
- Parity (step 0) NOT established: L-BFGS E 0.178 (316 s); FIRE at round 12 of 30 (~3.5 min/round) with E NOT monotone (0.195, 0.164, 0.169, 0.254,
  0.224, 0.252). Reported to K. The strip runs L-BFGS. tests/test_solver_parity_corot.py stays uncommitted and is left out of suite_j until it reports.
- suite_i (started 19:29 on code before these fixes) left running (rule: no stopping processes); suite_j on the final code without the parity test.

## For the audit (temporary instance, 2026-12-09 evening - 2026-12-10)

### ONE LIST FOR K: every DEFAULT change since 4a64fd6 (all uncommitted), evidence, status
| # | Change (where) | Evidence | Status |
|---|---|---|---|
| 1 | Loop-spacing WALL off: LOOP_SPACING_TOL 0.10 -> 0 (shell_fold, relax_job) | the wall was binding (k16 ended at exactly 10.0 %), so it set the loop shape; real yarn has no such force | K DECIDED 12-10 05:40 |
| 2 | CHECKS instead (run fails, no force), measured between ACTUAL loop centres (build loop identity; cell grid only as fallback): interior WALE and COURSE spacing medians each <= 10 % (Munden band, Spencer p. 281); EDGE-row/col p95 <= 25 % | Munden kc/kw dry -> fully relaxed; 25 % is UNSOURCED (fails k19 and k28 tsp0 edges; k30 m0 24.0 % just passes; r3/r6c/k16 pass) | median rule: review request; 25 % ACCEPTED BY K AS PROVISIONAL (12-10 ~09:30) |
| 3 | Capstan rest-length transfer OFF: shell_fold (12-09 night), relax_job (12-10 07:00; on with the slip extensions), relax_state.Params (07:50) | it moved ~1e-5 mm per round and double-counts the slip the solver's Coulomb friction allows (R5 note); NO controlled on/off pair run | K ACCEPTED (12-10 ~09:30) |
| 4 | Corotating rest curvature ON in relax_job and stretch_test (12-09 night, agent C3) | the 12-09 curl fix (shell_fold, K accepted); relax_job's flat reference keeps --straight/curl (reviewed); affects Simulate page runs | K ACCEPTED (12-10 ~09:30) |
| 5 | bend_scale 0.11 -> 0.06, FROZEN (yarn_defaults) | fabric KES of Assefa 2024 (B = 0.41 x share at 16 tex; 0.06 ASSUMES EI ~ tex^2, EI ~ tex gives ~0.02); Ucar/Alshukur upper bound <= 0.07 (tex) / <= 0.12 (tex^2) | changed under K's research rule; any further change needs K's sign-off; K: stays FROZEN until k38/k39 are back (12-10 ~09:30) |
| 6 | Contact friction anchors in the FABRIC FRAME (mean rotation of both pair vertices), default with corotation (shell_fold, relax_job); --no-friction-frame | global anchors charged sliding work for a rigid turn (0.0083 of 0.0086; tests/test_friction_frame.py); every earlier mu > 0 result carries it | K ACCEPTED (12-10 ~09:30) |
| 7 | kb0 re-turned at the END of each round too (shell_fold final rounds, relax_job) | the checkpoint / logged energy / stretch_test reference were one round's rotation behind X; dynamics unchanged (next round recomputes the same) | review request (done) |
| 8 | Resume never switches a setting mid-run: shell_fold takes omitted options from the run, refuses explicit differences (caveat 22; rules file, friction_frame, bend_friction); relax_job: spacing_tol (no key -> 0.10), bend_scale (no key -> WARNING), capstan (no key -> on), friction frame (no key -> global) | the defaults above would otherwise change old runs when resumed (the web page resumes with the original command) | review request (done); tests ALL OK |
OPT-IN only (default off, no behaviour change): --ref-inplane (split set), --lock-wale-cN/--lock-course-cN (Mahadevan), --bend-friction (fibre friction,
not calibrated), tile_sim --do kes / kescycle. Fixes without a default change: yarn_kaggle fetch --file-pattern; tile_sim stress()['m'] units; measure tools.
NOT DECIDED / OPEN: M_c calibration (k40) and controlled friction pairs (k36 P1, k37 P2) queued; bend trio rerun (k38/k39) queued; old kernels k33/k34/k35 =
GLOBAL anchors, not for decisions; tile wale mode invalid; split set not a default.
EDGE TREATMENT (13:40, k41): the default model PASSES all physical checks on an 8 x 8 with KNITTED edges (selvedge, cast-on, bind-off; mu 0.5),
FAILS with cut edges (k36). The default stays --edges cut until K decides; recommended: knitted for runs compared with K's flat-knitted samples.

COMMITS: K allowed commits at vital points on 2026-12-10 ~09:30. (a) f0dcdee = all work since 4a64fd6; 066d1d8 (worklog, before the Pattern 1 fold); 1875521 (stretch_test friction frame, docs). 871b731 (13:55, yarn_kaggle edge_ties.csv + k41 docs; suite 62/62 full_suite_1210g; before the knitted Pattern 1 push). All pushed. Before that nothing was committed (K's earlier rule).
Diff base for the audit: `git diff 4a64fd6` plus the untracked files listed. Nothing was deleted (Li 2020 IPC invalid download left in place).

Changed files (tracked):
- scripts/kaggle/yarn_kaggle.py: fetch downloads only `out_*.tar` and `yarn_manifest.json` (`--file-pattern`); the old fetch pulled the code/ tree and broke.
- scripts/yarn_model/relax_state.py: Params `ref_inplane` (None) and `capstan_slip` (default False since 2026-12-10 07:50; was True); run() calls migrate() only when capstan_slip.
- scripts/yarn_model/relax_solver.py: baseline_curvature split set (ref_inplane: z part of the binormal x ref_inplane, x-y part x ref_scale; None = old).
- scripts/shell_derived_target/shell_fold.py: --ref-inplane, --lock-wale-cN / --lock-course-cN (per-class rest-length prestrain), --capstan-slip
  (DEFAULT OFF), class_strain + lock in the summary, resume compares the new options (old runs without the key resume with capstan ON).
- scripts/yarn_model/relax_job.py, stretch_test.py (agent C3): --corotate DEFAULT ON (flat-build reference, 64-neighbour Kabsch frame, chunked;
  supersedes rotate_kb0 with --shell; off with --ramp/--fold-search; plastic/creep changes carried back to the flat reference; checkpoint stores
  corotate + kb0_flat, older checkpoints resume on the fixed frame). tile_sim.py: docstring only.
- scripts/tools/measure_curvature.py, measure_curl.py (agent C2b): Taubin circle fit, rigid turn removed (Kabsch), IQR / point counts; measure_curl
  prints the old line and a rot-robust line.
- shell_fold.py also: --resume takes options not given on the command line from the run (caveat 22; module GIVEN set by parse).
- tests/test_boot.py: stale fixture fixed (fold_checkpoint.npz, shell_dir, ne); stale since 3c71c4a, not caused by this instance.
- tests/test_measure_curvature.py: updated for the Taubin fit.
- Docs: SOURCES.md (49 -> 79 source rows, verified details), docs/REPORT_NOTES.md 6.8, docs/REVIEW_HANDOVER.md, docs/PAPERS_TO_SOURCE.md (18-23).
New files: tests/test_shell_fold_e2e.py (real solver on a 4 x 4 synthetic piece, ~30 s), test_yarn_kaggle_tile.py, test_measure_curl.py,
  test_corotate_drivers.py, test_yarn_set_split.py, test_capstan_gate.py, test_shell_fold_resume_adopt.py; docs/WORKLOG_TEMP_INSTANCE.md; docs/research/*.md (R1-R5, S1, S2, U1).
  CLAUDE.md (gitignored) got a dated log entry. Untracked files NOT from this instance: CLAUDE.md.bak-20261205, HANDOVER_yarn.md, campaigns/fidelity/*.

DEFAULT CHANGES (check these first):
1. shell_fold: capstan rest-length transfer OFF (relax_state.migrate double-counted the slip the Coulomb friction already allows). Every shell_fold
   run from now on differs from the earlier ones in this; `--capstan-slip` restores it. Effect measured small (~1e-5 mm per round before).
2. relax_job and stretch_test: --corotate ON. Affects the Simulate page's relax_job runs and any campaign spec that calls relax_job (old campaign
   results are not comparable without `--no-corotate`). Reviewed 2026-12-10 03:50 by the main instance: the flat reference takes the cached
   sim.kb0 (so --straight and curl are kept); no defect found. NOT run on Pattern 1 or on a real Simulate job.
8. (2026-12-10 09:00) CONTACT FRICTION ANCHORS IN THE FABRIC FRAME [resume-safe since 09:45: older runs keep global anchors; --no-friction-frame restores them] (relax_solver.friction_args + sim.fric_frame; on whenever corotation is on, i.e. by
   default in shell_fold and relax_job): changes every friction run. relax_job re-turns kb0 at the end of every round. run_checks also fails p95 spacing
   change > 25 % (UNSOURCED). Opt-in: --bend-friction (shell_fold, relax_job), tile_sim --do kescycle.
7. (2026-12-10 07:50, review) run_checks fails a run whose MEDIAN loop-spacing change exceeds the Munden band 10 %; relax_state.Params capstan_slip default False.
6. (2026-12-10 07:40, K's research rule) yarn_defaults bend_scale 0.11 -> 0.06 (FROZEN; change only with K's sign-off) (fabric KES of Assefa 2024 + Alshukur's two-support correction).
   relax_job checkpoints store bend_scale; resume adopts it.
5. (2026-12-10 07:00, review item 5) relax_job capstan transfer OFF by default (--capstan-slip; on with the slip extensions; older checkpoints keep it on).
   relax_job --resume keeps the run's spacing tolerance (checkpoint key spacing_tol; older checkpoints 0.10).
4. tile_sim: Tile.stress()['m'] units fixed (x L^2); new --do kes (mode x only). Not a default change for existing analyses.
3. (2026-12-10 05:50, K's ruling) yarn_defaults.LOOP_SPACING_TOL 0.10 -> 0.0: the loop-spacing wall is OFF in shell_fold and relax_job;
   spacing is reported without a force (relax_solver.spacing_report, summary loop_shape.measured) against the Munden band 10 % as a yardstick.
RISKIEST CHANGES: (a) the corotation default in relax_job (above); (b) shell_fold's lock code changes y.l0 right after load (only when a lock
  option is given); (c) the measure tools changed their numbers (old k19 values were taken with the old tool; compare old with old).
TESTS: FINAL FULL SUITE 62 of 62 ALL OK at 2026-12-10 09:22 on the final code (scratch/full_suite_1210e.log). Earlier: 60 of 60 ALL OK at 2026-12-10 ~07:40 on the final code after the review fixes (log scratch/full_suite_1210c.log; a run during the edits, 59/59, scratch/full_suite_1210b.log, does not count). Earlier: 57 of 57 at 01:50 (scratch/full_suite_1210.log). Since then: the caveat 22 change (shell_fold parse/resume) with its new test and 4 related tests ALL OK; full suite to be rerun before stopping.
NOT DONE / OPEN: T2 (gravity on a long strip: needs a built piece of ~75-135 courses, R2's estimate; not built or run); caveats 4, 5, 8, 9-14
  (defaults for K), 17, 18, 21 (GPU: K) (22 fixed 04:45); preset "x" in webui/presets.json still says bend 0.006 (K's file, not edited: caveat 23).
K DECIDED 2026-12-10: wall off (done), keep the yarn softness (set 0.4 uniform; ref_inplane stays opt-in); constants by research; bend 0.06 FROZEN (any change needs K's sign-off; comparison 0.02 / 0.06 / 0.12 = k34 / k35); bending friction BUILT (opt-in, default off; M_c to be calibrated). K DECIDES: the 95th-percentile spacing limit (0.25, UNSOURCED); the controlled friction pairs P1 / P2 (REPORT_NOTES 6.8); the M_c calibration push; whether bending friction becomes a default; yield 1 % vs 1.5 %;
  mu range 0.2-0.5 (Ute 2016 dynamic 0.18); whether to commit all of this.
RUNS ON KAGGLE: Pattern 1 GPU webui/results/fold-S000001-k10 (pushed 11:11). k36-k40 fetched (scratch/k_new_*, k_mc_*). k33 fetched into scratch/k_old_std/stdw/stdmu0 (labelled). k34/k35 fetched into scratch/k_old_* (OLD global anchors, labelled). Code hashes: code_sha256.txt in each folder (worklog 09:40). Both assefa_sj1 kernels fetched. k30_trap fetched 06:20 (scratch/k_m0_run, k_m0w_run, k_l400_run). All earlier kernels are fetched (scratch/k_<job>_run).
