# Parameter table (K 2026-12-10 evening, task 77 step 1)

YARN (K 2026-12-10, final): the sample yarn is ONE ring-spun single yarn, Ne 10 (no ply model; the Z/S choice was removed 2026-12-11: no effect). Default twist alpha_e 3.2 -> TPI 10.1, Neckar free radius 0.182 mm, bend 0.06 at E 500 MPa = 0.0267 at E 1122.5 MPa (same EI; frozen; single yarn, no /3).

Every model input, its default, its source, where it appears on the Simulate page, and whether the source is on COTTON RING-SPUN yarn.
"Page" = the Simulate form field id in webui/index.html (fE, fMu, fBend, fRef, fTen, fFoldTo, fWhere), or "no" (code default only).
Values from scripts/yarn_model/yarn_defaults.py unless stated. UNSOURCED = no paper; listed at the end for K.

| Input | Default | Source | Page | Cotton ring-spun? |
|---|---|---|---|---|
| Yarn count | Ne 10 (59.0 tex) = production default since 2026-12-10 (the old page default was Ne 12, 49.2 tex) | K's input. K 2026-12-10: the sample yarn is taken as ONE single yarn (not a ply), Z or S twist as the user states on the form, converted to Ne 10 | New-model form | (input) |
| CPI / WPI | 22 / 16 | K's input | New-model form | (input) |
| Yarn twist | alpha_e 3.2 (TPI 11.1 at Ne 12; 10.1 at Ne 10) | Assefa & Govindan 2024, IJFTR 49, Table 1 p. 65 (knitting ring yarns, alpha_e 3.2-4.4) | TPI on the New-model form | YES (16 tex) |
| Free yarn radius R | Neckar packing law, Q 9.61e-8 m^2 tex^-1/2 (Ne 12: 0.164 mm, packing 0.383) | Neckar via Das, NPTEL lec. 7 (carded cotton ring yarn); Tyagi 2010 measured 0.40-0.42 | no | YES |
| Section radius (EA, EI) | Peirce d = 1/(28 sqrt Ne) inch (0.131 mm) | Peirce 1937 (cotton yarn geometry) | no | cotton, spinning not stated |
| Fibre density | 1520 kg/m^3 | cotton fibre (standard; Xiong 2026) | no | YES (fibre) |
| Yarn modulus E | 1762.0 MPa (S6 18 Dec, from the IS 13683 tenacity; 1122.5 MPa from 2026-12-11 to 18 Dec, kept on resume of runs relaxed with it) on Peirce's section (yarn_defaults.axial_modulus(), STANDARD E since 2026-12-11 evening, K: "both should have the same stiffness ... match it to 1122 MPa"): the SAME for the fold, the page, the tile and the stretch test | DERIVED: yarn breaking load (row below) / (Peirce section x breaking strain 7 %); count-independent. ASSUMES a straight load-elongation line to the break (secant modulus). Before: 500 MPa (Xiong et al. 2026, 480-880 MPa; their yarns are weak, 3-4 cN/tex). Check before the change: the folded strip / 8 x 8 re-settled at 1122 MPa kept every crossing (0 of 3718 / 234 lost), points moved median 0.08 / 0.03 R | fE | YES (derived from cotton ring-yarn data) |
| Breaking strain | 0.070 | Xiong 2026 Fig. 7a, yarn Y4 36.9 tex (read off the graph, +-0.002); Xiong's yarns stop at 36.9 tex, so 49.2 tex (Ne 12) and 59.0 tex (Ne 10, Pattern 1 from 2026-12-10) are EXTRAPOLATIONS (re-checked 2026-12-10 night: no table of breaking strain in the paper) CHECKED 2026-12-11 at the project's count: Nagarajan & Ramachandran 2018 (IJCRT, Table 6 p. 400), 100 % cotton carded ring Ne 10: 6.25 % at a 500 mm gauge (Uster Tensorapid, ASTM D2256); kept 7 % (50 mm gauge is nearer the mm-long yarn pieces of a fabric; a longer gauge breaks earlier) | no | YES (count now checked: 6.25-7.0 % for gauge 500-50 mm) |
| Yarn breaking load (tenacity) | BY COUNT AND TWIST (yarn_defaults.yarn_tenacity; S6 18 Dec): x twist factor from Assefa & Govindan 2024 Table 1 p. 65 (strength at twist multiplier 3.2 / 3.6 / 4.0 / 4.4 = 1 / 1.132 / 1.283 / 1.243; 1 at the lowest knitting twist 3.2, where the IS minimum is taken to hold; end segments extended outside 3.2-4.4, EXTRAPOLATED; floor 0.05 UNSOURCED; ASSUMPTION: the 16 tex ratio holds at every count); IS 13683 Table 1 carded bands, Ne <= 10 13.5, 10-16 14.0, 17-20 14.5, 21-29 15.0, 30-39 15.5, 40-54 16.5, finer 17.0 cN/tex; sourced Ne 5-140 (Uster SE 586 Fig. 1), outside EXTRAPOLATED (end band held). 13.5 cN/tex (Ne 10: 7.97 N) (yarn_defaults.YARN_TENACITY, S6 2026-12-18; was 8.60 cN/tex = 5.08 N) | IS 13683:2006 (BIS, ring spun grey cotton yarn, superior type) Table 1 p. 2: carded single yarn >= 59 tex (<= 10s), yarn tenacity MIN 13.5 cN/tex, CV max 9.0 %, test IS 1670. Corroborated by Behera 2001 (14.51 cN/tex measured, 21.6 tex cotton ring) and Uster SE 586 p. 17 (tenacity nearly count-independent). The old value (Nagarajan 2018 10.69 x Assefa 2024 twist ratio 0.804) was below the standard's minimum; K 18 Dec: 'if sourced constant bad, then get better source'. ASSUMPTION: the judge's yarn meets the standard at its own twist. | yes (national standard, minimum) | YES |
| Bending share bend_scale | 0.0267 at E 1122.5 MPa = 0.06 at E 500 MPa (EI FROZEN: yarn_defaults.BEND_E_MPA 30 = E x share) | Assefa 2024 KES B of 16 tex jersey via virtual KES; ASSUMES EI ~ tex^2 (EI ~ tex gives ~0.02); Ucar 2000 / Alshukur & Macintyre 2020 upper bound | fBend | YES (16 tex); count scaling ASSUMED |
| Yarn-yarn friction mu | 0.5 | Xiong 2026 fibre-fibre fit to ring-yarn tensile tests; used for yarn on yarn (assumption); J. Nat. Fibers 2022 cotton yarns 0.36-0.52 (abstract only) | fMu | YES (fibre-fibre) |
| Yarn set ref_scale | 0 in production (straight rest yarn, N1 15 Dec; the old default was 0.4) | J. Text. Inst. 45(6) 1954 paper 27 (cotton stress relaxation 30-50 %/day); Nasir et al. 2013 (unravelled yarn crimp) | fRef | cotton, ring-spun NOT stated. NATURAL PROTOCOL N1 (REPORT_NOTES 6.63, 15 Dec): 0 = straight rest yarn (Singal 2024, Poincloux), so the yarn keeps no memory of its built start; knitted edges stop cut ends spraying |
| Feeder tension | 10 cN | webui/main.py CONFIG note: 10/20/30 cN on a circular machine (cotton, polyester, polyamide) | fTen | cotton, spinning not stated |
| Soft contact stiffness | E_c 0.78 N/mm^2 | El Messiry & Eltahan 2023, J. Ind. Textiles 53, Table 4 (50 tex warp ring yarns) | no | YES |
| Stiff core radius | auto sqrt(mu0/0.8) = 0.69 R | derived from the Neckar packing (above); Ozmen via Baser 2021 0.72-0.77 R | no | derived |
| Contact stiffness kc_ratio | 30 x EA/R | numerical (penalty) | no | UNSOURCED (numerical) |
| Stage strain guard | 7 % (= breaking strain) | Xiong 2026 | no | YES |
| Yield strain (axial plastic set) | 0.01, ON in the fold default (shell_fold --yield-strain, default YD.YIELD_STRAIN; axial only, --no-yield-bending) | cotton FIBRE recovers 91 % of a 1 % and 74 % of a 2 % extension: SECONDARY table (slideshare deck citing Meredith; original not read) | no | cotton FIBRE, not yarn; secondary source |
| Creep time | off / 1 h if used | none | no | UNSOURCED |
| Twist direction Z / S | REMOVED 2026-12-11 (K: it has no effect, remove the option). Not on the page, not recorded; shell_fold still accepts --twist-dir and ignores it (commands of the 12-10/11 runs). Real effect documented: Hasani et al. 2014 (pp. 1, 4, Table 5; 27 Ne cotton/polyester ring yarn) measured MORE curl with Z than with S twist; the model has no twist drive (task 65) | none | n/a | gap |
| Stretch test: segment break | 7 % (= breaking strain) | Xiong 2026 (above) | no | YES |
| Stretch test: --tear-frac | 0.05 (torn when the grip force falls below 5 % of its peak after the first break) | none | no | UNSOURCED |
| Stretch test: clamps | the points whose BUILT (flat) position lies within 1 stitch row of the built ends (the fabric's end rows wherever the fold carried them), held rigidly; far clamp translated (2026-12-11; before: the points near the folded piece's extreme coordinates = 39 points at each end tip of the folded strip) | protocol (clamped ends, as a strip test) | no | n/a (protocol) |
| Stretch test: steps | 0.05 grip strain per solve, 0.01 once a yarn passes half its breaking strain or has broken | numerical | no | UNSOURCED (numerical) |
| Stretch test: strains (tape rectangle) | fixed set of stitches in material (built) coordinates: bands at 1/4 and 3/4 of the material gauge inside the middle half of the width, and at 1/4 and 3/4 of the width inside the middle half of the gauge; plan-view distances between band centroids, engineering strain vs step 0; nu = -eps_trans / eps_long (secant). Also recorded: 3-D width, full-width extent, height range (2026-12-11) | mirrors K's tape marks (data/pattern1_npr: tape rectangle ~1.64 x longer than wide; middle half of the model strip ~1.7) | no | n/a (protocol) |
| Stretch test: jaws (--clamp-flat N, rule of 2026-12-13 18:30, session 2) | the jaw faces close in N stages (10 on the page): z of the gripped rows driven to the as-knit thickness profile with x / y FREE (hand-smoothed closing), then all coordinates locked (no slip); a stage that breaks a yarn (> 7 %) or passes yarns through each other is undone and halved. Before 18:30 the rows were PLACED at their as-knit width (tore deep folds; REPORT_NOTES 6.19-6.20) | ISO 13934-1 cl. 9.3 (flat parallel jaw faces, no slippage); Luan 2023 (clamps pin the width at the ends); REPORT_NOTES 6.24 | fClamp | YES (protocol); N UNSOURCED (numerical) |
| Stretch test: jaw depth (--grip, rows or columns in each jaw) | 1 (default); Liu-like 1.4, Anas-like 4 on a 24-row piece; Hu-like (KES) 22 of 60 columns | share of the specimen held in the jaws: Liu 2010 p. 860 (170 mm specimen, 150 mm gauge), Anas 2022 (150 mm, 100 mm effective); Hu 2011 KES 20 x 20 cm (chuck gap UNSOURCED) | fGrip | YES (Liu, Anas); Hu gap UNSOURCED |
| Stretch test: grip balance (--balance-tol / --balance-floor / --balance-max) | each step re-solved until |imbalance| <= 0.1 x |force| + 0.02 N, at most 10 extra solves; balanced flag per row (session 2) | Newton at rest (the two jaws pull equally); tolerances numerical | no | UNSOURCED (numerical) |
| Stretch test: step start guess (--predictor) | material (default) or secant (opt-in: the last increment extrapolated) | Allgower & Georg 1990 (continuation) | no | n/a (numerical method) |
| Stretch test: grip force | mean of the two clamps' reactions, contact friction included, imbalance recorded; TARED at step 0 in the graphs (load cell zeroed with the specimen mounted); the last point = the state at the first yarn break, interpolated in the largest yarn strain to the breaking strain (2026-12-11) | dE/du by central difference | no | n/a (method) |
| Stretch test: yarn axial modulus | E = YARN_TENACITY x tex / (Peirce section x breaking strain) = 1762 MPa at Ne 10 since S6 18 Dec (1122 MPa from 2026-12-11 to 18 Dec, row Yarn modulus E); bending share rescaled so EI is unchanged (2026-12-11; since the evening the STANDARD for every run, row Yarn modulus E) | see Yarn breaking load | no | YES (derived) |
| Stretch test: solve stop | strict convergence, the project stall rule (stall_tol 1e-6 / round, stall_move 0.01 R / round, per 4-round chunk), or 20 rounds per step; step 0 settle the same (2026-12-11: before, only strict convergence ended the settle: ~60 h on the strip) | yarn_defaults stall rule | no | UNSOURCED (numerical) |
| Stretch report: equilibrium flag | a point is 'NOT equilibrated' when |sum of the two grip reactions| / mean grip force > 0.5 (only steps above 5 % of the peak tared force are counted) (2026-12-12) | none: a screening value | no | UNSOURCED (numerical) |
| Stretch report: 'no yarn break' note | given when no yarn broke and the last force is below 0.8 x the tared peak (2026-12-12) | none: a screening value | no | UNSOURCED (numerical) |
| Width split (width_split.py) | one bin per stitch row across / along the pull (material span / pitch); exact split 1 + eps_W = (1 + eps_S)(1 + eps_fold); false network strain +1.5 % at 24 bins per fold (synthetic test) | geometric (measurement method, own) | no | n/a (method) |
| Rigid-Miura comparison | Liu 2010 eq. 3 / 5 with theta_0 from the fold ratio along the wales (sin theta_0), course pull = AF direction | Liu et al. 2010 (eq. 3, 5, Table 1) | no | NO (geometry, wool fabric) |
| Stretch test --hold | N extra solves at a fixed grip for a convergence check (not used in the curves) | numerical | no | n/a (diagnostic) |
| Corotating rest curvature | on (64 neighbours); since 2026-12-12 the turn is INSIDE the energy (relax_solver.COROT_INSIDE, --corot-inside; resumes of older runs keep the lagged turn) so FIRE and L-BFGS minimise the same function | principle: Bergou et al. 2008; rotation = polar factor of Hn + cof(Hn) (Higham 1986 iteration; the cofactor construction is our own derivation, = Kabsch rotation also for inside-out neighbourhoods, tested 1e-14); neighbour count and the det <= 1e-9 fallback numerical (UNSOURCED) | no | n/a (method) |
| Friction smoothing eps | 0.01 R | numerical | no | UNSOURCED (numerical) |
| Perturbation | 0.02 R | numerical symmetry breaking | no | UNSOURCED (numerical) |
| Stall rule | 1e-6 / 3 rounds / 0.01 R | numerical | no | UNSOURCED (numerical) |
| Fold amount (Simulate page) | fold-to 0.5 of the shell's fold path (webui/main.py SimBody.fold_to; K 2026-12-05, run r3) | none: a choice; the 8 x 8 Simulate piece is then nearly flat across (fold ratio 0.97, REPORT_NOTES 6.12) | fFoldTo | UNSOURCED |
| Fold amount (command-line folds: Pattern 1 strip / k15, Anas, Liu) | fold-to 1.0, stopped earlier by the stage strain guard (7 %) | shell (an aid, not a source) | no | n/a |
| Final relaxation of the Simulate fold | r6c: 40 outer rounds, the first 20 elastic only (settle), maxiter 300, 16 tube sides, soft contact auto (short_fold.R6C; K accepted r6c 2026-12-06). A run that stops at round 40 with the energy still falling is reported 'failed: the last solve stopped at its step or iteration limit' (the 8 x 8 E2E run 12-12: -0.06 %/round at round 40) | none: numerical | no | UNSOURCED (numerical) |
| Simulate stretch test | wale and course pull of the finite piece to the first yarn break, --settle 20 --settle-tries 1 (sim_suite.TO_BREAK, 2026-12-12) | protocol | no | n/a (protocol) |
| Shell (kappa, h scales, nu 0.4) | kappa = 1.2 / C (Niu: 1 for a 1.4 x 1.2 stitch), h = 0.5 / 1.2 x C, sheet nu 0.4, Y 1; kappa_scale = h_scale = 1 in the benchmark folds (k15, Anas zigzag) | Niu, Dion & Kamien, PNAS 2025, Fig. 3 caption and "Tuning Parameters" (h = 0.5 for all their simulations, chosen by comparison with their knitted samples; h 0.1 too small, up to 1.0 no change; 0 < nu < 0.5 from the Poisson effect of knit swatches): their values exactly, scaled per stitch | no | YES (Niu 2025; h is THEIR tuning value, a fabric-scale fit, not a yarn property) |
| Munden band (yardstick only) | 10 % | Spencer p. 281 (plain WOOL) | no | NO (wool) |
| Edges | cut (K's sample is cut) | K 2026-12-10 | no | (choice) |
| Sliding (migration) field: tracking window | a built crossing is followed within +- 0.5 x the pair's median built crossing spacing on both courses (measure_migration.TRACK_WINDOW; default match since 2026-12-11, works on folded fabric) | geometric: beyond half a spacing two crossings cannot be told apart | no (field not on the page) | n/a (numerical) |
| Edge spacing p95 (old cut-edge check) | reported only since 2026-12-11 (was a failure above 25 %); the cut-side criterion is the unravelled length (measure_unravel, recorded in fold_summary 'unravel') | K's target (task 77) | no | n/a |
| Sliding (migration) field: end-trim cut-off (in-order method only, --order) | a trimmed crossing match is kept only if its mean slide < 0.25 x the pair's median built crossing spacing (measure_migration.END_TRIM_SLIP) | none | no (field not on the page) | UNSOURCED |
| CPI / WPI of the Pattern 1 runs | 22 / 16 | shell2 run S000001 settings (the project's simulation values); the real sample's CPI / WPI are NOT recorded (data/pattern1_npr/meta.json: null) | New-model form | (input; sample values unknown) |

## Benchmark build: Anas et al. 2022 cotton 'line' structure (2026-12-12)
| Input | Value | Source | Cotton ring-spun? |
|---|---|---|---|
| Stitch matrix | 48 x 48 knit/purl pinwheel of 4-stitch stripes | Anas 2022 Fig. 2b, digitised (data/benchmarks/anas2022_fig2b_lines_matrix.txt); last row added (figure crop, ASSUMPTION) | (structure) |
| Yarn count | 16 tex = Ne 36.91 | Anas 2022 Table 5 | cotton, spun (ring not stated) |
| Twist | TPI 18 | Anas 2022 Table 5 | as above |
| Stitch length | 0.38 cm | Anas 2022 Table 6 (text p. 3: 0.42 cm; the table is used) | as above |
| CPI / WPI (as knit) | 33.4 / 25.4 in all runs up to 14 Dec (Munden dry-relaxed WOOL constants kc 5.0, kw 3.8, Spencer p. 281, at l = 0.38 cm: UNSOURCED for cotton). FROM THE SESSION-4 RERUNS: Anas Table 6 MEASURED values, zigzag CPI 34 / WPI 19, lines CPI 38 / WPI 24 (stitch length 0.38 cm, 16 tex cotton; pick glass, ASTM D8007 / D3776; counts of the relaxed, folded fabric, so the flat as-knit counts are at most these) | Anas et al. 2022, Table 6 (claude folder full text) | yes (cotton, spun; ring/OE not stated) |
| Compare with | course pull, nu vs extension/100 mm | Anas 2022 Fig. 18 cotton (data/benchmarks/anas2022_fig18_cotton_lines_course.csv) | YES (cotton) |
Yarn modulus, tenacity, breaking strain, bending and friction: the project defaults above (they are for Ne 10/12 carded ring yarn; at 16 tex the breaking strain
of Xiong's 14.8-36.9 tex range applies directly).

## Benchmark build: Anas et al. 2022 cotton ZIGZAG (2026-12-12 night)
| Input | Value | Source | Cotton ring-spun? |
|---|---|---|---|
| Stitch matrix | 12 x 12 unit cell (6 front + 6 back courses per wale, band shifted 0 1 3 4 5 7 8 7 5 4 3 1 courses over 12 wales), 2 x 2 = 24 x 24 | Anas 2022 Fig. 1b decoded (data/benchmarks/anas2022_fig1b_zigzag_matrix.txt); band repeat every 12 courses ASSUMED (the figure shows one band pair) | (structure) |
| Yarn, CPI / WPI, TPI | as the 'line' build: 16 tex (Ne 36.91), TPI 18, CPI 33.4 / WPI 25.4 (Munden, wool constants) up to 14 Dec; from fold-bar-anas12-t6-d05 on: Anas Table 6 MEASURED zigzag CPI 34 / WPI 19 (REPORT_NOTES 6.53) | Anas 2022 Table 5 / 6; Spencer p. 281 | cotton spun; constants NO (wool) |
| Piece size | 24 x 24 stitches (about 18 x 24 mm) vs Anas's 100 x 100 mm sample: compare sign and trend | laptop budget | (choice) |
| Compare with | course pull | Anas 2022 Fig. 14 cotton (data/benchmarks/anas2022_fig14_cotton_zigzag_course.csv) | YES (cotton) |

## Benchmark build: Liu et al. 2010 C12-W12 (2026-12-12)
| Input | Value | Source | Cotton ring-spun? |
|---|---|---|---|
| Stitch matrix | unit cell 24 x 24 (each course 12 reverse + 12 face loops, shifted one wale per course), tiled 2 x 2 = 48 x 48 | Liu 2010 Fig. 2 / Table 1, decoded from the figure | (structure) |
| Yarn, CPI / WPI | the project yarn: Ne 10 cotton ring single, CPI 22 / WPI 16 (Pattern 1 values) | NOT Liu's (100 % wool 2/28 Nm, Stoll E7.2 gauge 14, NP 12.5; Liu gives no CPI / WPI): a COMPARABLE example, compare sign and trend only | project yarn |
| Compare with | course pull, nu vs course strain | Liu 2010 Fig. 6 C12-W12 (data/benchmarks/liu2010_fig6_c12w12_course.csv, from the PDF vector graphics); geometry: Liu eq. 5, theta_0 0.62 rad, gamma 1.23 rad (Table 1) | NO (wool) |
| Half-scale variant (laptop Simulate, 2026-12-12) | unit 12 x 12 (6 reverse + 6 face, one-wale shift per course), tiled 2 x 2 = 24 x 24, same yarn; fold-to 1.0 (stopped at 0.8 by the 7 % guard) | Liu's pattern scaled by 1/2: a mechanism test, NOT a benchmark | NO (wool) |

## UNSOURCED list for K
1. kc_ratio 30 x EA/R (contact penalty: numerical).
2. Yield strain 0.01 (ON in the default fold; secondary cotton-FIBRE source only) and creep time (off).
3. Friction smoothing 0.01 R, perturbation 0.02 R, stall rule thresholds (numerical).
4. Shell settings: now traced to Niu et al. 2025 (their exact values, session 2); h remains their fitted tuning value, not yarn data.
5. Partly sourced, not ring-spun-specific: yarn set 0.4 (cotton, spinning not stated), feeder tension 10 cN, Peirce section radius.
6. Assumptions inside sourced values: bend_scale count scaling (tex^2), mu fibre-fibre used for yarn-yarn, breaking strain extrapolated 36.9 -> 49.2 tex.
7. Stretch test: --tear-frac 0.05 (unused with --stop-at-break), step sizes, grip-balance tolerances, jaw-closing stage count. The jaw DEPTH is now sourced per benchmark (Liu / Anas specimens; session 2); the default 1 row is not.
8. Sliding-field end-trim cut-off 0.25 x crossing spacing.
9. Pattern 1 CPI / WPI 22 / 16: simulation values, the sample's are unknown.
10. Simulate fold-to 0.5 and the r6c final relaxation (40 rounds, 20 settle).
11. Benchmarks: the Anas cotton CPI / WPI are now SOURCED from Anas Table 6 (measured; 14 Dec, session 3) - the runs up to 14 Dec used Munden WOOL constants (WPI 25.4 vs measured 19); the project cotton yarn in place of Liu's wool.
12. Stretch report screening values: equilibrium flag 0.5, 'no yarn break' note 0.8 x peak.
