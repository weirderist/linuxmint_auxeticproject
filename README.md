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
   radius = Neckar free radius from count and twist; contact = Neckar fibre-bulk compression (soft to the free radius, stiffening to packing 0.8).
3. **Shell** (`scripts/shell_model/shell_sim.py`): a thin continuum shell with each stitch's curvature (Niu, Dion & Kamien) gives the fold path.
4. **Guided fold and relaxation** (`scripts/shell_derived_target/shell_fold.py`): the yarn mesh follows the shell's path in stages, then relaxes
   freely (stretching, bending, contact, friction; straight rest yarn; knitted edges). Solvers: L-BFGS (CPU), FIRE (GPU), same energy.
5. **Pull to break** (`scripts/yarn_model/stretch_test.py --stop-at-break`): rigid bars on the end rows; the far bar moves in steps; each
   step is solved to balance; tape-mark strains are read in the middle of the piece.
6. **Report** (`scripts/yarn_model/stretch_report.py`): graphs against force, strain maps, break location, published curves overlaid.

## Running it
- Set up: `python -m venv venv`, then `venv\Scripts\pip install -r requirements.txt`.
- Web page: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\windows\start_services.ps1`, then http://127.0.0.1:8080/sim
  (**+ New** builds a model; **Simulate** runs shell + fold; **Induce force to break** runs the pulls; **Strain graphs** shows the results;
  **Loop length** / **Strain** colour the mesh).
- Kaggle (large runs): `venv\Scripts\python.exe scripts\kaggle\yarn_kaggle.py push|status|fetch <folder> ...` (`--shellfold`, `--fold`,
  `--stretch`, `--cpu`; GPU = `--solver fire` only).
- Tests: each `tests/test_*.py` runs on its own (`tests/README.md`).

## Inputs and sources
Every input, value and source: [docs/PARAMETER_TABLE.md](docs/PARAMETER_TABLE.md) (values without a paper are marked UNSOURCED). All sources:
[SOURCES.md](SOURCES.md). Default yarn: cotton ring-spun single, Ne 10, twist multiplier 3.2 (10.1 TPI) when TPI is not given.

## Validation data
| Source | Fabric | What is compared |
|---|---|---|
| Singal et al. 2024 (Nat. Commun.), cotton | jersey, garter, 1x1 rib, seed | relaxed stitch area ratios (garter / rib / seed over jersey 0.55 / 0.55 / 0.79) and Poisson's ratio (0.42 / 0.56 / 0.21 / 0.44) |
| Anas et al. 2022, cotton zigzag | Miura-type knit / purl chevrons | nu -0.20 at 10 %, 0 at 40 %, +0.19 at 100 % (Fig. 14) |
| Liu et al. 2010, C12-W12 | Miura zigzag, wool | nu -0.50 at 33 % falling to -0.25 (Fig. 6), courses only |
| Hu et al. 2011 | face / reverse rectangles | nu down to about -0.13 near 120 % |

## Status (16 Dec 2026; details in [docs/REPORT_NOTES.md](docs/REPORT_NOTES.md) 6.63)
- Guided Anas cotton zigzag pulled between rigid bars: auxetic, nu -0.06 / -0.08 / -0.05 / 0 / +0.05 at 10-50 %, zero at 40 % as Anas
  Fig. 14; small-strain magnitude 1/4-1/2 of Anas's (6.64). Guided Liu zigzag course pull: not auxetic (its folds form one way only, 6.59).
- Plain patterns (jersey, garter, rib, seed) relaxed without the shell: rib and seed area ratios inside Singal's band, garter outside
  (0.86 vs 0.55); none converged. Singal's own simulation is frictionless; frictionless relaxation and the guided runs of the plain four are
  running now, then their pulls to break.
- Folding mechanism under study (K's TM-axis finding): bands of two or more same-type lines draw yarn from their surroundings and fold;
  single alternating lines stay flat; jersey curls.

## Known gaps
- Relaxation does not reach the stall rule within the Kaggle time cap (energy still falls ~0.4-2 % per 100 rounds): numbers are snapshots.
- Zigzag patterns with diagonal knit / purl boundaries fold one way, not as a two-way Miura (6.33-6.39, 6.52-6.56).
- The pull has no unloading, plasticity or damage (not needed for the current deliverables).
- Several numerical constants (contact penalty, stall rule, step sizes) are UNSOURCED; see the parameter table.
