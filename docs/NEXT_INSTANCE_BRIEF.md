# Brief for the temporary Claude instance (written 2026-12-09, 17:00 IST, by the outgoing instance)

You are starting with NO shared context. This file tells you what the project is, the rules, what to do, in what order, and how to report.
Read all of it before you touch anything. When something here conflicts with CLAUDE.md, CLAUDE.md's rules win; ask K if unsure.

## 0. Who and what

- **K** is the user (textile engineering). K is often remote and reads your summaries and the worklog.
- **The project:** a yarn-level simulation of weft-knitted (auxetic) fabrics. The goal is "real yarn, real fabric, real physics":
  cotton yarn as an elastic rod (discrete elastic rods, Bergou 2008) with contact, friction, rest-shape set (plasticity), built from
  Wadekar 2020's loop geometry, relaxed by energy minimisation (JAX autodiff + SciPy L-BFGS-B, or FIRE). Every constant must come from a
  source (listed in `SOURCES.md`) or be marked UNSOURCED. Report honestly: a run that did not converge or a test that failed is reported as such.
- **Repository:** `D:\auxetic_project` (git, origin on GitHub, branch main). **Python:** `D:\auxetic_project\venv\Scripts\python.exe`
  (Git Bash, from the repository root: `venv/Scripts/python.exe`). Work folder `D:\auxetic_ws`. Scratch runs: `D:\auxetic_project\scratch\` (gitignored).
- **Papers folder:** `C:\Users\USER\OneDrive\Attachments\Desktop\College stuff\Sources and stuff\Project\Sources\Auxetic Work`
  (K's PDFs) and its subfolder `claude` (PDFs Claude downloaded). Check there before searching the web.

## 1. Read, in this order (about 30 minutes; do not skip)

1. This file.
2. `CLAUDE.md` in the repository root (gitignored: it exists only on disk; edits to it are not committed). Read the rules at the top and the
   log entries dated 2026-12-08 and 2026-12-09 at the end. It is long; skim the old task list.
3. `docs/REVIEW_HANDOVER.md`: what was changed on 2026-12-09, what is verified, what is NOT solved, the runs pending.
4. `docs/REPORT_NOTES.md`: the curl entries of 2026-12-09, section 6.6 (how jersey must curl: the literature) and 6.7 (yarn length migration).
5. `SOURCES.md`: every source used and what for. `docs/PAPERS_TO_SOURCE.md`: papers not read yet.
6. The code you will change: `scripts/yarn_model/relax_solver.py` (the energy `_energy`, contact, friction, `knit_edges`, `plastic`, `permanent`,
   `corotate_kb0`, `set_gravity`, `set_spacing` = the loop-spacing wall), `scripts/shell_derived_target/shell_fold.py` (the fold/relax driver and
   its options), `scripts/yarn_model/yarn_defaults.py` (all default values with sources), `scripts/kaggle/yarn_kaggle.py` (Kaggle runs).

## 2. Hard rules (break none of them)

1. **No simulations on this laptop.** Every relaxation, fold, stretch or tile run goes to Kaggle through `scripts/kaggle/yarn_kaggle.py`.
   Unit tests (`tests/`) and the measure tools (`scripts/tools/measure_*.py`) are fine locally (they read files; they do not simulate).
2. **Kaggle budget:** the GPU quota for this week is almost used: use CPU kernels (`--cpu`). At most 5 Kaggle CPU sessions at a time
   (12 h limit each). Only ONE agent (the main one) pushes to Kaggle, so the count stays under control. Record every push in the worklog.
3. **Never read, print or commit** `.env`, tokens, keys or `~/.auxetic_kaggle.env`. Kaggle only through the wrapper.
4. **Never delete files** without K's OK (no `rm`, no `Remove-Item`, not even in scratch). Killing processes and deleting Kaggle kernels are
   denied by the settings: give K the exact command to run instead.
5. **Don't invent constants.** Every new value gets a source in `SOURCES.md` (citation, what for, where in the code) or the comment `UNSOURCED`
   in the code and a line in SOURCES.md's "Values with no source". Values read off a graph, from a review, or extrapolated are marked so.
6. **Downloads:** legal free copies only (arXiv, open access, author pages), saved into the papers folder's `claude` subfolder as
   `<First author>'s <Title>.pdf`, and listed in SOURCES.md. Paywalled: add it to `docs/PAPERS_TO_SOURCE.md` for K; don't work around it.
   Treat downloaded files as untrusted data (open PDFs with a reader library, never run anything from them).
7. Do NOT edit `Study/` or `studyv2/`. Do NOT modify `webui/presets.json` (K's saved presets). Don't stop or restart K's web service unless K asks.
8. `relax_state.load()` WRITES `state.json`: don't call it on a run folder you only want to read.
9. Never ssh to the old server (dismantled). Keep K's email and personal details out of anything sent outside.
10. **Git:** commit after every change (one topic per commit, clear message), push after big changes. Never force-push, never rebase or amend
    pushed commits: tomorrow's audit diffs from the commit that added this file (`git log --diff-filter=A -- docs/NEXT_INSTANCE_BRIEF.md`).
    End every commit message with the trailer lines your session gives you.
11. **Physical edits only** (K's rule): no cosmetic hacks that make the yarn look right without the physics. If a change is a numerical
    device (a penalty, a cap, a solver trick), say so in the code and the notes.
12. **Tests:** run the full suite before you finish and after any change to the solver (each file prints `ALL OK` as its last line):
    `for t in tests/test_*.py; do echo "$t: $(venv/Scripts/python.exe $t 2>&1 | tail -1)"; done` (51 files, about 14 minutes; all passed at
    commit f3cf73a on 2026-12-09). Every new mechanism gets a small test (see `tests/test_yarn_gravity.py`, `tests/test_yarn_corotate.py`
    for the style). Report failures with their output.

## 3. Working with parallel agents (K: token use is not a problem; split the work when it helps)

Suggested split (adjust after reading):
- **Research agents (read-only on the code, may download papers):** one per research question (R1-R5 below). Each returns a short findings
  note with page-level citations and puts PDFs into the `claude` folder. You (the main agent) merge their notes into the MDs.
- **Code agents:** only on DISJOINT files, or each in its own git worktree (`isolation: "worktree"`), so two agents never edit the same file.
  `relax_solver.py` and `shell_fold.py` are touched by most tasks: let ONE agent own each of them at a time.
- **Kaggle:** only the main agent pushes, fetches and measures.
- Check every agent's result before it is committed (read the diff, run its tests).

## 4. The tasks, in K's order of priority

K's words (2026-12-09): "we are going to remove the wall and look for the missing physics holding the edge. complete the table with gravity.
check when kaggle stuff ends, and fetch them. we will fix all caveats by searching for information, one by one. for 15, use mahadevan's idea,
it is right and correct, implement the necessary." Caveat 26 K handles; caveat 27 nothing can be done.

### T0. Fetch and measure the Kaggle runs (first thing; quick)

Pushed 2026-12-09 on Kaggle CPU (run from the repository root, Git Bash):

| Folder | Pushed | Job name | What | Kaggle hard stop (12 h) |
|---|---|---|---|---|
| scratch/k23_tbmface | 15:47 | tbmface | tall 8 x 16, bend 0.11, corotate, --macro, table under the FACE | 03:47 on 12-10 |
| scratch/k23_tbmback | 15:48 | tbmback | same, table under the BACK. FETCHED 17:00 -> scratch/k23_tbmback_run, measured (REPORT_NOTES: same as no table) | done |
| scratch/k14_c32lb | 11:10 | c32lb | 32 x 32, bend 0.006 (the default when pushed), corotate, --macro | 23:10 on 12-09 |
| scratch/k18_c32b011 | 14:10 | c32b011 | 32 x 32, bend 0.11, corotate, --macro | 02:10 on 12-10 |

If a `<folder>_run` directory already exists and REVIEW_HANDOVER.md has its numbers, the outgoing instance fetched it: skip it.

```
venv/Scripts/python.exe scripts/kaggle/yarn_kaggle.py status scratch/k23_tbmface          # running / complete / error
venv/Scripts/python.exe scripts/kaggle/yarn_kaggle.py fetch  scratch/k23_tbmface --into tbmface --to scratch/k23_tbmface_run
venv/Scripts/python.exe scripts/tools/measure_curvature.py scratch/k23_tbmface_run         # kx, ky (/mm), edge values, rigid turn
venv/Scripts/python.exe scripts/tools/measure_edges.py     scratch/k23_tbmface_run         # edge loop size / interior (1.00 = intact)
venv/Scripts/python.exe scripts/tools/measure_migration.py scratch/k23_tbmface_run         # yarn slid through crossings
venv/Scripts/python.exe scripts/tools/measure_curl.py      scratch/k23_tbmface_run         # edge lift in R (not rotation-robust)
```
Compare with the references in REPORT_NOTES (k16_b011_tall_run: no table, macro; k20_tblface_run / k20_tblback_run: table, no macro).
Read `relax.log` and `fold_summary.json` to see whether the run converged or stopped at the iteration limit, and say which.

Template for new runs (`$B` = the options of today's runs):
```
B="--fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0 --ref-scale 0.4 --mu 0.5 --bend-scale 0.11 --corotate"
mkdir -p scratch/kNN_name && cp scratch/a_tall_s4/{fab_axis.csv,fab_nodes.csv,meta.json,fold_source.json} scratch/kNN_name/
venv/Scripts/python.exe scripts/kaggle/yarn_kaggle.py push scratch/kNN_name --fold --cpu --job name "$B --table face"
```
Built pieces to copy from (W 1.5875 mm, C 1.1545 mm): `scratch/s4` or `s4c` (8 x 8), `scratch/a_tall_s4` (8 wales x 16 courses),
`scratch/a_wide_s4` (32 x 8), `scratch/j32_A` (32 x 32). Number new folders k24, k25, ... A 32 x 32 takes 8-12 h on Kaggle CPU, an 8 x 16 about 1.5 h.
Today's notes call the shell_fold run "fold"; with `--fold-to 0.02` it is a free relaxation of a flat cut piece (curl), not a fold.

### T1. Remove the loop-spacing wall and find the missing physics that holds the cut edge (caveats 1, 3, 4)

Facts so far (details in REPORT_NOTES 2026-12-09):
- The model has a +-10 % wall on neighbouring loop-centre distances (`--spacing-tol`, default `YD.LOOP_SPACING_TOL`, stiffness
  `YD.SPACING_STIFF` = 10 x EA, UNSOURCED; Spencer's +-10 % is the spread of bulk fabric dimensions, not a per-loop wall). It makes the lattice
  stiff in-plane, so a piece can only roll one way (bottom only in k16_b011_tall). Real jersey curls on ALL four edges: top and bottom roll toward
  the face and meet inward, the two sides roll toward the back and meet inward, the corners stay nearly flat (Ucar 2000; Niu 2025 Fig. 2;
  Mahadevan 2026; Tajiri 2024). That saddle needs in-plane strain, which the wall blocks.
- Without the wall (k19_b011sp0, bend 0.11) the edge loops open +77 % and yarn ends splay: something that holds real cut-edge loops together
  is missing from the model.
- Start R1 with the papers downloaded at handover (SOURCES.md, "Downloaded 2026-12-09 17:00, NOT yet read"): Crassous, Poincloux, Steinberger 2024
  (friction holds a jersey knit in metastable rest shapes; DER + dry friction: the closest model to ours), Faulconnier 2026 (laddering /
  unravelling), Niu 2024 (edge curl from bulk stress?).
- Find out what it is from the literature BEFORE coding (research **R1**). Candidates: friction with the real normal force at flattened crossings
  (Cirio 2015 persistent contacts; Poincloux 2018 PRL stick-slip); the set (plastic rest shape) of the loops, which our model gives only past the
  1 % yield; fibre cohesion / hairiness at a cut end; how the edges of our pieces are made (`relax_solver.knit_edges`: which edges are bound off,
  cast on, selvedge or cut, and whether that matches real samples: Tajiri binds top/bottom; Cirio stitches the first and last row differently
  "to avoid unravelling"); the knit unravelling / run-resistance literature; and whether real cut-edge loops are in fact stable unbound.
- **Done when:** the wall is off by default (keep the option for comparison), the edge loops of the 8 x 8 and the tall 8 x 16 stay intact
  (measure_edges close to the interior; state the number), the piece curls on all four edges in the right directions (measure_curvature:
  top/bottom toward the face, sides toward the back), and the mechanism is sourced. If something cannot be sourced, say so.
- Then re-check caveat 3 (bistable, path dependence) and caveat 4 (roll stops after 2-6 courses; real jersey rolls 55-193 stitches on a table,
  Ucar 2000 part 2): they may change once the wall is gone.

### T2. Complete the table with gravity (caveat 7)

- `relax_solver.set_gravity(w, z0, sign)` and `shell_fold --table off|face|back` exist and are unit-tested (`tests/test_yarn_gravity.py`), but
  the table is frictionless and the weight is negligible on 1-2 cm pieces (49.2 tex = 4.8e-7 N/mm).
- To do: the T0 k23 results; table friction with a sourced fabric-on-surface coefficient (research **R2**); decide which piece size shows
  Ucar's "gravity (the mass of the roll) stops the curl" (top/bottom 2.3-5.7 cm, sides 7-15 cm); test that size on Kaggle CPU if affordable,
  otherwise state the size needed and why it is not affordable.

### T3. Caveat 15: Mahadevan's locked-in knitting tension (K: "it is right and correct. implement the necessary")

- Today the 10 cN tension is the knitting machine's feeder tension; in a free (cut) piece the model releases it, so it does not drive curl.
  Mahadevan argues that the tension locked in during knitting drives curl. K decided Mahadevan is right.
- Read `Mahadevan's Knitting Multistability.pdf` (papers folder) first (research **R3**): what exactly is locked in (yarn tension? a rest-length
  mismatch? rest curvature?), its size, and how and when it relaxes. Implement it the way the paper describes (likely a stored rest-length or
  rest-curvature state that a cut piece does NOT release), source the magnitude, test on Kaggle CPU (8 x 8 and tall), and update the notes
  that say the tension is released (REPORT_NOTES, REVIEW_HANDOVER, CLAUDE.md).

### T4. All other caveats, one by one, each by searching for information first

The 27 caveats are in section 6. For each: research, decide (or ask K when it is K's call), implement, test, record in the worklog.
Good parallel research jobs: **R4** (caveats 9-13: cotton yarn bending rigidity vs count, yarn set, measured yarn-on-yarn friction, the
primary source for the yield strain, twist multiplier) and **R5** (caveats 16-18: yarn migration during fold stages, capstan, plasticity
during stages). Caveat 21 (Pattern 1 at the new defaults) needs GPU: ask K before using GPU quota.

### T5. Keep the documents current as you go

`CLAUDE.md` (a log entry per day), `docs/REVIEW_HANDOVER.md` (current state), `docs/REPORT_NOTES.md` (results with run folders), `SOURCES.md`
(every new source), `docs/PAPERS_TO_SOURCE.md` (papers you could not get), and YOUR WORKLOG (section 5).

## 5. Your worklog (required): `docs/WORKLOG_TEMP_INSTANCE.md`

Create it at the start and update it after every step, not at the end. Tomorrow evening a fresh Claude instance audits your work from this
file, so write it for a reader with no context. For each entry:
- date and time (IST), task (T0-T5 / caveat number), what you did and why;
- sources used (with page numbers) and what value or method came from each;
- files changed, commit hashes;
- tests run and their results (pass/fail, with the output of a failure);
- Kaggle runs: folder, slug, arguments, pushed/fetched times, the measure-tool numbers, converged or not;
- what is NOT verified, guesses, open questions for K, decisions K made.
End with a section **"For the audit"**: the commits in order, the riskiest changes (what could be wrong), what to check first, which defaults
changed, and anything still running on Kaggle (folder, slug, expected end, fetch command).

## 6. The caveats (as of 2026-12-09 17:00; K: "we will fix all caveats")

**Curl**
1. One-sided curl comes from the +-10 % spacing wall (UNSOURCED); it blocks the four-edge saddle. Without it the edge loops open +77 % at
   bend 0.11: a physical edge-holding mechanism is missing. -> T1.
2. Large pieces not shown to roll: the 32 x 32 with FIRE crawled and stayed flat; the L-BFGS runs k14, k18 are pending. -> T0.
3. Bistable and path dependent: small pieces roll one way; a flat start gives top/bottom curl though a side roll has lower energy (Tajiri's square type).
4. The roll stops early: the tall piece rolls ~2 courses at bend 0.006, ~6 at 0.11; real jersey rolls 55-193 stitches on a table. Friction limits it
   (with friction 0 it rolls further).
5. Solver dependence: without `--macro` the solver crawls on the slow curl mode; most runs end at the iteration limit, not converged.
6. The corotation fix is partial: its frame (64 nearest vertices) is UNSOURCED; only in shell_fold's final relaxation (not stretch_test,
   relax_job, tile_sim); no material frame / twist, so a loop turning relative to its neighbours still costs energy.
7. Gravity and table untested in a real run, negligible below several cm, table frictionless. -> T2.
8. The endless-tile curvature (tile_sim) is computed one direction at a time: it cannot represent a saddle.

**Parameters**
9. Bend 0.11 rests on one measurement (Ucar 2000, 29.5 tex) scaled with the count; tex^2 scaling would give 0.19. Pattern 1 not folded at 0.11.
   NEW (17:00): Ucar used a two-support method; the abstract of IJFTR 45(1) 40-48 (2020) says the two-support beam reads at least 1.6 x the
   KES-FB-2 pure-bending value, so 0.11 may be too high (docs/PAPERS_TO_SOURCE.md 7b; abstract only, not yet in SOURCES.md).
10. Yarn set 0.4 rests on indirect evidence (Nasir is qualitative; the 1954 data are tensile stress relaxation, not curvature set).
11. Friction 0.5 is fibre-on-fibre used as yarn-on-yarn; the measured yarn-on-yarn 0.36-0.40 is unread (paywalled).
12. Yield 1 % from a secondary source; one yield value, no hardening; the 7 % set cap is a judgement.
13. TPI uses a placeholder twist multiplier 3.2; the candidate source is unread.
14. Assumptions: stiffness on Peirce's radius for a Neckar build; contact flattening; spacing wall 10 x EA, STRAIN_STIFF, FIRE constants UNSOURCED.
15. Tension: the 10 cN feeder tension is released in a free piece vs Mahadevan's locked-in tension. K: Mahadevan is right. -> T3.

**Yarn migration**
16. The capstan slip rule is nearly inert at rest; migration comes from material sliding plus plastic set past the 1 % yield.
17. No plasticity during fold stages: stage strains up to 5 % are elastic and relax afterwards; whether they are physical is unchecked.
18. Migration numbers are upper bounds (a contact point can move along a long contact without sliding); courses whose crossing count changes are skipped.

**Measurement tools**
19. measure_curvature: edge-stitch values are noisy; the circle/parabola switch at 10 % is a judgement.
20. measure_curl does not remove a piece's rigid turn.

**Defaults and results**
21. Today's default changes (corotation on, bend 0.11, stage guard 7 %, yield 1 % axial only) are not tested on Pattern 1 or in stretch (Poisson)
    tests; earlier results used the old defaults.
22. Resuming older runs refuses unless the old values are passed.
23. The Simulate web page needs a web-service restart (K does it) and has not been tested end to end in a browser; K's preset "x" still says
    bend 0.006 (don't edit presets.json; tell K).

**Code and tests**
24. test_shell_fold does not reach the fold's run code (that is how a crash slipped through on 2026-12-09); no tiny end-to-end fold test.
25. `yarn_kaggle --tile` has no test.

**Infrastructure**
26. Laptop memory leak (wlanext): K handles it.
27. Kaggle quota: nothing to do.

## 7. Before you stop

Full test suite run and reported; everything committed and pushed; the worklog's "For the audit" section complete; REVIEW_HANDOVER.md says
what is running on Kaggle and how to fetch it; a short summary to K in the chat.
