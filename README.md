working on finite element analysis of weft knitted structures w/ my bff (claude) 

# Auxetic weft-knit simulator (yarn level)

From a knit / purl stitch matrix and the yarn and machine inputs (yarn count Ne, CPI, WPI, TPI), the project builds a cut piece of
weft-knitted cotton fabric at the yarn level, lets it fold into its relaxed 3-D shape and pulls it in a tensile test to the first yarn
break. Outputs: the folded fabric (3-D), the strain map and the loop-length (yarn migration) map, and Poisson's ratio, longitudinal
and transverse strain against force for pulls along the wales and the courses. Knit / purl block fabrics can be auxetic (negative
Poisson's ratio) along the courses (Liu et al. 2010; Hu et al. 2011); the model is compared with published curves.

**Headline claim (since 15 Dec 2026):** the model reproduces ANY knit / purl pattern naturally. Every pattern goes through one protocol
(`docs/REPORT_NOTES.md` 6.63, "N1"): the same yarn inputs, one shared flat start, no shell guide, no hand-made seed, a straight rest yarn,
and `shell_fold.py --no-guide`. The relaxed shape and the Poisson's ratio come from relaxation and the pull alone. It is tested on plain
patterns against Singal et al. 2024, with the Anas 2022 and Liu auxetic knits and a random pattern as predictions. Results made with the
shell guide (pipeline step 2 below) are kept as a baseline only.

## Pipeline
1. **Stitch matrix**: 1 = face (knit) loop, 2 = reverse (purl) loop; rows separated by `/`, the first row is the bottom course.
2. **Shell run** (`scripts/campaigns/shell_run.py`): a continuum shell with the pattern's knit / purl curvature gives the fold path.
   It is a guide only, not the result.
3. **Yarn build and fold** (`scripts/shell_derived_target/shell_fold.py`): the yarn centrelines (Wadekar et al. 2020 unit cells) are
   moved along the shell's fold path in stages and relaxed. The energy has yarn stretching, bending and twist, a two-phase contact
   (soft fibre bulk plus a stiff core) and friction. Solvers: L-BFGS (CPU) and FIRE (GPU); both minimise the same energy.
4. **Stretch test** (`scripts/yarn_model/stretch_test.py`): the end rows are gripped as in a tensile tester (`--clamp-flat N`: the jaw
   faces close on them, pressing them flat while the fabric spreads freely, then lock without slip; `--grip` = rows in each jaw, taken from
   the benchmark's own specimen: Liu 2010 1.4, Anas 2022 4), and the far jaw is moved step by step to the first yarn break (yarn breaking
   strain 7 %). Each step is solved until the two jaws pull equally (Newton at rest; `--balance-tol`). The tape-rectangle strains are
   measured in the middle, as with tape marks on a real sample.
5. **Report** (`scripts/yarn_model/stretch_report.py`): graphs against force, per-stitch strain maps, the first-break location, and
   published curves overlaid (`--benchmark data/benchmarks/<file>.csv`; a Simulate course pull overlays all five course curves itself).
6. **Width split** (`scripts/yarn_model/width_split.py`): splits the transverse strain into the yarn network's contraction and the
   opening of the folds. This is how an auxetic (or non-auxetic) result is explained.
7. **Report figures and tables**:
   - `scripts/yarn_model/benchmark_overlay.py`: model course pulls against the published curves, one figure;
   - `scripts/tools/measure_unravel.py --table <folds>`: unravelled length at the cut sides, in loop lengths;
   - `scripts/yarn_model/width_split.py --fold <fold>`: fold depth compared with Liu 2010, and the rigid-Miura Poisson's ratio it would allow;
   - `scripts/yarn_model/crease_angles.py <stretch> <fold> <grip>`: whether the knit / purl creases open under the pull, and which ones.

## Running it
- Set up: `python -m venv venv`, then `venv\Scripts\pip install -r requirements.txt`.
- Web page: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\windows\start_services.ps1`, then open http://127.0.0.1:8080/sim.
  1. **+ New**: build a model from a stitch matrix (1 = face, 2 = reverse; rows separated by `/`, first row = bottom course), Ne, CPI, WPI, TPI.
  2. **Run on** (top bar): *This PC (CPU)*, *Kaggle CPU* or *Kaggle GPU* (weekly quota); it applies to both buttons below. Kaggle needs the
     Kaggle token on this PC (`%USERPROFILE%\.auxetic_kaggle.env`); a Kaggle session lasts 11.5 h and is continued automatically.
  3. **Simulate**: the shell run (fold guide) and the yarn fold of the finite cut piece. The fields (yarn modulus, bending, friction, feeder tension,
     yarn set, fold amount, curvature smoothing) have hover notes with their sources; **Defaults** restores the sourced values.
     *Rigid bars* (course ends / wale ends) hold the end rows flat at their knitted width while the fabric folds, as the T-bar clamps of
     Liu et al. 2010 (Fig. 5): the body forms a waist. *Bar rows* = rows in each bar (Liu 1.4, Anas 4 on a 24-row piece).
  4. **Induce force to break** (after a fold): the pulls along the wales and / or the courses to the first yarn break. *Rows in each jaw* sets the
     grip depth; *Flat-jaw stages* closes jaw plates on a folded end (0 = clamped as it lies). After a rigid-bar fold use Rows in each jaw = Bar
     rows and Flat-jaw stages 0 (the bars already hold the ends flat). **Cancel** stops either job (and its Kaggle session).
  5. **Strain graphs** (top bar) swaps the 3-D view for Poisson's ratio, longitudinal and transverse strain against force, nu against strain and a
     table of every value (CSV download); the strain maps are at the bottom. **Relaxed** / **Baseline** and the colour buttons (**Loop length**,
     **Strain**) show the fabric; the yarn tubes are drawn flattened where they press into each other (the soft layer, down to the stiff core).
- Large pieces run on Kaggle: `venv\Scripts\python.exe scripts\kaggle\yarn_kaggle.py push|status|fetch ...`
  (`--fold`, `--shellfold`, `--stretch`, `--cpu`). On the GPU use `--solver fire` only.
- Tests: every `tests/test_*.py` runs on its own, e.g. `venv\Scripts\python.exe tests\test_width_split.py`.

## Inputs and sources
Every model input, its value, its source and whether that source is on cotton ring-spun yarn is in
[docs/PARAMETER_TABLE.md](docs/PARAMETER_TABLE.md). Values without a paper are marked UNSOURCED there. All papers used are listed in
[SOURCES.md](SOURCES.md). The default yarn is a carded cotton ring single yarn, Ne 10, twist multiplier 3.2 (10.1 TPI).

## Benchmarks (published auxetic knits, course pull)
| Benchmark | Structure | Published curve | Model build |
|---|---|---|---|
| Liu et al. 2010, C12-W12 | Miura zigzag knit / purl, wool | nu -0.50 at 33 % falling to -0.25 (Fig. 6) | 48 x 48, project cotton yarn (compare sign and trend) |
| Liu et al. 2010, eq. 5 (theory) | rigid parallelogram Miura, theta_0 0.62 rad | nu -1.96 at small strain, -1.10 at 33 % (computed) | the geometric limit; Liu's fabric reached ~45 % of it |
| Hu et al. 2011, Fig. 2d | face / reverse rectangles with brick offset, lambswool | nu 0 -> min about -0.13 at about 120 % -> 0 | Pattern 1 family |
| Anas et al. 2022, cotton zigzag | Miura-type knit / purl chevron bands (Fig. 1b), 16 tex cotton | nu -0.20 at 10 %, 0 at 40 %, +0.19 at 100 % (Fig. 14) | 24 x 24 (12 x 12 unit decoded), 16 tex, TPI 18 |
| Anas et al. 2022, cotton 'lines' | knit / purl pinwheel stripes, 16 tex cotton | nu min -0.25 at 10 %, positive beyond about 50 % (Fig. 18) | 48 x 48, 16 tex, TPI 18 |

Figure: [docs/img/course_pulls_vs_published.png](docs/img/course_pulls_vs_published.png) (model course pulls against the published curves).

## Findings so far (details and numbers in [docs/REPORT_NOTES.md](docs/REPORT_NOTES.md))
- Pulled along the **wales**, the folded Pattern 1 strip is **not auxetic**: nu stays between +0.02 and +0.10 up to the first yarn
  break (grip strain 2.43, about 36 N). This agrees with Liu 2010 and Hu 2011, who found these fabrics auxetic only along the courses.
- Pulled along the **courses**, the strip is not auxetic either: nu stays between 0 and +0.03. Its folds open across the pull
  (+7 to +10 %), but the yarn network contracts across by about as much (-8 to -12 %), so the width hardly changes. Along the course
  pull the strip holds only one pattern repeat, a single tent fold, so a Miura-type coupling cannot form there. The full Pattern 1
  piece (3 repeats) and the Anas cotton builds decide the question (REPORT_NOTES 6.12).
- The model folds as deeply as Liu's auxetic fabric (fold ratios 0.33 / 0.59 against 0.41 / 0.58), and its knit / purl creases do open
  under the pull (by 13-20 degrees), so the folds are not locked; the loops' own contraction across cancels the opening.
- Caveat: the strip's course pull was not equilibrated (the two clamp forces differ by more than the force itself; it ran with an older
  corotation scheme), so it is being repeated (c3). Extra solves at a fixed grip move nu further from auxetic (+0.036 -> +0.040).
- Liu 2010's Miura zigzag pattern (half and full scale) folds only ONE way in the model: the shell guide makes an accordion (fold ratio 0.15
  across the courses, 0.99 along the wales; Liu's fabric 0.58 / 0.41), so the second fold family of a Miura sheet is missing and the
  rigid-Miura limit of that shape is only -0.03 (REPORT_NOTES 6.14). This is a gap in the fold guide.
- Pulled along those pleats (wale direction), the Liu half-scale piece IS auxetic at small strain: nu -0.21 at 5 %, -0.13 at 21 %, -0.05 at 38 %
  and -0.02 at the first yarn break (tape +92 %, 100 N), measured on the tape marks in the middle of the piece. This is the model's first negative
  Poisson's ratio. Caveats: the piece's overall width draws in (-20 % at the break) because the free edges neck; a centroid-line width gives
  -0.15 at 5 % and about 0 to slightly positive beyond 35 %; steps are snapshots (round cap), clamp forces balance (median 0.02).
  Liu 2010 found its real fabric auxetic ONLY along the courses, so this wale result disagrees with the paper as stated (Liu's own theory
  mapping of the Miura directions to wale / course is ambiguous; REPORT_NOTES 6.14). Its course pull is NOT auxetic (nu +0.01 to 48 %).
- The cut sides unravel 0.03 loop lengths (median) and at most about 0.9 on the strip. K's estimate on the real sample is about one loop.

## Known gaps
- Fold guide (the thin shell after Niu, Dion & Kamien 2025): knit/purl patterns with DIAGONAL boundaries (Liu 2010, Anas 2022 zigzags) fold
  one way in the shell, while the real fabrics form a two-way Miura; no sourced change tried (tuning range, oriented curvature, unequal curls,
  compliant boundaries, thick sheet) fixes it (REPORT_NOTES 6.33-6.39). Patterns with axis-aligned blocks (Pattern 1) fold two ways.
- The Anas cotton zigzag course pull at yarn spacing 1.0 R reproduced the SIGN and TREND of Anas Fig. 14 at the centre of a 12 x 12 piece, but at 0.5 R the small-strain sign is lost (REPORT_NOTES 6.44: resolution-sensitive) (zero crossing at
  40 % strain, RMS 0.06) but with ~1/4 of the small-strain magnitude; the whole-width measure of that narrow piece is not auxetic (6.42).
- No twist drive: Z and S twist curl differently in real yarn (Hasani et al. 2014), not in the model.
- Clamps: pulls before 2026-12-13 held the end rows in their FOLDED shape (or, briefly, forced them to the flat as-knit width, which tore
  deep folds). The jaw press (REPORT_NOTES 6.24) replaces both; its benchmark pulls are queued on Kaggle CPU. The report's waist profile
  (`waist.png`) shows the width along the piece (the clamp effect described by Luan et al. 2023).
- Stretch steps before 2026-12-13 ran one solve per step and many ended at their round cap (snapshots); new pulls repeat each step until the
  jaws balance and record `balanced` per point (REPORT_NOTES 6.25).
- Several numerical constants (contact penalty, stall rule, step sizes) and the shell settings are UNSOURCED; see the parameter table.
