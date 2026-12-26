working on finite element analysis of weft knitted structures w/ my bff (claude)

# Auxetic weft-knit simulator (yarn level)

From a knit / purl stitch matrix and the yarn and machine inputs (yarn count, TPI, CPI, WPI), the project builds a cut piece of weft-knitted
cotton fabric at the yarn level, relaxes it into its 3-D shape and pulls it between rigid bars to the first yarn break. Knit / purl fabrics can
be auxetic (negative Poisson's ratio) along the courses (Liu et al. 2010; Hu et al. 2011; Anas et al. 2022).

## What it delivers for any input
1. The simulated yarn mesh (relaxed, 3-D).
2. Yarn-length-change colouring on the mesh (how much yarn each loop gained or lost by sliding through the crossings).
3. Strain colouring on the mesh (per-stitch fabric strain; yarn axial strain as a second view).
4. Longitudinal strain, transverse strain and Poisson's ratio against force, from zero force to the first yarn break.
5. The force at break for that yarn count / CPI / WPI configuration.

No data for a specific fabric is taken from papers (no fabric-specific seed or answer). The fabric-level shell model is part of the method:
it is computed from the same inputs and points the yarn mesh toward its relaxed shape. Papers are used only to check the results.

## Pipeline
1. **Stitch matrix**: 1 = knit (face) loop, 2 = purl (reverse) loop; rows separated by `/`, first row = bottom course.
2. **Yarn build** (`scripts/yarn_model/build_knit.py`): yarn centrelines from Wadekar et al. 2020 unit cells at the given CPI / WPI; yarn
   radius = Neckar free radius from count and twist; contact = Neckar fibre-bulk compression (soft at first touch, up to a stiff core at 0.68 of the free radius).
3. **Shell** (`scripts/shell_model/shell_sim.py`): a thin continuum shell with each stitch's curvature (Niu, Dion & Kamien) gives the fold path.
4. **Guided fold and relaxation** (`scripts/shell_derived_target/shell_fold.py`): the yarn mesh follows the shell's path in stages, then relaxes
   freely (stretching, bending, contact, friction; straight rest yarn; first and last courses closed by real yarn). Solvers: L-BFGS and projected
   Newton (CPU), FIRE (GPU), same energy.
5. **Pull to break** (`scripts/yarn_model/stretch_test.py --stop-at-break`): rigid bars on the end rows; the far bar moves in steps; each
   step is solved to balance; tape-mark strains are read in the middle of the piece.
6. **Report** (`scripts/yarn_model/stretch_report.py`): graphs against force, strain maps, break location, published curves overlaid.

Other folders: `scripts/tools` judges runs and makes the tables and pictures, `scripts/kaggle` starts and fetches jobs, `scripts/shell_learning` holds the rules learnt from the shell runs;
`scripts/legacy` and `deploy` are history, `campaigns` holds the earlier shell series.

## Running it
- Set up: `python -m venv venv`, then `venv\Scripts\pip install -r requirements.txt`.
- Web page: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\windows\start_services.ps1 -NoKaggle -NoAgent -AnalysisCampaigns ""`, then http://127.0.0.1:8080/sim
  (**+ New** builds a model; **Simulate** runs shell + fold; **Uniaxial Test** and **Biaxial Test** run the pulls; **Strain graphs** shows the results;
  **Loop length** / **Strain** / **Yarn strain** colour the mesh). The page works without internet; Simulate and the tests run on Kaggle. A small
  pattern is repeated to at least 12 x 12 stitches; the largest piece is 576 stitches (24 x 24).
  The finished runs are too large for the repository, so the library of the page is empty after a clone; the results are in docs/RESULTS_FINAL.md. Without the switches
  the script also starts the background jobs of this project.
- Kaggle (large runs; needs an own Kaggle account, the key stays in a file outside the repository): `venv\Scripts\python.exe scripts\kaggle\yarn_kaggle.py push|status|fetch <folder> ...` (`--shellfold`, `--fold`,
  `--stretch`, `--cpu`; GPU = `--solver fire` only).
- Tests: each `tests/test_*.py` runs on its own (`tests/README.md`).

## Inputs and sources
Every input, value and source: [docs/PARAMETER_TABLE.md](docs/PARAMETER_TABLE.md) (values without a paper are marked UNSOURCED). All sources:
[SOURCES.md](SOURCES.md). Default yarn: cotton ring-spun single, Ne 10, twist multiplier 3.2 (10.1 TPI) when TPI is not given.

## Validation data
| Source | Fabric | What is compared |
|---|---|---|
| Singal et al. 2024 (Nat. Commun.), cotton | jersey, garter, 1x1 rib, seed | relaxed stitch area ratios (garter / rib / seed over jersey 0.55 / 0.55 / 0.79) and Poisson's ratio (jersey / garter / rib / seed: courses 0.42 / 0.56 / 0.21 / 0.44, wales 0.41 / 0.18 / 0.29 / 0.17) |
| Anas et al. 2022, cotton zigzag | Miura-type knit / purl chevrons | nu -0.20 at 10 %, 0 at 40 %, +0.19 at 100 % (Fig. 14); yarn data incomplete, so no test (see Status) |
| Liu et al. 2010, C12-W12 | Miura zigzag, wool | nu -0.50 at 33 % falling to -0.25 (Fig. 6), courses only |
| Hu et al. 2011 | face / reverse rectangles | nu down to about -0.13 near 120 % |
| Own samples (this project), cotton of about Ne 10 | Pattern 1 and Miura-ori as knitted, one hand pull each, filmed | sign only: Pattern 1 along the wales nu -0.28 / -0.24 / -0.23 at 25 / 50 / 100 %, Miura along the courses -0.06 / -0.06 / -0.10 at 50 / 100 / 200 % (outline at half length; marks inside the fabric give -0.33 / -0.31 / -0.28 and -0.08 / -0.13 / -0.13) |

The published fabrics are hints and not the final test, because no paper gives all settings. What a fabric with known settings needs, and what the program cannot take in yet: [docs/KNOWN_FABRIC.md](docs/KNOWN_FABRIC.md).

## Status (24 Dec 2026; all numbers: [docs/RESULTS_FINAL.md](docs/RESULTS_FINAL.md), history: [docs/REPORT_NOTES.md](docs/REPORT_NOTES.md))
- **Relaxed pieces**: jersey, garter, rib and seed (12 x 12, Ne 10, 22 x 16 per inch) come to rest and keep their loops. Stitch area over jersey:
  rib 0.52 (Singal 0.55) inside the project's band of +-0.10; garter 0.80 (0.55) and seed 1.03 (0.79) outside.
- **Pulls to the first yarn break**: all eight finished. Fitted Poisson's ratio within 0.15 of Singal in five of the eight (jersey and garter both ways,
  rib along the wales); too high for rib along the courses (0.48 against 0.21) and both seed pulls (courses 0.77 against 0.44, wales 0.38 against 0.17).
  One constant value for all fabrics also reaches five of eight and lies closer on average (RMS difference 0.14 against 0.18). The score also depends strongly on where the strain starts to count (write-up, section 5). The whole curves agree less well
  than the fitted slopes, worst for jersey.
- **Force at break**: the strength test fixed in advance (Sitotaw and Adamu 2017) is not passed. The real rib is 3.2 times as strong along the wales
  as along the courses; the model gives 1.56 for equal widths of relaxed fabric. Garter, seed and rib along the wales were repeated with three times as many
  solver rounds; their forces fell by 6 to 29 % and are still not settled. Six of the eight breaks lie at or near a clamp.
- **Auxetic patterns** (Anas and Liu zigzags, 24 x 24): the final relaxed pieces are at rest with their loops intact. An auxetic result is NOT shown yet. A small free jersey
  also widens at first, because its rolled edges open. A rule was therefore fixed before the deciding runs: a knit is called auxetic only if it is wider at every reading
  strain and a jersey piece of the same size, yarn and start is not (`scripts/tools/sign_rule.py`; it calls none of 43 pulls of ordinary knits auxetic; since 26 December width and strain are read by `scripts/tools/npr.py`, which gives the exact ratio on five kinds of sheets with a known answer, `tests/test_npr_known.py`). Two cotton fabrics
  really knitted for this project, which get wider when pulled, were simulated. Pattern 1 folds like the real one (0.33 x 0.53 of a jersey stitch, video 0.31 x 0.54; assumed density; the width varies by about ±0.06 between runs; a larger piece from a faster start gave 0.37 x 0.44 and is not used further). Pulled, four
  slightly different pieces of it narrow less than jersey of the same size or not at all (mean width −6 to +15 % at a strain of 0.5, jersey −16 %), but by the rule the sign is not decided, because too few
  solver steps settled (ratio −0.04 to +0.26, real −0.24). The Miura-ori keeps its width as well (0.00, real −0.06 to −0.13). Pieces twice as long do not change this: Pattern 1 becomes up to 6.6 % wider, but none of its steps settled, so it stays undecided; the Miura-ori does not widen (+0.02, settled). The Anas zigzag, pulled as in the paper, gives +0.02 at 10 %
  stretch where the paper has −0.20, but the simulated fabric has only one seventh of the weight of the real one (61 against 410 g/m²), so this is not a fair test. The
  Liu zigzag, pulled along the courses, keeps its width (ratio +0.04 at a strain of 0.33). It has panels of 6 x 6 stitches; the paper measured −0.50 on panels of 12 x 12 and only −0.20 and −0.02 when one side was halved, and it folds along
  the courses as much as the real fabric (0.40 against 0.41 of the flat size), but not along the wales (1.00 against about 0.6). With full panels the zigzag does become wider: from a strain of 0.7 to 5.2, at most
  by 4.6 %, every step settled. Its ratio (−0.01 at 1.5 and 2.0, paper −0.36 and −0.30) is not below the limit of the rule and, with a scatter of about ±0.01 between runs, cannot be told from zero.
  Plain jersey of 24 x 20 stitches widens more in the same pull (+16 % at 1.5, up to a strain of 2.4), so this pull does not prove an effect of the folds.
  On endlessly repeated patterns, without edges and clamps, plain jersey and two narrow zigzags come out positive as measured, but none of four auxetic knits comes out auxetic
  (rule fixed before the runs; write-up, section 5.3).
- **Biaxial pulls** (one pair of sides pulled, the other held): the held sides pull back in jersey, rib, garter, seed and one random fabric, in both
  directions, so none of the five is auxetic under biaxial load.
- **Unseen inputs**: eight random fabrics were fixed in advance (`data/surprise_inputs.json`). All eight come to rest with their loops intact.
  Seven have passed all five rules and one has failed (too dense for its yarn). The test shows that the program gives a complete
  and labelled answer for an unknown pattern; no measurement of these fabrics exists, so it does not show that the numbers are right.
- **Thesis of the project**: every knit and purl fabric has a first phase in which it can become wider, because its curl and folds open before the yarn is loaded; the length of this phase says how auxetic
  the fabric is. What supports it and what is not shown yet: [docs/THESIS.md](docs/THESIS.md).

## Known gaps
- A piece of 12 x 12 stitches is small: plain jersey rolls over its whole width, so its width under load cannot be compared with a real strip.
  The agreement of jersey along the wales with Singal is therefore a coincidence, not evidence.
- The fabric of the comparison is not the model's fabric: Singal's yarn is 6.7 times as heavy and thicker for its loops. His own fabric, built from
  the yarn data he measured and pulled by a rule fixed in advance, agrees better: seed is right in both directions (0.44 against 0.44, 0.20 against 0.17), jersey along the wales is not (0.17 against 0.41).
  By the strict rule 2 of 3 values are within 0.15 (a constant does as well); over all six settled pulls 5 of 6, closer than one constant (RMS difference 0.11 against 0.14).
- The breaking force depends directly on the assumed yarn strength (13.0 cN/tex, the minimum of IS 834, not a measured value). A break at a clamp
  gives only a lower limit.
- The friction coefficient 0.5 is a nominal value from friction between fibres. The smoothed law of the program lets about 0.35 act, close to the
  value reported for cotton strings; no measurement on two yarns inside a fabric was found.
- The rule for a usable biaxial value was changed twice after runs had failed it; only seed and the random fabric were run after the final rule; both passed,
  the random one narrowly. The four biaxial values that can be compared are hardly better than one constant (section 6 of the write-up).
- No unloading, permanent deformation or damage of the fabric during the pull.
- Several numerical constants (contact penalty, stall rule, step sizes) are UNSOURCED; see the parameter table.
