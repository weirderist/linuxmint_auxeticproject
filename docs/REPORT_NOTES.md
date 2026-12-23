# Report notes (for K's report; kept by Claude)

What changed and what was found since the studyv2 books (built 27 Nov 2026, `Sources/studyv2`). Study/ and studyv2/ are K's and are not edited.
Every number below was measured in this project unless a source is named. UNSOURCED = a value chosen by us with no source. Sources: SOURCES.md.

## 0. SUMMARY FOR THE REPORT (state 2026-12-16, session 4; kept current; details in the sections cited)
- STATE 2026-12-20 (end of S8; deadline now 25 Dec 18:00 = S13): (1) Anas was built rotated 90 deg (K): TM axis now along the wales; all older Anas verdicts VOID; the transposed Anas 24 relaxes with NEGATIVE unfolding NPR (nu_x -0.14, nu_area -0.07), as Anas. (2) BIAXIAL CLIP TEST added (stretch_test --direction biaxial: clips with gaps, levelling with stop-at-resistance, flat 'built' start) and NPR FROM FORCES (small probes on both axes -> compliance -> nu_xy, nu_yx, nu_area), because under a 4-side pull the strain ratio alone calls every fabric auxetic (K 09:05). (3) K's CURL THESIS (12:40; Spencer 5.10-5.12, 7.5: face and reverse loop are two sides of one stitch): knit/purl folds are loop curl; with the curl removed every pattern of a setting is the same fabric, so one cached large jersey per setting gives the after-unfolding phase of every pattern (two_phase.py). (4) OVERALL AUXETICITY (13:30) = work-weighted mean tangent NPR to the first break, with auxetic work share and strength; the textbook secant NPR is its constant-force special case; calibrated once on jersey vs Singal 0.42 (K's exception), other patterns are predictions. (5) Uniaxial S8 verdicts: seed wale -nt IN (0.255), garter course -nt OUT (0.355), jersey 12 bar course -nt OUT, Liu course OUT (no break at 1235 %), rib 24 relaxed (rib/jersey 0.485 IN). Running: cache jerseys (Ne 10 and Anas inputs) with force probes, Anas transposed and rib 24 course pulls (CLAUDE.md STATE).
- STATE 2026-12-22 09:55 (S10a): friction back to 0.5; the m3 course pulls unroved (open edges), their forces at break are withdrawn; every state is being re-run with bound edges (m4: jersey, rib, garter folds settled); independent data (Sitotaw 2017, Chang 2026) and pre-registered checks in the S10 entries.
- STATE 2026-12-19 (end of S7): final pulls now run WITHOUT selvedge turn yarns (A/B: turns held rib / jersey sides; rib wale nu 0.119 -> 0.353, IN). Judged nu vs Singal (+-0.15): IN jersey wale, garter wale (edge), rib wale, seed course + wale, jersey course 24 (centre-line 0.546; Singal protocol 0.076 from ~290 % unroll slack); OUT jersey course 12 (rolled), garter course 0.325, rib course ~0; Liu course 0.001 (OUT vs -0.50). Anas 24 course +0.21 at 10 % (pre-registered size test FALSIFIED; never negative); the inputs test (Anas's Ne 36.91 / CPI 34 / WPI 19 on today's pipeline) is running. New tool break_sites.py: 5 of 11 pulls first tear at a clamp (ASTM D5034-21 discards such breaks); BREAK_FORCE reports the first in-gauge break too. Square specimens kept (Singal 2024: 32 x 32). Details 6.63 (S7 entries).
- STATE 2026-12-18 (end of S6): pn production solver; selvedge turns hold the sides; converged relaxations of jersey (12 and 24), rib, garter, seed, random, Anas; yarn strength sourced by count x twist (IS 13683 x Assefa 2024; E 1762 MPa); final pulls to the tear report first-break and peak force per width (jersey wale 42.7 N/cm, jersey course 59.5 N/cm, both with clamp caveats); nu in Singal's band for rib course, seed course + wale, garter wale, jersey wale; out for jersey course, rib wale, garter course; Anas matches at 100 % but not at small strain from the production state (ghost D reproduced Fig. 14 locally from another state, RMS 0.062). 5 pulls / relaxations running; 8 final pulls still to push. Details 6.63.
- GOAL (K, 16 Dec 13:40; REPLACES the 15 Dec N1 claim below): for any judge input (stitch matrix, yarn count, TPI, CPI, WPI) the most accurate
  simulated yarn mesh, yarn-length-change colouring, strain colouring on the mesh, strain and Poisson's-ratio graphs from force 0 to the first
  yarn break, and the force at break per count / CPI / WPI config. "Unseeded" = no data for a specific fabric from papers (no Miura seed from
  measured geometry, no paper's relaxed answer); the SHELL GUIDE IS PART OF THE METHOD (computed from the same inputs). Papers only validate:
  Singal 2024 plain patterns (area, nu), Anas 2022 Fig. 14, Liu 2010, Hu 2011. Deadline 23 Dec. Session 4 log: 6.63 (end of file).
- (history) HEADLINE CLAIM (K, 15 Dec; replaced 16 Dec): THE MODEL REPRODUCES ANY KNIT / PURL PATTERN
  NATURALLY: one protocol for every pattern (N1, 6.63: the same yarn inputs, one shared flat start, no shell guide, no seed, no measured relaxed
  CPI / WPI, straight rest yarn), geometry and Poisson's ratio from relaxation and the pull alone. Evidence: plain patterns vs Singal 2024
  cotton (size, Poisson's ratio), Anas / Liu auxetic as PREDICTIONS, a random pattern, start and noise independence. Every result below that
  used the shell guide or a seed is a BASELINE (6.64), not the claim.
- STATE 15 Dec 16:45: N1 protocol and pass criteria fixed before any run (6.63); shell_fold --no-guide; N1 jersey, garter, rib (13:02) and
  seed, Anas (16:03) running on Kaggle; no N1 result yet. Baseline (seeded) Anas bar pull with the corrected inputs: nu -0.056 / -0.077 /
  -0.049 / +0.001 / +0.052 at 10-50 %, zero at 40 % as Anas, small-strain NPR 1/4-1/2 of Anas's (6.64). The 80-round shell-guided garter /
  rib runs had not converged and their stitch area was growing (6.61): a hint that alternating knit / purl under-relaxes. A known limit of
  the yarn builder: at equal loop length every start has nearly the jersey stitch area, so a jersey match alone cannot prove non-seeding.
- SESSION 3 STATE (15 Dec morning; supersedes the older points below where they differ):
  * FOLD (problem 1) CONCLUDED FOR NOW (6.52, 6.56): under the same yarn model, a two-family Miura start STAYS a Miura when relaxed freely, but
    the one-way accordion has the LOWER energy, with friction (E 0.357 vs 0.389 / 0.382) and without (0.328 vs 0.357 / 0.346). Pass criteria
    were fixed before the runs; the test failed and nothing was tuned. No sourced boundary term exists that could tip it (Knittel 2015 measures a
    ZERO of the diagonal boundary drive, 6.55). Open: whether the real fabric reaches the Miura by its knitting / relaxation path, which an
    energy minimum from a flat start cannot show.
  * ANAS COTTON ZIGZAG, course pull with RIGID BARS (the tester's jaws), 0.5 R (6.58): AUXETIC by Anas's own protocol (grip strain, whole width
    at mid-gauge): nu -0.10 / -0.13 / -0.13 / -0.10 at 10 / 20 / 30 / 40 %, zero near 58 % (Anas -0.20 / -0.15 / -0.08 / 0). Sign and order
    of magnitude match; the curve sits at larger strain. Mechanism: the accordion's pleats open across the pull and offset the loop
    network's contraction (at the last step, where nu ~0: folds +15.4 %, network -17.0 %, width -4.2 %). It uses the OLD wool-transfer CPI / WPI; the rerun with Anas's measured Table 6 counts (6.53) is running and decides it.
    The earlier folded-clamp small-strain NPR (6.42) was resolution-made (6.44, 6.54).
  * LIU HALF ZIGZAG, course bar pull (6.59): NOT auxetic (nu +0.01 to 213 %; Liu -0.50): its accordion pleats lie across the pull and just open.
    For Liu the missing second fold family IS the limit; for Anas the accordion lies the other way and opens sideways.
- PIPELINE (task 77): stitch matrix + Ne + CPI + WPI (+ TPI) -> yarn mesh -> shell run (fold guide) -> yarn fold of the FINITE cut piece -> stretch
  test to the first yarn break along the wales and the courses -> three graphs (nu, longitudinal and transverse strain against force), strain maps,
  loop-length (migration) map; all from the Simulator page (6.13; end to end on the laptop, browser-checked).
- WALE PULL: not auxetic (Pattern 1 strip nu +0.02 .. +0.10 to the first break at 36.5 N; 8 x 8 piece +0.19 .. +0.65) = the papers (Liu 2010, Hu 2011:
  these fabrics are auxetic only along the courses) (6.10, 6.11, 6.13).
- COURSE PULL: NOT auxetic so far (strip nu 0 .. +0.04; 8 x 8 piece +0.01 .. +0.36), against published -0.13 (Hu, the Pattern 1 family), -0.25 / -0.20
  (Anas cotton lines / zigzag), -0.50 (Liu wool zigzag). Cause, measured (6.12): the model folds as deeply as Liu's fabric (fold ratios 0.33 / 0.59 vs
  0.41 / 0.58) and its creases open under the pull (boundary creases -20 / -13 deg), but the loops contract across about as much as the folds open
  (-12 % vs +10 %), so the width hardly changes; rigid-Miura kinematics of the same fold would give nu -1.1 at 33 % (Liu's real fabric reached ~45 %
  of its rigid value, the model ~0 %). Not an equilibrium artefact (hold check, 8 extra solves: nu +0.036 -> +0.048 as the imbalance halves). Open: the Pattern 1 full
  piece (k15), the Anas cotton lines (g1) and zigzag (24 x 24) pulls, and Liu's C12-W12 (slow, CPU) decide whether this holds for real Miura folds.
- MIURA ZIGZAG: Liu's C12-W12 pattern (full and half scale) folds ONE way in the model: its stripes close into standing pleats (fold ratios
  0.15 / 0.99 against Liu's 0.58 / 0.41); the second fold family of a Miura sheet does not form, already in the shell guide. CORRECTED session 2
  (6.29, 6.31): Anas's cotton zigzag shell ALSO folds one way (0.98 / 0.76), and Liu's full-scale shell gets the course fold right (0.44 vs Liu
  eq. 3 target 0.41) but not the wale fold (1.01 vs 0.62). With these folds no clamping can give the published course nu (the rigid bound of the
  Anas fold is fully open at 2.9 % strain; Anas measured auxetic to ~40 %). THE FOLD GUIDE IS THE HEADLINE BLOCKER: a calibration within Niu's
  tuning range + a boundary-oriented curvature rule (AUTEX 2026) + stuck-fold and settling tests are running (6.27, 6.29, 6.31); stop date 16 Dec.
  Figures: docs/img/.
  Pulled ALONG its pleats (wales), the Liu half-scale piece is the first AUXETIC model result: nu -0.21 at 5 %, -0.02 at the first break (tape),
  near 0 by other width measures; but Liu's real fabric is auxetic only along the COURSES, so this disagrees with the paper (6.14).
  Its COURSE pull (Liu's test direction) is NOT auxetic: nu +0.01 to 48 % with almost no force, as the accordion unfolds (6.14).
- CORRECTED 6.44 (09:45 14 Dec): the small-strain negative nu below is RESOLUTION-SENSITIVE: at yarn spacing 0.5 R the same pull gives nu >= 0
  at small strain (trend and large-strain values hold). The sign match is NOT established.
- FIRST SIGN-AND-TREND MATCH (session 2, 6.42): Anas 2022 cotton zigzag, course pull of one 12 x 12 repeat (folded clamps): the CENTRE of the
  piece is auxetic, nu -0.05 at 6-25 % strain, crossing zero near 40 % and positive after, as Anas Fig. 14 (-0.20 / -0.15 / -0.08 / 0 at
  10 / 20 / 30 / 40 %); magnitude ~1/4. The whole-width measure of this 12-wale piece is not auxetic (edge-dominated); a 24 x 24 pull and the
  plate-jaw version are queued. Jaws: the single-layer press stalled at 22-23 % on two pieces; rebuilt as closing plates that stop at the
  fabric's resistance (6.41). Fold guide: no sourced shell change gives the zigzags two fold families (6.33-6.39).
- CLAMPS (K 12-13; 6.19, 6.20, 6.24): pulls before session 2 held the end rows FOLDED (or, briefly, forced them flat, which tore deep folds). Now
  the jaws close as in a tester (ISO 13934-1): the gripped rows are pressed flat in thickness while the fabric spreads freely, then locked
  without slip; jaw depth = the benchmark's own share of the specimen in its jaws (Liu 1.4, Anas 4 rows of 24; Hu: KES, wide short gauge). The
  report draws the WAIST profile (the clamp effect described by Luan et al. 2023). Every nu above is for folded clamps.
- MEASUREMENT (6.25, 6.30): every pull step is solved until the two jaws pull equally (Newton at rest; 'balanced' recorded per point); strains
  and nu are computed the way each paper did (Liu: central marks; Hu: grip strain + central marks; Anas: grip strain + mid width; gauge between
  the inner jaw edges), because for nonlinear fabrics nu depends on the strain definition (Smith, Wootton & Evans 1999).
- CUT SIDES: unravel median -0.06 .. 0.03, at most 0.7-0.9 loop lengths on the deep folds (K's estimate on the real sample ~1) (6.15).
- INPUTS: docs/PARAMETER_TABLE.md (source or UNSOURCED for every value); the yarn is cotton ring Ne 10; the published fabrics' yarns differ (sign and
  trend are compared, not values).

## 1. Yarn size and compression (2026-12-08)

### 1.1 Packing density depends on twist (Neckar)
- Law (Neckar & Das 2018; taught in D. Das, NPTEL "Theory of Yarn Structure", lecture 7): mu^2.5 / (1 - (mu/mu_m)^3)^3 = Q Z^2 sqrt(T),
  mu packing density (fibre share of the yarn section), mu_m = 0.8 (practical maximum), Z twist per metre, T tex, Q = 9.61e-8 m^2 tex^-1/2 (carded cotton ring yarn).
  Diameter d = sqrt(4T / (pi mu rho)), rho = 1520 kg/m^3 (cotton).
- Checked: the code reproduces the lecture's table (f(0.38) = 0.1251 ... f(0.50) = 0.4094) and its example (29.5 tex, 719 /m -> mu 0.46, d 0.231 mm).
- Against measurement: Tyagi et al. 2010 (IJFTR 35, 128) measured 0.40 -> 0.42 where the law gives 0.465 -> 0.49 (optical diameters include hair); same +5 % rise with twist.
- Ne 12 (49.2 tex): alpha_e 2.8 -> mu 0.354, 3.2 -> 0.383, 3.6 -> 0.408, 4.0 -> 0.430.
- Peirce's rule d = 1/(28 sqrt Ne) inch (used until now) is a packing of 0.60 for any count: denser than free cotton yarn (0.35-0.46).
  The old soft-layer reach 1.28 R (Peirce) = mu 0.367 = alpha_e 3.0 by this law: a normal knitting twist, so the old value was reasonable.
- Code: yarn_defaults.packing_from_twist, radius_at, neckar_radius; tests/test_packing.py. (98bb29b)

### 1.2 Compression of the yarn at a crossing is nonlinear (Neckar)
- Same theory: pressure p proportional to mu^3 / (1 - (mu/mu_m)^3)^3 (fibre-assembly compression, a = 1).
- Implemented as the soft contact phase (relax_solver.outer_law): light touch = the old linear spring, then stiffens steeply toward mu_m (~40x the linear spring at 0.7 R).
- ASSUMPTION (UNSOURCED, in SOURCES.md): a pressed yarn flattens keeping its width (mu = mu0 * free diameter / axis gap).
- Contact energy integrated by 8-point Gauss-Legendre; force = -d(energy)/d(gap) checked to 0.2 % (test_packing). Calibrated so a fully pressed crossing pushes with the knitting tension (UNSOURCED rule).

### 1.3 Building the fabric at the Neckar free diameter (2026-12-08, K)
- Wadekar et al. 2020 (the builder) only needs W, C and R; R now comes from Neckar (build_knit --diameter neckar, default; --diameter peirce keeps the old rule).
- Twist not known yet: placeholder alpha_e = 3.2 (TPI = 3.2 sqrt Ne = 11.1 at Ne 12; knitting yarns lie below the weaving threshold alpha_e ~3.7-3.9; 3.2 used in knitted-cotton studies). The Simulate form will ask for TPI (task 76).
- Ne 12, alpha_e 3.2: mu 0.383, R = 0.164 mm = 1.253 x Peirce (0.131 mm). Pattern 1 (CPI 22, WPI 16): W/R 12.1 -> 9.7, C/R 8.8 -> 7.0; the Wadekar cells still fit (closest axes 99.4 % of 2R, PASS).
- Soft contact reaches R itself (nothing to swell into); stiff core at the radius where the yarn would reach mu_m = 0.8: sqrt(mu0/0.8) = 0.69 R (the old UNSOURCED core 0.70 lands on it).
- ASSUMPTION: stretch and bending stiffness stay computed on Peirce's radius (E 500 MPa and bend scale 0.02 were chosen on it), so the diameter model changes size and contact only.
- RESULT: see 2.1.

## 2. Edge unravelling and curl of the finite piece

### 2.1 Cause of the large edge opening in the fold path (2026-12-08)
- 8 x 8 single jersey, shell fold, edge loop size vs built (interior in brackets):
  soft layer on (old, linear) +75 % (+6 %); soft layer off +10 % (+3 %) but the fold then pinches the yarn (5.6 % stretch at stage 1);
  soft layer at 1/5 stiffness +75 % (+7 %); Neckar law, fold 0.5 +65 % (+7 %).
- So it is the REACH of the soft layer, not its stiffness or law shape: built at Peirce's dense diameter, yarns at a free edge swell to the free size (2 x 1.28 R) and push loops open.
- Neckar free-diameter build (soft layer reaches R, nothing to swell into): edges STILL +83 % (interior +15 %). So the reach was NOT the cause either. Knitted edges
  (cast-on, bind-off, selvedge ties): +82 %: no help (K: a real cut piece does not unravel, so the model must hold with cut edges).
- REAL CAUSE: the fold runs used ref-scale 0 (the yarn's stress-free shape = straight; no set from knitting). At a free edge nothing holds a loop, so the yarn unbends and the
  10 cN tension drags the last course over the loops below (picture: top course pulled straight). Sweep, same piece, Neckar build, soft layer on, friction fix on:
  ref 0: edges +84-88 %, interior +15 %; 0.5: +11 % / +5 %; 0.7: +8 % / +4 %; 0.85: +5 % / +2 %; 0.95: +3 % / +1 % (settled, spacing 2.3 %). All >= 0.5 look like intact fabric.
  Without the soft layer ref 0 holds better (+12 %) because the hard contact resists the pull; with it (compliant, as real fibre bulk) the set is what holds the loops.
- Physical reading: cotton loops keep most of the shape they were knitted into (plastic / viscoelastic set); ref-scale is the share kept. Its value is UNSOURCED.
- Pattern 1 on Kaggle (k5, old settings: Peirce, linear soft layer, ref 0, fold 0.5): 0 pass-throughs, strain 0.05 %, spacing 10.0 %, edges +70-98 %: the same fault.

- Curl needs the yarn's elastic bending stress: flat 10 x 10 jersey, 120 rounds, Neckar build: ref 0.5 / 0.7 / 0.95 hold (edges +7 / +5 / +1 %) but stay FLAT (curl <= 0.55 R);
  the straight yarn with hard contact (this morning, Peirce) holds (+10 %) AND curls the right way. Stored tension is not the cause of the collapse (0 / 2 / 10 cN: same +84 %).
- Hard contact cannot fold: the half fold pinches the yarn (6 % at stage 2, guard stops at 0.05). Set 0.5 + soft layer folds to 0.5 (0 pass-throughs, strain 0.06 %, edges +31-37 %,
  interior +19 % from the fold's loop changes; old settings +65 %, k5 +70-98 %).
- OPEN TRADE-OFF: holding edges vs curl. Missing physics candidate: a sourced soft-layer stiffness (Neckar's kP b is not measurable per Das; my calibration to the 10 cN tension is UNSOURCED).
- Pattern 1 on Kaggle (k6, 2026-12-08 18:42): Neckar build (closest built axes 80 % of 2R_free = Peirce's diameter at knit/purl transitions), friction fix, soft layer, set 0.5 vs 0.95.

### 2.1b Friction creep fixed (2026-12-08, 23e114b)
- Lagged Coulomb friction re-anchored at every solve, so a contact below the friction limit still crept up to 0.01 R per round: results depended on the round count.
- Now each contact keeps a stick anchor across solves; only a contact that slides more than the smoothing length drags it. Test: tests/test_yarn_plastic.py.

### 2.2 Bending stiffness of spun yarn (2026-12-08)
- Solid-rod bending (EI = E pi R^4/4) made edge loops unravel (+79 % on a 10 x 10 jersey with cut edges).
- A spun yarn bends like its fibres when they slide: lower bound n_f E_f pi r_f^4/4 = 0.006 x rod (Xiong et al. 2026: 15 um fibres, ~186 in Ne 12). bend_scale 0.02 (ESTIMATE in 0.006-0.035).
- With 0.006 / 0.02 / 0.035: edges +7 / +10..14 / +11 %; curl the Niu / Tajiri way (top and bottom roll to the face, sides to the back); curl grows with rounds (slow mode).

## 3. Yarn solver and fold (27 Nov - 8 Dec)
- One standard settings file (yarn_defaults.py): E 500 MPa, mu 0.49, contact 30 EA/R, tension 10 cN, ref-scale 0.95, stall rule. The fold path had used contact 0.19 EA/R absolute (yarns passed through each other): fixed 2026-11-28.
- Progressive fold (shell_fold.py): pre-clear, 10 stages, bounded steps, per-course rest-length conservation, friction (mu 0.49, Cirio et al. 2015 normal force), plastic set and creep (UNSOURCED times), strain limits.
- r3 (fold 0.5): first fold that keeps the loops: spacing change 7.1 %, 0 pass-throughs, strain 0.03 %, x -67 %. K "really happy".
- Two-phase contact (Sperl et al. 2022): closes the tow gap K saw (contact share 64.8 % -> 90.6 %, r6c; K satisfied).
- Loop-head "omega dip" K saw: already in the flat Wadekar build; ref-scale 0.95 keeps it as the stress-free shape. Tube narrowing tried and reverted (looked pinched).
- L-BFGS stop rule = FIRE's (max |grad| < 1e-6 EA); old absolute 1e-9 was never reached, so every solve ran to its cap.
- FIRE vs L-BFGS (S000617): Kaggle GPU FIRE ~60 s per stage vs ThinkPad L-BFGS 500-1200 s; end energies equal after settling (9.71 vs 9.44). Not yet an equal-budget benchmark.
- Stage strain guard: a fold stage that stretches yarn past 1 % (UNSOURCED) is undone and the fold stops there.
- Tensile test to rupture (stretch_test.py): grips, breaking strain 7 % (read from Xiong 2026 Fig. 7a, +-0.2 %), cut and re-relax, force curve, Poisson's ratio per 2 x 2 cell against measured Pattern 1 (nu -0.69 at 0.21 ... -0.41).
- Twist drive (preferred torsion) does NOT make wale skew (~1000x smaller than real fabric); parked.

## 4. Shell model and rules (to 3 Dec)
- shell2 rules on 299 unseen runs: shrink_x 66 % success (average guess 28 %), shrink_y 74 % (29 %), wave amplitude 80 % (62 %); thickness and fold turns no better than average.
- Software prediction test on 3 new patterns: 1 of 6 (two were extrapolations): NOT passed.
- Strain location (shell2): TM lines compressed along themselves, mildly stretched across; knit/purl boundaries in tension; effects 0.1-0.4 % strain.

## 5. Open, to state honestly in the report
- Twist (TPI) of the real yarn unknown: alpha_e 3.2 placeholder.
- Combed and rotor Q not readable in the lecture transcript; carded Q used for all cotton.
- Flattening assumption, calibration of the soft stiffness, stage strain limit 1 %, creep times, bend_scale 0.02: UNSOURCED or estimates.
- Sha 2021 and Petrulyte & Petrulis 2021 (cited in old code) could not be found: possibly invented citations, flagged in SOURCES.md.
- (session 3) The model's zigzags relax to a one-way accordion, not Liu's two-family Miura: the Miura is a stable state but not the lowest
  energy (6.56). The knitting / relaxation path that may select the Miura in real fabric is not modelled.
- (session 3) The shell guide's rest-length rule (--gain) is UNSOURCED; the decisive fold comparison used --gain 0 (6.52).
- (session 3) Most pulls stop on steps that are grip-balanced but not converged (6.58 caveats): values are read from balanced steps only.
- (session 3) Anas's CPI / WPI were a wool-constant transfer until 6.53; results before the Table 6 rerun carry that input error.

## 6. Sourcing the yarn model (2026-12-08 evening, K: "source anything", "most authentic fabric")

### 6.1 How curl is simulated in the literature, and what our collapse meant
- Tajiri et al. 2024 (and Kaldor 2008, their base): naturally STRAIGHT rod + stiff penalty contact + pre-stretch 0.2 + bound-off top/bottom; reproduces the three curl shapes
  (side, double, top/bottom) qualitatively; they list yarn plasticity (spontaneous curvature) as a missing piece.
- Sperl et al. 2022 (source of our soft two-phase contact): soft contact is paired with a rest shape = the knitted shape ("heavily influenced by plasticity during knitting");
  their model does not include curl, though jersey "showed evident curling on the yarn model".
- Our collapse (cut edges +84-100 %) came from mixing them: straight yarn + soft contact (no paper does this). Both published pairings hold together.
- Measured curl target: Hasani et al. 2014, a 10 cm slit in single jersey curls 1.6-2.0 cm (CD/L 0.16-0.26).

### 6.2 The yarn is wavy: set grows with time (sourced)
- Nasir et al. 2013 (cotton/acrylic, 75 tex, flat bed): yarn unravelled soon after knitting is straight; after 24 h dry relaxation the knitting crimp is noticeable; after
  steaming/washing the crimp is full ("fully dimensionally stable").
- J. Text. Inst. 1954 (45(6), paper 27): cotton loses 30-50 % of its stress between 0.1 s and one day (linear in log time).
- So a dry-relaxed cotton knit keeps about 0.4 of its knitted curvature as set (yarn set / ref_scale ~0.4), more after wetting; relaxation continues slowly (creep).

### 6.3 Values now sourced (commits 3c71c4a, dc64350)
- Friction mu 0.5: Xiong et al. 2026 fit of cotton fibre-fibre friction to ring-yarn tensile tests (was 0.49, no source).
- Bending 0.006 x solid rod: cotton free-fibre bound from Xiong's fibre data; Ding et al. measured 0.0032 for a spun yarn (was 0.02 estimate).
- Soft contact stiffness: El Messiry & Eltahan 2023 compression modulus 0.78 N/mm^2 (50 tex cotton ring yarn), k_out = Ec / (2 r_out) (was my tension rule; similar size).
- Yarn diameter: Neckar free diameter from twist (section 1.3); core at maximum packing 0.8.

### 6.4 Test results (8 x 8 cut jersey, nearly flat, 150 rounds, L-BFGS with bending modes)
- straight + stiff contact, bend 0.02: edges +16 %, curl top/bottom -2.7 R, sides +2.5 R (holds AND curls); with the sourced bend 0.006: +12 %, -0.75 R (weaker).
- straight + soft: top/bottom roll into tubes (strong curl) but cut yarn ends spray at the sides (+100 %); set 0.2 the same; 0.35 weak curl, sides spray; 0.5 holds, flat.
- Half fold: stiff contact pinches the yarn (2.5 % stage 1, 4.4 % stage 2, guard stops at 0.05) even with bend 0.006; soft contact + set 0.5 folds.
- OPEN: curl magnitude is far below the measured centimetre scale in every holding setting; a 32 x 32 piece on Kaggle (curl depends on size, Tajiri) is queued.

### 6.5 Yarn set 0.4 adopted (2026-12-08 night, commit 43d7fa9)
- Curl measured against a plane fitted to the interior (removes rigid tilt), x R, - = toward the face, 8 x 8 cut jersey, 150 rounds:
  straight + stiff -0.5 / -1.0 / sides +1.6 (holds); straight + soft -9.3 / -9.0 / +1.4 (sides spray); set 0.4 + soft +0.1 / -0.6 / +1.5 (holds); set 0.5 + soft +0.2 / -0.3 / +1.5.
- Tajiri et al. 2024, Fig. 1b: a near-square piece (Nw/Nc < ~2) shows SIDE curl only (sides roll front to back); wide pieces switch to double and then top/bottom curl.
  Set 0.4 reproduces the square case (side curl only, top/bottom flat); the straight yarn curls top/bottom strongly, which a square piece should not.
- Running: wide 32 wales x 8 courses (Nw/Nc 4: Tajiri predicts double / top-bottom curl) and tall 8 x 16 (side curl) with set 0.4 (scratch/a_wide_s4, a_tall_s4).
- Half fold with set 0.4 + soft: holds (+16 %), reaches 0.35 of the shell path (stage 8 strain 1.12 % > the 1 % guard).
- Stage-strain guard 1 %: cotton fibre elastic recovery 91 % at 1 % extension, 74 % at 2 % (secondary table, slideshare; classic Meredith data, original not read).
- Curl magnitude: energy still falling at 150 rounds (slow mode). CHECKED 2026-12-09 (scratch/s4c600, 600 rounds, same 8 x 8 set 0.4 + soft):
  energy 0.10347 at 150 -> 0.10325 at 600 (-0.2 %); curl top +0.03 / bottom -0.59 / sides +1.44 R vs +0.06 / -0.60 / +1.50 at 150 rounds, edges 1.12.
  The curl at 150 rounds is converged within ~4 %: 150 rounds are enough.
- TENSION RESOLVED (2026-12-09): the 10 cN is the feeder INPUT tension of a circular-knitting study (Mechanika, KTU), applied as a 0.37 % rest-length
  shortening. It is NOT kept: at the end of every free relaxation the largest yarn strain is 0.003-0.006 % (s4c, s4c600, s4mu0, a_wide30_s4, j32_soft05),
  i.e. about 0.1 cN left: the free piece shortens its loops by 0.37 % and releases the tension itself, as a fabric off the machine does (consistent with
  the 1954 stress-relaxation data and Nasir 2013). The input only changes the loop length by 0.37 %, inside the error of a measured loop length.
  Tension 0 tests running on Kaggle CPU (scratch/kc_curl ten0, scratch/kc_sp0 sp0ten0) to confirm it does not change hold or curl.
- WAS OPEN: the stored knitting tension (10 cN) is not relaxed; the same stress-relaxation data say it should drop 30-50 % in a day (K decided 2026-12-05 to keep the tension).
- Kaggle 2026-12-08 20:41: two 32 x 32 kernels (sets 0.5/0.3 soft, straight stiff) QUEUED for over an hour; they hold both GPU slots, so a third push (Pattern 1) was refused
  ("Maximum batch GPU session count of 2 reached"). Pattern 1 with the sourced defaults runs on the ThinkPad instead (webui/results/fold-S000001-k7, scratch/p1_sourced.log).
- Aspect test, set 0.4 + soft, 150 rounds: TALL 8 wales x 16 courses: side curl +1.6 R, top/bottom small, edges +10 % (Tajiri: side curl, agrees).
  WIDE 32 wales x 8 courses: holds (+16 %), the whole width bends into a U (sides +15 R = 2.5 mm): still side curl, where Tajiri find double / top-bottom curl.
  Tajiri attribute the switch to the LOOP shape: their wide pieces had horizontally elongated loops (w/c grows with Nw/Nc, Fig. 2b) from the tension on the machine. Our builder
  gives every piece the same loop (from CPI/WPI), so the model cannot switch curl type with piece size: a limit of the build, not of the yarn set. To test it: build the wide
  piece with its measured loop shape (if CPI/WPI of wide samples are known) and repeat.
- LARGE piece (K's request), Kaggle FIRE GPU, 32 x 32 cut jersey, soft contact, 300 rounds (scratch/j32_soft05, j32_soft03; 2026-12-09):
  set 0.5: edges +10 %, curl top +0.2 / bottom -1.1 / sides +6.4 R; set 0.3: edges +14 %, top 0.0 / bottom -1.6 / sides +6.0 R. No pass-throughs, no unravelling.
  Square piece -> side curl only, as Tajiri; the side curl is a shallow U across the width (sides lift ~1 mm on a 51 mm piece), not a tight edge roll.
  MAGNITUDE vs Hasani 2014: their slit (10 cm, clamped frame) opens CD 1.6-2.6 cm seen from above, i.e. each edge rolls back several mm. Our edges barely
  roll: the model UNDER-PREDICTS curl by roughly an order of magnitude (different measures, so only the order is compared). Being diagnosed: friction
  holding the roll back (mu 0 test, scratch/s4mu0) or the quasi-static minimiser staying in the flat state.
  mu 0 test (8 x 8, set 0.4, 150 rounds, 2026-12-09 06:00): side curl +1.5 -> +2.8 R, top/bottom stay small, edges loosen 1.12 -> 1.30.
  Friction holds back about half of the curl (agrees with Hasani: friction reduces curl) but cannot explain a ~10x shortfall. Next: bending scale
  (0.006 vs 0.02) and the stored tension, one run at a time after Pattern 1.
- CURL LITERATURE CHECK (2026-12-09): no yarn-level model reproduces curl MAGNITUDE. Tajiri 2024: naturally straight rod, stiff contact, pre-stretch 0.2,
  dynamic relaxation, bind-off: curl TYPE only ("do not agree quantitatively"). Cirio 2015: edge curl from an added "stitch wrapping" energy with an
  empirically set stiffness and rest angle pi/2 chosen "for a visually realistic wrapping effect" (not physics: our model resolves the wrapping with real
  contact, so adding it would count it twice). Sperl 2022: curling explicitly left out. Mahadevan 2026 (Knitting Multistability): cut jersey curls on all
  four edges, curvature CONCENTRATED AT THE EDGES (rolls), saddle overall.
- SUSPECT FOUND: the loop-spacing limit (+-10 % on neighbouring loop-centre distances, 10 x EA wall, added 2026-12-05). Spencer's +-10 % is the spread of
  BULK fabric dimensions between dry and fully relaxed, not a wall on every loop pair at a cut edge. Every run ends at exactly "largest change 10.0 %":
  the wall is active. It may both hold the edges (the earlier "holds" results) and stop them rolling. Test without it on Kaggle CPU (scratch/kc_sp0).
- KEY EVIDENCE: the ENDLESS tile (tile_sim natural curvature, scripts/cell_cache/tile_kappa_cache.json, our pattern W 1.5875 C 1.1545 mm, set 0.5, E 3700):
  kx +0.18 /mm, ky -0.145 /mm: a SADDLE with roll radii 5.5-7 mm, sides to the back and top/bottom to the face = real jersey, at a realistic size.
  The yarn model therefore produces the right natural curl; the FINITE pieces only show a U-bend of radius ~300 mm. A saddle cannot be taken by a flat
  sheet without stretching, so real fabric puts the curvature into edge rolls (Mahadevan 2026); something in the finite runs blocks that edge layer.
- Kaggle CPU (scratch/kc_bend02, kc_ten0; 8 x 8, set 0.4, 150 rounds, spacing wall ON): bending 0.02 (3.3x) -> sides +1.51 R, top/bottom +0.05/-0.56,
  edges 1.12; tension 0 -> +1.50 / +0.06 / -0.60, edges 1.12; baseline s4c +1.50 / +0.06 / -0.60. NEITHER changes the curl. Tension 0 also holds
  exactly as 10 cN (tension confirmed irrelevant). (An earlier note here blamed the spacing wall: DISPROVED by the next line.)
- Spacing wall OFF (scratch/kc_sp0_run, kc_sp0ten0_run): sides +1.68 / +1.72 R (was +1.50), top +0.03, bottom -0.33, edges 1.22 (was 1.12), no yarn crossings.
  The wall is NOT why the edges do not roll. Cause still unknown; see docs/REVIEW_HANDOVER.md, item 1.
- CAVEAT: the mu 0, bending, tension, spacing and 32 x 32 runs end "failed" (last solve hit its step / iteration limit); only s4c and s4c600 are "settled".
- PATTERN 1 HALF FOLD, sourced defaults (2026-12-09, Kaggle FIRE GPU, webui/results/fold-S000001-k8): all 10 stages done, fold 0.50 reached (the local
  L-BFGS 8 x 8 test had stopped at 0.35 on the 1 % stage-strain guard), largest yarn strain 0.04 %, no yarn crossings, closest axes 0.77 x 2R at the end,
  edge loops +22 % / +17 %, interior +13 %. Front view: four zigzag pleats (the auxetic fold). State "failed" = a final check (not a collapse).
- CURL CAUSE FOUND (2026-12-09 09:45). Curvature now measured with scripts/tools/measure_curvature.py (circle fits to per-loop points, 1/mm, as tile_sim).
  Endless tile (stiff contact) +0.295 / -0.161 /mm; with the soft contact +0.414 / -0.350; soft and in-plane size free +0.321 / -0.276. Cut 8 x 8 pieces: kx
  +0.02..0.04 whatever the friction (0.5 / 0), contact (soft / stiff, k9_stiffmu0 +0.024), solver (L-BFGS / FIRE GPU 300 rounds, k10_g1fire +0.020) or start:
  a piece STARTED ROLLED at the tile's kx 0.295 with no friction UNROLLED back to +0.038 (k10_w1mu0). (A saddle start, k10_w3mu0saddle, pushed yarns through
  each other: invalid.) Cause: the stress-free curvature kb0 is a set of GLOBAL vectors, so a pre-curved yarn that turns over as a rigid body pays bending
  energy ~ EI |kb0|^2 (1 - cos angle); a roll turns the edges by 1-2 rad. relax_job.rotate_kb0 already says so ("only valid for small tilts") and turns kb0 with
  the SHELL during a fold, but nothing turned it when the fabric itself rolls. This fits every earlier result: set 0.2 curls more than 0.4 (smaller kb0),
  the straight yarn (kb0 = 0) rolls and sprays, and bending x3.3, tension, friction, spacing wall and solver barely change it.
  FIX (0ab5102): relax_solver.corotate_kb0, shell_fold --corotate: kb0 is turned every round by the best rotation (Kabsch) of each vertex's 64 nearest
  baseline vertices, i.e. the rest curvature lives in the fabric's own frame, as a rod's lives in its material frame (Bergou et al. 2008). Self-check: a
  rigid rotation of the whole sheet turns kb0 exactly. Tests running on Kaggle: k12_c1mu05, k12_c2mu0, k12_c3warp (8 x 8), k12_g32co (32 x 32, FIRE GPU).
  RESULTS (8 x 8, set 0.4, soft contact, 150 rounds; kx along the courses, ky along the wales, 1/mm):
    tile (natural curl, soft, free size) kx +0.32, ky -0.28 | tile at set 1.0: 0 / 0 (the tile method is sound: no drive when the yarn keeps its loop shape)
    no fix, any setting: kx +0.02..0.04, ky about -0.015 | no fix, started rolled, mu 0 / 0.5: UNROLLS to +0.038 (k10_w1mu0, k10_w2mu05)
    FIX, flat start, mu 0.5 (k12_c1mu05): kx +0.030, ky -0.108 (top/bottom roll to the face), edges +14 %, no crossings
    FIX, flat start, mu 0   (k12_c2mu0):  kx +0.034, ky -0.169 = the tile's natural wale curvature, edges +13 %, no crossings
    FIX, rolled start, mu 0.5 (k12_c3warp): STAYS ROLLED, kx +0.319 = the tile's natural course curvature (radius 3.1 mm), edges +15 %, no crossings
  So with the fix a cut piece curls at the material's own curvature (radii 3-6 mm, the order Hasani's slit test implies) and holds together. The natural
  curl is a saddle, which a small flat piece cannot take whole: it picks one direction (from flat: top/bottom to the face; from a side roll: sides to the
  back). Which one a real square piece picks (Tajiri: side curl) depends on the path; larger pieces can roll different edges different ways (k12_g32co).
  For comparison, the straight yarn + stiff contact 32 x 32 (scratch/j32_B, no fix needed: kb0 = 0) rolls its edge stitches (+0.35 /mm) but its edge loops
  grow +96 %: the edges come apart. DEFAULT: --corotate ON in shell_fold's final relaxation since 3a4a596 (resumed older runs keep the fixed frame).
  Pattern 1 with the fix: webui/results/fold-S000001-k9 on Kaggle GPU (pushed 10:33, about 2.5 h).
- TILE AT TODAY'S VALUES (2026-12-09 08:35, Kaggle CPU, scratch/k9_tnew_run, tile_sim --do curl, Neckar build R 0.164 mm, E 500, bend 0.006, set 0.4; the tile has
  stiff vertex contact and NO friction): natural curvature kx +0.295 /mm (roll radius 3.4 mm), ky -0.161 /mm (6.2 mm): a strong saddle, sides to the back,
  top/bottom to the face, as real jersey. With solid-rod bending (k9_tb1_run, bend 1.0): +0.401 / -0.337 /mm. So TODAY'S YARN VALUES DO DRIVE A REAL ROLL.
  The finite 8 x 8 piece reaches about 0.012 /mm (25 x less). The block is in the finite-piece relaxation, not in the yarn values: friction (stick anchors,
  mu 0.5) and/or the soft contact layer (the tile has neither), or the quasi-static solver not reaching the rolled state. Test pushed for the reviewer:
  scratch/k9_stiffmu0 (finite 8 x 8, stiff contact, mu 0, set 0.4, 150 rounds) = the tile's assumptions on a cut piece.
- Loop-shape test (2026-12-09 00:12, scratch/a_wide30_s4): same wide 32 x 8, set 0.4 + soft, 150 rounds, CPI 30 (C 0.847 mm, W 1.588 mm: loops elongated
  horizontally). Side U-bend halves (+15.3 R -> +8.6 R), top/bottom stay flat (+0.1 / -0.2 R), edges +18 %. So the elongated loop weakens the side curl but does
  NOT switch it to top/bottom in our model. Tajiri get the switch with a straight rest yarn + stiff contact; with a set (wavy) yarn the course-wise bending
  moment that drives top/bottom curl is smaller. Not resolved: either the switch needs more elongation than CPI 30 gives, or our set yarn under-predicts the
  top/bottom curl of wide pieces. Report as a known difference from Tajiri, not as agreement.

### 6.6 How a cut jersey piece MUST curl (literature, 2026-12-09; K: "edges roll, not a cylinder; corners neutral; narrow strips become rope-like")
- DIRECTIONS: top and bottom edges roll from the back to the FACE, the sides from the face to the BACK (Ucar 2000 Part 2, p. 120 and Fig. 2; Tajiri 2024;
  Niu, Dion, Kamien PNAS 2025). The natural curl is therefore a SADDLE (opposite signs), which a sheet cannot take whole (Gaussian curvature costs stretching).
- HOW FAR (Ucar 2000 Part 2, Table 1, 12 dry-relaxed cotton jerseys, 1 m x 1 m on a table, corners cut at 45 deg "because the curling of one edge will
  prevent the curling of the other edges"): top/bottom curling distance 2.3-5.7 cm = 55-114 courses; side 7.2-14.8 cm = 93-193 wales; "not more than 20 cm".
  Side curl reaches further than top/bottom although the loop moment about the course axis is larger, because the fabric is stiffer in that bending.
  The roll stops when its weight (moment of inertia of the rolled mass) balances the loop moments: GRAVITY sets the curling distance on a table.
- SO: a large fabric on a table (>> 20 cm): edges roll inward 5-15 cm, the bulk stays flat under its weight, and at the corners the two curls oppose each
  other (K's observation; Ucar's reason for the 45-deg cut). A piece smaller than the curling distance has nothing holding it flat and rolls up COMPLETELY.
- WIDTH (Guo, Mehta, Grover, Chen, Lynn, Chen 2013, arXiv:1312.3571, saddle-curved elastic strips): critical width Wc ~ 2.5 sqrt(H / kappa). Narrow strips
  (W << Wc) keep both curvatures and twist into a helix (rope-like); wide ones (W >> Wc) have one curvature ~0 "for the most parts (except near the edges)" and,
  when the two natural curvatures have opposite signs (jersey), are BISTABLE: they roll about one axis or the other. Ours: H ~ 0.66 mm (2 yarn diameters),
  kappa ~ 0.3 /mm (tile) -> Wc ~ 3.7 mm, about 2-3 stitches. Near the free edges the shape departs from the bulk in a boundary layer whose width scales with
  sqrt(thickness) (Efrati, Sharon, Kupferman 2009, PRE 80 016602).
- FOR OUR RUNS: every model so far (1.3-5 cm) is far below the curling distance and the model has no gravity or table, so a correct result is a piece that
  rolls up FULLY in one of the two directions (a tube along the courses or along the wales; a strip becomes a rope). The 8 x 8 with the corotation fix does
  this (flat start -> top/bottom roll toward the face, k12_c1mu05 / k12_c2mu0; side-roll start -> stays rolled, k12_c3warp): both are valid bistable states.
  The 32 x 32 from flat (k12_g32co, FIRE GPU, mu 0.5, 300 rounds) stayed flat (kx +0.003, edge stitches +0.033 /mm): WRONG by this standard, still open.
  "Edges only, bulk flat" needs gravity and a table (or pieces >> 20 cm), which the model does not have.
- Yarn weight and a table (2026-12-09, 92efa91, OFF by default): `shell_fold --table face|back` puts the piece on a frictionless table with that side down,
  under the yarn weight from the count (49.2 tex -> 4.8e-7 N per mm of yarn). Per stitch the weight is tiny next to the loop moments, so it can only matter
  for pieces of many centimetres (Ucar's gravity-limited curling distances); not yet run. Test: tests/test_yarn_gravity.py.
- TALL 8 x 16 with the fix (scratch/k13_tall_run, flat start, mu 0.5, 150 rounds): the BOTTOM edge curls toward the face (-6.8 R from the interior plane),
  the bulk stays nearly flat (median ky -0.02 /mm), edges +12 %, no crossings: an edge curl, as K describes, but it stops after about two courses where real
  jersey keeps rolling for dozens. No gravity in the model, so what stops it is friction or the solver. Friction tests pushed: scratch/k15_tallmu036
  (mu 0.36, the measured ring-yarn value, source unverified) and k15_tallmu0 (no friction).
- BENDING RIGIDITY, SOURCED CHECK (Ucar 2000 Part 1, p. 113): measured B of 20 Ne (29.5 tex) cotton knitting yarn = 0.8e-2 gf cm^2 = 7.8e-3 N mm^2 (mean of 10;
  a simple two-support method). Our yarn (Ne 12, 49.2 tex): bend_scale 0.006 x solid rod (E 500 MPa on Peirce's radius, 0.115 N mm^2) = 6.9e-4 N mm^2, i.e.
  11 x LOWER than that measurement although our yarn is coarser. Scaled to 49.2 tex in proportion to the count (free fibres): 1.3e-2 N mm^2 = bend_scale 0.11
  (0.19 if it scaled with tex^2 as a solid rod). The 0.006 (free-fibre bound with a low fibre modulus; Ding's acrylic 0.0032) is therefore probably too low
  for cotton. Test with 0.11 pushed (scratch/k16_b011_8x8; the tall one waits for a Kaggle CPU slot). Default NOT changed yet: it also changes folds and
  stretch tests; K to decide with the results.
- WIDE 32 x 8 strip with the fix (scratch/k13_wide_run, flat start, mu 0.5): across the narrow width the strip curls toward the FACE (ky -0.113 /mm, bottom
  edge -5.6 R), along its length the ends lift to the BACK in a shallow U (sides +13 R): a saddle / "double curl" (Tajiri), the start of a rope. Without the
  fix the same strip only did the U (a_wide_s4). Edges +17 %, no crossings. So the wide piece now shows top/bottom curl, as Tajiri's wide pieces do.
- 2026-12-09 13:10, with the fix (curvatures after removing the piece's rigid turn, measure_curvature):
    tall 8 x 16, mu 0.5: ky -0.020 (bottom edge -6.8 R) | mu 0.36: -0.023 (bottom -7.7 R) | mu 0: -0.066 (bottom -14.2 R, top -7.9 R; edges +23-28 %)
    -> friction limits how far the edge roll runs; the measured yarn-yarn range (0.36-0.5) makes little difference, only no friction does.
    [2026-12-10 09:30: SUSPECT. These runs had GLOBAL friction anchors, which charged sliding friction for a rigid turn of touching yarns, i.e. for
     rolling itself; the mu 0 vs 0.36/0.5 difference may be partly that artefact. Re-test before reporting: see 'FRICTION FINDINGS RE-CHECKED' in 6.8.]
    8 x 8, bend_scale 0.11 (Ucar's measured cotton B scaled to our count), mu 0.5: ky -0.219 /mm (top and bottom roll to the face; the piece also turned
    91 deg as a whole, which is free now), edges +21 / +33 % (some spreading of the corner yarn ends). With 0.006 the same run gave -0.108.
    -> with the measured bending rigidity the curl reaches the tile's natural curvature range from a flat start, with normal friction.
  Fold check with 0.11 pushed: scratch/k17_f4b011 (the f4 half fold of the 8 x 8, which reached 0.35 at 0.006); tall with 0.11: scratch/k16_b011_tall.
- PATTERN 1 WITH THE FIX (webui/results/fold-S000001-k9, Kaggle FIRE GPU): fold 0.50 reached, strain 0.04 %, no crossings, edges +22 / +17 %, interior +13 %:
  the same as without it (k8); vertices differ by median 0.11 mm (95th 0.22, max 0.63 mm). The corotating rest curvature does not change the fold.
- FOLD CHECK with bend 0.11 + fix (scratch/k17_f4b011: the f4 half fold of the 8 x 8 jersey along its shell path): stops at 0.35 like the 0.006 run (stage 8
  strain 2.16 % > 1 % guard; 1.12 % at 0.006), final course curvature +0.377 /mm (0.006: +0.391), no crossings, but edge loops +29 / +34 % (0.006: +16 %).
  Stiffer bending opens the edge loops more (the solid rod unravelled at +79 %, yarn_defaults note); 0.11 is in between.
- TALL 8 x 16 with bend 0.11 + fix, mu 0.5 (scratch/k16_b011_tall_run): top and bottom both curl toward the face, the bottom ROLLS over about 6 courses
  (-24.5 R from the interior plane, about 4 mm; top -7.7 R), whole-piece ky -0.126 /mm (0.006: -0.020), edges +13 / +18 %, no crossings.
  SUMMARY for bend_scale: the measured cotton yarn rigidity (0.11) gives edge rolls that run inward from a flat start with normal friction, in the
  directions the literature gives; 0.006 curls only the last ~2 courses. The fold pipeline still works with 0.11 (k17_f4b011), edge loops open a little more.
  Default still 0.006: changing it also changes folds and stretch tests (Pattern 1 at 0.11 not run: GPU budget). K to decide.
- DEFAULT CHANGED (2026-12-09 14:10, K's decision): bend_scale 0.006 -> 0.11 (yarn_defaults.STANDARD; Ucar 2000 measured cotton yarn, scaled to the count).
  shell_fold --resume now also compares bend_scale, so an older run is not silently continued at the new value (pass --bend-scale 0.006 to resume it).
  The web page reads the defaults at start-up: restart the web service to see 0.11 there. Pattern 1 at 0.11: not run yet (GPU budget).

### 6.7 Yarn length migration (K 2026-12-09: "yarn must not be concretely fixed; loops supply yarn where it is needed; keep the loop shape")
- LITERATURE (PDFs in Auxetic Work\claude): Poincloux, Adda-Bedia, Lechenault 2018 PRX 8 021075 (arXiv:1801.08355): a knit's shape and elasticity follow from
  yarn bending + CONSERVATION OF THE TOTAL YARN LENGTH + fixed stitch topology; "the yarn is not attached to these topological units and is allowed to slide
  from one stitch to another". Poincloux et al. 2018 PRL 121 058002 (arXiv:1803.00815): under load the yarn slides at the crossings in stick-slip events
  (friction), smaller than a stitch; "the connectivity of the network is locked". Munden 1959 (via citing works): in relaxation the loop length stays about
  constant and the dimensions follow from it; yarn moves between loops under load (and by "robbing back" during knitting, Spencer).
- IN THE CODE, three routes: (1) fold stages: rest lengths follow the shell strain map (stage_factors; K's strain-map rule, 2026-12-05: shortened where
  compressed, lengthened where stretched); (2) every final round: capstan slip moves rest length toward the higher tension (relax_state.migrate, Shiryaev
  2018) - nearly inert in a free piece because tensions equalise; (3) material sliding: the yarn's own points slide through the crossings (vertices move
  along the yarn), limited by stick friction and contact.
- MEASURED (scripts/tools/measure_migration.py: crossings with each neighbouring course, built resampled to the relaxed resolution, matched in order):
  s4c600 (0.006, no fix): yarn slid through a crossing median 0.17 mm, 95th 0.64, max 0.88; yarn between neighbouring crossings changed median 13 %, 95th 62 %.
  k12_c1mu05 (fix): 0.30 / 0.74 / 0.82 mm, 18 % / 64 %. k16_b011_tall (fix, 0.11): 0.24 / 0.79 / 0.97 mm, 18 % / 56 %. Course length -0.37 % = exactly the
  10 cN knitting-tension shortening released. Crossing counts per course pair unchanged in almost all pairs: the interlooping holds.
  -> the yarn is NOT fixed: it slides 1-2 R through crossings and loops trade length, with the topology kept. Upper bounds: the contact point can also move
  along a long contact without sliding.
- WHAT STOPS RELAXATION SHORT OF THE PHYSICAL LIMITS: the fold's stage-strain guard (--stage-strain-max 0.01: undo a stage above 1 % yarn strain and stop;
  the code calls it UNSOURCED, "K to choose"; the cotton recovery table puts the elastic limit near 1 %) and the +-10 % loop-spacing wall (unsourced).
  The physical alternative: strain allowed up to breaking (7 %), with a permanent set above the elastic limit (--yield-strain 0.01, existing). Test queued
  (scratch/k21_f4yield, the f4 half fold at bend 0.11 with --stage-strain-max 0.07 --yield-strain 0.01).
- SPACING WALL at bend 0.11 (scratch/k19_b011sp0_run, 8 x 8, fix, mu 0.5, wall OFF): curls BOTH ways (kx +0.291 sides to the back, ky -0.124 top/bottom to the
  face: the four-edge saddle) but edge loops +77 % (interior +22 %), top-course yarn ends splay: the loop shape at the edges is damaged (the solid rod
  unravelled at +79 %). With the wall ON (k16_b011_8x8) loops hold (+21/+33 %) and one direction dominates. So at 0.11 the unsourced wall is what keeps the
  edge loops; real fabric keeps them by mechanisms the model lacks or underplays (fibre cohesion/hairiness, yarn flattening at crossings). OPEN, K to decide.
- FOLD TO THE PHYSICAL LIMIT (scratch/k21_f4yield_run: f4 half fold, bend 0.11, fix, guard at 7 % = breaking, yield 1 %): reaches fold 0.50 (was 0.35 with
  the 1 % guard), stage yarn strain up to 5.2 % (< 7 %), no crossings, edges +23 / +24 %, yarn slid median 0.48 mm through crossings. BUT the yield also acted
  on BENDING (solid-rod surface strain R x d-kappa, tens of % in loops): "plastic: strain beyond yield 23 %", i.e. it set nearly every loop's curvature
  (capped at 7 %). A spun yarn bends with its fibres sliding (its bending set is the yarn set); so now --no-yield-bending (axial yield only, ef61a92).
  The axial set also MOVES rest length along each course from slack to stretched segments, total kept (relax_solver.permanent): this is yarn length
  migration driven by the tension/compression sites, as K describes; it is OFF in default runs (yield 0). Test with axial-only yield: scratch/k22_f4yax.
- TABLE, tall 8 x 16, bend 0.11, fix, NO macro modes (scratch/k20_tblface_run, k20_tblback_run): face down -> nearly flat (sides +1.7 R toward the back,
  top/bottom blocked by the table); back down -> bottom -8 R toward the face (free), sides +0.8 R (blocked). Both curl far less than the same piece with the
  macro modes and no table (k16_b011_tall: bottom -24.5 R): without the large-scale bending modes the solver crawls on the slow curl mode, so these do not
  test the table. Gravity is negligible at 1-2 cm, as estimated. Re-run with --macro: scratch/k23_tbmface, k23_tbmback.
- WHY ONE SIDE CURLS (K 2026-12-09: "it must curl all sides: top and bottom the same way, left and right the other way"): the natural curl is a saddle, and
  a saddle needs in-plane strain (Gaussian curvature; Guo 2013, Efrati 2009). Real knit is very compliant in-plane, so a real piece curls on all four
  edges (Mahadevan 2026 5 x 20 cm samples). The +-10 % loop-spacing wall makes the model's lattice stiff in-plane, which pushes it to ONE roll direction
  (bistable cylinder): with the wall the 8 x 8 / tall pieces roll one way; without it (k19_b011sp0) the 8 x 8 curls both ways (kx +0.29, ky -0.12) at once.
  But without it the edge loops open +77 % at bend 0.11: the model lacks a physical mechanism that holds cut-edge loops (candidates: friction with the
  real normal forces at flattened crossings, fibre cohesion/hairiness at the cut ends). The wall is a stand-in for it. Decision for K / the review.
- DEFAULTS CHANGED (2026-12-09 16:00, K: "relaxation should occur until physical properties such as strain and strength allow", "yarn must not be fixed"):
  shell_fold --stage-strain-max 0.01 -> 0.07 (the breaking strain), --yield-strain 0 -> 0.01 (yarn_defaults.YIELD_STRAIN, cotton elastic limit, secondary
  source), axial only (--yield-bending off). So a fold continues until the yarn nears its breaking strain, and yarn stretched past its elastic limit takes
  a permanent set that moves rest length from slack to stretched segments along the course (migration). Checked on the f4 half fold (k21/k22): fold 0.50
  (was 0.35), stage strains up to 5.2 %, end strain 0.075 %, no crossings. Pattern 1's stage strains are 0.04 %, so these limits do not act there.
  Resuming a run started with the old values now refuses unless they are passed (both are in the resume check).
- TABLE + MACRO, back down (scratch/k23_tbmback_run; tall 8 x 16, bend 0.11, corotate, --macro, --table back; Kaggle CPU, fetched 2026-12-09 17:00):
  the same as without a table (k16_b011_tall_run): bottom -23.1 R (k16 -24.5), top -7.3 R (-7.7), sides -1.5 R (-1.4), all toward the FACE, i.e. away
  from the table; measure_curvature ky -0.119 /mm (k16 -0.126), kx 0.000; edge columns 1.12 / 1.12 vs interior 1.09 (wall on); yarn slid median 0.17 mm
  (95th 0.76), course length -0.36 %. No table penetration (axis z max 0.57 mm on the table side). NOT converged: the last solve stopped at its iteration
  limit. Reading: a table under the back does not block rolls toward the face, and the weight is negligible at this size (as estimated): the table
  changes nothing here. Still one-sided (wall on). k23_tbmface (face down: rolls INTO the table) still running at 17:00.

### 6.8 Night of 2026-12-09/10 (temporary instance; details and run folders in docs/WORKLOG_TEMP_INSTANCE.md, literature notes in docs/research/)
- MEASUREMENT TOOLS: measure_curvature now fits circles with Taubin's algebraic fit (no circle/parabola switch) and prints IQRs; measure_curl
  removes the piece's rigid turn first. Earlier curl numbers of turned pieces were wrong: k16_b011_8x8 read top +27.85 / bottom -14.88 R
  (old), -7.82 / -7.99 R (rigid turn of 91 deg removed): both edges roll toward the face. Tall ky -0.126 -> -0.105 (old parabola branch).
- TABLE, face down (scratch/k23_tbmface_run, tall 8 x 16, bend 0.11): the top/bottom roll toward the face goes into the table and is blocked
  (ky +0.005 vs -0.126 without a table); the sides curl toward the back, away from the table (kx +0.059). The table side decides which curl a
  small piece shows; the weight itself is negligible at this size. Ucar 2000 Part 2 clamped the side edges when measuring top/bottom curl
  (docs/research/R2_table.md). No sourced friction coefficient for cotton knit on a table was found: the table stays frictionless.
- 32 x 32 L-BFGS + macro (k14 bend 0.006, k18 bend 0.11; not converged): the bulk stays flat (ky -0.003 / -0.020), only the bottom edge rolls
  toward the face (-7.5 R / -29 R, i.e. ~1.2 / ~4.8 mm). Large pieces do NOT roll up fully in the model.
- WHAT HOLDS A CUT EDGE (wall OFF, 8 x 8, bend 0.11; reference k19: edges +77 %, interior +22 %): mu 1.0 still +60 % (friction is not the
  lever: Faulconnier et al. 2026, laddering, show a free loop is pinned by B kappa_bar^2 of its natural curvature, "not due to fibre-fibre
  friction"); uniform set 0.7 +7 % but weak curl; no soft layer +16 % weak curl; SPLIT SET (in-plane loop curvature set 0.95, out-of-plane
  crimp 0.4, shell_fold --ref-inplane): edges +16 %, interior +10 %, strong top/bottom roll toward the face (ky -0.315 /mm, top -11 R,
  bottom -10.6 R) but almost no side curl (kx +0.03); the reverse split (in 0.4, out 0.95) holds (+5 %) and does not curl. So the elastic
  out-of-plane part of the loop curvature drives the curl, and a set in-plane loop shape holds the edge. Which part of the real yarn's
  curvature is set more is an inference (no measurement found). The four-edge saddle with intact loops is NOT yet reproduced.
- LOCKED-IN TENSION (Mahadevan et al. 2026, implemented as shell_fold --lock-wale-cN / --lock-course-cN): with the sourced tensions (legs
  12 cN from Spencer p. 279, heads 10 cN) the curl is unchanged (ky -0.254 vs control -0.257) and ~3 % of the prestrain is kept; even a
  5.6 % leg prestrain (diagnostic) is released (0.3 % kept) and changes ky by -0.04 /mm. In the model the interlocked loops do not keep a
  locked tension: it relaxes by loop-shape change (Spencer p. 279: relaxation changes loop shape, not loop length). Mahadevan's yarn was
  elastomeric and stretched ~105 % on the machine; cotton is knitted at ~0.4 %. The mechanism is real for their yarn, negligible for ours.
- CAPSTAN SLIP: the rest-length transfer of relax_state.migrate double-counted the slip the solver's friction already allows; shell_fold
  now runs without it (--capstan-slip restores it).
- TWO STABLE ROLLS (2026-12-10, Kaggle CPU, 8 x 8 and 8 x 16, wall off, bend 0.11, all unconverged at the iteration limit, 0 crossings):
  with the split set 0.95 a FLAT start ends in the top/bottom roll (ky -0.315 /mm), while a start bent about the other axis (warp kx +0.3)
  keeps the side roll (kx +0.281 /mm, as k19's +0.29) with the edge loops held (+23 % against k19's +77 %). The same piece therefore has two
  stable one-axis rolls, which is the bistability of saddle-curved strips (Guo et al. 2013) and Ucar 2000's corner observation (one edge's curl
  prevents the other's). The four-edge saddle of k19 was most likely a symptom of its opening edge loops, not an equilibrium of an intact
  piece (inference from unconverged runs). An in-plane set of 0.7 shares the curl between both axes (kx +0.06, ky -0.24) with edges +25 %.
  The tall 8 x 16 repeats this: uniform set 0.4 without the wall opens the side edges (+69 %) and rolls the sides; split 0.95 / 0.7 holds them
  (+11 / +17 %) and rolls the bottom edge toward the face (~3 mm). Rolls are still ~2-3 courses long against 55-114 on a table (Ucar 2000).
  Energy (round 150): side roll 0.333 vs top/bottom roll 0.376 (built units): the side roll is ~11 % lower, but a flat start ends in the
  top/bottom roll: a metastable, friction-held state (Crassous et al. 2024), as caveat 3 said for the uniform set.
  CORRECTED BY k30 (2026-12-10 06:20; scratch/k_m0_run, k_m0w_run, k_l400_run; same piece and set): with NO friction, the flat start and the
  side-roll start end in the SAME state, a saddle curling all four edges (kx +0.11..0.12, ky -0.19..-0.20 /mm; top/bottom to the face, sides to
  the back, as Spencer p. 62 describes for cut jersey), E 0.337-0.339; with friction 0.5 the flat start stays in the top/bottom roll for 312 rounds
  (E 0.375). So BOTH one-axis rolls are friction-held rest states (Crassous et al. 2024), and the frictionless equilibrium is the saddle. The
  sentence above about k19's saddle being only a symptom of opening loops is therefore NOT supported: an intact piece also takes a saddle when
  friction does not hold it. Still unconverged, one 8 x 8 piece, split set (which is NOT the default: K 2026-12-10 keeps the sourced softness).
  CAUTION (2026-12-10 09:00): until then the contact friction kept its stick anchors as GLOBAL vectors, so yarns that turn together rigidly (a rolling
  edge) were charged sliding friction (a 0.3 rad rigid turn: 0.0083 of the full sliding work 0.0086; tests/test_friction_frame.py). Fixed (anchors in the
  fabric frame). Every earlier friction result, including "friction holds the one-axis rolls" and "friction limits how far the roll runs", carries this
  artefact and must be re-tested before it is reported.
  POLICY (K 2026-12-10): the model must not carry features real fabric lacks. The loop-spacing wall is now OFF by default (it was binding, so it
  had set the loop shape); spacing is reported against Munden's 10 % band (Spencer p. 281) without a force. Uniform set 0.4 without the wall
  opens cut edge loops (+60-77 %); no source measures this for cut cotton jersey (Spencer pp. 61-62: cut plain edges unrove and fray), so it is
  reported as a model prediction without a measured target.
- FRICTION FINDINGS RE-CHECKED (2026-12-10 09:30) after the anchor artefact (contact friction charged sliding work for a rigid turn of touching yarns;
  fixed: anchors in the fabric frame). The artefact only ADDS friction work, and only for rigid turning of contact pairs, so:
  (a) "friction does not hold a cut edge" (k25 sp0mu1: mu 1.0 still +60 % edge loops; k12 mu 0 vs 0.5 +13 vs +14 %): STANDS. Removing a spurious
      resistance can only lower what friction holds; the conclusion is on the conservative side.
  (b) "friction limits how far the edge roll runs" / "mu 0 rolls further" (12-09, k15 tall: ky -0.066 at mu 0 vs -0.020 at 0.5): SUSPECT. Rolling
      is a rigid turn of contact pairs, exactly what the artefact charged. Needs pair P1 below.
      RE-TESTED 2026-12-10 (k36, pair P1 at the new defaults, fabric-frame anchors): mu 0.5 ky -0.036 vs mu 0 ky -0.073, kx +0.220 vs +0.239: friction
      still shortens the top/bottom roll (about half) and barely changes the side curl; it keeps the interior loop shape (6.6 vs 13.2 %).
  (c) "the one-axis rolls are friction-held" (k30: mu 0 -> four-edge saddle from both starts; mu 0.5 -> stays in the top/bottom roll): SUSPECT
      for the same reason (leaving a roll turns whole regions). The mu 0 part (saddle) is unaffected (no friction). Needs pair P2.
      RE-TESTED 2026-12-10 (k37, pair P2, fabric-frame anchors): STANDS. mu 0.5: ky -0.261 /mm, E 0.371 (top/bottom roll kept); mu 0: saddle, E 0.342.
  Proposed controlled pairs (NOT pushed; K to approve), each mu 0 vs mu 0.5, current code (fabric-frame anchors), everything else equal, Kaggle CPU:
    P1 (current defaults): 8 x 8 from scratch/s4, flat start: --fold-to 0.02 --outer 150 --settle-rounds 150 --macro --contact-outer auto --ne 12.0
       --corotate, with --mu 0 and with --mu 0.5 (set 0.4 uniform, bend 0.06, wall off, capstan off by default). Answers (b) for the model as it now is.
    P2 (k30 settings): the same + --ref-inplane 0.95 --bend-scale 0.11, flat start, --mu 0 and --mu 0.5. Answers (c) as it was stated.
  Runs in flight (k33, k34, k35, pushed 07:33-07:58) used the GLOBAL anchors: compare them only with each other; nothing about the new defaults is
  decided from their mu > 0 results without this note.
- FRICTION WITH THE CORRECTED ANCHORS, pair P1 (2026-12-10, k36, commit f0dcdee; 8 x 8 at the new defaults, flat start, 150 rounds, unconverged):
  mu 0.5: kx +0.220 / ky -0.036 /mm, interior wale / course spacing 6.6 / 0.3 %, edge p95 67.3 %; mu 0: +0.239 / -0.073, 13.2 / 5.3 %, edge 68.1 %;
  0 crossings. Friction keeps the INTERIOR loop shape within Munden's band (13.2 % without it); it does not hold the cut edges (67 vs 68 %); the side
  curl is about the same with and without friction. The default model therefore fails the edge check on a small cut piece.
- BEND TRIO WITH THE CORRECTED FRICTION (2026-12-10, k38/k39, 8 x 8, new defaults, mu 0.5, unconverged, 0 crossings): free curl kx +0.09 / +0.22 / +0.26
  /mm at bend 0.02 / 0.06 / 0.12, edge p95 40 / 67 / 75 %; full shell folds: 0.02 stopped at 0.70 of the path by the stage guard (yarn strain would pass
  7 %), 0.06 and 0.12 reached 1.00; edge p95 40 / 43 / 84 %. No bend value in the range passes the edge check at the uniform set; the bend value rests on
  the measured bending, not on edges or curl (frozen at 0.06 by K pending review).
- KNITTED EDGES HOLD THE PIECE (2026-12-10, k41, code of 1875521; 8 x 8 at the new defaults = k36's settings with shell_fold --edges knitted,
  flat start, 150 rounds, unconverged: energy -0.2 % over the last 50 rounds, 0 crossings, largest yarn strain 0.04 %). Reason for the test: K's
  Batch A samples were knitted on a flat machine (Longxing LXU, 14 gauge), so their edges are a selvedge at the sides and cast-on / bind-off rows,
  not cut yarn ends (Spencer pp. 61-62; Cirio et al. 2015 and Tajiri et al. 2024 model the same boundary). The ties are tension-only yarn links
  (relax_solver.knit_edges; selvedge length pi/2 x the course-end distance is a geometric assumption).
     edges     mu    interior wale / course   edge p95   curl kx / ky (/mm)   checks
     cut       0.5   6.6 / 0.3 %              67.3 %     +0.220 / -0.036      FAIL edge                    (k36)
     cut       0     13.2 / 5.3 %             68.1 %     +0.239 / -0.073      FAIL interior wale, edge     (k36)
     knitted   0.5   5.5 / 1.2 %              8.5 %      -0.032 / -0.267      PASS (all physical checks)   (k41)
     knitted   0     9.4 / 7.6 %              37.8 %     -0.026 / -0.450      FAIL edge                    (k41)
  READING: the edge loops open on a CUT piece because the yarn ends are free (they unrove, as Spencer says a cut plain edge does unless secured);
  with the sample's real boundary AND yarn friction the default model (uniform set 0.4, bend 0.06, no wall, no split set) keeps every loop within
  the checks. Friction is needed as well: without it the knitted piece still opens at the edges (37.8 %). With knitted edges the piece rolls about
  one axis, the top and bottom edges toward the face (ky -0.267 /mm, the direction real jersey rolls them); the side curl toward the back that a
  cut jersey piece shows (Ucar 2000: sides 93-193 wales on a table) nearly vanishes here (kx -0.03). Whether a selvedge suppresses side curl is
  NOT sourced: an open point, not a validation. One small piece, unconverged; the split set is not needed to hold it.
- BENDING FRICTION CALIBRATION (2026-12-10, k40): on a model of Assefa's 16-tex jersey with crossing friction mu 0.5 the crossing friction alone gives
  2HB 0.0001 gf cm/cm against the measured course 0.022; the fibres' couple would have to be M_c ~ 8e-4 N mm (extrapolated; eps sensitivity 20 %),
  ~11 x the yarn's elastic moment at 0.1 /mm. Because the model's crossings are barely pressed (soft contact at the free radius), that value would carry
  the missing crossing friction too: an UPPER BOUND, not adopted; bending friction stays opt-in. Open: the real contact pressure at crossings.
- FABRIC BENDING CHECK AND bend_scale 0.06 (2026-12-10 07:40). Target: Assefa & Govindan 2024 (IJFTR 49, 63-71), 100 % cotton single jersey,
  16 tex, twist factor 3.2-4.4, KES-FB2 pure bending: B course 0.02, wale 0.03 gf cm^2/cm at twist factor 3.2 (Fig. 3, read off the graph).
  Model: the same fabric built with our generator (Ne 36.9, TPI 19.4, CPC 14.5 x WPC 11.2 with the ratio 1.3 assumed; yarn per stitch 3.31 mm vs
  measured 3.36 mm), endless tile, virtual KES (tile_sim --do kes: slope of moment per width between 0.05 and 0.15 /mm, both signs). Without a
  set the model gives B = 0.41 x bend_scale gf cm^2/cm (linear to 1 % over 0.03-0.11), so the measured fabric needs bend 0.05-0.07; the yarn-level
  route (Ucar's two-support value / 1.6, Alshukur & Macintyre 2020) gives 0.07. Default changed 0.11 -> 0.06: 0.11 included frictional bending,
  which the model does not have. With set 0.4 the flat tile is an energy maximum in course bending (negative KES slope), unlike the real fabric;
  the model's curl moment there (0.003-0.024 gf cm/cm) is of the size of the real fabric's bending friction (HB 0.011-0.045 gf cm/cm), so
  friction between the fibres of the yarn is a plausible real mechanism that keeps a real jersey's bulk flat (inference; not built).
  Limits: one fabric, KES direction labels not stated in the paper, only the course-bending mode of the tile is valid (the wale mode has no yarn
  across its boundary), frictionless tile.

### 6.9 K's target pipeline and the Pattern 1 strip (2026-12-10 evening - 2026-12-11; details in docs/WORKLOG_TEMP_INSTANCE.md)
- TARGET (K 2026-12-10, task 77): from matrix + yarn count + CPI + WPI, ONE finite CUT fabric (no endless repeat), behaving like the real fabric
  with the shell as a guide; the cut sides unravel about ONE loop length (K's visual estimate on the real cut Pattern 1 sample); strain map and
  yarn-migration map; Poisson's ratio, longitudinal and transverse strain from zero force to the first yarn break (three graphs); every input from
  cotton ring-spun yarn papers or marked UNSOURCED (docs/PARAMETER_TABLE.md).
- YARN (K, final): one ring-spun single yarn, Ne 10 (59.0 tex), twist multiplier 3.2 (Assefa & Govindan 2024) -> 10.1 TPI, Neckar free radius
  0.182 mm (packing 0.373), bend share 0.06. The Z/S choice was added, then REMOVED (2026-12-11, K) because the model has no twist drive
  (Hasani et al. 2014 measured more curl with Z than S: a documented gap, task 65).
- UNRAVEL MEASURE (scripts/tools/measure_unravel.py): at each course end, the free tail = arc length from the yarn end to the last point still
  held by another course, minus the built tail, in loop lengths (course yarn length / wales). Two rules: LOOSE (held = touches any course within
  1.1 x 2R) and STRICT (held only at a contact between material points that already touched in the built fabric, i.e. a persistent
  interlooping). Since 2026-12-11 every fold records both in fold_summary.json; the older edge-spacing check (p95 <= 25 %, UNSOURCED) is reported
  but no longer fails a run.
  Cut 8 x 8 jersey (k36, mu 0.5), medians after the 2026-12-11 sampling fix: loose 0.43 / strict 0.50 loop lengths, max 0.66 / 1.02 (mu 0: 0.30 /
  0.62, max 0.58 / 1.69); before the fix 0.45 / 0.52.
- YARN MIGRATION MEASURE (scripts/tools/measure_migration.py): the yarn is nearly inextensible (strain ~0.05 %), so arc length is a material
  coordinate. Each crossing of the BUILT fabric is followed to the relaxed fabric (still a contact within half a crossing spacing on both courses);
  the shift of its arc position is yarn that slid through it (Poincloux et al. 2018), and the yarn in a loop = the relaxed arc between its two
  carried boundaries. Folding makes and breaks contacts, so crossings are followed one by one, not matched in order (in order, only 2 of 95
  course pairs of the strip could be matched; tracked: 94 of 94).
- FIRE vs L-BFGS (parity test): not a FIRE defect. The rest curvature turns with the fabric only BETWEEN solves (lagged corotation); FIRE
  converges inside a solve and moves further, so the re-turn raises its elastic energy (~+0.02 per round on a 4 x 4 piece), while L-BFGS, capped
  each round, moves less. K to choose the remedy before GPU runs.
- PATTERN 1 STRIP (finished 2026-12-11; webui/results/fold-P1strip-48x20-s2): 48 courses x 20 wales (three repeats of the 16 x 20 S000001 matrix
  along the wales; length / width ~1.75, close to the measured marker region ~1.6), Ne 10, CPI / WPI 22 / 16 (shell2 S000001 values; the real
  sample's are not recorded), cut edges, set 0.4, bend 0.06, mu 0.5, L-BFGS on Kaggle CPU in two sessions (~15 h).
  Fold: reached 0.80 of the shell path (stage 9 would have strained a yarn to 7.31 % > the 7 % breaking strain, so it was undone); at stages
  7-8 the yarn lagged the shell (rms 0.9-1.4 R). Settle 150 rounds: energy 21.85 -> 20.62 (stopped falling; not a strict minimum).
  Checks: 0 yarn pass-throughs; largest yarn strain 0.052 % (knitting tension strain 0.31 %); interior spacing change wale 9.7 %, course 3.3 %
  (inside Munden's 10 % band, Spencer p. 281, plain wool: a yardstick).
  Unravel at the cut sides (loop length 6.21 mm; CORRECTED 2026-12-11 after a review found a sampling bias at the finish end, see below): STRICT
  median 0.03, mean 0.16, 90th percentile 0.52, max 0.90 loop lengths; LOOSE median -0.03, max 0.53. So the strip's sides unravel LESS than K's
  ~1 loop (most courses hardly at all, the worst about 0.9). The 8 x 8 cut pieces are barely affected by the fix (mu 0.5: strict median 0.50, max 1.02;
  mu 0: 0.62, 1.69). Not tuned toward K's value.
  MEASUREMENT FIX: the built axis file is sampled ~7 x finer than the relaxed one and a coarse polyline is ~1 % shorter on the loops, so arc positions
  drifted apart along a 124 mm course and the strict rule lost the built contacts near the finish end (finish-end median 0.72 vs start 0.03). The
  built courses are now resampled to the relaxed resolution (as the migration tool already did); a test with the same yarn sampled fine and coarse
  now gives zero (the old code gave 40-63 mm false tails).
  Migration: 909 of 960 loops valued; yarn per loop vs built |change| median 4.6 %, 5th / 95th percentile -12.1 / +10.8 %, range -24..+20 %;
  slide through a crossing median 0.26 mm (1.4 R), max 1.55 mm; course length -0.30 %. Neighbouring wales alternately gain and lose yarn,
  strongest at the knit / purl block borders and the cut sides (picture docs/img/P1strip_maps.png). The flat 8 x 8 cut piece gives a similar
  size (|change| median 4.2 %).
- STRETCH TO BREAK (wale, the measured direction): running on Kaggle CPU from 2026-12-11 12:23 (webui/results/stretch-P1strip-w1); grips one
  stitch row at each end, markers at 1/4 and 3/4 of the gauge, width between them (as the tape marks of data/pattern1_npr); a segment breaks at
  7 %. Measured Pattern 1 (one hand stretch, wale): nu -0.69 at 0.21 strain, about -0.4 to -0.6 over 0.3-1.4.
- STRETCH MEASUREMENT FIX (2026-12-11, review): the longitudinal strain between the "markers" was the grip strain (bands fixed in space); now the
  marker and width points are chosen once at step 0 and followed, as tape marks are. On an earlier 8 x 8 wale run the true marker strain was
  ~0.65 x the grip strain, so earlier model Poisson's ratios were too small in magnitude by ~1.5 x. The grip force now includes contact friction
  and is the mean of both grips (their difference recorded as a check of equilibrium).
- STRETCH TEST SET-UP CORRECTED (2026-12-11): (1) clamps are the fabric's END ROWS in material (built) coordinates; before, on the folded strip they held
  two end tips (39 points each), so the first stretch runs (w1, w2) are not valid; (2) the tape-mark strains come from a tape rectangle of stitches clear of
  clamps and cut sides, seen from above as the camera; (3) the yarn breaks at its measured LOAD: Ne 10 carded cotton ring yarn 10.69 cN/tex (Nagarajan &
  Ramachandran 2018, Table 6) x 0.804 for the knitting twist factor 3.2 (Assefa & Govindan 2024, Table 1) = 8.60 cN/tex = 5.08 N at 7 %, i.e. an axial
  modulus of 1122 MPa on the Peirce section with the bending stiffness unchanged; the earlier E 500 MPa (from Xiong's 3-4 cN/tex yarns) broke it at 2.3 N,
  which would have put the fabric force at break ~2.2 x too low; (4) the force is tared at step 0 and the last graph point is the state at the first yarn
  break (interpolated to the breaking strain); where that break happens is recorded.
- LIMITS: one strip, unconverged runs (snapshots), CPI/WPI of the real sample unknown, breaking strain extrapolated from 36.9 tex to 59 tex,
  stage 9 of the fold not reached, tubes drawn at constant radius.
- ONE YARN STIFFNESS (2026-12-11 evening, K: "both should have the same stiffness because both are technically the same thing, match it to 1122 MPa"): the
  standard yarn modulus of every run (fold, Simulate page, tile, stretch test) is now E = 1122.5 MPa on the Peirce section (yarn_defaults.axial_modulus():
  breaking load 8.60 cN/tex / (section x 7 %); the same for every count because the Peirce section is proportional to tex). The bending share follows
  (0.06 -> 0.0267) so the bending stiffness EI is unchanged; the contact stiffness (30 x EA/R) rises with EA. CHECK made first: the folded strip and an 8 x 8
  jersey re-settled 20 rounds at 1122 MPa (the stretch tests' step 0) against their folds at 500 MPa: 0 of 3718 / 234 yarn crossings lost, yarn points moved
  median 0.08 / 0.03 R (max 0.57 / 0.52 R), piece size unchanged to 0.03 mm, yarn per course unchanged to 0.008 %: the stiffness does not change the
  looping (the loop shape is set by bending and contact; the yarn in the fold stretches only 0.05 %). Runs made before keep their own E on resume.
  ASSUMPTION: a straight load-elongation line to the break (the modulus is a secant value; real cotton yarn curves are not straight).

### 6.10 Benchmarks, pull direction and the FIRE solver (2026-12-12; details in docs/WORKLOG_TEMP_INSTANCE.md)
- WALE STRETCH OF THE PATTERN 1 STRIP (w4, first valid run with material clamps; webui/results/stretch-P1strip-w4-s1; Kaggle CPU, 11.5 h, no yarn
  break yet): at grip strain 2.34 the tape length is +216 %, the plan width -16.1 %, the height range 15.48 -> 9.23 mm (the fold opens), force 25.5 N,
  largest yarn strain 5.17 % (break at 7 %). Poisson's ratio from the tape rectangle +0.02 at the start, +0.06 at 1.5 N, +0.074 at the end: pulled
  along the WALES the model strip narrows while it unfolds, i.e. it is NOT auxetic in that direction. A load drop 25.4 -> 20.1 N at grip 2.20-2.25 with
  no yarn break is a rearrangement AT THE CLAMPS: between grip 2.20 and 2.21 the stored energy FELL (96.45 -> 92.76) while the grip moved on, so the
  2.20 state was jammed, not at equilibrium; of the 200 points that moved most beyond a uniform stretch, 120 are in courses 0-1 and 49 in courses 45-47 (the
  clamped end rows), and the largest yarn strain fell 4.21 -> 4.01 %. This is a grip effect (as slippage in a tensile jaw), not fabric behaviour. No step
  of w4 converged (every step ends at its round cap; the two grip forces differ by 15-25 %): the curve is a sequence of snapshots. The resume to the
  first break (w4b) runs on Kaggle CPU.
- LITERATURE ON THE PULL DIRECTION (read in full): Hu, Wang & Liu 2011 (Text. Res. J. 81(14); face / reverse loops in rectangle blocks with a brick
  offset = the family of Pattern 1; lambswool) state that "the auxetic effect of the fabric was only found in one fabric principal direction" and show
  only the COURSE pull (Fig. 2d: nu from 0 to a minimum of about -0.13 at about 120 % strain, back to 0 at about 240 %; graph estimate). Liu, Hu, Lam &
  Liu 2010 (Text. Res. J.; Miura zigzag knit / purl; wool 2/28 Nm) extended along the course direction "since the fabric only exhibited NPR in this
  direction" (p. 860); Fig. 6 (p. 862): C12-W12 measured -0.50 at strain 0.33 falling to -0.27 at 2.33 and -0.25 at 2.67 (extracted from the PDF vector graphics, 2026-12-12; an earlier eye reading "-0.33 at 2.4" was wrong); C12-W6 -0.20 -> -0.04; C6-W12 -0.015 -> -0.004.
  So the model's non-auxetic WALE result agrees with both papers. The course pull of the same strip (c1) runs on Kaggle CPU.
- BENCHMARKS (K 2026-12-12): K's own Pattern 1 hand-stretch measurement (data/pattern1_npr) is dropped as a target ("incredibly crude"); published
  tested results are used instead, as a COMPARABLE EXAMPLE only: the yarn stays cotton ring-spun Ne 10 and the papers' wool / acrylic constants are
  never adopted. Every comparison must state the yarn difference. Auxetic benchmark: Liu 2010 C12-W12 (unit cell decoded from the paper's figure:
  24 x 24, each course 12 reverse + 12 face loops, shifted one wale per course), tiled 2 x 2 = 48 x 48, fold running on Kaggle CPU
  (webui/results/fold-LiuC12W12-48x48-c1, about 3 sessions), then a course pull. Cotton force-strain benchmarks: du Pasquier et al. 2025 (cotton 20/2,
  jersey / garter / rib / seed, FE validated mainly by equibiaxial cruciform tests) and Singal et al. 2023 (Pearl cotton 3/2, machine knit); their sample data:
  docs/research/benchmark_cotton.md. FINDING: neither paper states the yarn count in tex / Ne or the courses and wales per length separately, so a
  cotton sample cannot be rebuilt without UNSOURCED inputs. Singal's measured cotton stockinette: tensile stiffness 0.122 (x, course) and 0.545 (y, wale)
  N/mm of clamp width, Poisson's ratio 0.420 +- 0.003 (pull along x) and 0.412 +- 0.020 (pull along y) (Supp. Table 12, p. 43), yarn per stitch
  12.28 mm (Supp. Table 3, p. 25); all their cotton Poisson's ratios are POSITIVE (0.17-0.56): plain cotton knits are not auxetic, so an auxetic result
  must come from the knit / purl pattern, as in Liu 2010 and Hu 2011. du Pasquier's main test is equibiaxial (no Poisson's ratio).
  Published curves for overlay (Hu digitised from the figure image, Liu extracted from the vector graphics; wool): data/benchmarks/ (stretch_report.py --benchmark).
- FABRIC FORCE AT BREAK (literature, docs/research/fabric_break_literature.md; sources folder searched, 87 PDFs): only ONE tabulated breaking value of a
  cotton weft knit was found: Behera, Sardana & Verma 2001, Table 9 (p. 285): 100 % cotton ring-spun 21.63 tex single jersey, 133.5 g/m2, strip test:
  67.6 "kg/m" (unit doubtful), breaking extension 196 %; direction, width and gauge not stated. Scaled to the model strip (assumptions: wale pull, force
  per wale proportional to the yarn breaking load) about 30 N; the model w4 carried 25 N at +216 % without a yarn break yet: the same order. No cotton
  knit / purl or auxetic knit tested to break was found (Hu 2011 and Liu 2010 report only Poisson's ratio); Goncalves et al. 2018 (polyamide, grab test):
  the knit / purl auxetic broke at ~1.14 x the force and ~1.62 x the extension of jersey (ratios only).
- FIRE AND L-BFGS NOW MINIMISE THE SAME ENERGY (K: "do not run L-BFGS on the GPU, fix the mismatch and run FIRE"): the stress-free curvature of the
  yarn turns with the fabric (corotation, Bergou et al. 2008). Before, it was turned between solves and frozen inside each solve; FIRE converges further
  inside a solve than L-BFGS (capped), so the two solvers followed different functions (12-10: FIRE 11 % lower on a 4 x 4 fold). Now the turn is part
  of the energy: the rotation of each vertex's neighbourhood is the PROPER best rotation (Kabsch) of its 64 nearest built vertices, computed as the polar
  factor of Hn + cof(Hn) (Hn = normalised cross-covariance, cof = cofactor matrix; Higham 1986 iteration) with an exact derivative, so the bending force
  includes the turn of the frame. The cofactor term matters where a neighbourhood is turned inside out (a crease through it): there the plain polar factor
  is a mirror image, not a rotation. Measured on the Pattern 1 strip: 0.25 % of neighbourhoods inverted after the fold, 1.3 % at the end of the wale
  stretch; all are handled by the formula (equal to Kabsch to 1e-14). At fixed positions the energy is
  unchanged; only the force changes. EVIDENCE: on a clamped sheet that converges, FIRE and L-BFGS end 1.3e-5 apart (relative to the minimum) with the
  fix, 3.1e-4 without, and without the fix both stop above the true minimum (4.742e-6 vs 4.703e-6). On the 4 x 4 fold neither solver settles in 30
  rounds (a slow mode, gap (d)): FIRE 0.175 vs L-BFGS 0.182; L-BFGS at 120 rounds 0.158 with the interior spacing (16.2 / 1.9 %) close to FIRE's
  at 30 (16.9 / 1.0 %): the difference is speed of convergence. COST: one energy + gradient on the strip is 5.6 x slower on the laptop CPU. Runs started
  before keep the old scheme on resume. Two more places where a "FIRE" fold still used L-BFGS were found: the macro-mode option (always L-BFGS; not used
  on the GPU) and the recomputed shell fold path (now uses the run's own shell solver).
- PATTERN 1 FULL PIECE ON THE GPU (FIRE, with the fix; 48 courses x 60 wales, Ne 10, CPI / WPI 22 / 16): a first push (k13) was cancelled after ~2 h
  because it ran the version without the inside-out correction (K's decision); re-pushed with the corrected code (commit 5bfa6d3)
  as webui/results/fold-S000001-k14 (kernel auxetic-yarn-1212114116-k; see docs/HANDOVER_2026-12-12.md).

### 6.11 Pattern 1 strip pulled along the wales to the first yarn break; Simulate reworked; cotton benchmark (2026-12-12 evening)
- WALE PULL TO BREAK (strip 48 courses x 20 wales, Ne 10 cotton, E 1122.5 MPa, L-BFGS, Kaggle CPU, sessions w4 + w4b; folder
  webui/results/stretch-P1strip-w4-s2, report by stretch_report.py): first yarn break at grip strain 2.426 (interpolated to the breaking strain 0.070
  between grip 2.420 and the pre-cut state of 2.430). Just before the break: tape rectangle length +224.5 %, plan width -18.7 %, tared force 36.5 N,
  nu +0.08 (positive over the whole pull, +0.02 .. +0.10). The first break is two segments in the END courses (0 and 47, at 0.009 and 0.992 of the
  gauge): a break next to the clamps, as a jaw break in a real tensile test. Peak force after the first breaks 50.1 N (grip 2.53). Not auxetic along the
  wales, which agrees with Hu 2011 and Liu 2010 (these knit/purl block fabrics are auxetic only along the courses). No step converged (gap (d)): every value
  is a snapshot at the round cap.
- SIMULATE (sim_suite.py, commit 54bf10c): the endless repeat is no longer run (K's target: finite piece only); the strain part now runs the stretch test to
  the first yarn break along the wales and the courses (before: a 2/4/6 % estimate). The page shows the three graphs (strains and Poisson's ratio against
  force) and the strain maps of every stretch result under the 3-D viewer (commit b4042d8, 54bf10c).
- COTTON BENCHMARK: Anas et al. 2022 (doi:10.1155/2022/1896634; SOURCES.md) knit 'line' structures of 16 tex ring-spun-type cotton (TPI 18) on a 14 gauge
  flat machine and measured nu along the courses: cotton min -0.25 at 10 % extension, back to positive beyond about 50 % (Fig. 18, digitised to
  data/benchmarks/anas2022_fig18_cotton_lines_course.csv, nu +-0.006). The structure (Fig. 2b) was digitised to a 48 x 48 knit/purl matrix. The model
  input CPI/WPI (33.4 / 25.4) come from Munden's dry-relaxed constants (Spencer p. 281, measured on worsted wool: an UNSOURCED transfer to cotton) at
  Anas's stitch length 0.38 cm. Fold pushed to the Kaggle GPU 12-12 19:33 (folder webui/results/fold-Anas2022lines-48x48-g1).

### 6.12 Why the course pulls are not auxetic: width split into network and fold (2026-12-12 night)
- TOOL: scripts/yarn_model/width_split.py <stretch folder> (test: tests/test_width_split.py). Across the tape region the points are binned by their
  MATERIAL position (one bin per stitch row); the bin centroids give the contour width S (3-D, folds included) and the plan width W (camera from above);
  fold ratio f = W/S (1 = flat). Exactly 1 + eps_W = (1 + eps_S)(1 + eps_f): eps_S = the yarn network's own contraction, eps_f = the folds opening.
  Limit: a fold must span several bins (synthetic V sheet: +1.5 % false network strain at 24 bins per fold, +3.9 % at 10); bins finer than a loop
  count the loop wiggle (24 fixed bins on an 8-stitch piece gave +33 %): hence one bin per stitch row.
- MEASURED (fold ratio across at step 0; strains at the grip named):
  | pull | fold ratio across | eps_long | folds across | network across | plan width | nu |
  | Pattern 1 strip c1, course (to grip 1.10) | 0.59 | +0.88 | +7.0 % | -7.8 % | -1.3 % | +0.00 .. +0.03 |
  | Pattern 1 strip w4, wale (grip 2.42, before the first break) | 0.33 | +2.31 | +41.7 % | -41.1 % | -16.5 % | +0.01 .. +0.07 |
  | Simulate 8 x 8 knit/purl 4x4 blocks (fold 0.5), course (to grip 1.10) | 0.97 | +1.29 | +2.1 % | -42.3 % | -41.1 % | +0.22 .. +0.40 |
  The model's folds DO open when pulled, but in the strip pulls the opening across is cancelled by the network's contraction across, so the width
  hardly changes; the 8 x 8 Simulate piece (half fold, the Simulate default fold-to 0.5) is nearly flat across and has nothing to open.
- THE FOLD DEPTH MATCHES LIU'S REAL FABRIC (width_split.py --fold, relaxed folds before any pull): Pattern 1 strip (fold-P1strip-48x20-s2) fold
  ratio along the courses 0.33, along the wales 0.59; Liu's relaxed C12-W12 (Table 1 with eq. 3: sin theta_0, cos gamma / cos theta_0) 0.58 / 0.41.
  So the model folds as deeply as the measured auxetic fabric; the difference is in how the folded fabric deforms under load, not in the fold.
  The 8 x 8 Simulate piece (fold-to 0.5): 0.94 / 0.97, nearly flat.
- CLAMPS ARE NOT THE CAUSE (plan width profile along the gauge, c1 at grip 1.60): +0.4 % at the clamps, -4 to -6 % in the middle; no bulge anywhere.
- COMPARISON WITH LIU'S GEOMETRY (Liu et al. 2010, eq. 1-5: rigid parallelogram facets in a Miura zigzag, both directions open with one angle theta;
  nu depends only on theta and theta_0; "a smaller theta_0 ... higher NPR"; C12-W12 theta_0 = 0.62 rad, Table 1). Fitted to the strip's step-0 fold
  ratios (along 0.43, across 0.59; across = sin theta: theta_0 0.63 rad, gamma 1.22 rad, close to Liu's C12-W12 0.62 / 1.23), a rigid Miura opened to the
  measured along ratio at grip 1.60 (0.86) would end at 0.92 across (with the other assignment: fully open, 1.00); the model ends at 0.65.
  Over the whole c1 pull (+130 % along) the c1 strip's eps_S and eps_fold are -11.8 % and +9.7 % (the table above: up to grip 1.10). So in the model the unfolding ALONG the pull is not tied to an opening ACROSS: the facets deform instead (Liu's own first reason why real
  fabrics fall short of the theory: "a, b and gamma cannot be kept constant during extension due to loop structure deformation", p. 862), and in the
  model this deformation takes all of it. CAVEAT: along the course pull the strip holds ONE repeat (20 wales), folded into a single tent (views of
  12-12, fold-P1strip-48x20-s2; ~3 zigzag folds along the wales). Flattening one tent does not need the zigzag across to open, so a Miura-type coupling
  cannot show on this strip. OPEN: model gap (facet loops too compliant) or this geometry; decided on k15 (Pattern 1, 48 courses x 60 wales = 3 repeats
  along the courses) and the Anas 2022 cotton 'lines' fold (48 x 48).
- CONVERGENCE CAVEAT (measured 12-12 night): the clamp-force imbalance (sum of the two grip reactions, 0 at equilibrium; friction is pair-relative,
  so it cannot carry load to ground) relative to the mean grip force, median over steps: strip c1 course pull 1.31 (far grip ~0.90 N vs near ~0.23 N at
  grip 1.5), strip w4 wale pull 0.19, Simulate 8 x 8 wale 0.04, course 0.03. The c1 interior lags the grips (cell eps_long along the gauge at grip 1.6:
  +0.56 / +1.09 / +0.40), so c1's nu ~ 0 is a snapshot of an unequilibrated state; the soft course direction (forces ~0.5 N) suffers most at 20 rounds
  per step. Course pulls of k15 / Anas: report this ratio with every curve; points with ratio > 0.5 are marked as not equilibrated.
  c1 was started (12-12 08:20) BEFORE the in-energy corotation: its resumes keep the LAGGED turn (the rest curvature turned between solves, so the
  energy changes at every solve), a candidate cause of its poor equilibrium. A fresh course pull of the same strip with the current code (c3,
  webui/results/stretch-P1strip-c3, Kaggle CPU, 12-12 night) and a fixed-grip hold of c1's last state (stretch_test --hold, laptop) test this.
- KINEMATIC EFFICIENCY (the fraction of the rigid-Miura auxeticity a fabric reaches; Liu eq. 5 at small strain: nu -> -cot^2(theta_0)): Liu's
  C12-W12 theory at the SAME strain 0.33 (eq. 5, data/benchmarks/liu2010_eq5_c12w12_theory_course.csv) -1.10, measured -0.50 (Fig. 6): about 45 %
  (small-strain limit -cot^2 = -1.96; the rigid structure is fully open at strain 1.44). Pattern 1 strip with its own fold ratios (across = sin theta_0 = 0.59):
  -cot^2 = -1.9; the model's c1 course pull: about 0 %. Report this ratio for k15 and the Anas fold (width_split.py --fold gives theta_0).
- WHICH BENCHMARK FITS WHICH PIECE: Pattern 1 is Hu 2011's face / reverse rectangles with a brick offset (straight crease lines in two directions),
  for which Hu measured only a WEAK effect (nu 0 -> -0.13 at ~120 % -> 0); the strong rigid-Miura coupling belongs to Liu 2010's zigzag (C12-W12
  -0.50). So against its own family the strip misses by ~0.15 in nu (model +0.02 .. +0.03 vs Hu -0.10 .. -0.13 over 50-130 %), not by Liu's 0.5.
  Liu's C12-W12 fold (CPU, slow) is the decisive test of the coupling; Anas's cotton 'lines' (min -0.25 at 10 %) the cotton one.

### 6.13 Simulate end to end on the laptop (2026-12-12 evening; task 77 DONE items 1, 3, 4)
- New model through the page API: 8 x 8 knit / purl 4 x 4 blocks, 1 tile, Ne 10, CPI 22, WPI 16, TPI default (10.1). Simulate where = this PC, page
  defaults (webui/results/20261212-193938; shell webui/results_shell/20261212-194026). One press ran: the shell (15 growth steps), the yarn fold of the
  finite cut piece (fold-to 0.5, r6c final relaxation; 19:40-20:00), the wale pull to break (20:01-21:20) and the course pull to break (from 21:22).
  No endless-repeat step (removed 12-12).
- FOLD: 0 pass-throughs, largest yarn strain 0.016 %, closest axes 0.85 x 2R. Marked "failed" ONLY because the last solve reached the r6c cap of 40
  rounds with the energy still falling ~0.06 %/round. Cut sides unravelled: strict median -0.03, max 0.03 loop lengths (fold ratio 0.94 / 0.97: the
  half fold leaves this piece nearly flat).
- WALE PULL: nu +0.19 .. +0.65; first yarn break at grip 0.908, 35.0 N, in course 1 next to a clamp; tape +101 % long, -41.6 % wide.
- COURSE PULL: nu +0.01 .. +0.36. The force peaked at 1.8 N near grip 1.3, dipped to 1.0 N as the edge courses (cut top and bottom) were pulled
  straight, then rose again as the yarn went taut; first yarn break (interpolated to 7 % yarn strain) at grip 2.20-2.21: 12.4 N tared, tape +253 %,
  nu +0.26, one segment in course 1 next to the far clamp; equilibrium ratio median 0.03. The pull went on to the tear at grip 2.81 (peak 26.2 N);
  Simulate now stops at the first break (--stop-at-break, 9b4dabd).
- PAGE (browser, 12-12 ~21:58): both pulls' graphs and strain maps under the 3-D view, Loop length (0.99-1.01) and Strain (+-0.62) colours on Relaxed.
  The 3-D view was squeezed to 0 px by the open panel (fixed, 0358164).
- HOLD CHECK of c1's last state (stretch_test --resume --hold, laptop, grip 1.60 kept): imbalance 0.698 -> 0.645 -> 0.577 N after 1 / 2 extra
  20-round solves, energy 23.788 -> 23.702 -> 23.631, eps_trans -0.049 -> -0.052 -> -0.054, nu +0.036 -> +0.038 -> +0.040. The state converges slowly
  and nu drifts MORE POSITIVE as it does: c1's non-auxetic result is not an artefact of its poor equilibrium (scratchpad hold_c1/hold.csv; run continues).
- CREASES (scripts/yarn_model/crease_angles.py, test tests/test_crease_angles.py; H2 "the fold set into the yarn locks the hinges" tested, 12-12 night; plane fitted to each stitch cell of the material grid, dihedral angle
  between neighbouring cells, c1 step 0 -> grip 1.60): knit / purl boundary creases ACROSS the pull 68.2 -> 47.8 deg (-20.4), ALONG the pull 90.9 ->
  78.3 deg (-12.6); inside same-type regions 29.0 -> 27.6 and 42.5 -> 41.9 deg. So the creases along the pull DO open (about 60 % as much as those
  across it): the hinges are not locked, H2 is NOT supported. The faces are not flat parallelograms but curved shells (30-42 deg between neighbouring
  stitch cells of one type). The gap is quantitative: the opening across is too small to beat the loops' own contraction across (about -12 %).
  Wale pull w4 (step 0 -> grip 2.42, the same strip): boundary creases along the pull 68.2 -> 31.0 deg (-37.2), across it 90.9 -> 28.6 deg (-62.4),
  same-type 29.2 -> 23.4 and 42.2 -> 13.3 deg: the strip nearly flattens both ways, yet nu stays +0.01 .. +0.07 (the loops' contraction across wins).
  Hold check complete (8 extra 20-round solves at grip 1.60): imbalance 0.698 -> 0.381 N, energy 23.788 -> 23.381, eps_trans -0.049 -> -0.065,
  nu +0.036 -> +0.048, every quantity monotonic and still drifting: equilibrium is reached very slowly (a coherent, long-wavelength residual; both
  solvers stop on max|grad| per coordinate, which this mode stays below), and it moves the strip further from auxetic.
  Slow-mode probe (stretch_test --hold-probe, c1 state at grip 1.60, energy with friction for a UNIFORM shift d of every free point along the pull):
  dE +0.47 / +0.43 at d = -0.05 / +0.05 R, +1.9 / +1.7 at 0.1 R, ~+1500 at 2 R (total E ~23.8); a parabola puts the minimum at d = +0.001 R with a gain
  of ~2e-4. So the residual is NOT a sliding of the whole interior (the clamped rows pin it): it is a smooth redistribution inside the piece, and a
  uniform-shift line search would not speed the stretch steps up. Not pursued further.

### 6.14 Liu C12-W12 pattern at half scale on the laptop: the model folds it one way only (2026-12-13 night)
- Build: Liu 2010's Miura zigzag knit / purl at half scale (6 face + 6 reverse, 1-wale shift per course for 6 courses each way), 2 x 2 repeats =
  24 x 24, Ne 10, CPI 22, WPI 16 (webui/results/20261212-224636; shell webui/results_shell/20261213-001626). Simulate, this PC, fold-to 1.0.
- SHELL GUIDE: it folds about the wale direction only: fold turn 2.10 rad across the courses' direction against 0.17 rad the other way, plan 38.1 x 27.7
  -> 10.4 x 28.2 mm, 8.6 mm thick (metrics.json; all 15 growth steps at their iteration cap, final max gradient 3e-6).
- YARN FOLD: stopped at fold 0.8 (the 0.9 stage stretched a yarn to 7 %, the breaking strain, and was reverted; hence state 'failed'); 0 pass-throughs.
  Plan 38.1 x 28.4 -> 12.6 x 29.6 mm, 13.2 mm thick: the 6-wale stripes stand up as closed pleat walls side by side (docs/img/liu_half_fold_side_views.png). Fold ratios (width_split --fold) 0.145 along the courses, 0.986 along the wales; Liu's relaxed
  C12-W12: 0.58 / 0.41. The rigid-Miura Poisson's ratio these ratios allow is only -0.03 (Liu: -1.96 at small strain).
- Meaning: the shell's knit / purl curvature rule turns a zigzag block pattern into a ONE-WAY accordion; the second, crossing fold family that makes
  a Miura sheet (and couples the two directions) does not appear, so the yarn fold that follows it cannot be a Miura either. A course pull of this
  shape is expected to UNFOLD the accordion (large tape strain at low force), not to widen it. The gap is in the fold guide, not the yarn model:
  each shell cell has one fixed natural curvature from its stitch type (kx = -k, ky = +k, sign flipped for reverse loops; Niu et al.), so across a
  zigzag band boundary only the sign changes. Why that gives an accordion here is NOT yet tested; a guess: nothing in it makes the bands buckle where they change direction, as a real zigzag panel does.
- The full-scale Liu build's shell guide (48 x 48, webui/results/fold-LiuC12W12-48x48-s1/shellrun) does the same: plan 76.2 x 55.4 -> 33.3 x 56.1 mm,
  fold turn 1.08 rad against 0.15 rad. The Pattern 1 strip (rectangular blocks) does fold both ways (0.33 / 0.59), so the one-way result is
  specific to the zigzag bands: the face / reverse stripes run up the wales, and only the folds between stripes form.
- WALE PULL (laptop, along the pleat walls; first steps, 12-13 05:45): AUXETIC at small strain. Tape eps_long / eps_trans / nu: 0.053 / +0.011 / -0.21,
  0.106 / +0.023 / -0.22, 0.160 / +0.028 / -0.18, 0.214 / +0.028 / -0.13, 0.268 / +0.026 / -0.10, 0.325 / +0.022 / -0.07, 0.383 / +0.018 / -0.05;
  force 0.23 -> 1.83 N, height range 9.4 -> 7.6 mm (the pleats flatten), clamp imbalance 0.01-0.02 (equilibrated), but every step ends at its
  20-round cap (snapshots). The piece widens up to +2.8 % and then narrows back: the first negative Poisson's ratio of any model run, with the
  trend of the published curves (largest |nu| at small strain, falling toward 0). It comes in the direction ALONG the pleats, where pulling
  straightens the zigzag stripes and so pushes the pleat walls apart. Still running to the first break; course pull on Kaggle CPU.
  Later steps (tape): 0.441 / +0.015 / -0.03, 0.497 / +0.013 / -0.03, 0.549 / +0.015 / -0.03, 0.602 / +0.019 / -0.03, 0.657 / +0.024 / -0.04;
  the force rises steeply from grip 0.5 (5.2 -> 12.5 N) as the pleats run out of slack.
  CHECK with a second width measure (width_split.py, centroid line across the middle half of the gauge, 2nd-98th percentile of the width): nu -0.15
  at 5 %, -0.05 at 22 %, 0 at 39 %, +0.02 from 50 %; folds open across (+1 % -> +38 %) while the network contracts (-0.2 % -> -29 %). So the
  negative ratio at small strain is seen by both measures, but beyond ~35 % its sign depends on where the width is taken (the tape edges vs the
  ends of the centroid line): there the effect is within +-0.04 of zero and should be read as 'about zero'.
  CREASES (crease_angles.py, step 0 -> grip 0.30): the pleat creases (running along the pull, knit / purl boundaries) stay at 92 -> 93 deg; the
  boundary creases across the pull open 72 -> 49 deg (-23), same-type cells 29 -> 22 deg. So the pleats do not open: the stripe zigzag straightens
  (creases across the pull flatten) and the widening comes with it. (crease_angles.py read tiled builds as one repeat until 2026-12-13; fixed;
  the strip and 8 x 8 numbers of 6.13 are untiled and unchanged.)
  FIRST YARN BREAK (12-13 09:05): grip 0.836, 100.4 N tared, tape +92.0 % long, +1.9 % wide (3-D +2.6 %), nu -0.020; one segment in course 23 next
  to the far clamp (0.985 of the gauge); clamp imbalance median 0.02 of the force. So the tape-mark nu stays NEGATIVE (-0.22 .. -0.02) from 5 % to
  the break. CAVEAT: the piece's overall extent across (eps_trans_extent) narrows -20 % at the break: the widening is in the middle (tape) region
  only, while the free edges draw in; and the centroid-line width (width_split) gives -4 % at grip 0.83 (network -45 %, folds +74 %).
  AGAINST THE PAPER: Liu 2010 (p. 860) tested along the courses only, 'since the fabric only exhibited NPR in this direction'. So a negative
  ratio along the WALES is NOT what Liu's real fabric does: the model's first auxetic result is in the direction the paper reports as not
  auxetic (for a rigid Miura sheet both in-plane ratios are negative; Liu's real fabric is not a rigid Miura). Its tape-mark magnitude is
  small (-0.02 .. -0.22) and the other width measures above are not negative throughout. The course pull (laptop + Kaggle) is the comparison
  with Liu's measured -0.50 at 33 %.
  COURSE PULL (laptop, from 09:07; first steps): tape eps_long / nu 0.084 / +0.010, 0.158 / +0.012, 0.227 / +0.013, 0.353 / +0.013, 0.475 / +0.011;
  force 0.00-0.03 N (the accordion unfolds freely), height range 8.9-9.0 mm. NOT auxetic along the courses, where Liu measured -0.50 at 33 %.
  (Its 'NOT equilibrated' flags in the figures come from dividing a tiny clamp imbalance, ~0.006 N, by a near-zero force; the absolute
  imbalance is about 100x smaller than in c1 / c3, ~0.5 N.) Figure docs/img/course_pulls_vs_published.png now shows c3 and this pull.
  ORIENTATION CHECK (Liu PDF read 12-13 ~09:30): Fig. 2 (p. 858) shows the face / reverse zigzag stripes running UP THE WALES (wale vertical,
  course horizontal), as in the model build, so the model's wale is Liu's wale. In Fig. 1 the zigzag crease columns run along AF, i.e. along
  the stripes = the WALE direction by this geometry; yet Liu's own dashed theory curve in Fig. 6 (course pull) follows nu_AF (-cot^2 theta_0;
  -0.57 / -0.33 / -0.23 at strain 1 / 2 / 3), and nu_BE (-tan^2 theta_0 = -0.51 at small strain) cannot reach strain 1. So Liu's mapping of AF / BE to
  wale / course is NOT settled by the paper: either the model's wale pull is the AF (most auxetic, rigid -1.96) direction that Liu did not
  find auxetic, or Liu's figure is rotated. Stated as an open point; the 'efficiency ~45 %' of 6.12 assumes Liu's own course = AF mapping.
  Fig. 4 (p. 860, test scheme, read 12-13 12:40): the zigzag crease columns run along the WALE direction, the sample is held in two straight
  flat clamps on its wale-direction edges and pulled along the COURSES, across the zigzag columns; markers in the centre. So the model's
  build orientation and its course pull match Liu's test; Liu's course pull is across the columns (BE in Fig. 1's drawing).
  Figure: docs/img/wale_pulls.png (the three model wale pulls; same colour = same run, dots = steps whose clamp forces do not balance).
- Contrast, Anas 2022 cotton zigzag (Fig. 1b decoded, 24 x 24, same shell settings, run locally 12-13 04:07, scratchpad shell_zigzag): fold turn
  0.61 rad across the courses' direction and 0.59 rad the other way ('both'), plan 24.0 x 18.3 -> 23.6 x 13.9 mm, 6.8 mm thick. So the shell CAN
  fold a zigzag two ways; Liu's half-scale bands (6-stitch stripes with a 1-wale shift per course) give the accordion, Anas's chevron bands do not.
  Rigid Miura (width_split.miura_course) with the shell's plan ratios 0.98 (courses) / 0.76 (wales): theta_0 0.86 rad, nu -0.73 at small strain, fully
  open before 33 % course strain (Anas measured -0.20 at 10 %, 0 at 40 %). Plan ratios of a sheet that hardly stretches stand in for fold ratios here.

### 6.15 Unravelled length at the cut sides, all finished folds (measure_unravel --table, 2026-12-13)
In loop lengths (yarn per loop); K's visual estimate on the real Pattern 1 sample: about 1.
| fold | courses x wales | loop length mm | strict median | strict 90th | strict max | loose median | loose max |
|---|---|---|---|---|---|---|---|
| fold-P1strip-48x20-s2 (Pattern 1 strip, fold 0.8) | 48 x 20 | 6.21 | 0.03 | 0.52 | 0.90 | -0.03 | 0.53 |
| 20261212-193938 (8 x 8 Simulate, fold 0.5) | 8 x 8 | 6.24 | -0.03 | 0.02 | 0.03 | -0.06 | 0.03 |
| 20261212-224636 (Liu half scale, fold 0.8) | 24 x 24 | 6.25 | -0.06 | 0.50 | 0.72 | -0.06 | 0.49 |
The deeper folds unravel up to 0.7-0.9 loop lengths at the worst side loop, the typical side loop hardly at all: below K's ~1, same order at the maximum.
Figure of the course pulls against the published curves: docs/img/course_pulls_vs_published.png (benchmark_overlay.py).

### 6.16 Kaggle folds of 12-12 night (fetched 12-13 08:25)
- All three ended at the 11.5 h job limit without finishing the settle; none has a relaxed fabric yet:
  - Anas 2022 cotton 'lines' 48 x 48 (GPU FIRE, fold-Anas2022lines-48x48-g1-s1): fold stopped at 0.80 of the shell path (the 0.9 stage stretched a
    yarn to 7.09 % > 7 % and was undone), 0 pass-throughs; settle reached outer round 1.
  - Pattern 1 full piece 48 x 60 (GPU FIRE, fold-S000001-k15-s1): all 10 stages to fold 1.0 (largest yarn strain 3.98 %, closest axes 0.68 x 2R),
    0 pass-throughs; settle not started. Stage times 1700-6300 s on the T4.
  - Liu C12-W12 48 x 48 (CPU L-BFGS, fold-LiuC12W12-48x48-s1-s1): stage 3 of 10 after a whole session (26.5 ks for one stage). Dropped: ~6 more
    sessions; the half-scale laptop run (6.14) answers the geometry question.
- g1 and k15 continue on Kaggle CPU with FIRE kept (the GPU quota left, ~6 h, is less than one session each).

### 6.17 Three widths, one Poisson's ratio: which one the report quotes (2026-12-13)
- TAPE (the quoted nu): marker bands at 1/4 and 3/4 of the material width, inside the middle half of the gauge, and at 1/4 and 3/4 of the gauge
  (stretch_report.tape_sets). It stays clear of the clamps and of the cut sides, as the published protocols do: Liu 2010 p. 860, five marker
  pairs in a local area at the centre of the sample "to reduce the clamp effect"; Hu 2011 p. 3, two marks. This is the like-for-like number.
- CENTROID LINE (width_split.py): the plan distance between the ends of a line through bin centroids across the full width (2nd-98th percentile)
  of the middle half of the gauge. It includes the cut sides, so edge draw-in and unravelling count; it also splits the width change into the
  network and the folds.
- EXTENT (eps_trans_extent in graphs_vs_force.csv): the outermost points across; dominated by the free edges.
- When they disagree in sign (Liu half-scale wale pull: tape -0.02 .. -0.22, centroid line about 0 beyond 35 %, extent clearly positive), the
  centre of the piece widens while its edges neck in. The report quotes the tape value, with the others beside it.

### 6.18 Strip course pull repeated with the current code (c3, Kaggle CPU, 12-12 22:25 -> 12-13 10:00)
- Same Pattern 1 strip fold as c1, stretch_test with the in-energy corotation (c1 used the lagged scheme), 20 rounds per step, Neckar contact.
  Session 1 reached grip 1.05 (tape +76.6 %): nu +0.019 at 3.6 %, +0.012 .. +0.015 from 30 % to 77 % (c1: 0 .. +0.03); force 0.43 N.
- Equilibrium: the clamp-force imbalance is again ABOVE the force (ratio median 1.36): the slow interior lag of c1 is NOT caused by the old
  corotation scheme. Width split at grip 1.05: folds open across +3.7 %, the network contracts -4.8 %: the same cancellation as c1 (6.12).
- Continues to the first break on Kaggle CPU (webui/results/stretch-P1strip-c3-s1, kernel auxetic-yarn-1213101338-k, --resume --stop-at-break).

### 6.19 K's two points on the pulls (2026-12-13 ~11:20): TM axes and flat clamps
K: "i think its auxetic among its wales, when you pull it, you open up the folded areas? so you have to clamp flat the two ends" and "auxetic where the
TM axis is present".
- TM AXES of each built piece (a wale or course line is an axis when one loop type has share f with s = 2 (f - 0.5) >= 0.2, loop_grade.py's rule;
  the 0.2 is UNSOURCED): Liu half-scale 16 / 24 wale lines, 0 / 24 course lines (mean s 0.50 / 0); Pattern 1 strip 4 / 20 wale, 0 / 48 course;
  Pattern 1 full 12 / 60 wale, 0 / 48 course; Anas 'lines' 48 / 48 both; Anas zigzag 0 / 24 wale, 16 / 24 course; the 8 x 8 Simulate 4 x 4 blocks
  none. K's rule (auxetic along the TM axis) predicts: Liu half -> wales (the model: auxetic along the wales, 6.14), Anas zigzag -> courses (Anas
  measured auxetic along the courses, Fig. 14), Pattern 1 -> weakly along the wales (model wale pulls +0.02 .. +0.10: not met).
- CLAMPS: until now the clamped end rows were held RIGIDLY IN THEIR FOLDED SHAPE (stretch_test: 'wherever the fold carried them'; on the Liu piece
  a clamped row spans ~9-13 mm in height), so the folds at the ends stayed closed. NEW stretch_test --clamp-flat N (e0987e7, test
  tests/test_clamp_flat.py): before step 0 the clamped rows are moved in N stages to their FLAT built (as-knit) shape, placed at each clamp's
  centroid, relaxing 'settle' rounds after each stage, as jaws press the fabric ends flat. N = 5 and the as-knit jaw width are UNSOURCED choices.
  Resumes keep the clamping they started with. All results above (6.10-6.18) are with folded clamps.
- TRIED and FAILED (12-13 11:45-12:10): Liu half-scale wale pull with --clamp-flat 5 on the laptop (webui/results/stretch-LiuHalf-flat-w1). Stage 1
  of 5 (the clamped end rows moved 1/5 of the way from their folded shape, ~13 mm wide, toward the flat as-knit width, 38 mm) left the yarn at
  1130 % strain with 12 pass-throughs after 20 rounds: the next rows stay folded, so spreading only the clamped row tears the fabric between.
  The run was then stopped by Claude Code for low memory. --clamp-flat is REMOVED from Simulate's defaults again and marked unusable on deep
  folds. A jaw that presses the end flat needs another rule (for example squeezing the height at the current width, or opening several rows
  gradually over many more stages); not built. All pulls so far keep the clamps in their folded shape, and the results stand with that caveat.

### 6.20 Flat clamps rebuilt (2026-12-13 afternoon; K: 'when you flat clamp the top and bottom edges, the folds are unravelled and the body looks like
the classic auxetic body shape: a waist in the centre when relaxed, which pops out when stretched')
- stretch_test --clamp-flat N now (1) gives the free points a start guess that fades the clamp displacement linearly to zero over --clamp-flat-decay
  rows (3, UNSOURCED; a guess only, the relaxation sets the waist) and (2) undoes and halves any stage that breaks a yarn (> 7 %) or passes yarns through
  each other. Tested (tests/test_clamp_flat.py).
- Laptop check on the Liu half-scale piece, wale clamps (end courses opened from ~13 mm to the 38 mm as-knit width), 10 stages of 20 rounds:
  t 0.1 .. 0.5 largest yarn strain 0.08 / 0.16 / 0.24 / 0.33 / 0.43 %, 0 pass-throughs, energy 35 -> 1316; the stage 0.5 -> 0.6 reached 177 % and was
  undone and halved (as designed); then Claude Code stopped the run for low memory (two solvers on the laptop). So the rebuilt ramp opens the ends
  half-way without damage; whether it reaches fully flat is decided by the GPU runs below.
- Runs: Liu half WALE with flat clamps on Kaggle GPU (stretch-LiuHalf-flatw-g2, 2.5 h cap; queued) and Liu half COURSE with flat clamps on Google Colab
  T4 (colab job liu-half-course-flat, started 14:01 by K, device cuda:0).

### 6.21 Anas cotton zigzag fold finished (Kaggle CPU, 2 sessions, fetched 12-13 15:00)
- webui/results/fold-AnasZigzag-24x24-c1-s2: all 10 stages to fold 1.0 (largest yarn strain during the stages 2.1 %), 150 settle rounds, 0 pass-throughs;
  'failed' only by the settle cap. Fold ratios (width_split --fold) 0.972 along the courses, 0.714 along the wales: it folds mainly across the
  courses' TM axes (6.19), the OTHER way from the Liu piece; rigid Miura with these ratios: theta_0 0.80 rad, nu -0.96 at small strain.
  Unravelled at the cut sides: strict median 0.02, max 0.56 loop lengths.
- Course pull to the first break WITH FLAT CLAMPS pushed to Kaggle CPU (stretch-AnasZigzag-flatc-c1), to compare with Anas Fig. 14 (-0.20 at 10 %).

### 6.22 Page and display changes, model cleanup (2026-12-13 15:00-15:30; K)
- SOFT LAYER VISIBLE (K: 'the softening from 0.7R to 1.3R isn't visible in any model'): the yarn tube was drawn round at the free radius R, so yarns
  pressed into each other's soft layer simply overlapped. build_knit.write_obj(..., flatten_core) now flattens each tube cross-section along the
  contact normal to half the axis distance, never below the stiff core (Neckar builds: 0.683 R), keeping R across it (test tests/test_tube_flatten.py).
  New folds draw it (shell_fold, relax_job); scripts/tools/retube.py redrew 27 of the 41 finished results that have a relaxed fabric (14 old non-Neckar
  folds without a core are skipped). Liu half-scale piece: 54 % of the tube sections are flattened, median half-depth 0.93 R. Note: the current runs
  use a soft layer from the core (0.68 R) to 1.0 R (the Neckar free radius), not to 1.3 R (OUTER_MAX_R, the cap of older runs).
- STRAIN GRAPH VIEWER (page): a 'Strain graphs' button swaps the 3-D view for four interactive graphs (nu, longitudinal and transverse strain
  against tared force, nu against longitudinal strain; unconverged steps hollow, first break marked) and a table of every calculated column (CSV
  download), per pull (wale / course). Needs a web restart for the extra columns (force, imbalance, 3-D / extent widths, height range, stalled).
- CLEANUP (K allowed deleting unnecessary models created in the last 5 days): deleted through the page API: stretch-P1strip-w1, -w2, -w3, -w3-s1
  (invalid clamps / false break), stretch-8x8-v1 and -v1-out (invalid), stretch-P1strip-w4, -w4-s1, -c1, -c3 (session inputs; results kept in
  w4-s2, c1-s1, c3-s1), fold-S000001-k6, -k10 (split set, not production), -k11 (superseded), fold-LiuC12W12-48x48-s1-s1 (dropped Liu full fold),
  fold-AnasZigzag-24x24-c1-s1, fold-P1strip-48x20-s1 (session intermediates; results in -c1-s2 / -s2), 20261212-225717 (zigzag copy never run).
  Not listed on the page (no meta.json) and left on disk: k12-k15, g1, LiuC12W12-c1, AnasZigzag-c1, P1strip-c1 input copies, LiuHalf-flat-w1.
  stretch-LiuHalf-flatw-g1 (cancelled by K) is refused while the laptop Simulate job runs (it carries a copy of that job's job.json): delete later.
- COLAB: K deleted the Colab folder (not viable for the project). Kaggle CPU is the only remote lane; the Colab course job's results are gone.
  scripts/colab/colab_job.py stays in the code but is not used.

### 6.23 Why the shell guide folds Liu's zigzag one way: mesh resolution and piece size ruled out (2026-12-13 16:20)
Shell runs of the Liu half-scale pattern (shell_run.py, same settings as the Simulate shell 20261213-001626, scratchpad of session 1):
| run | plan x / flat x (mm) | plan y / flat y (mm) | fold turn x / y (rad) |
|---|---|---|---|
| original, sub 2, tiles 2 | 10.4 / 38.1 | 28.2 / 27.7 | 2.10 / 0.17 |
| finer mesh, sub 4 | 7.6 / 38.1 | 28.1 / 27.7 | 1.60 / 0.05 |
| more repeats, tiles 3 | 14.6 / 57.2 | 42.0 / 41.6 | 1.10 / 0.07 |
A finer mesh folds it MORE one-way, and three repeats do the same: the accordion is not a resolution or size effect. A rigid Miura that folds this
deep along x must also shorten along y (Liu eq. 3); the shell keeps y at its flat length, so it must be absorbing the zigzag in-plane (membrane
shear / stretch at the band turns) instead of forming the second fold family. NEXT (session 3): measure the shell's in-plane strain at the band
turns; test the membrane-to-bending stiffness ratio (thickness h) and the sign rule of the per-cell curvature (kx = -k, ky = +k) against the
zigzag; Liu Fig. 3 shows the real fabric's second folds at the band turns.
- Membrane hypothesis TESTED and rejected (same day): in-plane strain of the shell grid against its flat grid: Liu half edge strain p95 1.6 % (x) /
  2.1 % (y), shear angle p95 4.7 deg (max 13.8); Anas zigzag (folds both ways) 3.3 % / 2.3 %, 3.9 deg (max 30.2). The Liu sheet is nearly
  isometric: its accordion is a pure bending mode, straight pleats along the wales that follow the stripes' curvature only on average.
- Working explanation: a Miura sheet needs FLAT facets and SHARP hinges (Liu eq. 1-5; the parallelograms of Liu Fig. 3b); the shell gives every
  stitch cell its own natural curvature (Niu et al. per-cell kx, ky), so the facets are curved and the cheapest isometric fold is a straight
  pleat. CANDIDATE FIX (session 3, to source): natural curvature concentrated at the knit / purl boundaries (hinges) and much smaller inside
  one-type regions (facets), then check that Liu's pattern folds two ways and Pattern 1 / Anas still fold as before.
- Hinge prototype TESTED and rejected (scratchpad shell_hinge.py, wraps shell_sim.build; 33 % of triangles in boundary cells): curvature kept
  in full at boundary cells and scaled to 20 % inside: plan 32.2 x 27.8 mm (fold turn 0.38 / 0.04 rad); 0 % inside: 36.8 x 27.7 mm. Shallower,
  still ONE-WAY (y stays at its flat 27.7 mm). So flat facets alone do not make the Miura.
- Next hypothesis (session 3): the shell's natural curvature is an AXIS-ALIGNED saddle per cell (kx = -k, ky = +k, Niu et al.); a saddle cannot be
  met by an isometric sheet (Gaussian curvature 0), so the sheet satisfies kx along straight lines (pleats along y) and drops ky. At Liu's
  diagonal knit / purl boundaries the crease should lie ALONG the boundary; test a curvature jump oriented by the local boundary direction
  (normal to the boundary) instead of axis-aligned cell curvature, and check against the zigzag's rigid-Miura y contraction (cos of the leg
  angle, ~0.59 for the half-scale legs of 6 wales x 6 courses).
- ORIENTED-CURVATURE PROTOTYPE (same afternoon; docs/research/proto_shell_oriented_curvature.py, scratch only, NOT in the model): each cell's
  Niu saddle (kx = -k, ky = +k) rotated so its x axis is the normal of the nearby knit / purl boundary (gradient of the stitch-type field smoothed
  over sigma cells); cells away from boundaries unchanged. Liu half-scale pattern, same shell settings:
  | run | plan x / flat (ratio) | plan y / flat (ratio) | fold turn x / y (rad) | thickness |
|---|---|---|---|---|
  | standard (axis-aligned) | 10.4 / 38.1 (0.27) | 28.2 / 27.7 (1.02) | 2.10 / 0.17 | 8.6 mm |
  | oriented, sigma 1 cell | 35.0 / 38.1 (0.92) | 18.6 / 27.7 (0.67) | 0.72 / 2.40 | 9.2 mm |
  | oriented, sigma 2 cells | 33.8 / 38.1 (0.89) | 24.8 / 27.7 (0.90) | 0.13 / 0.60 | 6.3 mm |
  The FIRST TWO-WAY fold of Liu's zigzag in the fold guide: orienting the curvature to the boundaries makes the second fold family appear. NOT
  ADOPTED: knit loops physically curl along their own wale / course axes (Niu et al.), so a rotated saddle needs a physical justification and a
  source; and for Pattern 1 (axis-aligned blocks) the rotation SWAPS kx / ky at the horizontal boundaries, which would change Pattern 1's
  accepted fold. SESSION 3: find the physical basis (literature on knit / purl boundary curl, Liu Fig. 3, Mahadevan's checkerboards), test the
  rule on Pattern 1 and Anas, then a yarn fold + course pull of Liu half-scale with it.
- EVIDENCE AGAINST the oriented rule (read 12-13 ~16:50, Niu, Dion & Kamien 2024, arXiv:2408.08409, the source of the shell's per-stitch
  curvature): natural curvature b0 = -diag(kx, ky), axis-aligned and fixed per stitch type; 'interfaces between regions of knit and purl stitches
  often do not correspond to regions of large fabric curvatures or folds'; for their knit / purl Miura-Ori pattern (Fig. 3a) the fold lines 'run
  directly horizontally and vertically instead of following the diagonal interfaces' (simulation and knitted nylon sample; comparison only
  visual). So the standard shell reproduces THAT paper's behaviour, and rotating the curvature is not supported in general. Liu's wool C12-W12
  (Fig. 3b, parallelogram facets) does fold as a Miura: what differs (scale of the blocks: Liu 12 x 12 stitches vs the Miura-Ori of Niu; yarn;
  the 3-day relaxation; tightness) is the open question for session 3. The oriented prototype stays a diagnostic, not a model change.
- And on Pattern 1 the oriented rule changes the accepted fold drastically: strip shell guide (48 x 20) standard 19.4 x 14.9 mm of a flat 31.8 x
  55.4 (ratios 0.61 / 0.27, fold turn 0.24 / 0.43 rad) -> oriented 30.9 x 40.3 mm (0.97 / 0.73). Rejected as a model change (12-13 16:50).

### 6.24 Jaws clamp as a person does (session 2, 2026-12-13 18:30; K: "you aren't gripping it properly, like how a person will clamp it in real life ... a very small section unfolds at the edges ... so that a waist forms"; "make it as real lifey as possible")
- WHY THE OLD RULE WAS WRONG: --clamp-flat (6.19, 6.20) PLACED the gripped rows in their as-knit in-plane shape (full flat width) and guessed how the
  next rows fade. No jaw does that: a jaw only closes in the thickness direction; the in-plane width of the gripped end is whatever the fabric takes
  when it is smoothed flat. The forced width tore the yarn on every deep fold tried: Liu half (stage 0.2 -> 1130 %, 6.19), and K's page check on the
  8 x 8 'review' model (webui/results/20261213-160946/strain/wale.log, 12-13 18:00: stage 0.613 -> 0.619 still 9.8 %, run stopped "the ends cannot be
  pressed flat this way").
- NEW RULE (stretch_test --clamp-flat N, same option, so the page and sim_suite are unchanged): the real-life sequence of a strip test (ISO 13934-1
  clause 9.3 'Mounting of test specimens'; flat, parallel jaw faces closing on the specimen end, Instron's ISO 13934-1 note; the standards require
  no slippage in the jaws):
  (1) CLOSING, N stages: only the out-of-plane coordinate (z) of the gripped points is driven, to the as-knit thickness profile (built z) centred on
      the end's mean height; x and y are FREE (a hand smoothing the end flat while the jaw closes). The fabric itself decides how far the end spreads
      and how far into the body the unfolding reaches; nothing is guessed (the --clamp-flat-decay guess is removed).
  (2) LOCKED: all three coordinates of the gripped points fixed (friction, no slip) for the settle and the pull. The gauge is measured between the
      CLOSED jaws. A closing stage that breaks a yarn or passes yarns through each other is undone and halved (as before).
  Recorded per run: stretch_summary.json clamp_flat.jaw_width_folded_mm / jaw_width_closed_mm / jaw_width_built_mm (how far the jaw opened the end).
- Assumptions to state: the jaw faces are parallel to the fabric's mean plane (z = out of plane), the jaw grips the full width (jaws wider than the
  specimen), the yarn is pressed to its as-knit thickness profile (no extra flattening of the yarn under jaw pressure), friction during the closing is
  neglected (the hand smooths the end), no pre-tension (ISO 13934-1 prescribes one; its value is behind the paywall: not applied). N is numerical.
- Test: tests/test_clamp_flat.py (curled end pressed flat in z, curl opened, closing logged, resume keeps the run's clamping). Runs: Liu half WALE
  (stretch-LiuHalf-jaww-c1) and Anas zigzag COURSE (stretch-AnasZigzag-jawc-c1) on Kaggle CPU as soon as a slot frees (5 / 5 busy at 18:10).
  The old-rule runs (stretch-LiuHalf-flatc-c1, stretch-AnasZigzag-flatc-c1, GPU stretch-LiuHalf-flatw-g2) are kept as the 'before' comparison.

### 6.25 Every pull step held until the grips balance (session 2, 2026-12-13 19:00; plan item 'fix the course-pull equilibrium')
- Cause recalled (6.12, 6.18, day log 12-12 23:25 / 12-13 00:20): one solve of 20 rounds per step leaves a slow coherent interior mode; the two clamp
  reactions then differ by MORE than the force (c1 / c3 ratio 1.3-1.4), and 8 extra solves at a fixed grip moved nu +0.036 -> +0.048 (imbalance
  0.70 -> 0.38). The solvers' per-vertex gradient test does not see this mode, and a uniform shift does not remove it (probe, 00:20).
- FIX (stretch_test, default ON for new runs): after each step (and after the yarn cuts) the same grip is solved again until the grips balance,
  |imbalance| <= 0.1 x |force| + 0.02 N (--balance-tol, --balance-floor; numerical choices, UNSOURCED), at most 10 extra solves (--balance-max).
  This is Newton's third law at rest (the near and far jaws pull equally), so it is a physical test of equilibrium, not a tuned constant. Every
  row of stretch_curve.csv now records balanced (True / False) and balance_solves; graphs should read only balanced rows, or state the share.
  Cost: up to 11 solves per step instead of 1. Tested: tests/test_stretch_rupture.py (every pre-break step balanced).
- JAW DEPTH FROM THE BENCHMARKS' OWN TESTS (session 2, 19:00): Liu 2010 p. 860: specimens cut 170 mm (course) x 150 mm (wale), "clamped at its two
  ends with a gauge length of 150 mm", pulled along the courses, markers in the centre "to reduce the clamp effect" -> ~10 mm in each jaw = 0.059 of
  the specimen length. Anas 2022 (Sec. 2, test method): samples 100 x 150 mm "cut to size to fit into the jaws", effective 100 x 100 mm, jaws moved
  in 10 mm steps to 100 mm -> 25 mm in each jaw = 0.167 of the length. Model jaws scaled to the same share of the piece: Liu half (24 columns /
  rows) --grip 1.4, Anas zigzag (24 rows) --grip 4. (Pieces are smaller than the specimens; the SHARE in the jaws is what is kept.)

### 6.26 Data point for session 3 (the network contraction across, 6.12): how hard the crossings are pressed during a pull (session 2, 19:10)
- Strip wale pull w4 (stretch-P1strip-w4-s2), per-vertex closest other-yarn axis distance / 2R (R = Neckar free radius 0.182 mm; stiff core 0.69 R),
  over the vertices in contact: step 0 p10 / median / p90 0.87 / 0.93 / 0.98; grip 1.35 (1.0 N) 0.82 / 0.88 / 0.96; grip 2.42 (36.5 N, first
  break) 0.68 / 0.68 / 0.87: at the break HALF the contacts are pressed to the core (packing 0.37 / 0.68^2 = 0.80 = Neckar's maximum 0.8). The minimum
  in stretch_curve.csv (closest_over_2R) reaches the core already at grip ~1.3 on c1 / c3 / w4.
- Reading (not yet a conclusion): at high load the yarn network contracts across partly by flattening the yarn at the crossings to the core. Real
  yarns do flatten (El Messiry 2023 transverse compression, already the soft-layer source), so this is physical in kind; whether the soft layer is too
  soft at the forces of the auxetic range (< 1-2 N) is the session-3 question (compare the soft-layer law with El Messiry's measured pressure-
  thickness curve at the contact forces of the pull).
- CHECKED AGAINST EL MESSIRY & ELTAHAN 2023 (session 2, 19:30; J. Ind. Textiles 53; Table 1, Fig. 6, text p. 8): ring-spun cotton yarns lose at most
  16-26 % of their thickness under increasing pressure (most of it below 6 N/cm^2), then harden asymptotically; the two yarns nearest ours (sample 4:
  52 tex, 800 TPM, -26 %; sample 6: 50 tex, 700 TPM, -24 %; ours 59 tex, 398 TPM) -25 %. Their reference thickness is the yarn as measured (cross-
  section packing 0.51, Fig. 3e), ours the Neckar FREE radius (packing 0.37-0.38): in our units the measured minimum thickness is 0.75 x sqrt(0.37 /
  0.51) = 0.64 of 2R, below the model's stiff core (0.69). So the core does NOT let the yarn flatten further than measured: this source gives no
  ground for a stiffer core, and the crossings pressed to the core at the break (above) are within real cotton behaviour. The contraction question
  (6.12) stays open for session 3 with the yarn compression ruled out as the obvious culprit (the soft-layer modulus at light load is this paper's).
- HU 2011 (the Pattern 1 family; session 2, 19:45): Hu, Wang & Liu 2011 (TRJ 81(14), p. 1494, Fig. 1) measured nu on a KES tensile tester with a
  microscope reading two marks (transverse) and the KES axial strain; no specimen size given. The KES-FB1 specimen is 20 x 20 cm (Assefa 2024,
  KES-FB1-AUTO-A, 2.2.5), held across its full 20 cm width; the chuck gap is NOT confirmed by a source read (commonly quoted 5 cm; one patent lists a
  2.5 cm effective tensile length; the Kawabata manual was not reachable): UNSOURCED. Either way Hu's specimens were very WIDE and SHORT between the
  jaws (L/W 0.125-0.25) with 37-44 % of the length in each chuck: the jaws constrain the whole gauge far more than in Liu's (150 x 150 mm gauge) or
  Anas's (100 x 100 mm) tests. For a Hu-like pull of the full Pattern 1 piece (k15, 60 wales along the courses) the jaw share 0.375 gives --grip 22
  columns at each end (gauge 16 columns); flagged with the chuck-gap caveat. NOTE: K's gap (c) (the model piece's aspect vs the test's) matters
  most here: a wide short gauge suppresses the lateral contraction near the jaws, the transverse marks of Hu sit in the middle of a 5 cm gauge.

### 6.27 Fold-guide literature for the one-way Liu fold (session 2, 20:00; session-2 research item, input for session 3)
- Sun, Pepper & Breen (AUTEX 2026, Drexel; yarn-level, on the SAME Wadekar yarn geometry as this project; straight stress-free yarn reference, strut
  contacts, no collision / friction, uncalibrated, "qualitatively accurate" by their own statement): folds come from the knit/purl TRANSITIONS with an
  orientation-dependent sign: along a course, knit->purl bends backward and purl->knit forward (2 x 2 rib); along a wale the opposite (double garter).
  This is a boundary-ORIENTED rule: the physical basis that session 1's oriented-curvature prototype (6.23) lacked, from a yarn-level model rather
  than the continuum one of Niu et al. Their ZIG-ZAG pattern (Fancy2, Fig. 9) gives "slightly wavy vertical folds" = ONE fold family, in the
  simulation AND in their real knitted sample (Fig. 9c). So a knit/purl zigzag can genuinely fold one way; a two-family Miura is not automatic.
- Niu, Dion & Kamien, PNAS 2025 ("Geometric modeling of knitted fabrics"; the published version of the shell's source): the Miura-Ori knit pattern
  folds along axis lines, not along the diagonal interfaces (as noted in 6.23).
- Jeong et al. 2025 (arXiv:2511.01272, knitted origami): a clean knitted Miura-ori needed heat-fusible yarn to make RIGID panels (plus tuck / twist
  stitches); knit/purl alone gave the fold direction but the panels bent and curled. Consistent with Liu 2010 p. 862 (facets deform, NPR falls short
  of the rigid theory).
- READING FOR SESSION 3: the model's one-way accordion for Liu's half-scale zigzag is not by itself a defect: whether a zigzag forms a Miura depends
  on block size / aspect (Liu's C12-W12: 12 x 12 blocks, wool 2/28 Nm, relaxed 3 + 3 days). The oriented rule has a yarn-level basis (AUTEX 2026) and
  can be tested as an option on Liu FULL scale (12 x 12 blocks), not adopted by default without a Pattern 1 / Anas check (6.23). New benchmark lead:
  Luan, West, DenHartog & McCord 2020, "Auxetic deformation of the weft-knitted Miura-ori fold", TRJ 90(5-6) 617-630 (not yet obtained).
- THE WAIST IN THE LITERATURE (session 2, 20:10): Luan, West et al. 2023 (Textiles 3(3) 18, open access, p. 2): in a strip test of conventional or
  NPR knit fabric "the fabric deformation in the lateral direction gradually narrows or expands, reaching a critical value at the middle line", and
  "the fixture of the clamps/hands limits the deformation on both ends of the fabric specimen": the jaws pin the width at the ends, the body narrows
  (or, auxetic, widens) most at mid-gauge. This is the waist profile K described and what stretch_report's waist.png now measures; it is also why
  every benchmark (Liu, Hu, Anas, Luan) reads the transverse strain in the MIDDLE, as the model's tape rectangle does. Luan's own test: clamps on
  two edges along the wales, 5 mm/min (quasi-static), stopped when the fabric was pulled flat.
- BUILT (session 2, 20:20) as an OPTION, default OFF (every existing run bit-identical; test tests/test_shell_orient.py): shell settings key
  "curvature_orient": {"sigma": cells, "thresh": share} turns each triangle's saddle to the local knit / purl boundary normal (shell_sim.orient_angles,
  rest_tensor th=; plate bending only), passed by shell_run.py and by shell_fold's path recomputation. Session 3: run Liu full scale (12 x 12 blocks)
  and the Pattern 1 / Anas zigzag shells with and without it on Kaggle CPU before any default changes (6.23: it flattened the Pattern 1 strip guide).

### 6.28 Faster routes to nu, eps_long, eps_trans from zero force to break (session 2, 19:20; K asked for an efficient way, with literature)
What the literature uses, and what applies here (found by search 2026-12-13; only the parts named were read):
1. PREDICTOR-CORRECTOR CONTINUATION (the standard way to follow a quasi-static load path; Allgower & Georg, Numerical Continuation Methods, Springer
   1990 / SIAM 2003, paid, not downloaded): each step starts from a PREDICTION of the next equilibrium (tangent or secant extrapolation of the path)
   and a corrector (the solver) only removes the small error. The model's steps started from an affine guess (every free point shifted in proportion
   to its material position), which ignores how the folds actually move, so each step re-solved the whole unfolding. BUILT: stretch_test
   --predictor secant (the previous step's increment, scaled; the jaws still move exactly); same equilibria on the rupture test fixture
   (tests/test_stretch_rupture.py); OPT-IN until a benchmark pull shows its round counts and its curve against the default (with friction the
   start guess could select a different equilibrium in principle). Expected gain: fewer rounds per step, most where the grip-balance loop (6.25)
   would otherwise take extra solves.
2. RELAXATION BEFORE LOADING, THEN QUASI-STATIC STEPS (Ding et al., arXiv:2307.12360, explicit yarn-level dynamics of knits: relax as the
   experiment does, then pull quasi-statically; J-shaped curve from bending- to stretching-dominated): this IS the model's sequence (fold, jaw
   closing, settle, steps). Explicit dynamics with mass scaling (the Abaqus/Explicit route) only pays on a GPU with many small steps; GPU = FIRE here,
   and the quota is spent.
3. HOMOGENISATION / REDUCED-ORDER ENERGIES (Sperl, Narain & Wojtan 2020, "Homogenized yarn-level cloth", ACM TOG 39(4); volumetric homogenisation,
   arXiv:2405.12484, ~100x faster than yarn level; reduced-order knit energy for FEA, arXiv:2501.07567): a continuum energy fitted to many yarn-level
   tests. Fast, but it needs the yarn-level tests first and removes the loop-level mechanism (folds opening vs loops contracting, 6.12) that decides
   the sign of nu here; and K excludes the infinite (periodic) version. Not adopted; worth one paragraph in the report as the route for large pieces.
4. GEOMETRY ONLY, NO PULL: Liu 2010 eq. 5 (rigid Miura facets: nu(eps) from theta_0 and gamma of the RELAXED fabric; width_split.py --fold already
   fits them) gives the kinematic upper bound of the auxetic curve instantly; Luan et al. 2023 estimate nu from TWO states only (relaxed and pulled
   flat, coefficients K1, K2), and report values above the grid method. Both give no force axis and no break, so they cannot replace the pull for
   K's three graphs; they are cheap CHECKS: the model's pull must lie between 0 and the rigid bound, and its end state can be compared with Luan's
   two-state estimate.
5. Already in place and the biggest savings: --stop-at-break (no steps after the first break), the coarse step (5 %) far from the break and the
   fine step (1 %) near it, the stall rule, and checkpoints so Kaggle sessions continue a pull.

### 6.29 Rigid-fold bounds of the benchmark folds, before their jaw pulls land (session 2, 19:25; width_split.py --fold, Liu eq. 3 / 5)
- Anas zigzag (fold-AnasZigzag-24x24-c1-s2): fold ratios courses 0.972 / wales 0.714 -> theta_0 0.795 rad, gamma 0.814 rad: a rigid Miura with this
  geometry gives nu -0.94 at 1 % course strain but is FULLY OPEN at only 2.9 % (data/benchmarks/anas2022_zigzag_model_fold_theory_course.csv);
  with the other assignment of the ratios, nu only -0.06. Anas 2022 Fig. 14 (cotton zigzag, course) is auxetic to ~40 % (-0.20 at 10 %, 0 at 40 %).
  CORRECTION (19:30, same session): an earlier line here read the 'fully open before 0.33' message as an opening AT 0.33; the full opening is at 2.9 %.
  So the model's zigzag fold is nearly FLAT ALONG THE COURSES (0.97; Liu C12-W12 relaxed 0.58 / 0.41): it folded mainly one way (wales 0.71), the
  same one-family folding as the Liu half piece (6.14, 6.23, 6.27). With this fold the course pull cannot reproduce Anas's auxetic range, whatever
  the jaws: the fold guide (session 3; option curvature_orient) is the decisive fix for the headline claim, not the clamping.
- Liu half (20261212-224636): accordion, ratios 0.145 / 0.986 -> rigid course nu only -0.03 (6.14): its COURSE pull cannot be strongly auxetic
  whatever the jaws do; its WALE pull (the TM axis, first negative nu of the model, -0.21 at 5 % with folded clamps) is the informative jaw test.
  Queue order changed accordingly: Anas zigzag course (--grip 4), Liu half WALE (--grip 1.4), then Liu half course.
- SHELL BASELINE (metrics.json shrink_x / shrink_y; fold ratio = plan / flat): Anas zigzag 0.98 (courses) / 0.76 (wales); Liu full C12-W12 0.44 / 1.01;
  Pattern 1 strip 0.61 / 0.27; Pattern 1 full (k15) 0.32 / 0.78. The two ZIGZAG benchmarks fold ONE way in the shell itself (Liu along the courses,
  Anas along the wales), Pattern 1 both ways. Test pushed next: webui/results/shell-orient-cmp-c1 (std / curvature_orient sigma 1 / sigma 2 for each).
  Success = Anas and Liu fold both ways (ratios < ~0.8 in both directions, Liu C12-W12 relaxed 0.58 / 0.41) while Pattern 1 keeps its two-way fold.

### 6.30 Strain and nu measured the way each benchmark measured them (session 2, 19:55; K: "make sure we get perfect strain, NPR values")
- Literature: Smith, Wootton & Evans 1999 (Exp. Mech. 39, 356-362, doi:10.1007/BF02329817; paywalled, abstract read): for highly nonlinear materials
  nu is a FUNCTION of strain and its value depends on how strain is defined (secant vs incremental, engineering vs true); a comparison must use the
  same definition as the data. The benchmarks do NOT all measure the same way:
  * Liu 2010 eq. 6-7 (p. 860): both strains between markers of a CENTRAL marked area (5 pairs averaged), engineering, against the start = the
    model's tape rectangle ('tape').
  * Hu 2011 eq. 1 (p. 2, Fig. 1): axial strain from the KES tester = GRIP displacement / gauge; transverse from two central marks (microscope)
    ('grip_marks').
  * Anas 2022: axial = jaw extension / 100 mm gauge (their 10 mm steps); the width read against a scale behind the whole specimen ('grip_width');
    their equations (1)-(3) are images on a page that refuses automated download (publisher 403): engineering secant ASSUMED, not read.
- BUILT: every benchmark file carries '# protocol:'; stretch_report draws, next to the tape curve, the model's nu with the protocol of each overlaid
  paper (Hu: grip strain + central marks; Anas: grip strain + mid-gauge full width) and writes nu_protocols.csv (all three per step).
- WHY IT MATTERS (measured on stretch-LiuHalf-c1, folded clamps): at grip strain 0.05 the central tape strain was 0.084 (the middle stretches more
  than the gauge because the clamped ends stay folded); nu by the three definitions +0.010 / +0.017 / -0.004 at that step. With jaws the ends are
  pinned flat, so grip and tape strains differ further: the x-axis and nu of a model point depend on the protocol by tens of percent.
- GAUGE LENGTH (same session): a tester's gauge is the distance between the jaws' INNER edges (Liu 150 mm, Anas 100 mm); the model's steps move the far
  jaw by eps_grip x the jaw-CENTROID distance. stretch_test now records gauge_jaws_mm and gauge_inner_mm at step 0, and the Hu / Anas protocol curves
  use extension / inner gauge (with --grip 4 on a 24-row piece the centroid distance is ~20 % longer than the inner gauge, so the grip strain would
  otherwise read ~20 % low).

### 6.31 Liu C12-W12: matrix checked, calibration targets for the fold (session 2, 19:45; Liu 2010 Table 1 and Fig. 1-2 read from the rendered PDF)
- MATRIX OK: Table 1's C12-W12 unit cell is a chevron pointing along the COURSES (reverse-loop band moving 1 wale per course, reversing every 12
  courses); the model's decoded matrix is the same. The relaxed photo shows zigzag ridges running along the WALES.
- TARGETS from Liu's own eq. 3 with the measured relaxed values (gamma 1.23, theta_0 0.62 rad), AF = course direction (the pull direction, nu_AF):
  fold ratio along the COURSES AF/AF_open = cos(gamma)/cos(theta_0) = 0.41; along the WALES BE/BE_open = sin(theta_0)/sin(gamma) = 0.62.
- MODEL SHELL (Liu full, fold-LiuC12W12-48x48-s1): courses 0.44 (target 0.41: GOOD), wales 1.01 (target 0.62: MISSING). The shell makes Liu's
  accordion to the right depth but not the second (zigzag) fold family that shortens the wales; in a rigid Miura the two are coupled (one degree of
  freedom), so the shell's folds are not following the zigzag boundaries. This is the quantitative calibration target for session 3's fold work:
  wales 0.62 with courses 0.41, from parameters inside Niu's tuning range or the boundary-oriented rule (AUTEX 2026), checked on Pattern 1 too.
- Facet angle: the as-knit facet of the model (boundary 1 wale per course, C/W 0.72) is 36 deg to the course line; Liu's gamma (70 deg) is
  measured on the RELAXED, deformed facets and the text does not state how Fig. 1(b) is oriented on the fabric, so gamma is not used to check the matrix.

### 6.32 Why the zigzag benchmarks fold one way in the shell: the axis-aligned saddle barely drives diagonal creases (claude2 sandbox, 2026-12-13 20:05)
- MECHANISM: in the shell (shell_sim.py; Niu, Dion & Kamien PNAS 2025) every stitch has the axis-aligned saddle S = s diag(-k, +k) (s = +1 knit, -1 purl).
  A crease ALONG a knit / purl boundary with in-plane unit normal n is driven by the jump of the normal curvature n.S.n across it: 2k |cos 2a|, with a the
  angle of n from the course axis, measured in mm. A boundary along a wale or a course gets the full 2k; a boundary at 45 deg in mm gets nothing (there
  the saddle is a pure twist). Liu's band moves 1 wale per course: its boundary normal lies atan(W/C) from the courses, so |cos 2a| = 0.31 at the
  model's C/W 0.72, and 0 at C/W 1. Any realistic stitch aspect (C/W ~0.7-0.85) keeps it weak.
- MEASURED (scripts/tools/boundary_drive.py, test tests/test_boundary_drive.py; boundary-weighted mean of |cos 2a| over cells next to a transition,
  normal from the stitch field smoothed over 1 cell as in shell_sim.orient_angles; 'weak' = |cos 2a| < 0.5):
  | pattern (settings of webui/results/shell-orient-cmp-c1) | mean |cos 2a| | weakly driven share | median normal angle |
  |---|---|---|---|
  | Liu C12-W12, 48 x 48, CPI 22 / WPI 16 | 0.305 | 96 % | 54 deg |
  | Anas zigzag, 12 x 12 unit, W 1.00 / C 0.76 mm | 0.297 | 81 % | 48 deg |
  | Pattern 1, 20 x 48 | 0.913 | 8.5 % | 73 deg |
- READING: the shell's curvature drives the zigzag benchmarks' boundaries at only ~30 % strength, so the sheet folds by the full-strength axis-aligned
  corrugation instead: straight pleats along one axis, the accordion of 6.14 / 6.23 / 6.29. Pattern 1's block boundaries are axis-aligned (91 %) and
  it folds both ways. This one number explains (i) the shell baseline of 6.29 (both zigzags fold one way, Pattern 1 both ways), (ii) Niu, Dion &
  Kamien's own report that their knit / purl Miura-Ori folds along axis lines, not along its diagonal interfaces (6.23), and (iii) why the oriented-
  curvature prototype (6.23) folds Liu both ways: turning the saddle to the boundary normal restores the full drive (|cos 2a| = 1 by construction).
- CONSEQUENCE (wording tightened in the session-2 review): the one-way fold is EXPLAINED by the MODEL'S CURVATURE LAW (per-stitch axis-aligned
  saddle, no boundary term); boundary_drive is a first-order (linear) estimate, so it does not by itself exclude the solver or the start state. The stuck-fold / seed / iteration tests (webui/results/shell-orient-cmp-c1: liu_seed1-5, liu_it5000, liu_fnewton) still close the
  solver question, but this mechanism predicts they will not change the fold family. A two-family Miura for Liu needs a physically sourced
  BOUNDARY term: the yarn-level transition rule of Sun, Pepper & Breen (AUTEX 2026; 6.27): a crease at every knit / purl transition, with a sign set
  by the transition's direction (course or wale). NEXT (sandbox): build that hinge term from the course and wale transitions, as an option, and
  test it on the Liu, Anas and Pattern 1 shells.
- CAVEAT: this is a geometric measure of the drive, not a fold simulation; it ignores the isometry constraint that couples the two fold families.
- ADDENDUM (20:10, K's question "maybe the 45 degree thing is because of yarn stiffness?"): YES, it depends on stiffness. With an ORTHOTROPIC bending
  stiffness (D11 course, D22 wale, D12) and UNEQUAL natural curvatures (kx, ky), the crease drive at a boundary with normal angle a is
  |M0x cos^2 a + M0y sin^2 a| with M0 = D kappa0 (M0x = D11 kx + D12 ky, M0y = D12 kx + D22 ky); it vanishes at tan^2 a* = -M0x / M0y, which is 45 deg
  ONLY for the shell's defaults (isotropic, |kx| = |ky|). Sweep (boundary_drive.py --kx --ky --d22 --d12; relative drive, Liu / Anas / Pattern 1):
  | assumption | zero-drive angle | Liu | Anas zigzag | Pattern 1 |
  |---|---|---|---|---|
  | shell defaults (Niu: kx = -k, ky = +k, isotropic, nu 0.4) | 45.0 deg | 0.31 | 0.30 | 0.91 |
  | course curl 1.9 x wale curl (|ky/kx| 0.53), isotropic | 67.9 deg | 0.30 | 0.37 | 0.45 |
  | wale curl 1.9 x course curl (|ky/kx| 1.88), isotropic | 22.1 deg | 0.55 | 0.49 | 0.65 |
  | equal curl, wale bending 2 x stiffer (D22/D11 2) | 28.7 deg | 0.50 | 0.43 | 0.69 |
  | equal curl, wale bending 0.5 x (D22/D11 0.5) | 61.1 deg | 0.22 | 0.33 | 0.52 |
  (the 1.9 ratio is from the yarn model's endless-tile curvature kx +0.32 / ky -0.17 per mm, CLAUDE.md 2026-12-09, older settings; which shell axis it
  maps to is NOT verified, so both assignments are shown.) READING: realistic anisotropy changes the zigzag boundary drive by a factor ~2.5 either
  way and also changes Pattern 1's: the shell's generic Niu values (equal curls, isotropic plate) are not a safe basis for a pattern whose fold is
  unknown. ENGINE CONSEQUENCE (for independent patterns): the shell's per-stitch constants (kx, ky, D11, D22, D12, D66, membrane) should be MEASURED
  from the yarn-level model of the user's own yarn and stitch (knit and purl unit cells: endless-tile natural curvature + virtual KES bending in both
  directions, tile_sim --do kes), not taken from Niu's generic values; then the fold guide is calibrated per yarn, not per benchmark. Plan in the
  sandbox worklog (claude2_work/WORKLOG_CLAUDE2.md).
- MEASURED ANISOTROPY (sandbox research, 20:15; details claude2_work/research_stiffness_anisotropy.md): Assefa & Govindan 2024 (IJFTR 49:63-71, Fig. 3a,
  KES-FB2, 16 tex carded ring-spun cotton single jersey, 4 twist levels; values read off the chart, +-0.005): B wale / course 0.03/0.02, 0.08/0.06,
  0.12/0.10, 0.145/0.12 gf cm^2/cm -> D22/D11 ~1.2-1.5 (mean ~1.3). With D22/D11 1.3 (D12 0.4 sqrt(D11 D22), equal curls): zero-drive angle 38.8 deg;
  Liu 0.40 (was 0.31), Anas 0.32 (0.30), Pattern 1 0.80 (0.91). Measured stiffness anisotropy alone helps Liu only a little. Amanatides et al. 2022
  (TRJ, doi:10.1177/00405175221099670, Table 3 p. 15, pp. 16-17; wool): horizontal knit/purl boundaries need 1.3-2.8 x the unrolling force of vertical
  ones, and unbalanced patterns folded "skewed diagonally" - the two fold families are NOT equally strong, as the shell's equal curls assume. Niu,
  Dion & Kamien 2025 use an isotropic sheet with kx = -1, ky = +1 (p. 4). The curl ratio |ky|/|kx| for cotton is NOT FOUND in a source: it must
  come from the yarn model (worklog NEXT 0). No twist (D66) data for knits found.
- SESSION-2 REVIEW of this rework (merged 08050b4): boundary_drive logic checked (crease drive = jump of the natural moment projected on n n; the
  45 deg blind spot follows for equal, opposite curls with isotropic D); the orthotropic energy is the standard Kirchhoff form (isotropic limit
  d12 = nu, d66 = (1 - nu)/2 reproduced). GAP FIXED: shell_fold recomputes the shell path for the yarn fold and did not pass kappa_xy_scale /
  bending_aniso, so a run using them would have guided the yarn along a different path (end_diff check only); it now uses the run's own curvatures
  and bending law, and refuses init_shell runs (diagnostics, not retraceable from flat). Measurement-based values for D22 / D11 and the curl ratio
  are still missing (as stated above); the options stay OFF until sourced.

### 6.33 Shell calibration batch, Anas zigzag + Pattern 1 (session 2, fetched 20:50; webui/results/shell-orient-<job>; fold ratio = plan / flat)
| run | Anas courses | Anas wales | P1 courses | P1 wales |
| std (control) | 0.982 | 0.761 | 0.612 | 0.270 |
| or1 (curvature_orient sigma 1) | 0.829 | 0.944 | 0.973 | 0.726 |
| or2 (sigma 2) | 0.877 | 0.958 | 0.846 | 0.645 |
| h05 (h x 0.5) | 0.991 | 0.811 | 0.659 | 0.873 |
| k15 (kappa x 1.5) | 0.913 | 0.494 | 0.561 | 0.257 |
| h05or1 | 0.859 | 0.947 | - | - |
| k15or1 | 0.579 | 0.907 | - | - |
- Controls reproduce the earlier shells exactly (Anas 0.982 / 0.761, P1 0.612 / 0.270): the batch is deterministic.
- The boundary-oriented rule SWITCHES the Anas fold family (folds along the courses instead of the wales) instead of adding the second one, and it
  destroys Pattern 1's two-way fold (0.97 / 0.73). No variant gives Anas two fold families. Consistent with 6.32: rotating the saddle restores the
  crease drive along the diagonal boundaries but removes it along the axis-aligned ones; a two-family fold needs BOTH (a boundary term on top of the
  per-stitch saddle, e.g. Sun / Pepper / Breen's transition rule), not a rotated saddle. curvature_orient stays OFF. kappa x 1.5 deepens Anas's
  one-way fold and leaves Pattern 1 almost unchanged. Liu batch (13, incl. the seed / settling tests) still running.

### 6.34 Which rule can drive the zigzag creases: transition rule vs unequal curls (session 2, 21:05)
- The Sun / Pepper / Breen transition rule as stated (course transitions bend one way, wale transitions the opposite) has the SAME form as the jump
  of Niu's saddle across a boundary (2k |cos 2a|): adding it on top only rescales the existing drive and keeps the 45-deg blind spot. Not a fix.
- Unequal curls (6.32): Amanatides et al. 2022 (wool, Table 3 p. 15) measured horizontal knit/purl boundaries needing 1.3-2.8 x the unrolling
  force of vertical ones = the moment ratio R = |M0y| / |M0x|; with the shell's nu 0.4 that is a curl ratio ky/|kx| = (R + 0.4)/(1 + 0.4 R) =
  1.12-1.51. boundary_drive (margin 2): Liu 0.31 -> 0.37 / 0.50 (weak share 97 % -> 97 % / 13 %), Anas 0.27 -> 0.29 / 0.44, Pattern 1 0.90 ->
  0.84 / 0.72. Liu's fabric is wool, so Amanatides' wool ratio is the matching source for the Liu benchmark. Shell batch prepared:
  webui/results/shell-curlratio-c1 (liu / anas / p1 x ky/|kx| 1.118 / 1.509, kappa_xy_scale [1, r]); judged on the Liu targets 0.41 / 0.62
  with Pattern 1 kept two-way. For cotton (Anas, Pattern 1) the ratio stays unsourced (yarn-model measurement, 6.32).
- Singal et al. (arXiv:2302.13467; checked for a fold mechanism or a curl ratio): neither (in-plane stretching of stockinette / garter / rib /
  seed only).
- COTTON SOURCE for the curl ratio (21:25): Ucar 2000 Part 1 (J. Text. Eng. 46(4), Table 1 p. 116; cotton plain knit, Castigliano loop model,
  checked against Postle & Munden's worsted values 0.04 / 0.175 g cm): the loop moment that drives top / bottom curl (Mx, about the course axis =
  our ky) is 5.1-6.6 x the side-curl moment (My = our kx) over tightness factors 11-17 and yarn bending rigidity 0.6-0.8e-2 g cm^2. As the
  natural-moment ratio R = |M0y| / |M0x| this gives ky/|kx| = (R + 0.4)/(1 + 0.4 R) = 1.83-1.92 (taken 1.87). boundary_drive (margin 2) at 1.87:
  Liu 0.56 (weak share 13 %), Anas 0.52 (50 %), Pattern 1 0.68 (33 %). Ucar is a model, Amanatides a (wool) measurement of the unrolling force
  (which also contains the bending stiffness); the batch spans both: 1.12, 1.51 (Amanatides), 1.87 (Ucar cotton).

### 6.35 Liu shell batch: stuck-fold, settling and calibration tests (session 2, fetched 21:25; webui/results/shell-orient-liu_<job>)
| run | courses | wales | note |
| std | 0.437 | 1.013 | (targets Liu eq. 3: 0.41 / 0.62) |
| seed 1-5 | 0.437 | 1.013 | sheets differ by <= 0.015 mm from std: NOT a start-noise artefact (seed reaches the solver) |
| it5000 (5000 iterations per step) | 0.270 | 1.003 | the 2000-iteration shells were NOT settled: the course fold deepens 0.44 -> 0.27 |
| fnewton (FIRE + Newton) | 0.373 | 1.012 | |
| h05 | 0.236 | 1.004 | |
| k15 | 0.383 | 0.989 | |
| or1 / or2 | 0.787 / 0.802 | 0.843 / 0.518 | |
| h05or1 / k15or1 | 0.835 / 0.757 | 0.856 / 0.593 | k15or1: wales on target, courses too shallow; the oriented rule breaks Pattern 1 (6.33) |
- ANSWERS to the advice K relayed (19:50): (1) stuck fold: no; five seeds give the same fold. (2) settling: NO, the shells stop before equilibrium
  (every step at the 2000 cap, and 5000 iterations change the course ratio by 0.17); but settling does NOT create the wale fold (1.00 in every
  axis-aligned run). So the one-way fold is a property of the curvature law (6.32), not of the solver, and every existing shell / fold was made
  from an unsettled guide whose course fold is shallower than its own equilibrium.
- CONSEQUENCE: the curl-ratio batch (6.34, pushed 21:23, auxetic-yarn-1213212315-k) runs at 2000 iterations: valid for comparing variants, but
  the chosen variant must be re-run settled (iter 5000 or fire+newton) before it guides a yarn fold.

### 6.36 Curl-ratio batch: unequal curls do NOT make the second fold family (session 2, fetched 21:55; webui/results/shell-orient-curl_<job>)
| ky/|kx| | Liu courses / wales | Anas courses / wales | P1 courses / wales |
| 1 (std) | 0.437 / 1.013 | 0.982 / 0.761 | 0.612 / 0.270 |
| 1.12 | 0.454 / 1.005 | 0.983 / 0.713 | 0.567 / 0.339 (saddle) |
| 1.51 | 0.477 / 0.992 | 0.993 / 0.503 | 0.545 / 0.378 |
| 1.87 | 0.361 / 0.952 | 0.986 / 0.380 | 0.563 / 0.389 |
- The sourced curl ratios (Amanatides wool 1.12-1.51, Ucar cotton 1.87) deepen each pattern's EXISTING fold family (Anas wales 0.76 -> 0.38) and
  keep Pattern 1 two-way, but neither zigzag gains the second family. boundary_drive's linear estimate (Liu 0.31 -> 0.56) over-predicted: more
  drive along the diagonal boundaries is not enough for the sheet to crease along them. So, within Niu's continuum shell with sourced parameters,
  NEITHER the oriented rule (6.33, 6.35) NOR unequal curls produce Liu's two-way fold. Remaining candidate with a yarn-level basis: COMPLIANT
  boundaries (Singal et al., arXiv:2302.13467, Suppl. Note 8: the connecting yarn segments between a knit and a purl stitch have odd symmetry and
  'undergo extensile deformations by rotating into the fabric plane', unlike the even segments inside a block): a softer bending band along the
  knit/purl boundaries lets creases localise there (rigid facets + soft creases = Miura kinematics; cf. Jeong 2025, rigid panels needed).
- Also fetched: stretch-P1strip-c3-s2 (strip course pull, folded clamps, unsettled guide): grip 2.10, nu +0.039, no break; NOT resumed (default:
  old clamping + unsettled guide, superseded).

### 6.37 Compliant boundaries do not make the second fold family either (session 2, fetched 00:20 14 Dec; webui/results/shell-orient-soft_<job>)
| run (boundary bending x factor) | Liu courses / wales | Anas courses / wales | P1 courses / wales |
| std | 0.437 / 1.013 | 0.982 / 0.761 | 0.612 / 0.270 |
| soft 0.3 | 0.119 / 1.002 | 0.976 / 0.788 | 0.558 / 0.235 |
| soft 0.1 | 0.248 / 0.998 | 0.965 / 0.762 | 0.688 / 0.607 |
| soft 0.1 + ky/|kx| 1.87 | 0.273 / 0.822 (SADDLE: unstable) | 0.998 / 0.355 | - |
- Softer boundaries localise the creases but along the SAME family (Liu's accordion deepens to 0.12); the only partial two-way state is unstable.
- SUMMARY OF THE FOLD-GUIDE SEARCH (6.32-6.37): within Niu's continuum shell, none of (i) Niu's own tuning range (h, kappa), (ii) settling,
  (iii) a boundary-oriented saddle, (iv) sourced unequal curls (Amanatides wool, Ucar cotton), (v) compliant boundaries (Singal) gives Liu's or
  Anas's zigzag the two fold families measured on the real fabrics; Pattern 1 (axis-aligned blocks) folds two ways throughout. This is a
  documented limitation of the per-stitch-curvature shell as a fold guide for DIAGONAL knit/purl boundaries, consistent with Niu's own Miura
  pattern folding along axis lines (6.23) and Sun/Pepper/Breen's zigzag folding one way (6.27).
- NEXT (decisive for the headline, data-driven): guide the yarn fold with the MEASURED geometry instead of the shell: a rigid Miura sheet built
  from Liu's Table 1 (a, b, gamma, theta_0) with its creases on the pattern's knit/purl boundaries; fold the yarn model along it and pull with
  jaws. That separates the two questions: does the model fold like the fabric (shell: no) and, folded like the fabric, does it give Liu's nu?
- RIGID-MIURA CHECK of the as-knit Liu facets (00:35): with the band boundary at 1 wale per course (facet angle 36 deg as knit) a rigid Miura can
  shorten the COURSES only to cos(36 deg) = 0.81 (Schenk & Guest kinematics: the edge along the courses keeps its projection >= a cos(gamma));
  Liu's relaxed fabric reaches 0.41. So Liu's course shortening is NOT rigid-facet folding: the facets bend / the loops contract (Liu's own reason
  for the gap to theory, p. 862), which is what the shell does (0.44). What the shell misses is that its pleat RIDGES run straight along the wales
  instead of zigzagging with the band boundaries; a smooth zigzag ridge needs Gaussian curvature at the kinks, which a thin sheet penalises (Niu
  2025: 'smaller values of h energetically disfavor regions of nonzero Gaussian curvature'). A guide built from the rigid measured geometry is
  therefore NOT consistent with the as-knit yarn mesh (facet angle 36 vs 70 deg) and is not built. NEXT TEST: a thicker sheet, h x 2 = Niu's
  stated upper value 1.0 (webui/results/shell-thick-c1: liu / anas / p1 h20, liu h20 settled at 5000 iterations).

### 6.38 The jaw press stalls on a small curled piece (session 2, 01:35; webui/results/stretch-res-anas12-d10-c, Anas zigzag 12 x 12 at ds 1.0)
- Course pull with jaws (--clamp-flat 10, --grip 2): closing stages 0.1 / 0.2 fine (yarn 0.09 / 1.75 %), then every step past 0.21-0.22 strained
  the yarn 6-20 % within its 20 rounds and was undone; the closing stopped ('the ends cannot be pressed flat'). The gripped COLUMNS of a course pull
  hold the curled cut edges of the small piece; pressing them flat means unrolling the curl, with rest lengths fixed (no slip during a pull).
- Built --jaw-rounds (6c5328d): rounds per closing stage separate from --settle. DEFAULT choices (K away): the resolution comparison d10 / d05 is
  pulled with FOLDED clamps (the cross-contraction question does not need the jaws; stretch-res-anas12-d10-fc); a jaw test with 20 stages x 100
  rounds on the same fold (stretch-res-anas12-d10-jaw100) checks whether the stall is numerical. Liu half jaw wale pull still running (its
  closing log will show the same question on a deep accordion).

### 6.39 Thick sheet (h = Niu's upper value 1.0) does not make the zigzag fold two ways (session 2, fetched 02:00 14 Dec)
| run | courses | wales | |
| liu h x 2 | 0.193 | 0.988 | |
| liu h x 2, 5000 iterations | 0.228 | 0.986 | |
| anas h x 2 | 0.884 | 0.582 | SADDLE (unstable) |
| p1 h x 2 | 0.647 | 0.379 | two-way kept |
- With 6.33-6.37: no setting inside Niu's tuning range or with a sourced change (oriented saddle, unequal curls, compliant boundaries, thick
  sheet) gives a STABLE two-family fold for the zigzags; the only two-way zigzag states (Liu soft+curl 0.27 / 0.82, Anas thick 0.88 / 0.58) are
  saddles. The search inside the continuum shell is exhausted for now; per the plan, the fold guide will be frozen at the stop date (16 Dec) and
  the one-way zigzag fold reported as a measured limitation unless session 3 finds a new mechanism (e.g. the yarn model folding WITHOUT the shell,
  or loop-level effects at diagonal boundaries).

### 6.40 Yarn-resolution check, part 1: the fold (session 2, 02:45 14 Dec; advice K relayed 12-13 19:50)
- Anas zigzag, ONE 12 x 12 repeat, identical settings (lbfgs, 80 outer / 80 settle rounds), yarn point spacing 1.0 R vs 0.5 R:
  | spacing | fold ratio courses / wales | unravel at the cut sides, max (loop lengths) | run time |
  | 1.0 R (fold-res-anas12-d10) | 0.956 / 0.581 | 0.48 | 1.8 h |
  | 0.5 R (fold-res-anas12-d05) | 0.963 / 0.563 | 0.31 | 4.6 h |
- The FOLD does not depend on the point spacing (ratios within 0.02); the cut-side unravelling is somewhat smaller at the finer spacing (beaded
  contact lets loops slip a little more at 1.0 R). Part 2 = the course pulls with folded clamps (stretch-res-anas12-d10-fc running,
  stretch-res-anas12-d05-fc queued): does the cross-contraction change?

### 6.41 Jaws rebuilt as closing PLATES (session 2, 04:00 14 Dec)
- Liu half WALE pull with the 12-13 jaw rule (stretch-LiuHalf-jaww-c1, 6.8 h on Kaggle CPU): the closing stalled at 0.23 (transient yarn strain
  126-145 % in the large stages, 5-17 % in the halved ones), the same stall point as the small Anas piece (0.22, 6.38). Two different pieces
  stalling at the same fraction = a systematic fault of the rule, not numerics: it drove the gripped rows to ONE as-knit layer, i.e. demanded that
  the folded end unfold completely, which fixed-length yarn cannot do. A real jaw squeezes the pleats into stacked layers.
- NEW RULE (stretch_test --clamp-flat N): per jaw, two plates parallel to the fabric's mean plane close in N stages from the end's folded height
  towards one as-knit layer; gripped points beyond a plate are put on it and held there in z, everything else stays free (two passes per stage);
  a stage that breaks a yarn or passes yarns is undone and halved; when a small stage still fails the jaw STOPS at the fabric's resistance and
  locks there (recorded: closed_fraction, gap_final_mm, gap_one_layer_mm, layers = stacked-layer count). Then all gripped coordinates are locked
  (no slip). This is the jaw as a force-limited press, as in a tester, not a prescribed shape. Tested (tests/test_clamp_flat.py); the
  resistance-stop path is exercised only on real pieces so far.
- The --jaw-rounds test of the OLD rule (stretch-res-anas12-d10-jaw100, running) is kept: it still tells whether more rounds alone would have helped.

### 6.42 FIRST SIGN-AND-TREND MATCH: Anas cotton zigzag course pull, centre of the piece auxetic to ~40 % (session 2, fetched 04:40 14 Dec)
- Run: webui/results/stretch-res-anas12-d10-fc (Anas 2022 zigzag, ONE 12 x 12 repeat, yarn spacing 1.0 R, folded clamps --grip 2, course pull,
  L-BFGS, grip-balance test: 40 of 42 steps at rest; first yarn break at grip 1.47, 23 segments, mid-gauge; 2.5 h on Kaggle CPU).
- Central marks (tape rectangle; Liu's / Hu's way): nu -0.050 / -0.056 / -0.055 / -0.047 / -0.033 / -0.012 at tape strain 0.06 / 0.12 / 0.18 /
  0.25 / 0.31 / 0.37, ZERO near 0.40, then +0.02 .. +0.40 to the break. Anas Fig. 14 (cotton zigzag, course): -0.20 / -0.15 / -0.08 / 0 at
  0.10 / 0.20 / 0.30 / 0.40, positive beyond. SIGN, TREND and the ZERO CROSSING (~40 %) match; the magnitude is ~1/4 of Anas's at small strain.
- Whole mid-gauge width (Anas's assumed protocol, grip strain): nu +0.01 .. +0.07 over the same range: the FULL width narrows while the centre
  widens. On a 12-wale (~12 mm) piece the curling cut sides are a large share of the width; Anas's specimen was 100 mm wide. So the whole-width
  number of this piece is edge-dominated; a wider piece (several repeats across) is needed before comparing by Anas's protocol.
- Width split at the break: folds across open 0.52 -> 0.66 (+27.7 %) but the network contracts -68 % (6.12's mechanism at large strain). Waist at
  step 0 (folded clamps): middle 0.89 x the jaw width.
- Caveats: folded clamps (the plate-jaw version is queued); one repeat only; unsettled shell guide (6.35); the fold is the shell's one-way fold
  (wales folded 0.58, courses 0.96), so the auxetic centre comes from the wale-direction folds opening across a course pull.
- Figures: docs/img/anas12_course_nu_vs_anas2022.png (nu, transverse strain, force; red = central marks, brown = Anas protocol, green = Anas Fig. 14),
  docs/img/anas12_course_waist.png (width profile).
- Next: the same pull at 0.5 R (running: resolution part 2), with plate jaws (queued), and a WIDER Anas piece (2-3 repeats across) to test
  the whole-width protocol.
- FULL-RANGE COMPARISON (06:00, central marks, interpolated at Anas's strains): eps 0.1 / 0.2 / 0.3 / 0.4 / 0.5 / 0.6 / 0.7 / 0.8 / 0.9 / 1.0:
  model -0.054 / -0.053 / -0.035 / -0.002 / +0.022 / +0.042 / +0.073 / +0.114 / +0.156 / +0.198; Anas -0.199 / -0.150 / -0.081 / 0.000 / +0.059 /
  +0.108 / +0.139 / +0.159 / +0.170 / +0.190. Zero crossing exact (0.40), large-strain values within 0.02 at 0.9-1.0; the model's curve is
  FLATTER (0.15 short at 10 %, 0.04-0.07 in the middle); RMS difference over the ten points 0.06. Different yarn (Anas 16 tex cotton, TPI 18; model
  sourced cotton ring Ne 36.9 at that count) but the same pattern; the remaining gap is the small-strain magnitude, i.e. the fold depth across
  (6.29: the model's fold is shallow along the courses) and the network contraction (6.12).

### 6.43 K's rigid bars (session 2, 08:15 14 Dec; K: "extend our sample ... stiff and straight as a steel bar ... hold the bar and pull ... the waist forms
because of the folds unfolding flat at the connection with the bar")
- Both jaw rules forced an already FOLDED end open and stalled at 22-23 % (6.38, 6.41). K's bar instead joins the end rows to a stiff straight bar for
  the WHOLE fold and settle: built as shell_fold --bar-ends wale|course --bar-rows N (relax_solver.BAR_FIXED: every relax of the fold holds the bar
  rows' across-coordinate and height at their FLAT as-knit values; free along the pull so the piece can still shorten as it folds). The waist then
  forms as the fabric folds against the flat ends, with no forced opening. The pull grips the same rows (stretch_test --grip N, no --clamp-flat).
  Tested on a tiny fold (tests/test_shellfold_chain.py: the end course stays in its as-knit height band while the rest folds).
- Assumptions: the bar is held fixed across and in height (a bar is rigid and the two bars stay in one plane); the bar rows can still move
  along the pull independently (they slide on the bar), a simplification of a rigid bar's single translation.
- Next: re-fold the Anas 12 x 12 repeat with bars (--bar-ends course --bar-rows 2) and pull it (course, --grip 2): does the centre nu change, does
  the whole width go auxetic?
- Literature (K: any field that helps): a stretched sheet with CLAMPED ends is the setting of Cerda & Mahadevan 2003 (PRL 90, 074302; read from
  summaries only): a rectangular sheet clamped at its ends and stretched wrinkles beyond a critical strain. That clamped ends stop the sheet
  narrowing (and so stress the middle crosswise) is standard sheet mechanics, not confirmed for that paper from the summaries. The bar rows are such
  clamped ends; the knitted case adds the folds, which open where the bar holds the end flat (K's waist) - Luan et al. 2023 (6.24) for knits.
- CHECKED AGAINST LIU'S OWN TEST PICTURES (Liu 2010 Fig. 3-5, rendered pp. 860-861; K: "make sure it replicates the Liu et al. testing"):
  Fig. 5(a) relaxed specimen MOUNTED between two rigid T-shaped bars clamping the full wale height at the two course ends; the folded body is
  slightly NARROWER in the middle (a waist). Fig. 5(b) pulled along the courses: the body bulges far wider than at the bars (auxetic), the
  ends pinned at the bar width; 5 x 5 marker grid in the centre. Fig. 4: clamps at the course ends, gauge 150 mm, markers x_k (wale) / y_k
  (course), eq. 6-8 engineering strains vs the start, nu_yx = -eps_x / eps_y. So the rigid bar IS Liu's clamp. Model match: bars on the course
  ends (--bar-ends course), pull along the courses, bar share 10 / 170 -> --bar-rows / --grip 1.4 on 24 columns, central tape rectangle (tape
  protocol), strain to the first break (Liu to ~1.67). Difference: Liu relaxed the fabric free, cut it, then clamped; the model relaxes it with
  the bar ends attached (same end state as Fig. 5a: ends pinned at the bar width, waist in the body). Liu-faithful run prepared:
  fold-bar-liuhalf-c (Liu half 24 x 24, bars on the course ends, 1.4 columns) then its course pull.
- (09:20 14 Dec) stretch-res-anas12-d10-jaw100 (the 12-13 single-layer jaw rule with 20 stages x 100 rounds, 5 x the rounds): the closing stalls
  at EXACTLY the same fraction, 0.22 (last stages 'stalled': the solver had converged as far as it could). The stall is geometric, not numerical:
  an already folded end cannot be forced into one flat layer with fixed yarn lengths. Confirms the switch to closing plates (6.41) and to K's bars
  (6.43, the end is flat from the start).

### 6.44 Yarn-resolution check, part 2: the small-strain NPR of 6.42 is RESOLUTION-SENSITIVE (session 2, 09:45 14 Dec)
- Same Anas 12 x 12 course pull at yarn point spacing 0.5 R (stretch-res-anas12-d05-fc; 50 of 53 steps balanced; first break at grip 1.54):
  | tape strain | 0.1 | 0.2 | 0.3 | 0.4 | 0.6 | 0.8 | 1.0 | 1.4 |
  | nu at 1.0 R (6.42) | -0.054 | -0.053 | -0.035 | -0.002 | +0.042 | +0.114 | +0.198 | +0.340 |
  | nu at 0.5 R | +0.003 | +0.007 | +0.011 | +0.021 | +0.038 | +0.082 | +0.141 | +0.268 |
  At 0.5 R the folds across open MORE at the break (+42.6 % vs +27.7 %) and the step-0 waist is deeper (0.81 vs 0.89), but the centre no longer
  widens at small strain: nu stays >= 0. The fold itself was resolution-independent (6.40); the PULL is not.
- CONSEQUENCE (honest): the sign match of 6.42 (centre nu -0.05) is NOT robust to the yarn discretisation; the finer, less beaded contact (0.5 R)
  is the more accurate one, so the 1.0 R negative values may be partly a discretisation effect. What holds at both resolutions: the trend from
  ~0 to positive nu with strain, values within ~0.06 of Anas at 0.6-1.0, the waist, and the folds opening across. The headline claim
  (sign at small strain) is NOT met yet. The external advice K relayed (12-13 19:50) predicted exactly this risk.
- Next (session 3): a 0.25 R spot check on the same piece to see which way the small-strain nu converges, and the bar pulls (6.43) at 0.5 R.
- (10:30 14 Dec) FIRST BAR FOLD: fold-bar-anas12-c (Anas 12 x 12, yarn 1.0 R, bars on the course ends, 2 columns each; 989 + 992 points held):
  the fold reached 0.90 of the guide's path (all 144 cells frozen; the bars stop the last 10 %), fold ratios courses 0.990 / wales 0.687.
  WIDTH ACROSS (wales), bar to bar in 12 bands: 9.6 9.6 8.9 8.3 7.6 5.6 6.1 5.8 7.8 9.0 9.6 9.6 mm: a clear WAIST, the middle ~0.6 x the
  bar width, as in Liu Fig. 5(a). K's prediction holds: the waist forms because the ends are held flat while the body folds. Course pull pushed
  (stretch-bar-anas12-c, --grip 2, auxetic-yarn-1214102714-k). The 0.5 R bar fold (the reference resolution, 6.44) is running.

### 6.45 Origami mechanics for the magnitude gap (session 2, 12:20 14 Dec; literature from another field, K's rule)
- Schenk & Guest 2013 (PNAS 110, 3276, doi:10.1073/pnas.1217998110; abstract read): the Miura-ori sheet has a NEGATIVE in-plane Poisson's ratio
  but a POSITIVE Poisson's ratio in out-of-plane bending; Wei, Guo, Dudte, Liang & Mahadevan 2013 (PRL 110, 215501; arXiv:1211.6396): equal in
  magnitude, opposite in sign. Reading for the knits (an inference, not shown in those papers for fabrics): the measured nu of a folded knit mixes
  the auxetic fold kinematics (rigid-facet opening) with the deformation of facets that BEND and loops that contract (Liu p. 862); when facets
  bend instead of rotating rigidly the positive-sign mode enters. That is consistent with the model's small-strain nu near 0 / slightly positive
  at 0.5 R (6.44) and with Jeong et al. 2025 needing RIGID panels for a clean knitted Miura (6.27). Not a fix; a frame for the report's discussion.

### 6.46 The network contraction is physical: knits conserve area (session 2, 13:20 14 Dec; Poincloux et al. 2018, PRX, already in the claude folder)
- Poincloux, Adda-Bedia & Lechenault 2018 ("Geometry and elasticity of a knitted fabric", Phys. Rev. X 8, 021075; p. 4): a plain knit (model
  elastic yarn) has a geometric Poisson's ratio of 0.46 ("close to 0.5"); "even though the knitted fabric is very hollow, it behaves like an
  incompressible elastic bulk material with a conserved effective area". The model's own plain / knit-purl pulls gave +0.2 .. +0.65 (6.11, 6.13):
  the same order.
- So the network contraction that cancels the fold opening in the model (6.12, 6.42: network -68 % vs folds +28 %) is the knit's real
  area-conserving behaviour, not a model defect to remove. An auxetic knit must open its folds FASTER than its area-conserving network
  contracts. With the fold guide unable to make the zigzag's second fold family (6.33-6.39) and the folds bending rather than rotating rigidly
  (6.45), the remaining gap is in the fold, not in the network. For session 3: do not tune the contraction; the levers are the fold depth / family
  (bars 6.43 make deeper waists) and the measurement protocol (6.30).
- (15:10 14 Dec) BAR FOLD AT THE REFERENCE RESOLUTION 0.5 R (fold-bar-anas12-d05; 1972 + 1978 bar points): fold reached 0.80 of the guide's path
  (the bars stop the rest), ratios courses 0.987 / wales 0.730. Width, bar to bar: 9.6 9.6 9.1 8.5 7.5 6.2 6.5 6.1 8.0 9.0 9.6 9.6 mm: the WAIST
  again (middle ~0.65 x bar width). Its course pull pushed (stretch-bar-anas12-d05, --grip 2, auxetic-yarn-1214150648-k): the decisive run for
  the small-strain sign with bars at 0.5 R (6.44).

### 6.47 All pull values in one table (session 2, 15:50 14 Dec; K: "get lots of information ... we need to get the values")
- scripts/tools/collect_results.py scans every stretch run (webui/results/*/ and the page's <model>/strain/<dir>/) and writes docs/RESULTS_SUMMARY.csv:
  piece, yarn spacing, clamping, direction, grip, steps, first break (grip, force), nu (central marks) at tape strain 0.05-1.0, step-0 waist
  ratio, balanced share, finished. 12 runs at 15:50. Rerun after every fetch (the bar pulls and the 24 x 24 pull are still running).

### 6.48 How to apply force: keep displacement control, add a tangent probe (session 2, 14 Dec; design in docs/research/FORCE_METHOD.md)
- Survey (ISO 13934-1 CRE only; Liu / Anas / Hu all displacement-loaded; Singal 2024, Ding-Rycroft simulations read force as a reaction): the
  current stretch_test loading is the standard one. Dead-load force control rejected: it jumps across the near-zero-force toe where the folds
  open, cannot pass a force maximum, and lets a sheet break symmetry (Wang-Jin-Fu 2021).
- NEW (not yet coded, ~120 lines): `stretch_test --resume --probe`: one MINRES solve with Hessian-vector products (Pearlmutter 1994) at any
  equilibrium gives the incremental nu_t and dF/du, stick and free friction as a bracket. `--max-strain 0` + probe = small-strain sign of a fold
  without a pull: the cheap test of the 6.44 resolution question (1.0 / 0.5 / 0.25 R). Tests and validation plan in FORCE_METHOD.md section 3.
- Read-only check by the same study: bar points stay within +-0.1-0.2 mm of a line during the bar folds, so making bars fully rigid is low priority.
- Unverified: Hessian products through the corotation custom gradient (fallback: central difference of the gradient); probe cost.
- (15:45) CHECKED the open risk: Hessian-vector products through the corotation polar (_polar, custom_vjp): FORWARD-over-reverse
  (jax.jvp(jax.grad(E))) works and equals the central difference of the gradient to all printed digits (3 x 3 test); reverse-over-reverse FAILS
  (lax.while_loop in _polar_f). So the probe must use jvp-of-grad, as FORCE_METHOD.md plans; never jax.hessian / grad-of-grad.

### 6.49 The strain / NPR tester, built (session 2, 16:00-16:40 14 Dec; K: "build the fabric strain and npr tester properly")
- LOADING (unchanged, as every benchmark and ISO 13934-1): the far jaw moves in steps, each step relaxed until the jaw forces balance; force = jaw
  reaction; strains from the central tape rectangle; nu read per paper protocol (6.30). Clamping: rigid bars at the fold (6.43, Liu Fig. 5).
- NEW: TANGENT PROBE (a156aa4): `stretch_test --probe` (with --resume) or `--probe-every N` (during a pull, step 0 included). At an equilibrium the
  interior's linear response to a far-jaw move is solved (MINRES, Hessian-vector products by jvp-of-grad through the corotation, Pearlmutter 1994):
  incremental stiffness dF/du and incremental Poisson's ratio nu_t = -d eps_trans / d eps_long of the same tape rectangle, once with friction
  (stuck crossings = springs) and once without; the real small-move response lies between (expected, FORCE_METHOD.md). Output stretch_probe.csv;
  stretch_report draws nu_t as separate dots beside the secant curves (Smith 1999: tangent and secant nu differ for nonlinear materials).
  Page: 'Tangent probe every N steps' (464eca3). VERIFIED on a fixture (tests/test_stretch_probe.py): probe dF/du 22.348 N/mm = a real 0.1 % pull
  step 22.348 N/mm; near-jaw reaction balances it; the saved state is untouched; 31 MINRES products, 0.5 s. NOT YET VERIFIED: nu_t on a real fold
  against a tiny real step (fixture too narrow for transverse marks); cost on a 12 x 12 fold. Kaggle jobs probe-bar-anas12-d05 / -c,
  probe-res-anas12-d05 / -d10 (settle + probe at step 0) push as slots free: they answer the 6.44 question (small-strain sign vs resolution).
- (16:10) stretch-LiuHalf-jawp-w1 (plate jaws, Liu half wale, pushed 04:34 with code from BEFORE the jaw-closing checkpoint) hit the 11.5 h Kaggle
  limit with NO stretch output: it never left the jaw closing. Not re-pushed: plate jaws stall on deep folds (6.41) and the rigid bars (6.43)
  replace them; the freed slot goes to the tangent-probe jobs (6.49).
- (16:40) FIRST FOLD PROBE (probe-bar-anas12-d05: Anas 12 x 12 bar fold, 0.5 R, step 0; 48 s stick / 37 s free, 267 / 216 MINRES products):
  INVALID. Far-jaw stiffness 2.99 N/mm (stick) / 1.53 (free) but near-jaw reaction ~1e-21 and tape d eps_long/du ~1e-6 per mm: the far jaw's
  pull never reaches the near jaw. At zero load a folded piece is a MECHANISM (folds open at ~0 force: the toe of every pull), its Hessian has
  near-zero modes and the linear response is undefined; step 0 had also not settled (20 rounds). nu_t (+0.03 stick, -0.16 free) MEANS NOTHING.
  CONSEQUENCE: the probe cannot give the zero-load nu of a fold; it is a measurement for LOADED states (inside a pull, --probe-every). Probes now
  carry a 'valid' flag (jaw reactions balance within 10 %, UNSOURCED) and the report draws only valid ones (7f16737). The two step-0 probes not
  yet pushed (probe-bar-anas12-c, probe-res-anas12-d10) were dropped; probe-res-anas12-d05 (pushed 16:25) will most likely show the same.
- (16:40) LIU BAR FOLD done (fold-bar-liuhalf-c, 24 x 24, 1216 + 1220 bar points): fold 0.80 of the path; ratios courses 0.234 / wales 0.994
  (the one-way accordion, 6.14); extent across the pull per slice, end to end: 12.7 28.4 28.3 28.9 29.0 29.2 29.2 28.8 28.8 28.5 28.1 10.4 mm (end
  slices = bar slices). Course pull stretch-bar-liuhalf-c (--grip 1.4, --probe-every 5) waits for a Kaggle slot (background pusher).

### 6.50 Problem 3 measured: the "toe" (folds opening at ~0 force) covers the benchmarks' auxetic range (session 2, 17:10 14 Dec)
- collect_results.py now reports toe_grip_strain = grip strain where the force first reaches 5 % of its peak (5 % UNSOURCED), peak force and the
  VALID probe nu_t values (docs/RESULTS_SUMMARY.csv). Toe of the Anas 12 x 12 course pulls: 0.45 (1.0 R) and 0.50 (0.5 R); Liu half course 0.15;
  P1 strip course 0.05-0.15; 8 x 8 / Liu half wale 0.5; P1 strip wale 1.65.
- Anas Fig. 14 is auxetic from 0.10 to ~0.40 grip strain: ENTIRELY inside the model's toe. There the jaw force is a few % of the peak, so the
  shape is set by tiny force differences: this is why the small-strain sign is resolution-sensitive (6.44), why steps balance slowly, and why the
  tangent probe is a mechanism at zero load (6.49). Consequence for every later comparison: in the toe, report nu only from BALANCED steps and at
  two resolutions; the probe becomes valid only once the force leaves the toe. (Real fabrics have the same toe: the initial low-modulus region of
  knit tensile curves; the model's toe is a property to compare with the papers' force curves, not a defect by itself.)
- (17:20) EQUILIBRIUM IN THE TOE (problem 3): the grip-balance rule accepts |imbalance| <= 0.1 |F| + 0.02 N (floor UNSOURCED numerical, 6.25), but
  toe forces are 0.001-0.1 N, so the FLOOR alone accepts toe steps. New column toe_strictly_balanced (|imbalance| < 0.1 |F|, no floor):
  stretch-res-anas12-d10-fc 7/8, stretch-res-anas12-d05-fc only 4/9 (5 % grip: imbalance 0.0018 N vs force 0.0012 N).
  CORRECTION TO 6.44 (its strength, not its data): the 0.5 R small-strain values (nu ~0) are the LESS equilibrated ones, so "the centre NPR
  disappears at 0.5 R" is NOT established: it may be equilibrium error, not resolution. The question is OPEN again. To settle it: rerun both
  resolutions with --balance-floor 0.001 (numerical tolerance, UNSOURCED like the 0.02 it replaces for this test; slower) and compare only
  strictly balanced toe steps. Same rule for every benchmark comparison in the toe (Anas Fig. 14's auxetic range lies inside it, 6.50).
- (17:35) SECOND FOLD PROBE (probe-res-anas12-d05, folded clamps, 0.5 R, step 0): the same, near reaction ~1e-28, nu_t -0.009 stick / -0.19
  free = INVALID. Why exactly zero: the energy is translation-invariant, so the two jaw reactions must cancel UNLESS the free points are not in
  equilibrium; on a singular (mechanism) H_ff, MINRES converges to a LEAST-SQUARES answer with info 0 but a large residual, and the unbalanced
  force stays on the free points. Probes now also record rel_residual = |H_ff dx_f + H_fb e| / |H_fb e| and are valid only if it is < 1e-3
  (UNSOURCED numerical) as well as the jaw balance. Both zero-load probes (6.49) confirm: a folded piece at rest is a mechanism along the pull.

### 6.51 FIRST BAR PULL: auxetic with the sign and trend of Anas Fig. 14, equilibrated (session 2, 17:55 14 Dec; webui/results/stretch-bar-anas12-c)
- Anas zigzag 12 x 12, yarn spacing 1.0 R, folded WITH K's rigid bars (6.43; waist 0.58 x jaw width at rest), course pull, --grip 2, 1 % steps,
  59 steps to grip 0.59 (Kaggle session limit; no break yet, not finished). Equilibrium: from grip 0.08 every step STRICTLY balanced
  (|imbalance| <= 0.11 |F|, mostly <= 0.03; no floor needed); grip 0.04 not (0.63). No step reaches the solver's strict convergence (round cap).
- nu, tape (central marks): -0.44 (4 %), -0.48 (8-12 %), -0.46 (16 %), -0.41 (20 %), -0.34 (24 %), -0.27 (28 %), -0.19 (32 %), -0.11 (36 %),
  -0.04 (40 %), +0.02 (44 %), +0.05 .. +0.10 (48-56 %): zero at grip ~0.43. Force 0.014 -> 0.35 N, smooth.
  Anas protocol (grip strain on the inner-jaw gauge, whole width at mid-gauge): -0.48 (0.15), -0.41 (0.23), -0.35 (0.30), -0.28 (0.38),
  -0.19 (0.45), -0.10 (0.53), -0.04 (0.61), zero at 0.71. Anas Fig. 14: -0.20 at 0.10, zero at ~0.40. stretch_report: RMS 0.23 over 7 points.
- READING: FIRST equilibrated model curve with the SIGN and TREND of a published auxetic knit in the measured direction (course): largest |nu| at
  small strain, falling to zero, then positive. Magnitude ~2 x Anas's; zero crossing at Anas's 0.40 with the tape marks, later (0.71) read
  Anas's way.
- CAVEATS (must be cleared before any claim): (1) yarn spacing 1.0 R; the 0.5 R bar pull (stretch-bar-anas12-d05) is running, and the
  resolution question is open (6.50). (2) The widening plausibly comes from the bar-made WAIST popping out (K's mechanism; Liu Fig. 5 shows
  the same waist on the real specimen) on a SMALL 12 x 12 piece, where the end zones are a large share of the gauge; the fold itself is still the
  one-way family (problem 1). A larger piece (24 x 24, Anas aspect) is needed to separate the specimen effect from the material response.
  (3) Unfinished: resume to the first break (--resume, same folder).
- (17:20) WHERE the bar pull widens (caveat 2 of 6.51; from axis_grip*.csv, extent across the pull in 12 slices, 2nd-98th percentile):
  ends (bars) 9.2 mm at every step; middle (slices 5-8) 5.69 -> 5.95 (0.12) -> 6.24 (0.30) -> 6.02 (0.42) -> 5.73 mm (0.59): +9.7 % at most,
  then narrowing; shoulders (slices 3-4, 9-10) narrow throughout (8.0 / 7.7 -> 6.8 / 6.5 mm). So the widening is in the FOLDED BODY, not at the
  clamps: the Anas fold is folded across the width (wales ratio 0.71) and the pull runs along its pleats, the same configuration as the Liu half
  wale pull (6.14, also auxetic). What the bars add is the folded-narrow body between flat ends (the waist). Open: does a body far from the bars
  (24 x 24 or longer gauge) widen the same way? That separates specimen geometry from material response (session 3).
- (18:10) TOE RERUN 1.0 R (toe-res-anas12-d10: folded clamps, --balance-floor 0.001, --balance-max 20, --settle-tries 3, to grip 0.5): nu
  -0.049 / -0.053 / -0.051 / -0.042 / -0.027 / -0.005 / +0.016 at grip 0.05-0.35 vs the old run -0.050 / -0.056 / -0.055 / -0.047 / -0.033 /
  -0.012 / +0.010: the same within 0.007; |imbalance| / F 0.02-0.09 from 10 % (0.16 at 5 %). So the 1.0 R small-strain NPR (6.42) is NOT an
  artefact of the balance floor. The 0.5 R toe rerun (toe-res-anas12-d05, running) decides whether 0.5 R truly differs (6.44 / 6.50).

### 6.52 Problem 1 (fold family), session 3 STEP 1: energy test accordion vs Miura, PASS CRITERIA FIXED BEFORE THE RUNS (session 3, 20:00 14 Dec)
- QUESTION: under the UNCHANGED yarn model (no shell hold in the final relaxation, FINAL_SHELL_W = 0), is a two-family (Miura) fold of the Anas
  12 x 12 zigzag a stable state, and is its energy lower than the one-way accordion's? If yes, the yarn physics already prefers the Miura and the
  fault is only in the shell GUIDE (fix: guide the fold into the Miura, justified by the energy). If no (the Miura unfolds into the accordion, or
  keeps a higher energy), a physical ingredient is missing (STEP 2).
- STATE A (reference): fold-res-anas12-d10 (shell-guided accordion, ds 1.0 R, L-BFGS, 80 outer rounds): end energy 0.35487 (bend 0.35059,
  contact 0.00428, stretch 6e-6), same units as below.
- STATE B: the same build, the same yarn settings and the same final relaxation, but the fold path is a RIGID Miura-ori (Schenk & Guest 2013,
  PNAS 110, 3276; docs/research/miura_seed.py, self-checked: facet isometry, no tearing). Crease lines = the centre lines of the knit / purl
  chevron bands of the pattern (boundary slope 1.25 rows per column from the matrix, apex at column 6.5, band height 6 rows); fold angle to
  cos psi = 0.75 (the accordion's pleat compression). Both crease signs: miura-anas12-d10-p (laptop) and -m (Kaggle CPU). Rigid facets keep the
  rest lengths (lambda = 1), so B differs from A only in the path the yarn is led along.
- PASS / FAIL (fixed now): B PASSES STEP 1 when, after the same 80 outer rounds, (i) it keeps two fold families: width_split / plan ratios below
  0.9 in BOTH directions and crease_angles showing creases along the chevrons, (ii) no yarn passes through another (crossings 0), and (iii) its end
  energy is LOWER than A's (0.35487) by more than the run-to-run spread (the change of E over the last 10 rounds of each run). B equal within the
  spread = both states are minima, the guide decides (report as such, no claim). B higher or unfolding = STEP 2.
- Then (only if B passes): the same at 0.5 R (A = fold-res-anas12-d05, E 0.36282), the Liu half piece, and Pattern 1 unchanged (criteria of
  PROBLEM1_FOLD_BRIEF section 6).
- LITERATURE (20:00-20:30, for STEP 2 if needed): Niu, Dion & Kamien 2024 confirm their own knitted Miura pattern folds along horizontal /
  vertical lines (already 6.23). Mahadevan, ..., Bertoldi 2026 (arXiv:2607.07713): rib / garter CHECKERBOARDS corrugate in two directions because
  neighbouring patches carry perpendicular ridges, and are auxetic by unfolding (spring network with fitted rest angles 0.68-0.87 rad). Both
  support the Pattern 1 (block) family; neither gives a mechanism for diagonal zigzag boundaries. No published yarn-level model of a knitted
  zigzag Miura found (search 14 Dec).
- (20:30) miura-anas12-d10-p, guided stages: the yarn follows the rigid Miura closely to fold 0.5 (shell rms 0.01 R, strain <= 0.7 %), then
  departs from it (fold 0.6: rms 0.27 R, strain 3.3 %; fold 0.7: rms 0.66 R): the knit cannot take the sharp rigid creases at that depth. The
  free final relaxation decides (below).
- (21:00) PROTOCOL CORRECTION, made BEFORE any end result (criteria unchanged otherwise): the guide's rest-length rule (shell_fold.stage_factors,
  f = 1 + sign gain (e - e_bar), gain 1 = UNSOURCED default) reads the shell's strain per grid triangle; grid triangles that straddle a SHARP rigid
  crease see the chord shortening (rigid Miura sheet: strain p95 7 % at cos psi 0.9, 18 % at 0.75; the accordion shell 3 %), so the guided Miura
  fold redistributed loop length: rest lengths of miura-anas12-d10-p vs the accordion differ by p95 12.6 %, max 49 % at stage 9. That is a
  different yarn, not the same physics. The clean pair therefore runs BOTH states with --gain 0 (rest lengths stay as knitted; the guide only
  moves the yarn): acc-anas12-d10-g0 (accordion path, A0) vs miura-anas12-d10-p-g0 / -m-g0 (B0, both crease signs), Kaggle CPU as slots free.
  The gain-1 runs (miura-anas12-d10-p on the laptop) are kept as a secondary observation only. Also seen: beyond fold 0.5 the yarn stops
  following the sharp rigid creases (stage rms 0.27 -> 1.33 R with yarn strain <= 0.1 %): the guide's hold (STAGE_SHELL_W 0.005 EA/R) is too
  weak to force them, which is the intended behaviour (the shell is only a start).
- (21:30) SECONDARY RESULT (miura-anas12-d10-p, gain 1, laptop; NOT the clean test): after the guided stages and 80 FREE outer rounds (no shell
  hold) the yarn fabric is still folded TWO ways: fold ratio courses 0.739 / wales 0.823 (width_split --fold; the accordion A: 0.956 / 0.581),
  0 yarns through each other, yarn strain 0.02 %. First two-family zigzag fold held by the yarn model itself. BUT end energy 0.3962 vs A 0.3549
  (+12 %; E still falling 0.0026 per 10 rounds vs A 0.0016), and its rest lengths differ from A's by p95 12.6 % (guide rule, above), so neither
  stability nor the energy ranking is decided by this run. Criteria (i) and (ii) met, (iii) not met here. Decision waits for A0 / B0 (gain 0).

### 6.53 The Anas benchmark's CPI / WPI were not taken from the paper; its Table 6 gives them (session 3, 22:00 14 Dec; side work)
- Anas et al. 2022, Table 6 ("Physical parameters of samples"; pick glass, ASTM D8007 / D3776, mean of 5 places), 16 tex cotton, stitch length
  0.38 cm in every sample: cotton ZIGZAG WPI 19 / CPI 34 (stitch density 646 /in^2, 410 g/m^2); cotton LINES WPI 24 / CPI 38 (912, 530 g/m^2).
- The model has used CPI 33.4 / WPI 25.4 for both Anas structures since 12-12 (Munden dry-relaxed WORSTED-WOOL constants kc 5.0 / kw 3.8 at
  l = 0.38 cm, an UNSOURCED transfer; 6.11). CPI agrees (34 vs 33.4); WPI does NOT: 19 measured vs 25.4 (zigzag), i.e. the model's wales are
  ~34 % denser and its loops ~25 % narrower across than the real fabric. The measured counts are of the relaxed, FOLDED fabric; folding can only
  raise plan counts, so the flat as-knit counts are at most 34 / 19.
- Cross-check: Anas's cotton zigzag gives kc = 34/2.54 x 0.38 = 5.09, kw = 19/2.54 x 0.38 = 2.84; plain jersey of ring-spun cotton (relaxed):
  KC 5.77, KW 4.15-4.29 (NPTEL / IIT Delhi Knitting Technology, Module 5 FAQ Q4, from its appendix table). So the knit/purl structure is far
  wider per loop than plain jersey: the transfers between beds spread the wales; a plain-jersey constant (wool or cotton) cannot give it.
- CONSEQUENCE: every Anas fold and pull so far (6.11 onward, including the first bar-pull match 6.51) used a fabric ~25 % too narrow per loop.
  Session 4 reruns of the Anas benchmark use the measured Table 6 values (PARAMETER_TABLE row updated). The running accordion-vs-Miura test
  (6.52) keeps the old values: it compares two fold states of the SAME build, which this does not affect.

### 6.54 Resolution question decided for the folded-clamp pull; 24 x 24 Anas pull (session 3, fetched 21:30 14 Dec)
- toe-res-anas12-d05 (0.5 R, folded clamps, strict balance floor 0.001 N, 3 settle tries; the 0.5 R twin of toe-res-anas12-d10): nu +0.001 /
  +0.005 / +0.010 / +0.021 at grip 0.10 / 0.20 / 0.30 / 0.40, against -0.052 / -0.049 / -0.029 / +0.005 at 1.0 R with the same protocol. So 6.44
  is CONFIRMED with the strict floor: the small-strain NPR of the 12 x 12 Anas piece pulled by folded clamps is a 1.0 R resolution effect, gone at
  the reference resolution 0.5 R. It is not a balance-floor artefact (6.50 reopened -> closed).
- stretch-AnasZigzag-fc-c1 (24 x 24, folded clamps --grip 4, 1.0 R, Kaggle CPU, stopped at the 11.5 h limit at grip 0.75, no break): nu -0.017 /
  -0.020 / -0.023 / -0.024 at grip 0.10-0.40, i.e. mildly auxetic over Anas's range on the larger piece, BUT at 1.0 R, which the line above shows
  can carry a resolution-made NPR of this size. Not a claim; the larger piece at 0.5 R is needed.
- So the headline candidates stand on: the BAR pull at 0.5 R (stretch-bar-anas12-d05, running), and the fold-family test (6.52). With the
  corrected Anas inputs (6.53) all Anas pulls are rerun in session 4 anyway.
- (22:20) A0 (acc-anas12-d10-g0, accordion path, --gain 0, Kaggle CPU): E_end 0.35717 (spread over the last 10 rounds 0.00141), fold ratios
  courses 0.955 / wales 0.580, crossings 0. Practically the same as the gain-1 accordion A (0.35487; 0.956 / 0.581): the rest-length rule barely
  acts on the smooth shell path (its strains are ~3 %); the bias found above is specific to sharp-crease paths. A0 is the reference for B0.
- (23:20) B0+ (miura-anas12-d10-p-g0, Miura path, --gain 0): E_end 0.38890 (spread 0.00273), fold ratios courses 0.742 / wales 0.807, crossings 0.
  Two families KEPT (both < 0.9) but E is HIGHER than A0 by 0.032 = ~23x A0's spread (~12x its own): by the fixed criteria B0+ does NOT pass.
  It is still descending (0.0027 per 10 rounds), but closing 0.032 at that rate needs > 100 more rounds; not counted (the round budget was fixed).
  Verdict on STEP 1 waits for B0- (opposite fold sign, running); if B0- is also higher, STEP 1 fails -> STEP 2 (sourced boundary ingredient).

### 6.55 Knittel et al. 2015: a measured zero of the boundary fold drive at a diagonal transition angle (session 3, 23:50 14 Dec; side work for STEP 2)
- Knittel, Nicholas, Street, Schauer & Dion 2015, Fibers 3(4) 575-587 (doi:10.3390/fib3040575; read via the web-fetch agent, HTML), knit/purl
  transition lines knitted at every angle 0-90 deg (N = 3 per angle; polyester, merino, modal/nylon; Shima Seiki), Section 3.1: 0-45 deg "purl
  stitches are dominant" (strong fold), weakening toward 57 deg; 57-59 deg "the self-folding mechanisms are in equilibrium and a flat fabric is
  produced"; 59-75 deg knit-dominant, strengthening; 75-90 deg strong knit-dominant fold. Angles are in STITCH counts (45 deg = one stitch over,
  one up; stitches drawn square in their program). No fold angles or curvatures measured; no two-direction fold reported for any sample.
- MEANING FOR PROBLEM 1: a diagonal knit/purl boundary has a transition angle where it drives NO fold. That is what the shell's boundary jump
  2 |M0x cos^2 a + M0y sin^2 a| (scripts/tools/boundary_drive.py) predicts: a zero at tan^2 a = -M0x / M0y (45 deg physical for equal moments).
  So the "45-degree blind spot" (PROBLEM1_FOLD_BRIEF section 4) is a MEASURED property of real knit, not a model defect. Their zero at 57-59 deg
  in stitch counts is ~40-45 deg physical for typical stitch aspect (C/W 0.56-0.65), consistent, but their C/W is not given: not a quantitative check.
  Anas's band boundary (1.25 rows per column, 51 deg in stitch counts) lies in Knittel's weak purl-dominant range. So the second fold family of a
  zigzag cannot come from the boundary drive alone; together with B0+ (6.52: the yarn model holds a two-family fold but at higher energy) and
  Sun, Pepper & Breen 2026 (their yarn-level zigzag also folds one way, SOURCES), the evidence points to the two-way fold of the real zigzag fabrics
  being set by something outside the elastic ground state (knitting / relaxation history, friction-held states: Crassous et al. 2024), not a
  missing elastic boundary term. Inference, not proven; recorded for the STEP 2 decision after B0-.

### 6.56 STEP 1 VERDICT: FAIL (B0- fetched 00:30 15 Dec); STEP 2 diagnostic fixed before its runs
- B0- (miura-anas12-d10-m-g0, Miura path with the opposite crease sign, --gain 0): E_end 0.38178 (spread 0.00288), fold ratios courses 0.704 /
  wales 0.918, crossings 0. Higher than A0 (0.35717) by 0.025 = ~17x A0's spread, and the wale family has mostly opened (0.918 > 0.9).
- VERDICT by the criteria of 6.52: neither Miura sign passes. Under the unchanged yarn model (friction 0.5, the run's own settings) the two-family
  zigzag fold is a HIGHER-energy state than the accordion (+7 % / +9 %): the yarn physics does not prefer the Miura; fixing only the guide would be
  a hand-placed result. -> STEP 2.
- STEP 2, part a (diagnostic, no new physics; protocol fixed now, 00:40, before any result): is the two-family state a friction-held state
  (Crassous et al. 2024; 6.31-era k30: friction-held one-axis rolls became a saddle with friction 0)? Continue A0, B0+ and B0- from their end
  states for 80 more outer rounds with friction 0 (shell_fold --resume --mu 0 --outer 160; folders *-mu0, checkpoint phase set from 'done' to
  'final' at round 80, nothing else changed). Read-out: (1) does each keep its fold family/families (ratios < 0.9), (2) end-energy ranking A vs B
  with the same spread rule. Outcomes: Miura keeps two families and stays higher -> elastic ground state is the accordion, friction not the
  reason; Miura falls to the accordion -> two-family state exists only as a friction-held state, energy ranking unchanged; Miura ends LOWER
  than A at friction 0 -> friction was hiding the ranking (then the 0.5 R and Liu checks of 6.52 follow). A sourced elastic boundary term
  (STEP 2 part b) is not available: 6.55 (Knittel 2015, Sun-Pepper-Breen 2026, Niu-Dion-Kamien) gives none for diagonal boundaries.
- (00:50) The first push of B0+-mu0 (00:30) stopped at once: shell_fold refuses a resume whose --outer differs from the run's marker (guard
  against mixed runs). The continuation is deliberate, so each *-mu0 copy's fold_source.json now records outer 160, mu 0 and a
  continuation_note; repushed 00:33 (auxetic-yarn-1215003306-k), running. A0-mu0 and B0--mu0 queued (scratchpad push_mu0.sh).

### 6.57 Bar pull of the Anas 12 x 12 at 1.0 R, to 119 % grip strain (stretch-bar-anas12-c + resume -s1, fetched 01:40 15 Dec)
- stretch-bar-anas12-c-s1 (course direction, rigid bars, 2 grip rows, L-BFGS, mu 0.5, 1.0 R, OLD Anas inputs 33.4 / 25.4 cpi/wpi, see 6.53):
  120 steps, all grip-balanced, none converged (iteration limit, as every pull), 0 crossings, no yarn break. nu (mid-gauge width vs grip strain):
  -0.49 at 10 %, -0.41 at 20 %, -0.23 at 30 %, -0.04 at 40 %, zero at ~42 %, then positive: +0.13 at 60 %, +0.39 at 100 %, +0.42 at 119 %.
  Force rises to ~0.75 N at 90 %, then dips (0.63 N at 110 %). max_yarn_strain reads 0.067 at EVERY step including step 0 (break 0.07): a
  segment strained from the start (likely at a bar), not followed here. The job ended at step 1.19 with a JAX/XLA internal error on Kaggle
  ("Failed to materialize symbols"), not a model failure.
- Against Anas 2022 Fig. 14 (-0.20 at 10 %, 0 at ~40 %): the zero crossing matches; the magnitude is ~2.4x too large. NOT A CLAIM: at 1.0 R the
  small-strain NPR is resolution-made (6.44, 6.54), the inputs are the uncorrected ones (6.53) and the fold is the one-way accordion (6.56). The
  0.5 R bar pull (stretch-bar-anas12-d05, running) decides whether any of this survives.
- (02:25) B0+-mu0 (auxetic-yarn-1215003306-k, rounds 81-160 at friction 0): E 0.38555 (round 81) -> 0.35732 (round 160; spread over the last
  10 rounds 0.00196, still falling), fold ratios courses 0.758 / wales 0.773 (from 0.742 / 0.807: BOTH families kept, the wale fold deeper),
  crossings 0. So friction was holding the Miura ABOVE its elastic minimum, and without friction it does not unfold into the accordion. Its
  energy now equals A0's friction-0.5 value (0.35717), but the fair comparison is A0-mu0 (accordion with the same continuation; pushed 01:46,
  auxetic-yarn-1215014454-k). Verdict by the 6.56 read-out only when A0-mu0 and B0--mu0 are in.

### 6.58 DECISIVE BAR PULL AT 0.5 R: the Anas 12 x 12 course pull with rigid bars is auxetic to ~45 %, close to Anas Fig. 14 (fetched 02:45 15 Dec)
- stretch-bar-anas12-d05 (fold-bar-anas12-d05, ds 0.5 R; course direction, rigid bars over 2 grip rows, L-BFGS, mu 0.5; OLD inputs 33.4 / 25.4
  cpi/wpi, 6.53): 46 steps to grip strain 0.46 (stopped by the Kaggle time cap, no error), every step grip-balanced, none converged (stalled at
  the iteration limit, as every pull), 0 breaks; largest yarn strain 6.42 % at EVERY step from step 0 (as 6.57's 6.7 %: a pre-strained segment).
- nu against grip strain (Anas's method: grip strain, width) by three width measures:
  | grip | tape (middle-half marks) | 3-D width | full-width extent | Anas 2022 Fig. 14 |
  | 0.10 | -0.18 | -0.13 | -0.14 | -0.20 |
  | 0.20 | -0.21 | -0.13 | -0.17 | -0.15 |
  | 0.30 | -0.18 | -0.09 | -0.13 | -0.08 |
  | 0.40 | -0.08 |  0.00 | -0.07 |  0    |
  | 0.46 | -0.01 | +0.07 | -0.02 |  -    |
  Already at 1 % grip: tape nu -0.12. Sign, size and the zero crossing (40-46 %) agree with Anas; the model's minimum sits ~10 % strain later.
- This is the 0.5 R check that 6.44 demanded: with the folded clamps (toe-res-anas12-d05) the small-strain NPR vanished at 0.5 R; with RIGID
  BARS (Anas: 100 x 150 mm samples in jaws, 6.30) it survives at 0.5 R and is smaller than at 1.0 R (6.57: -0.49 at 10 %), i.e. 1.0 R overstated it.
- CAVEATS (why this is a candidate, not yet the claim): (1) inputs are the uncorrected cpi / wpi (fold-bar-anas12-t6-d05 with Table 6 values is
  running; the pull on it decides); (2) the fold is the one-way accordion (6.56): the NPR here comes from the accordion + bars, not from the
  Miura mechanism Anas describes; (3) steps are unconverged (stalled); (4) a 6.4 % strained segment exists from step 0 (not followed up);
  (5) one 12 x 12 repeat, Anas tested ~100 x 100 mm.
- (03:45) A0-mu0 (accordion, rounds 81-160 at friction 0): E 0.35486 -> 0.32823 (spread 0.00148, still falling), ratios 0.946 / 0.658 (the wale
  fold opens partly without friction, 0.580 -> 0.658), crossings 0. Against B0+-mu0 (0.35732): the accordion is LOWER by 0.029 = ~15-20x either
  spread, the same gap as at friction 0.5 (0.032). READ-OUT (6.56, fixed beforehand): "Miura keeps two families and stays higher -> the elastic
  ground state is the accordion; friction is not the reason". Both states lose ~8 % of their energy without friction, so friction held both
  above their minima by similar amounts. B0--mu0 (running) completes the set; it cannot change the + sign result.
- CONCLUSION FOR PROBLEM 1 (session 3; SCOPE: rigid-facet Miura seeds only, see 6.60): under the present yarn model the two-family Miura of the Anas zigzag is a stable (or very slow) state, but
  NOT the lowest one, with or without friction. No sourced elastic boundary term exists to change that (6.55). What remains open as physics:
  the knitting / relaxation history (a fabric relaxes off the machine from its knitted, flat, tensioned state; which fold it reaches is a path
  question, not a ground-state question) - that is a guide question that needs a source for the path, not an energy term. The 0.5 R bar pull
  (6.58) shows the accordion + bars already reproduces Anas's NPR curve closely, so the fold family may not be what limits the benchmark.
- (04:15) B0--mu0: E_end 0.34646 (spread 0.00249), ratios 0.693 / 0.905 (wale family mostly gone), crossings 0: higher than
  A0-mu0 (0.32823) by 0.018 = ~12x spread. The set is complete: both Miura signs stay above the accordion with and without friction.
- (04:15) fold-bar-anas12-t6-d05 (Anas Table 6 inputs cpi 34 / wpi 19, 6.53; 0.5 R, bar ends): E 0.59802, ratios 0.967 / 0.695 (old inputs
  fold-bar-anas12-d05: 0.987 / 0.730), crossings 0: again the accordion, slightly deeper. Its bar pull, same arguments as 6.58
  (stretch-bar-anas12-t6-d05, auxetic-yarn-1215041421-k), decides whether 6.58 survives the corrected inputs.
- (04:35) CAVEAT (4) CHECKED (side work, analysis of the saved axes; no solver): the 6.42 % segment is course 4, segment 26 at x = 0.2 mm (inside
  the LEFT bar); the next ones (6.1 %, 5.4 %, 3.0 %, courses 5-7) sit at x = 11.6-11.8 mm (inside the RIGHT bar; they move rigidly with it, +4.56 mm
  at grip 0.46). Their strain is identical at the fold end, at step 0 and at grip 0.46: segments held inside the rigid bars, strained while the
  fold was built with bar ends, never loaded by the pull. Not in the gauge, so not a break risk for the measurement; a defect of the bar-end fold
  (clamped edge loops), to note when the pull reaches the break check (--stop-at-break counts yarn strain beyond 7 %: these are below).
- (04:50) CORRECTION TO 6.58 (stretch_report.py, nu_protocols.csv, nu_curve.png with the Anas Fig. 14 overlay): the table above used the
  stretch step variable (grip strain on the centroid gauge). ANAS'S OWN PROTOCOL as stretch_report computes it (jaw extension / gauge between the
  INNER jaw edges, 1.269 x the step variable; whole width at mid-gauge): nu -0.01 at 2.5 %, -0.09 at 9 %, -0.12 at 15 %, -0.13 at 22 %, -0.13 at
  28 %, -0.12 at 34 %, -0.10 at 41 %, -0.07 at 47 %, -0.04 at 53 %, ~0 at ~58 % (last step). Anas: -0.20 / -0.15 / -0.08 / 0 at 10 / 20 / 30 / 40 %.
  So by the paper's method: SIGN right over the whole range Anas found auxetic, magnitude about half at 10 % and about right at 20 %, but the
  minimum is later (~25 % vs <= 10 %) and the zero crossing later (~58 % vs 40 %). The tape (middle marks) curve is stronger (-0.19 at 20 %).
  "Close to Anas Fig. 14" in the 6.58 title overstates it: read it as "auxetic over Anas's range with the right order of magnitude, curve shape
  shifted to larger strain". width_split at the last step: plan width -4.2 % = loop network across -17.0 % x folds opening +15.4 % (fold ratio
  across 0.70 -> 0.81), i.e. the NPR is the accordion's wale pleats opening faster than the network contracts (Poincloux 2018 condition).

### 6.59 Liu half piece, course bar pull at 1.0 R: NOT auxetic (fetched 04:40 15 Dec; stretch_report with the Liu Fig. 6 overlay)
- stretch-bar-liuhalf-c (Liu C12-W12 at half scale, the bar fold = accordion with fold ratios courses 0.234 / wales 0.994, --grip 1.4 steps to
  1.35; 27 steps, all balanced, none converged, 0 breaks, largest yarn strain 1.0 %): nu by Liu's protocol (central marks) +0.010 at 9 % falling to
  +0.003 at 213 %; grip/width +0.024 -> +0.007. Liu 2010 Fig. 6: -0.50 at 33 % -> -0.27 at 233 %. The tape length grows +292 % at 0.02 N: the
  course pleats simply OPEN (folded length -> flat); across the pull the fold ratio stays 0.99 -> 0.98 (there is no wale fold to open). One
  free-probe check at grip 1.25 reported a mechanism (jaw reactions unbalanced): the opening accordion carries almost no load.
- Meaning: an accordion with its pleats ACROSS the pull has no route to NPR; this is exactly the missing second family of problem 1 (6.56). For
  Liu the fold family IS the limit, unlike Anas (6.58), whose accordion pleats lie the other way (wale fold 0.70) and open sideways under a course
  pull. Consistent with PROBLEM1_FOLD_BRIEF section 3 (rigid-Miura nu allowed by our Liu-half fold ~ -0.03).

### 6.60 Scope of 6.56, and a sheared-Miura energy test for the Liu half piece (session 3, 06:40 15 Dec; protocol fixed BEFORE the runs)
- SCOPE OF 6.56 (prompted by an independent theory note K had made on an older commit, D:\suggestions\claude2_problem1, read-only; its shell
  code and shell jobs are NOT used): the STEP 1 / 2a Miura seeds were RIGID (facets isometric to the as-knit sheet). In a rigid Miura the
  plan ratio along the crease-spacing direction cannot fall below cos(leg angle to that direction) (Liu 2010 eq. 3: AF / AF_open =
  cos gamma / cos theta >= cos gamma). Liu's C12-W12 legs are at ~36 deg to the courses as knitted (model C / W), so a rigid Miura keeps the
  courses >= 0.81, while Liu's relaxed fabric is at 0.41 with facet angle gamma = 70.5 deg (Table 1). Mapping the as-knit leg onto Liu's
  relaxed facet gives an in-plane, area-keeping simple shear of ~42-46 deg alternating between legs (a compatible laminate; knit area
  conservation, Poincloux 2018; "the rectangles can be easily changed to the parallelograms", Hu, Wang & Liu 2011, p. 5). So 6.56 says:
  the accordion is lower than a RIGID-facet Miura. It does not test the sheared Miura Liu's own numbers describe.
- TEST (Liu half C12-W12, 24 x 24 stitches, the fold-bar-liuhalf-c build without bars, Ne 10, 1.0 R, L-BFGS, --gain 0, 80 + 80 rounds, free
  final relaxation FINAL_SHELL_W = 0; Kaggle CPU 06:37-06:39):
  A_L acc-liuhalf-d10-g0 (shell-guided accordion, -1215063617-k); B_L+ / B_L- miura-liuhalf-d10-s70p-g0 / -s70m-g0 (-1215063731-k /
  -1215063843-k): docs/research/miura_seed.py --axis wale --kink 6.5 --half 6 --amp 6 --band 6 --centre-row 3.0 --cos-end 0.41
  --shear-to-deg 70.5 [--flip]: the flat sheet is sheared (dv/du 1.02, wale-line edges +43 %, area exactly kept; self-check extended) while a
  rigid Miura folds it to Liu's relaxed state (per-facet course ratio 0.41 = Liu eq. 3 with Table 1 values; seed end plan x 0.465 / y 0.616).
  Every number of the seed is Liu's measurement or the pattern; nothing is fitted. Rest lengths stay as knitted (gain 0): the yarn has to
  find the shear by sliding / reshaping loops, or the guide stalls (stage strain guard) - both are results.
- PASS (fixed now, as 6.52): B_L PASSES when after the same rounds (i) both plan ratios < 0.9 (two families kept), (ii) crossings 0, (iii) its
  end energy is LOWER than A_L's by more than the run-to-run spread (change of E over the last 10 rounds). Equal within the spread = both
  minima, report only. Higher, or the fold collapses to one family = the sheared Miura is not preferred either: 6.56 then holds for
  sheared facets too, and problem 1 stays a path question. A pass would be the first physics-based route to Liu's fold; it would then need
  the Anas twin and Pattern 1 unchanged before any guide change.

### 6.61 Does the model relax knit/purl fabric by the right AMOUNT, for any pattern? Validation against Singal 2024 (session 3, 07:30 15 Dec; protocol fixed BEFORE the runs)
- K (15 Dec, 07:00): if the folds do not follow the literature, the mechanism is wrong: most likely too much relaxation and badly set limits.
  "The physical limit at which yarn resists relaxation due to yarn and stitch properties - make sure it is perfect", because judges may use
  ANY pattern. So the relaxed state must be checked on patterns whose relaxed size is MEASURED, not on the auxetic benchmarks.
- YARDSTICK (measured, caliper; Singal et al. 2024 Nat. Commun., arXiv:2302.13467v2, Supp. Tables 3, 5, 6; same yarn and machine settings
  per set): relaxed plan area per stitch A over yarn per stitch L squared, A / L^2 (dimensionless; removes the loop length):
  | yarn | stockinette | garter | 1x1 rib | seed | garter / rib / seed relative to stockinette |
  | cotton, machine (pearl cotton 3/2) | 0.0497 | 0.0272 | 0.0274 | 0.0394 | 0.55 / 0.55 / 0.79 |
  | 6 other yarns (acrylic, mohair x2, cashmere, bamboo, acrylic lace, wool-blend glove) | 0.024-0.058 | | | | 0.80-1.09 / 0.53-0.79 / 0.75-1.31 |
  Cotton contracts MOST; the spread between yarns shows the relaxed size is set by yarn properties (bending vs compression vs friction), as
  K says. Stockinette also: Munden dry-relaxed 1 / ks = 0.048-0.053 (Spencer p. 281).
- ALREADY MEASURED (existing outputs, interior stitches, scripts/tools/measure_relaxation.py, test tests/test_measure_relaxation.py; the scratch copy gave identical numbers): model JERSEY 8 x 8 (Ne 12, 12-10 defaults):
  built 0.0527, relaxed 0.0557 (mu 0.5) / 0.0561 (knitted edges) / 0.0491 (mu 0): INSIDE the jersey band. Model 4 x 2 RIB-like piece
  fold-S000617-r7b (older settings): built 0.0425 -> relaxed 0.0233 = 0.44 x the model jersey, below cotton 1 x 1 rib 0.55 (but a
  different rib and older defaults: a hint of over-relaxation, not a result).
- WHAT SETS THE LIMIT IN THE MODEL (source status): contact / jamming = Neckar packing + core 0.69 R + soft layer E_c (sourced; Singal FIT
  0.54 +- 0.05 R for knitted cotton - ours is the stiffer, larger core); bending EI (Assefa KES, count scaling assumed); friction mu 0.5
  (fibre fit; measured yarn-on-yarn 0.36-0.52); YARN SET ref_scale 0.4 = the share of the knitted loop curvature the yarn keeps as its rest
  shape, which sets the DRIVE of curl and folding: UNSOURCED (R4b: no measurement found, sensitivity 0.2-0.6; Singal and Poincloux use a
  straight rest yarn = 0); axial yield 0.01 (secondary source, fibre); the guide's rest-length gain (UNSOURCED; 0 in these runs).
- RUNS (Kaggle CPU, standard pipeline = shell guide -> yarn fold -> free final relaxation, the same path any judge's pattern takes; queued by
  scratchpad push_val.sh as slots free): val-jersey16-d10, val-garter16-d10, val-rib16-d10, val-seed16-d10 (16 x 16, matrices 1 / 11,22 /
  12,12 / 12,21; Ne 10, CPI 22 / WPI 16; L-BFGS, 1.0 R, --gain 0, 80 + 80 rounds, every other default STANDARD incl. ref_scale 0.4).
- READING (fixed now): model ratios garter / rib / seed to the model's own jersey, interior stitches.
  PASS = each within +-0.10 of cotton 0.55 / 0.55 / 0.79 (tolerance UNSOURCED, a judgement) -> the relaxation limit is right for cotton.
  More than 0.10 BELOW cotton = OVER-relaxation (the yarn gives way too far: the next test is ref_scale and the contact core);
  ABOVE the whole 8-yarn range = UNDER-relaxation (folds held back).
  Caveat: our yarn (Ne 10 ring single, built L / d ~ 18) is looser than Singal's pearl cotton (L / d ~ 9-13); jersey A / L^2 agrees anyway.
- IF NOT PASS: one sensitivity set at ref_scale 0 (the elastica standard) and 0.2 / 0.6 (R4b range) on the same four patterns; ref_scale
  would then be CALIBRATED on these measured plain patterns (independent of every auxetic benchmark), and Liu / Anas / Pattern 1 rerun with it
  as a PREDICTION. Never tuned on the benchmarks.
- (07:10) K cancelled the 6.60 Liu trio to give the slots to this validation (6.60 stays ready: folders built, seed paths written). Pushed:
  val-garter16-d10 (-1215070805-k), val-rib16-d10 (-1215070911-k), val-jersey16-d10 (-1215071014-k); val-seed16-d10 when a slot frees.
- (10:10) val-garter16-d10 FINISHED but NOT CONVERGED: the final relaxation stopped at its 80-round limit ("FAILED CHECKS: the last solve
  stopped at its step or iteration limit"); energy still falling at a nearly steady rate (5.4277 -> 5.4148 over the last 10 rounds, 0.24 %)
  and the largest move per round still ~0.09 mm (0.5 R), not shrinking; the loops are still tilting up (course z depth 0.70 mm built ->
  1.06-1.34 mm). Interim A/L^2 0.0520 (built 0.0507): garter has hardly contracted yet. NOT judged.
  CONVERGENCE CONDITION (added now, before any other result; tolerance UNSOURCED, a judgement): a pattern is judged only when its final
  relaxation has converged = energy drop over the last 10 outer rounds < 0.1 % of E. A run that stops short is continued from its end
  state (same settings; only --outer raised), and A/L^2 is recorded at every fetch so the trend is visible. The same applies to the other
  three patterns. Continuation: val-garter16-d10-c (copy; checkpoint phase done -> final, outer 80 -> 320, continuation_note; creep 0 and
  strain 0.02 % << yield 1 %, so nothing else changes), pushed when a slot frees (all 5 busy at 10:10).
- (10:10) val-rib16-d10 FINISHED, also NOT CONVERGED (energy -0.43 % over the last 10 rounds; stopped at its limit; interior wale spacing
  changed 21.3 %, the 1 x 1 rib's alternate wales pairing up across the faces). Interim A/L^2 0.0393 (built 0.0372): the area per stitch has
  not shrunk yet (w -2 %, c +5 %). NOT judged. Continuation val-rib16-d10-c (same recipe, outer 80 -> 320), queued behind garter-c.
- Convergence of the 8 x 8 jersey values quoted above (same condition, existing logs): mu 0.5 cut 0.0557 converged (-0.096 % over 10
  rounds); knitted edges 0.0561 converged (energy flat, +0.08 %); mu 0 0.0491 NOT converged (-0.75 %). The jersey band check stands on the
  two mu 0.5 values. Plain jersey settles in 80 rounds; the garter and rib (alternating faces) do not: they relax far more slowly.
- WHY SO SLOW: solver or physics? (10:15, code reading + existing logs) Each outer round is up to 4 L-BFGS passes of <= 300 iterations, each
  pass boxed to CONTACT_STEP = 0.29 R per coordinate (the contact-list validity bound). Garter rounds 2-6 moved exactly 0.2102 mm = 4 x 0.29 R:
  STEP-BOUND limited; later rounds ~0.09 mm, under the bound, so then either the 300-iteration cap or the round-to-round update of the
  corotation frame limits progress. The log did not say which, so shell_fold now prints per round each pass (iterations, c = maxiter hit,
  b = on the step bound) (1ad6721, no effect on results). garter-c was pushed before it (10:10); rib-c and later pushes log it. If the passes
  are capped, the slow drift is the SOLVER (more iterations per round reach the same end state sooner); if they converge, it is the slow
  physical path (soft folding modes) and only more rounds help.
- (11:00) val-jersey16-d10 FINISHED (energy -0.128 % over the last 10 rounds: just short of the 0.1 % rule). It ROLLED into a near tube
  (each course's ends 25.4 mm -> 2.7 mm apart, depth 8.8 mm: the side curl of single jersey), so the plan measure (PCA plane) gave a
  meaningless 0.0347. MEASURE FIXED (before any judgement): measure_relaxation.py now judges on the SURFACE measure = loop centres (mean of
  each stitch's yarn window), w and c from neighbours over TWO stitches / TWO courses, halved: unchanged when the piece rolls without
  stretching, and free of the knit / purl zigzag through the thickness in rib (wales), garter (courses) and seed (both); costs <= ~2 % on
  a tight roll (the over-1 value is printed beside it). Tested (tests/test_measure_relaxation.py: flat, back-and-forth courses, half tube,
  rib zigzag). The plan values above are superseded by (built -> relaxed, surface):
  jersey 16 x 16: 0.0488 -> 0.0521 (Munden band 0.048-0.053; Singal cotton 0.0497), nearly converged;
  garter: 0.0507 -> 0.0525 = 1.01 x jersey (cotton 0.55), NOT converged;
  rib: 0.0372 -> 0.0420 = 0.81 x jersey (cotton 0.55), NOT converged;
  8 x 8 jersey mu 0.5 cut / knitted: 0.0528 -> 0.0572 / 0.0572, converged.
  So far every pattern's stitch area GROWS from the build, while real garter and rib shrink to ~0.55 of jersey. If the converged garter / rib
  stay there, the model UNDER-relaxes the alternating-face patterns (the knit / purl crossings do not close up). Interim, NOT judged.
  Continuation val-jersey16-d10-c (same recipe) queued (scratchpad watch_queue.sh).

### 6.62 Session-3 item 2 ("the loop contraction across the pull that cancels the fold opening", 6.12): the network's own Poisson's ratio is NORMAL (session 3, 08:15 15 Dec; side work, analysis of existing output only)
- width_split on stretch-bar-anas12-d05 (0.5 R bar pull, 6.58; plan-extent width, so its nu differs from the Anas-protocol values of 6.58):
  the piece is flat ALONG the pull (fold ratio along 0.998), so the long strain is the network's own; across, the network strain is
  -0.004 / -0.025 / -0.077 / -0.144 / -0.170 at eps_long 0.035 / 0.158 / 0.329 / 0.496 / 0.555. Network Poisson's ratio: tangent 0.11 at
  small strain rising to 0.44 at 42-55 %; secant 0.31 at 55 %.
- Measured plain cotton knits pulled along the course (Singal et al. 2024, Supp. Table 12): jersey 0.420, garter 0.561, 1x1 rib 0.205, seed
  0.435. The model's network contraction lies INSIDE the measured range of real knit/purl networks (and below it at small strain). It is not
  an over-contraction to be removed: a real knit network contracts this much too.
- So the auxetic response has to come from the folds opening FASTER than a normal network contracts (Anas: real fabric auxetic to ~40 %).
  In the model the wale folds open 0.70 -> 0.81 over 55 % strain (+15 %), just short of the network's -17 %. What limits that is the fold:
  its family (6.56 / 6.60) and its depth and stiffness, i.e. how far and how stiffly the fabric relaxed into the fold (6.61). Item 2 of
  the session-3 row is therefore CLOSED as "no separate defect"; it is folded into 6.61.

### 6.63 K's end goal: "a random pattern as natural as possible, no seeds", done by session 3 or 4 (session 3, 11:35 15 Dec; protocol and pass criteria fixed BEFORE any run)
- K (11:10): the 6.61 jersey match (built 0.0488 -> relaxed 0.0521) started INSIDE the real band, so it counts as seeded, not natural.
  Any pattern must start from the same yarn-level inputs with no per-pattern starting shape; geometry and Poisson's ratio from relaxation alone.
- WHERE PER-PATTERN OR ANSWER INFORMATION ENTERS TODAY (audit): (1) the shell guide (shell_fold): a continuum-shell solve OF THAT PATTERN gives the
  fold path the yarn follows = a per-pattern starting shape; (2) Miura seeds (miura_seed.py) = hand-made per-pattern shapes; (3) the build
  spacing CPI / WPI: for the benchmarks these are the MEASURED relaxed counts of the real fabric = the answer's density (for 6.61 one shared
  22 / 16, near the jersey answer); (4) the yarn set ref_scale 0.4 = 40 % of the BUILT loop curvature kept as the rest shape, so the yarn
  remembers the start. (5) The rest length per stitch = the built length (gain 0): the yarn length is an input of the fabric (dissected yarn
  per stitch does not change in relaxation), not a seed.
- NATURAL PROTOCOL N1 (the same for every pattern, nothing per pattern but the knit/purl matrix):
  yarn Ne 10 cotton, every yarn constant at its standard (E, EI, mu 0.5, Neckar contact core, yield); ONE shared build (cpi 22 / wpi 16, flat,
  loop length 6.13 mm; it is only a start, see T1); rest yarn STRAIGHT (ref_scale 0, as Singal 2024 and Poincloux: no memory of the start);
  KNITTED edges (selvedges, cast-on, bind-off: what stops cut ends spraying, the reason 0.4 was chosen with cut edges); NO shell guide, NO fold
  path, NO seed: relax_job straight from the flat build with the standard numerical symmetry breaking (perturb 0.02 R, random seed 0, same for
  all); L-BFGS; run to relax_job's stall rule (energy change < 1e-6 per round, moves < 0.01 R, 3 rounds; outer cap 200), continued if capped.
  Piece 12 x 12 stitches (time). Read-out: surface A/L^2 (measure_relaxation.py), curl, fold amplitude; then the rigid-bar pull
  (stretch_test.py) for Poisson's ratio.
- NATURALNESS TESTS (pass criteria fixed now; tolerances UNSOURCED, judgements):
  T1 START INDEPENDENCE: jersey and garter also from two other flat starts with the SAME yarn per stitch (a tall and a wide build, loop
  length within 1 % of 6.13 mm): converged surface A/L^2 within +-5 % of the shared start, same curl direction. Fail = the result
  remembers its start = seeded; reported as such, nothing is tuned to pass it.
  T2 NOISE INDEPENDENCE: jersey with random seed 1: within +-2 %.
- VALIDATION (fixed now): V1 garter / rib / seed A/L^2 over the model's own jersey vs Singal cotton 0.55 / 0.55 / 0.79 (+-0.10) and the
  8-yarn range (6.61). V2 Poisson's ratio pulled along the course vs Singal Supp. Table 12 cotton (jersey 0.42, garter 0.56, rib 0.21,
  seed 0.44): each within +-0.15 and the order (rib lowest). If V1 / V2 fail, the only knobs allowed are the yarn constants with a measured
  RANGE (contact core 0.54-0.69 R: Singal fit vs Neckar; mu 0.36-0.52), chosen on these plain patterns only, never on a benchmark.
- PREDICTIONS (no change after V1 / V2): Anas 2022 cotton zigzag (auxetic at small strain), Liu C12-W12, and one RANDOM knit/purl matrix
  (numpy default_rng(2026), 12 x 12, 50 % purl), all through N1 unchanged.
- SCHEDULE. Session 3 (to 19:00): this protocol; relax_job records each solver pass per round (time diagnosis, no effect on results);
  build the N1 folders (jersey, garter, rib, seed; T1 tall / wide jersey and garter; T2 jersey seed 1); push as Kaggle slots free (all 5
  slots hold OLD-protocol runs: K decides whether to cancel them). Session 4: fetch / continue to the stall rule; T1, T2, V1; bar pulls
  for V2 and the predictions; report. If T1 fails, the report says the model is seeded by its start and why.
- The 6.61 continuations (garter-c, rib-c; shell-guided, ref_scale 0.4) become diagnostics of the OLD pipeline, not of this goal; the jersey
  continuation was not pushed (folder renamed val-jersey16-d10-c-hold).
- (11:36) K approved freeing slots: val-garter16-d10-c, val-rib16-d10-c and val-seed16-d10 CANCELLED (kernels deleted; garter and rib keep their
  round-80 states locally, seed has no result); the two Anas bar pulls (old pipeline) continue as the seeded comparison. N1 jersey, garter,
  rib pushed by scratchpad watch_n1.sh at its next check; seed and the T2 jersey (seed 1) when the Anas pulls end.
- (11:40) T1 LIMIT FOUND (geometry builds only, scratchpad nb/): along a line of equal loop length the builder's stitch area hardly changes
  (cpi/wpi 22/16: L 6.129, A/L^2 0.0487; 26/13: L 6.214, 0.0493; 18/19: L 6.405, 0.0459, overlapping 0.79 x 2R; 18/21: 0.0427, 0.62 x 2R).
  The builder's flat loop is a jersey-like loop at a near-jersey area, so NO start of the same yarn length can begin far from the jersey
  answer: for JERSEY the match can never prove non-seeding with this builder (K's point stands). T1 therefore tests start SHAPE (aspect
  W/C 1.38 vs ~2.0 and ~1.1, same loop length within 1 %, no overlap), and the evidence of natural relaxation is what moves FAR from its
  start: garter / rib / seed (start 1.04 / 0.77 / 0.66 x the jersey start area; cotton ends 0.55 / 0.55 / 0.79 x jersey) and the folds of
  the predictions, which start flat.
- PREDICTION FOLDERS (fixed now, before any N1 result; same shared start CPI 22 / WPI 16, not the measured counts): n1-anas-12 (Anas
  matrix, 12 x 12), n1-random-12 (default_rng(2026).integers(1, 3), 12 x 12, 47 % purl), n1-liu-24 (Liu C12-W12 half, 2 tiles = 24 x 24,
  ~4 x the cost: may need continuations). Pushed as slots free, in this order after the plain patterns: seed, anas, random, jersey-s1
  (T2), T1 starts, liu. If V1 / V2 force a change of an allowed yarn constant, the predictions are rerun with it.
- (11:42, before any T1 run) T1 MATCH WIDENED 1 % -> 2 %: the builder's loop length is not smooth in the spacing (cpi 26: wpi 13 / 13.4 /
  13.9 / 14 give L 6.214 / 5.981 / 5.899 / 6.015 mm, the unit-cell solves converge differently), so 1 % is luck. Wide start: cpi 26 / wpi 13
  (L +1.4 %, aspect W/C 2.0, area 0.0493, no overlap 0.996 x 2R).
- (11:50) T1 TALL START DROPPED: at the same loop length a taller start overlaps (cpi/wpi 20/17.6: L +2.1 %, 0.91 x 2R; 19/18.4: +2.4 %,
  0.85 x 2R; 18/19: +4.5 %, 0.79 x 2R). T1 = the WIDE start only (jersey cpi 26 / wpi 13, L +1.4 %; garter same spacing, L 5.899 vs
  6.011 = -1.9 %): folders n1-jersey-12-wide, n1-garter-12-wide.
- (session 4, 18:50 15 Dec, BEFORE any N1 result was fetched) OUTSIDE PREDICTIONS REGISTERED (a separate theory-only review of the
  code, D:\suggestions\claude2_problem1; nothing simulated there): (P1) the bending drive of the flat build enters linearly with
  (1 - ref_scale) (kb0 = ref_scale x kb_built), so N1 (ref 0) drives every fold 1.67 x harder than the ref-0.4 runs; the review predicts
  that the zigzags (n1-anas-12, n1-liu-24) then fold in ONE family or roll at the edges, not in the two-family Miura. Read-out fixed:
  width_split --fold >= 0.9 in one direction = one family (supports P1); < 0.9 both ways with creases along the chevrons = two families
  (refutes it). (V1') N1 garter / rib close further than the ref-0.4 interim (1.01 / 0.81 x jersey A/L^2). Caveat on V1: in Singal's
  cotton samples garter / rib used 1.31 / 1.46 x the yarn per stitch of jersey, so the 0.55 targets transfer to the one-loop-length N1
  builds only if A/L^2 does not depend on L for these structures (shown for jersey by Munden; not found for rib / garter: Knapton et al.
  1968, Textile Res. J., would show it; not accessed). Background (Spencer 2001, Knitting Technology, pp. 279-280): dry relaxation ends
  in a FRICTION-restrained state, so a dry-relaxed benchmark (Liu: three days dry) need not be an elastic minimum; Jeong et al. 2025
  (arXiv:2511.01272) could knit a clean Miura-ori only with stiff panels around soft creases.
- (session 4, 20:35 15 Dec) n1-jersey-12 FETCHED (Kaggle complete, 400 outer rounds): NOT CONVERGED. Energy 9.679 (round 1) -> 7.670 (50)
  -> 7.174 (200) -> 6.910 (300) -> 6.495 (400): still falling ~0.05 % per round and FASTER in rounds 300-400 than 200-300 (-6.0 % vs -3.7 %),
  every solver pass hit maxiter 300 ('c'), none on the step bound: iteration-bound, far from the 1e-6 stall rule. Interim surface A/L^2
  0.0520 (start 0.0487, +6.8 %; plan 0.0457), L 6.066 mm; cut-side unravel median 0.97 loop lengths (knitted edges). NOT judged (snapshot).
  Continuation n1-jersey-12-c (fold lane --resume, outer raised) queued after n1-liu-24.
- (21:10) n1-liu-24 RUNNING since 20:25 (-1215202526-k). n1-jersey-12-c PUSHED 21:07 (-1215210744-k; checkpoint phase done -> final,
  outer 400 -> 900 in fold_source.json, as the 6.61 -c folders; ~500 more rounds ~9 h). n1-garter-12 FETCHED: NOT CONVERGED (E 9.188 ->
  7.119 (100) -> 6.729 (200) -> 6.529 (300) -> 6.409 (400), -1.8 % in the last 100 rounds; no fold cells). Interim surface A/L^2 0.0435
  (start ~1.04 x jersey start; L 5.953 mm), interim ratio to the interim jersey 0.84 (Singal cotton 0.55 +-0.10; the 6.61 ref-0.4 interim
  was 1.01: V1' of the outside register points the predicted way so far). NOT judged. n1-garter-12-c prepared (outer 900), next slot.
- (21:55, session 4) n1-garter-12-c PUSHED 21:52 (-1215215257-k, fold lane --resume, outer 900). n1-rib-12 FETCHED: NOT CONVERGED (E 11.093
  -> 4.912 (100) -> 4.764 (200) -> 4.692 (300) -> 4.639 (400), -1.1 % in the last 100 rounds; every pass 300c, iteration-bound). Interim
  surface A/L^2 0.0293 (over 1: 0.0404; plan 0.0308; L 6.858 mm), interim ratio to the interim jersey 0.56 (Singal cotton 0.55 +-0.10:
  inside so far). NOT judged. n1-rib-12-c prepared (phase final, outer 900), next slot.
- (00:20 16 Dec, session 4) n1-rib-12-c PUSHED 00:16 (-1216001641-k, outer 900). n1-anas-12 (PREDICTION) FETCHED: NOT CONVERGED (E 9.744
  -> 7.133 (100) -> 6.763 (200) -> 6.430 (300) -> 6.268 (400), -2.5 % in the last 100 rounds; iteration-bound). Interim surface A/L^2
  0.0479 (over 1: 0.0492; plan 0.0450; L 6.220 mm); no fold cells (fold_check relations n = 0). NOT judged. n1-anas-12-c prepared
  (phase final, outer 900), next slot.
- (00:58 16 Dec, session 4) n1-anas-12-c PUSHED 00:55 (-1216005501-k, outer 900). n1-seed-12 FETCHED: NOT CONVERGED (E 11.867 -> 6.006
  (100) -> 5.764 (200) -> 5.610 (300) -> 5.518 (400), -1.7 % in the last 100 rounds; iteration-bound). Interim surface A/L^2 0.0419 (over
  1: 0.0428; plan 0.0405; L 7.383 mm), interim ratio to the interim jersey 0.81 (Singal cotton 0.79 +-0.10: inside so far). NOT judged.
  INTERIM V1 (all unconverged): garter 0.84 (out), rib 0.56 (in), seed 0.81 (in). n1-seed-12-c prepared (outer 900), next slot.
- (04:45 16 Dec, session 4) n1-seed-12-c PUSHED 04:29 (-1216042929-k). n1-garter-12-c FETCHED (900 rounds): STILL NOT CONVERGED (E 6.406
  (401) -> 6.059 (800) -> 5.995 (900), -1.0 % in the last 100 rounds; every pass at maxiter). Surface A/L^2 0.0435 (400) -> 0.0425 (900),
  -2.3 % over 500 rounds: the OBSERVABLE is nearly flat while the energy creeps. Ratio to the interim jersey 0.82: Singal 0.55 +-0.10 needs
  -33 %, so garter V1 FAILS unless the slow creep changes direction (judgement, recorded before jersey-c lands). Run's own check FAILED:
  interior course spacing -21.8 % (Munden band 10 %, a JERSEY band). Unravel median 1.52 loop lengths (was 0.97). No fold cells.
  SOLVER NOTE: at ~1 %/100 rounds the 1e-6 stall rule is thousands of rounds away; more rounds of the same pass are not a plan.
- (06:10 16 Dec, session 4) SOLVERS (K: "build both, test them"): --solver tr (trust-region Newton-Krylov, e637a37) and resume solver switch
  (24ee896). A/B from the garter 900-round state, 3 h cap each: n1-garter-ab-tr PUSHED 06:04 (CPU, -1216060439-k), n1-garter-ab-lbfgs (CPU,
  next slot), n1-garter-12-fire (GPU, when K has the quota). n1-jersey-12-c FETCHED (900 rounds): STILL NOT CONVERGED (E 6.490 (401) ->
  6.056 (800) -> 5.951 (900), -1.7 %/100 rounds). Surface A/L^2 0.0520 -> 0.0493 (-5 %); plan 0.0457 -> 0.0397 (rolling up more). Interim
  ratios over the new jersey: garter 0.0425/0.0493 = 0.86 (out), rib/seed pending their 900-round states. No fold cells.
- (08:15 16 Dec, session 4) n1-garter-ab-lbfgs PUSHED 08:01 (-1216080147-k, 3 h cap; the A/B reference). n1-liu-24 ended at Kaggle's 12 h
  cap: 214 of 400 rounds (E 39.461 -> 32.876, last rounds -0.02 %/round, every pass 300c), checkpoint phase final k 214 (resumable). NOT
  continued with L-BFGS: held for the solver the A/B picks (K: trust-region first). Its kaggle.json workdir held BEL characters from an
  unescaped "\a" in a 15 Dec rewrite; fixed so fetch works.
- (09:20 16 Dec, session 4) SOLVER A/B 1, tr (n1-garter-ab-tr, 2.1 h of solving from garter 900): ran clean ("solver switched lbfgs -> tr"),
  16 rounds, E 5.99512 -> 5.96044 (-0.58 %): per ROUND 3.4 x the L-BFGS drop, per HOUR ~2.5 x LESS. Every pass ended on the contact-step bound
  ('b', 9-36 iterations, none at the cap): tr finds a long descent but may move only 0.29 R per pass. Surface A/L^2 0.0425 unchanged; no folds.
  REFINEMENT (be151d5): tr lists contacts further (skin +0.5 x 2R, TR_SKIN_EXTRA) and gets a 2 x step bound; n1-garter-ab-tr2 PUSHED 09:13
  (-1216091321-k, 3 h cap). The L-BFGS reference (n1-garter-ab-lbfgs) lands ~11:00 for the per-hour comparison.
- (10:00 16 Dec, session 4) SINGAL'S OWN SIMULATION (Nat. Commun. 2024, Methods pp. 29-30, read in full): energy = yarn bending + contact
  compression (+ a numerical regulariser), NO FRICTION; ONE periodic stitch cell (purl = knit mirrored through z = 0; f(m, n) = 0 / n / m / m+n
  for stockinette / garter / rib / seed); cell size free until force-free (fx = fy = 0); yarn length per stitch = measured; four starts, lowest
  energy kept. The benchmark ratios are FRICTIONLESS FORCE-FREE states, and garter's compression is in-cell nesting, not a macroscopic fold.
  N1 keeps mu 0.5 through relaxation: friction can hold knit / purl rows where the flat build put them (fits garter stuck at 0.82-0.86 under
  both solvers, energy still creeping), and a friction-held state remembers its start (fails T1 by construction).
  CORRECTION (sourced, same for every pattern, not tuned): relax FRICTIONLESS (mu 0: friction_args returns None; bend_friction 0, capstan off,
  no locks already), friction kept for the pulls (measured, real). Order (K: "find the solution"): (1) n1-garter-mu0 (garter 900 state, mu 0,
  outer 1300) next CPU slot; (2) tr test 2 running; (3) Hessian lowest modes (saddle or minimum), run on the mu 0 state (lagged friction
  distorts the Hessian); (4) if garter stays ~0.85 at mu 0: a Singal-type periodic single-cell model with our yarn; (5) twist energy (sourced GJ).
- (10:35 16 Dec, session 4) n1-garter-mu0 PUSHED 10:27 (-1216102742-k, mu 0, outer 1300). n1-rib-12-c FETCHED (900 rounds): E 4.637 (401) ->
  4.553 (800) -> 4.534 (900), -0.4 %/100 rounds (slowest of all; not converged). Surface A/L^2 0.0292 (unchanged from 400), ratio to the
  900-round jersey 0.59 (Singal 0.55 +-0.10: inside).
- (10:55 16 Dec, session 4) n1-jersey-mu0 PUSHED 10:51 (-1216105123-k; the ratio needs jersey under the same frictionless protocol).
  n1-anas-12-c FETCHED (900 rounds, PREDICTION): E 6.263 (401) -> 5.744 (800) -> 5.618 (900), -2.2 %/100 rounds (fastest-moving, far from
  converged). Surface A/L^2 0.0479 -> 0.0450; plan 0.0401. No folds. NOT judged.
- (11:10 16 Dec, session 4) n1-rib-mu0 PUSHED 11:03 (-1216110339-k). SOLVER A/B REFERENCE (n1-garter-ab-lbfgs, same 3 h cap): 143 rounds,
  E 5.99512 -> 5.92700 (-1.14 %) vs tr test 1: 16 rounds, -0.58 %. MEASURED: L-BFGS ~2.0 x the energy drop per wall-hour (tr 3.4 x per
  round). Both: surface A/L^2 0.0425 unchanged, no folds. tr test 2 (wide skin) decides whether tr catches up.
- (11:20 16 Dec, session 4) n1-seed-12-c FETCHED (900 rounds): E 5.515 (401) -> 5.224 (800) -> 5.183 (900), -0.8 %/100 rounds. Surface
  A/L^2 0.0419 -> 0.0431 (ROSE), ratio to the 900-round jersey 0.87 (Singal 0.79 +-0.10: inside, near the edge). n1-seed-mu0 PUSHED 11:16
  (-1216111610-k). WITH FRICTION, 900 rounds (none converged): garter 0.86 (out), rib 0.59 (in), seed 0.87 (in). All four plain patterns now
  relax frictionless from their 900-round states.
- (12:00 16 Dec, session 4) WHOLE-PROJECT READ (K: shell rules, TM axis, auxetic_ws; read-only agent). auxetic_ws holds staging only (12 local
  shell runs, 2 shell2 batches, 226 kaggle_yarn push records), no lost results. Shell rules (shell2, 1310 runs): shrink along courses / wales
  from how one-type the wales / courses are (CV R2 0.61 / 0.63; 66-74 % success on 299 unseen runs) but FAILED the 3-new-pattern test (1/6)
  and are shell-only: usable only as PRE-REGISTERED outside predictions, never as a guide. Boundary drive 2k|cos 2a| (6.32, Knittel 2015):
  zigzags near 45 deg get ~0.3 of the drive -> one-way folds or flat is physical. TM-axis pulls: all seeded (Liu half wale nu -0.21 at 5 %;
  Liu 2010 says courses only). NO unseeded NPR exists yet; every earlier NPR (Anas bar pull -0.05 to -0.08) is shell-guided.
  EVIDENCE FOR THE PLAN: 6.8 (8 x 8): at mu 0 flat and side-roll starts reached the SAME curl; at mu 0.5 the flat start stayed held. Large
  flat starts stay flat (32 x 32), curl ~10 x short, friction only half of it; --macro (three large-scale bending modes as variables, L-BFGS)
  let curl develop and is NOT in N1. CAVEAT ON "NO FOLD CELLS": under --no-guide the fold-cell count is shell bookkeeping (the shell run is
  only read for cells): it is NOT a geometric fold measure; judge out-of-plane shape from the geometry (surface vs plan area, curl) instead.
  NEXT: n1-garter-mu0-macro (mu 0 + --macro, same for every pattern) into the tr-test-2 slot (~12:15); pre-register shell-rule shrink and TM
  predictions for anas / random / liu before their N1 results land.
- CORRECTION (12:30 16 Dec; the 12:25 entry overstated K): the TM axis is NOT failed. K: it is "genuinely useful": the TM axis shows in the
  recorded strain maps and loop-length (migration) maps, and some shell rules point to it. Only IF it proves obsolete does it go in the report
  as tried. Status: OPEN. Its unseeded use is as an OBSERVABLE, not a guide: do TM axes appear on their own in the unseeded (mu 0) strain and
  loop-length maps (measure_migration.py, strain maps), and do they line up with the folds / NPR direction? The weak points stay recorded as
  facts, not a verdict: shell rules 1/6 on new patterns; the seeded TM wale pull vs Liu 2010's courses. Target unchanged: NPR, strains and
  folding that are REAL (unseeded, against fabric data).
- K'S FINDING (12:35 16 Dec): "TM axis multiply foldability and auxeticity in my study". Recorded as hypothesis H-TM, to be TESTED on unseeded
  results, never put in as an input: across patterns, more / stronger TM axes (loop_grade.py rule; wale_ / course_majority_mean) -> larger
  fold amplitude (geometric: surface vs plan, curl) and more negative nu, along the TM direction. Pre-register per pattern (TM count, predicted
  fold axis and NPR direction) BEFORE each unseeded result lands: anas (TM courses), liu half (16/24 TM wales), random 12 x 12 (rng 2026), and
  the plain four. Open point to settle with K: jersey is all one type (every line "TM"), yet it does not fold or go auxetic, so H-TM must be
  read for one-type lines inside a MIXED pattern (contrast with the neighbours); state the exact definition before scoring.
  DEFINITION (K 12:45, replaces the 12:40 "contrast" wording, which K corrected): TM = CONTROL / DOMINANCE, not contrast. Lines (wales or
  courses) of the same type that run CONTINUOUSLY side by side are dominant and control the local shape. Jersey: every line the same -> all
  dominant -> the one-type wales / courses invoke the curl (and creep) rules -> single jersey curls. A mixed pattern: two or more continuous
  same-type lines form a TM axis = a fold PEAK; the inverse-type band beside it = the VALLEY (accordion). 1 x 1 rib (and garter by the same
  token): every line is single and balanced by its opposite neighbour -> the stable repeat gives good, flat structure (no curl, no fold).
  Physical reading (session 4, to be checked against K's maps): each one-type line carries a curl moment of its type's sign; over a 1-line
  repeat the moments cancel (flat, compressed), over a band of >= 2 lines they add (the band curls: peak or valley), with no opposite band
  the whole piece rolls (jersey). Predicts: fold amplitude grows with band width (1 x 1 flat, 2 x 2 and wider fold); peaks at one type's
  bands, valleys at the other's; plain 4 should NOT fold (jersey curls, garter / rib / seed compress flat). Scoring: TM axis = band of >= 2
  continuous same-type lines (each >= 75 % one type, loop_grade.py); band width and position per pattern pre-registered.
- H-TM FORMAL DEFINITION (K 12:55, "governments" analogy: a TM axis taxes yarn from its surroundings and grows; the surroundings get smaller
  loops, mostly evenly; jersey = everyone in power -> outward chain reaction -> the fabric "asks for more" = curl. K's evidence: strain maps of
  the yarn mesh and shell, and yarn-movement colouring after relaxation).
  D1 STRUCTURE: a TM axis is a band of >= 2 continuous same-type lines (wales or courses, each >= 75 % one loop type). Single alternating
  lines (1 x 1 rib, garter) are balanced: no TM axis. Jersey: the whole piece is one band (no inverse band).
  D2 MECHANISM (yarn draw, the "tax"): during relaxation yarn SLIDES through the crossings along each course (Poincloux 2018: total length
  conserved, topology locked) INTO the loops of a TM band: loop length (yarn material per loop) rises in the band and falls in the loops
  around it, the loss spread roughly evenly. Measured in the material coordinate (scripts/tools/measure_migration.py), not from rest lengths.
  D3 SHAPE: the enlarged band bulges = fold peak (its type's side); the inverse band = valley; band width sets the fold amplitude; with no
  inverse band (jersey) the draw has nowhere to stop and the edges roll = curl.
  D4 FALSIFIERS (scored on unseeded runs, before reading the shape): (a) no loop-length rise in TM bands; (b) folds where there is no band;
  (c) 1 x 1 rib / garter folding; (d) 1 x 1 -> 2 x 2 -> 3 x 3 rib not increasing in fold amplitude. Strain maps are the second read-out.
  CONSEQUENCE FOR THE PROTOCOL: D2 needs yarn to SLIDE through crossings. At mu 0.5 friction resists exactly this sliding: a friction-held
  start cannot pay the "tax", so no band grows and no fold forms. The mu 0 runs therefore test H-TM's mechanism directly (migration maps of
  n1-*-mu0 before vs after). (scipy 1.18.1 installed in the laptop python, K 13:05: analysis only.)
  BASELINE + CORRECTION (13:10): measure_migration on n1-garter-12-c (mu 0.5, 900 rounds): yarn slid through crossings median 0.43 mm
  (2.4 R), 95th 1.62 mm, max 2.53 mm; course length -0.13 %. So friction does NOT block sliding outright (the "cannot pay the tax" line above
  is too strong): it slows / limits it. Tracking is weak (116 of 526 built crossings lost), so the "between crossings" change (median 20.8 %,
  range -100..+299 %) is partly matching error. The tool prints totals only: D2 needs a PER-LOOP map (loop-length change by wale x course)
  to see a band gain and its even surround loss; to add when the first TM-band pattern (anas / random / 2 x 2 rib) has an unseeded result.
- K 13:20 16 Dec: (1) migration must sit at a CONTROLLED, physical level (not "too intense"); it feeds the folds, strains and NPR, so it is
  judged as one read-out among them, not maximised. (2) NEW ORDER AND DEADLINE: shell level PROPER first, then the yarn mesh level; done by
  23 Dec (replaces the 18 Dec date). (3) K's pull question: does a pull behave like real knitted fabric (NPR wears out to PPR as the loops
  elongate, loops migrate to avoid breaking, partial recovery on release with permanent plastic damage)?
  ANSWER FROM THE CODE (stretch_test.py:22): the yarn pull is LOADING ONLY, rest lengths FIXED during the pull (no slip, plastic set or creep;
  the fold's plastic set is kept as the start, line 150). It does: loop elongation and shape change, yarn sliding through crossings (free
  positions; friction on), NPR -> PPR (seen in the seeded Anas bar pull: -0.05 at 10 % -> +0.05 at 50 %), break by --stop-at-break. It does
  NOT do: unloading / release, hysteresis apart from friction, permanent plastic damage, recovery. So it cannot yet answer "partial recovery".
  Needed for that: an unload path in stretch_test (grip back to 0 in steps) and a plastic law in the yarn during the pull (yield 1 % from the
  cotton recovery data, line 191: 91 % recovery at 1 %, 74 % at 2 %), the yield already used in the fold stages.
- K 13:40 16 Dec, REDEFINITION (supersedes 6.63's "no shell guide"): "UNSEEDED" = NO DATA FOR A SPECIFIC FABRIC FROM PAPERS (e.g. the Miura
  seed from Liu's measured geometry, or a paper's relaxed answer). The SHELL IS PART OF THE METHOD: judge's inputs (yarn count, TPI, WPI, CPI,
  pattern) -> default sim settings -> baseline yarn mesh -> shell (fully baked fabric level) points the yarn mesh to the result -> yarn level
  (semi-baked, best effort). DELIVERABLES per judge input: the simulated yarn mesh, yarn-length-change colouring, strain map, strain and
  Poisson's-ratio graphs from force 0 to break, and the FORCE AT BREAK for each count / CPI / WPI configuration. Plasticity / unload / damage:
  NOT now. So the shell-guided route of 6.64 IS the production route (allowed), Miura seeds stay out. Rest yarn straight (ref_scale 0,
  Singal / Poincloux) and knitted edges stay (sourced physics, not paper data).
  PLAN: guided runs of the plain four (g-jersey/garter/rib/seed-12: shellfold WITH the guide, N1 args minus --no-guide), then bar pulls to
  break (stretch lane, --stop-at-break, course) -> nu vs Singal Supp. Table 12, area vs Singal, break force; Anas / Liu guided pulls exist
  (6.58, 6.59, 6.64) and are rerun on the same settings at the end. The mu 0 / --macro / tr experiments still decide the FINAL relaxation
  settings of the guided route (friction holds start states in it too).
- (12:25 16 Dec, session 4) g-garter-12 PUSHED 12:20 (-1216122008-k; guided, N1 args minus --no-guide). SOLVER A/B 2 (tr, wide skin): 9
  rounds in the 3 h cap, E 5.99512 -> 5.96009 (-0.58 %), the SAME drop per hour as tr test 1 (per round 1.8 x better, but each round costs
  more: the wider list adds pairs) and still bound-limited ('b' every pass). L-BFGS (-1.14 %) stays ~2 x faster per wall-hour. VERDICT: tr
  shelved; L-BFGS stays the CPU solver. Neither solver moved garter's area (0.0425). The final-relaxation question is friction / --macro.
- (17:45 16 Dec, session 4) FRICTIONLESS GARTER (n1-garter-mu0, mu 0 from the 900-round friction state, 400 rounds): FRICTION WAS THE BRAKE:
  E 5.895 -> 2.283 (100) -> 1.710 -> 1.382 -> 1.155 (400), -81 % (friction runs: -1 %/100 rounds); still falling (-16 % in the last 100).
  Yarn slid through crossings median 1.04 mm (friction run 0.43), max 3.0 mm; no yarns through each other; yarn strain 0.01 %.
  BUT THE CUT PIECE COMES APART AT THE SIDES: persistent-interlooping unravel median 5.64 loop lengths, max 11.85 (friction run 0.97 / 2.0;
  K's real sample ~1); loop-centre spacing +125 % (wale) / +128 % (course) interior median; surface A/L^2 0.0840 (over 1: 0.2515), plan 0.0347.
  Reading: without friction the yarn slides out of the side loops of a finite 12 x 12 piece (Singal's frictionless cell has NO edges, so it
  cannot unravel); the interior numbers are not usable as a garter area. VERDICT: friction-free relaxation is NOT viable for the finite cut
  piece (it fails K's ~1 loop unravel and the structure); friction stays (mu 0.5, Xiong 2026). Kept: friction holds most of the energy, so
  the friction runs' "converged look" is friction-held. g-jersey-12 PUSHED 17:38 (-1216173859-k) WITH friction (production settings).
  NEXT candidates for the friction-held garter: --macro (numerical, no physics change) at mu 0.5; the guided route itself (g-garter-12).
- (17:55 16 Dec) n1-jersey-mu0 CONFIRMS: E 5.869 -> 1.258 (-79 %); unravel strict median 5.69 loop lengths (max 11.8): the frictionless cut
  piece comes apart the same way. g-rib-12 PUSHED 17:51 (-1216175119-k, guided, friction).

### 6.64 Anas bar pulls with the OLD (shell-guided, seeded) pipeline: the baseline the natural protocol N1 must match without seeds (session 3, 16:10 15 Dec)
- Poisson's ratio (Anas protocol, scratchpad nu_at.py) at grip strain 10 / 20 / 30 / 40 / 50 %:
  Anas 2022 Fig. 14 cotton zigzag (course):            -0.199 / -0.150 / -0.081 / -0.000 / +0.059 (zero at ~0.40)
  stretch-bar-anas12-t6-d05 (Table 6 CPI 34 / WPI 19): -0.056 / -0.077 / -0.049 / +0.001 / +0.052 (zero at 0.40, max 54 %)
  stretch-bar-anas12-d05(-s1) (old CPI 33.4 / WPI 25.4): -0.105 / -0.129 / -0.126 / -0.099 / -0.056 (zero at 0.68, pulled to 117 %)
- With the corrected inputs the zero crossing (0.40) and the large-strain values match Anas; the small-strain auxeticity is 1/4-1/2 of
  Anas's. Width split at 42 %: network across -15.1 % x folds opening +7.0 % (fold ratio 0.67 -> 0.72): the folds open too little (6.62).
- Both runs are SEEDED by K's 6.63 standard (shell guide; measured relaxed CPI / WPI as the build). They are the baseline: N1 (n1-anas-12,
  pushed 16:04) must reach this without any seed.
- (16:05) The stalled watch_n1.sh woke at 15:59 when these pulls ended and pushed DUPLICATES of n1-jersey-12 / n1-garter-12; K approved
  cancelling them (-1215155758-k, -1215155921-k); the 13:02 runs continue and their records were restored. n1-seed-12 (-1215160243-k) and
  n1-anas-12 (-1215160412-k) pushed into the freed slots. Still queued for session 4: n1-random-12, n1-jersey-12-s1 (T2), n1-jersey-12-wide,
  n1-garter-12-wide (T1), n1-liu-24.

- S5 16 Dec ~19:50: frictionless checks fetched (measure_unravel.py, "persistent built interlooping" rule): n1-rib-mu0 side unravel median
  3.92 loop lengths (max 11.78); n1-seed-mu0 median 1.49 (max 1.94). Confirms the S4 rejection of mu 0. g-seed-12 pushed
  (auxetic-yarn-1216194644-k, guided, production args).
- S5 16 Dec ~20:10: g-garter-12 (guided, mu 0.5) finished at the 400-round cap, NOT converged (E 6.30854 -> 6.30769 last round, all solver
  passes hit maxiter). Surface: w 1.717, c 0.866, A/L^2 0.0419 (courses 3-8). Ratio over jersey needs g-jersey-12. Continuation
  g-garter-12-c pushed (auxetic-yarn-1216201054-k, --resume, outer 800).
- S5 16 Dec ~22:20: g-jersey-12 (guided) capped at 400, NOT converged (E 7.36681 -> 7.36517). Surface w 1.539, c 1.151, A/L^2 0.0481.
  Provisional garter / jersey surface ratio (both unconverged) 0.0419 / 0.0481 = 0.87 (Singal 0.55: still OUT, same as no-guide 0.86).
  -> S6 decision: --macro at mu 0.5 or research. g-jersey-12-c pushed (--resume, outer 800).
- S5 17 Dec ~02:30: g-rib-12 (guided) capped at 400, NOT converged (E 4.77246 -> 4.77194). Surface w 1.191, c 1.191, A/L^2 0.0302.
  Provisional rib / jersey 0.0302 / 0.0481 = 0.63 (no-guide 0.59). g-rib-12-c pushed (--resume, outer 800).
- S5 17 Dec ~04:40: g-garter-12-c capped at 800, NOT converged (E 6.308 -> 5.900 over 400 rounds, still ~1.2e-3/round, every pass at
  maxiter). Surface A/L^2 0.0419 -> 0.0406 (w 1.705, c 0.843): shape barely moves while energy falls. FOR S6: L-BFGS creep is not reaching
  the stall rule on 12 x 12; decide --macro / solver change rather than more blind continuations. g-garter-12-c2 pushed (outer 1200).
- S5 17 Dec ~05:25: g-seed-12 (guided) capped at 400, NOT converged (E 5.53478 -> 5.53332). Surface w 2.053, c 1.136, A/L^2 0.0428.
  Provisional seed / jersey 0.0428 / 0.0481 = 0.89 (no-guide 0.87). g-seed-12-c pushed (--resume, outer 800).
- S5 17 Dec ~05:50: ghost-session suggestions ADOPTED (K's instruction): changes.patch from D:\suggestions\2026-12-16_pn-solver applied
  (opt-in --solver pn, --corot-blend, --friction-law ipc, --pull-ties selvedge, Singal protocol in stretch_report; defaults unchanged).
  Laptop has no JAX: 3 non-JAX tests ALL OK, 5 JAX tests not run here. Kaggle A/B pushed: g-garter-12-pn (auxetic-yarn-1217054714-k,
  pn + blend 1e-9,1e-2, mu 0.5, from g-garter-12-c round 800, outer 2400) vs L-BFGS twin g-garter-12-c2. Ghost claim to check: garter /
  jersey surface ratio 0.87 -> 0.64 and stall rule reachable. Course pulls must use --pull-ties selvedge (edge-tie bug).
- S5 17 Dec ~06:15: JAX 0.12.1 (CPU) installed on the laptop; all 12 tests the ghost listed now ALL OK locally (test_pn_solver,
  test_corot_blend, test_knit_edges, test_friction_frame, test_stretch_test, test_corotate_drivers, test_stretch_markers,
  test_bend_friction, test_stretch_rupture + the 3 non-JAX ones).
- S5 17 Dec ~06:30: g-jersey-12-c capped at 800, NOT converged (E 7.10568 -> 7.10519; 7.365 -> 7.105 over 400 rounds). Surface A/L^2
  0.0481 unchanged (plan 0.0225: rolled). Continued with a SOLVER SWITCH to pn + blend: g-jersey-12-pn (outer 2400), the jersey reference
  for the garter pn A/B (ghost 1.3: the jersey reference had only 15 min of pn).
- S5 17 Dec ~07:15: g-garter-12-pn (FIRST Kaggle pn run, pn + blend, mu 0.5, from L-BFGS round 800) CRASHED after ~2 h at round 1475:
  "LLVM compilation error: Cannot allocate memory" (JAX/XLA JIT memory on Kaggle CPU; checkpoint at round 1474 intact; relaxed_axis.csv
  rebuilt from the checkpoint, the stale round-800 copy kept as relaxed_axis_round800_copy.csv). Result: E 5.898 -> 5.180 (-12.2 % in
  675 rounds / ~2 h; L-BFGS: -6.5 % in 400 rounds / ~8 h), still dE 1.2e-4 per round (not stalled). Surface A/L^2 0.0406 -> 0.0363
  (w 1.660, c 0.775); garter / jersey (jersey L-BFGS 0.0481) = 0.75 (ghost at a similar stage 0.75-0.77; Singal 0.55 +-0.10). Side unravel
  median 1.92, max 2.72 loop lengths (was 1.53 / 2.95 at round 800; K's sample ~1): watch. Resumed as g-garter-12-pn2
  (auxetic-yarn-1217071504-k, outer 2800). FOR S6: the memory crash (likely JIT recompiles accumulating) - find the cause or chunk runs.
- S5 17 Dec ~07:40: pn OOM ROOT CAUSE found and fixed: pn_solver.assemble filtered the contact list to the ACTIVE pairs (pr[on]) and
  passed that variable-length array to the jitted soft-contact derivative; JAX compiles one executable per array length and keeps it, so
  every round with a new active count added compiled code until LLVM could not allocate (~2 h on Kaggle CPU). Fix: pad to a multiple of
  8192 (the near_pairs pattern); check: 4 different counts -> 1 compiled version (was 4); test_pn_solver ALL OK. RAM at the crash is
  NOT KNOWN (the job logs no memory; Kaggle CPU sessions have ~30 GB). g-garter-12-pn2 / g-jersey-12-pn were pushed with the OLD code
  and may still crash at ~2 h; their resumes will carry the fix.
- S5: SIDE UNRAVEL under pn grows as the garter compresses (median 1.53 -> 1.92 loop lengths, K's sample ~1). K: this is a physics problem
  of ours. Logged for S6 (high effort) as a physics task, not a solver one.
- S5 17 Dec ~07:30: g-jersey-12-pn (pn, old code) OOM-crashed at round 1496 as predicted. E 7.10093 -> 7.00676 (-1.3 %), last dE 3.1e-6
  per round: NEAR the stall rule (1e-6). Surface A/L^2 0.0478 (L-BFGS 0.0481: jersey surface stable, so the jersey reference holds);
  plan 0.0203 (rolled). Side unravel median 0.76, max 1.70 loop lengths (inside K's ~1 at the median). Garter (pn, round 1474) / jersey
  = 0.0363 / 0.0478 = 0.76. Resumed as g-jersey-12-pn2 (auxetic-yarn-1217072952-k) WITH the padding fix.
- S5 17 Dec ~08:40: g-jersey-12-pn2 (with the padding fix) STILL OOM-crashed, at round 2210 (714 rounds; garter-pn 675, jersey-pn 696:
  the crash follows ROUND COUNT, not time). REAL ROOT CAUSE: relax_solver.energy_parts (4 x per round, logging) called _energy EAGERLY;
  _polar's lax.while_loop has fresh closures per call, so every call compiled and kept new code. L-BFGS shares the leak but never ran
  700 rounds in one Kaggle session. Fix: jitted _ej (fresh lambda, rebuilt in set_law); tests test_energy_parts_jit (new), outer_contact,
  yarn_fire ALL OK (rest killed by low laptop memory, not re-run). The padding change (07:40) stays (harmless, removes a smaller leak).
  Jersey pn2: E 7.00132 at round 2209, dE ~5e-6/round (not yet 1e-6), surface A/L^2 0.0479 (shape settled: 0.0481 / 0.0478 / 0.0479),
  unravel median 0.76. Resumed as g-jersey-12-pn3 (fixed code, outer 3600). g-garter-12-pn2 runs OLD code: expect a crash ~round 2150.
- S5 17 Dec ~09:25: LEAK FIX CONFIRMED ON KAGGLE: g-jersey-12-pn3 (fixed code) ran 1390 rounds (2210 -> 3600) with no OOM.
  JERSEY CONVERGED (first plain pattern): E 6.99894, dE 1.4e-7 per round (< 1e-6 stall rule) at round 3599. Surface A/L^2 0.0479
  (w 1.529, c 1.154), plan 0.0202 (rolled). Side unravel strict median 0.94, max 1.73 loop lengths (K's ~1). "fold done (failed)" in
  the log = fold-stage bookkeeping (min fraction 0.40), not the final relaxation.
- g-garter-12-pn2 (old code) OOM at round 2147 as predicted. E 5.180 -> 4.832 (-6.7 %) but surface A/L^2 0.0363 -> 0.0363 (no
  compression) while side unravel grew median 1.92 -> 2.48, max 3.70 loop lengths: THE ENERGY NOW GOES INTO UNRAVELLING THE SIDES, not
  into the garter shape. Garter / jersey (converged) = 0.0363 / 0.0479 = 0.76. NOT resumed: further relaxation only unravels; S6 must
  fix the side physics first (PLAN S6 PHYSICS). Instead rib and seed switched to pn from their L-BFGS round-400 states: g-rib-12-pn
  (auxetic-yarn-1217092449-k), g-seed-12-pn (-1217092544-k), outer 3200. g-garter-12-c2 (L-BFGS twin) left running (cancel needs K).
- S5 17 Dec ~09:35: g-garter-12-c2 (L-BFGS twin of the pn A/B) CANCELLED with K's OK (kernel deleted; the pn comparison already answered).
- S5 17 Dec ~11:40: g-rib-12-c (L-BFGS) capped at 800, not converged (E 4.61094 -> 4.61077); surface A/L^2 0.0302 (unchanged from 400), rib / jersey 0.0302 / 0.0479 = 0.63; unravel median 0.52, max 1.68. Superseded by g-rib-12-pn (running); logged only.
- S5 17 Dec ~12:45: g-rib-12-pn (pn, fixed code) 2800 rounds, no OOM, capped at 3200: E 4.77194 -> 4.22604, dE 8e-6 per round (near the
  stall rule). Surface A/L^2 0.0300 (stable: 0.0302 / 0.0302 / 0.0300), rib / jersey 0.0300 / 0.0479 = 0.63 (Singal's rib is the lowest
  of the four; area ratio not yet compared). Unravel median 1.01, max 1.68 (OK). Resumed as g-rib-12-pn2 (outer 4400) for the stall rule.
- g-seed-12-pn capped at 3200, NOT converged (E 5.533 -> 4.800, dE 6.8e-4 per round). Surface A/L^2 0.0428 -> 0.0443 (w 2.162, c 1.117),
  seed / jersey 0.92. Side unravel median 1.91, max 3.06 loop lengths: the SAME problem as garter (energy into the free sides). HELD for
  S6 physics (not resumed). Pattern: jersey 0.94 and rib 1.01 hold; garter 2.48 and seed 1.91 unravel - the two patterns with purl
  COURSES (garter) / alternating knit-purl along the course (seed): a lead for S6.
- S5 17 Dec ~13:20: RIB CONVERGED (second plain pattern): g-rib-12-pn2 stopped at round 3963 by the stall rule (dE 4.2e-8 per round,
  max over the last 20 rounds 4.9e-8 < 1e-6), 764 rounds, no OOM. E 4.22172. Surface A/L^2 0.0300 (w 1.176, c 1.199), plan 0.0303
  (flat, as a balanced 1x1 rib should be). Rib / jersey (both converged) = 0.0300 / 0.0479 = 0.63. Side unravel median 1.01, max 1.99.
  READY FOR PULL (S6 designs pulls: course, --pull-ties selvedge, step 0 settled, every step converged).
  Converged so far: jersey (g-jersey-12-pn3), rib (g-rib-12-pn2). Held for S6 side physics: garter (g-garter-12-pn2), seed (g-seed-12-pn).

- S5 17 Dec ~15:15: g-seed-12-c (L-BFGS continuation, -1217052245-k) capped at outer 800, unconverged (dE 4.5e-4/round, passes 300c): A/L^2 0.0431, unravel median 1.46, max 1.97. Superseded by g-seed-12-pn; seed held for S6 side-unravel physics.

- S6 17 Dec 18:05: session 6 started (Opus 5.5 xhigh). Kaggle empty at start. BAR PULLS PUSHED 18:07-18:14 from the two CONVERGED states,
  folders copied (inputs only) from g-jersey-12-pn3 / g-rib-12-pn2: p-jersey-12-course (auxetic-yarn-1217180745-k), p-rib-12-course
  (-1217181002-k), p-jersey-12-wale (-1217181139-k), p-rib-12-wale (-1217181432-k). Args: --direction course|wale --solver pn
  --corot-blend 1e-9,1e-2 --contact-law neckar --stop-at-break --grip 2 --ref-scale 0 --pull-ties selvedge (edge-tie review: bind-off /
  cast-on ties have the built chord 1.6 mm as rest vs ~5.9 mm of yarn per real stitch, so they carry ~99 % of a course-pull force; dropped
  for both directions so the two directions share one tie set; step 0 settle and per-step solve at script defaults (200 x 5, 20 rounds),
  tpi 0 as relaxed (OUTER_MAX_R 1.28 R = Neckar 0.373 at the default twist). Wale pulls added because 4 slots were free (Singal Supp.
  Table 12 also gives wale nu_xy: jersey 0.412, garter 0.177, rib 0.289, seed 0.165). One slot kept for the side-unravel test.
- S6 17 Dec ~18:20-18:35 SIDE UNRAVEL: ROOT CAUSE AND FIX (auxetic-research skill; xhigh). Pictures of every S5 relaxed piece on its best-fit plane
  (scratchpad s6/pca-*.png): the course yarn ENDS have slipped out of the edge stitches and straightened into tails several mm long (garter,
  seed, and ALSO rib; jersey's tails are hidden in its roll). measure_unravel's loose rule (0.36 loops garter) misses this; the strict rule
  (2.48) sees it. The selvedge ties are TAUT (dt / L = 1.00 garter / seed, 0.95 rib), so they hold the PAIR of course ends together but let the
  pair leave the fabric: a tie is a tension-only straight link with NO CONTACT, so the joined ends can pass through other yarns. A real
  selvedge cannot do that: "a selvedged edge is formed as the yarn rises up to the next course at either edge of the fabric" (Spencer 2001,
  sec. 5.17, p. 45): the turn is the same yarn, interlooped, so the edge loop is locked by the next course's loop drawn through it. Yarn-level
  models use ONE CONTINUOUS YARN: Kaldor et al. 2008 p. 3 ("when the yarn reaches the end of a row ... it then doubles back and forms the next
  row") and p. 4 (single yarn); Ding et al. 2023 (arXiv:2307.12360) p. 11 ("we connect all loose ends of yarns through an interpolation scheme
  to form a complete fabric solely composed of one continuous yarn"; jersey, garter, rib, seed) and p. 13 (relaxed until the side boundaries
  are curvature-neutral). Driver of the escape: the straight rest yarn (ref_scale 0) gives every loop bending energy; a freed end releases it,
  and pn now reaches those states (L-BFGS stalled before them). Pattern dependence (garter / seed most) is secondary: the defect is model-wide.
  FIX (code, opt-in for new builds, defaults and old runs unchanged): shell_fold --edges turns -> relax_solver.selvedge_turns: each course pair
  of knit_edges gets a TURN YARN (half circle out of the side, contact + bending + axial like any yarn, total length pi/2 x the end distance
  as the tie assumed: UNSOURCED geometry, unchanged), stopping 2R short of both course ends and WELDED to them (tension-only links, rest 2R:
  narrower than the stiff contact core, so no yarn passes). Yarn still slides through the selvedge from course to course (a chain). Turns
  are separate yarns (course id -(k+1)), written to relaxed_turns.csv / relaxed_turns_l0.csv, NOT to relaxed_axis.csv, so A/L^2, migration,
  strain and unravel tools are unchanged. stretch_test loads them (add_turns_from), --pull-ties selvedge keeps the 2 welds per pair, grip /
  tape / axis files stay course-only. Caveats: two hinges per turn (no bending across a weld; contact resists folding there); corner yarn
  ends (start of course 0, end of the top course) stay free as before (Kaldor glues them, p. 5: not done). CONSEQUENCE: all four S5 relaxed
  states (jersey, rib included) carry the edge defect: re-relax all four with --edges turns; the 4 pulls pushed at 18:07 are now PIPELINE
  CHECKS only (pn pull, selvedge welds, break detection, report), not results.
- S6 17 Dec ~18:35: tests after the _ej fix (CLAUDE.md task 1, one at a time, sonnet subagent): test_corot_blend, test_pn_solver,
  test_corotate_drivers, test_knit_edges, test_friction_frame ALL OK; test_stretch_resume SKIPPED itself (a laptop shell_fold job of the
  claude-2f copy, D:\claude2, pid 13324, was running: not ours, not touched; re-run when it ends). New tests/test_selvedge_turns.py ALL OK.
  Real 12 x 12 builds (no solve): 11 turns per piece (7-8 points), turn + welds 2.02 mm garter / seed, 1.80 mm jersey / rib; nearest course
  vertex to any turn vertex = 2.00 R (the weld partner), welds 2R; 45 ties. PUSHED t-garter-12 (auxetic-yarn-1217183503-k): production
  guided args with --edges turns, L-BFGS for the shell stages (pn in the stages is untested: ghost 3) and --outer 20; next a pn resume
  (t-garter-12-pn, stall rule). t-seed / t-jersey / t-rib-12 folders ready (shell_settings.json only) for the next free slots.
- S6 17 Dec ~18:50 JUDGED p-rib-12-wale (judge-run; PIPELINE CHECK, source g-rib-12-pn2 carries the S5 edge defect: not a result). Pull lane
  works end to end with pn: step 0 converged, 23 grip steps to the first yarn break at grip 0.89 (8 segments of course 1 at the clamp edge,
  gauge position ~0), force ~40 N at grip 0.87-0.89 (log), all 21 loaded steps balanced. BUT only 10 of 23 steps converged: from grip 0.50
  every step hit the 20-round cap (--rounds 20 default) -> PRODUCTION PULLS: --rounds 100 (numerical; ~2 h per pull at this size). Singal
  protocol nu 0.089 (16 points to the 30 N cap scaled 11.6 N; Singal rib wale nu_xy 0.289); tape nu +0.85 at 5 % falling to +0.33 near break;
  fold ratio across 0.38 (rib folded); the tape "height range" 10.4 mm is inflated by the unravelled side tails. ~25 min on Kaggle.
- S6 17 Dec ~18:55 H-TM PRE-REGISTRATION (task 5; written BEFORE any t-*-12 shape exists; rule of 6.63 D1-D4, loop_grade TM line >= 75 % one
  type, band = >= 2 continuous same-type lines). Runs: t-jersey / t-garter / t-rib / t-seed-12 (guided, --edges turns, pn to the stall rule).
  | pattern | TM bands (D1) | predicted shape (D3) | predicted per-loop yarn change (D2, runview loop length) |
  |---|---|---|---|
  | jersey | whole piece = one knit band, no inverse band | curl (rolled; plan A/L^2 well below surface) | no band contrast; edge loops may lose yarn to the interior |
  | garter | none (single knit / purl courses alternate) | flat, compressed along the wales; no fold | uniform (no band gain), course-to-course alternation only |
  | rib 1x1 | none (single knit / purl wales alternate) | flat, compressed across the wales; no fold | uniform |
  | seed | none (checkerboard: no line >= 75 % one type) | flat; no fold | uniform |
  Falsifiers scored on these four: (c) garter or rib folding (fold ratio < 0.9 in width_split --fold) falsifies "balanced = flat"; (a) is not
  testable here (no TM band besides jersey's whole piece). Anas zigzag and the random 12 x 12 (S7-S8) are the real H-TM tests: their bands
  are to be listed from the matrix with loop_grade BEFORE their runs are fetched.
- S6 17 Dec ~19:00 H-TM PRE-REGISTRATION, the patterns with bands (loop_grade.strengths / bands on the tiled matrix, line >= 75 % one type
  = s >= 0.5, band = >= 2 consecutive lines; computed now, before any t-run of these exists):
  | run | TM bands (D1) | prediction (D2 / D3) |
  |---|---|---|
  | t-liu-24 (24 x 24, Liu zigzag, 2 tiles) | WALE bands: K cols 0-1, P 4-7, K 10-13, P 16-19, K 22-23 (s 0.67 each); no course band | folds with axes ALONG the wales: peaks (K side) at cols 0-1 / 10-13 / 22-23, valleys at 4-7 / 16-19, period ~12 wales; K bands gain loop length, their surroundings lose it evenly |
  | t-anas-12 (Anas zigzag) | NONE by the line rule (the chevrons are diagonal: no wale or course is >= 75 % one type) | line-based H-TM predicts NO fold. If Anas folds (as the paper's fabric does), D1 is incomplete (diagonal bands) - falsifier (b) "folds where there is no band" |
  | t-random-12 (47 % purl) | one weak K wale band, cols 7-8 (s 0.5) | at most a small peak along wales 7-8; otherwise no systematic fold |
- S6 17 Dec ~18:55: K granted permission to cancel Kaggle runs started IN THIS SESSION. Cancelled (kernels deleted) the pipeline-check pulls
  p-rib-12-course (-1217181002-k) and p-jersey-12-wale (-1217181139-k). p-jersey-12-course had already COMPLETED (fetched): it ran to the
  --max-strain 5.0 safety stop with NO yarn break: force 0.2-0.7 N throughout, tape strain only 1.22 at grip 5.0, grip imbalance up to -0.57
  at the end; all 101 steps converged. The course jaws held the unravelled side tails of the S5 jersey and pulled them out of the fabric:
  the S5 edge defect makes course pulls meaningless (confirms the re-relaxation). PUSHED into the freed slots (stage jobs, L-BFGS, --outer
  20, --edges turns): t-jersey-12 (-1217184810-k), t-rib-12 (-1217185011-k), t-anas-12 (-1217185229-k). Running now: t-garter, t-seed,
  t-jersey, t-rib, t-anas (5 of 5).
- S6 17 Dec ~19:15: STAGE JOBS WITH TURNS (L-BFGS, stages + 20 rounds): t-garter-12 (E 8.068 at round 20) and t-seed-12 (E 7.218): 11 turn
  yarns + 45 ties each, no error; side unravel strict median 0.03 / 0.05, max 0.98 / 0.92 loop lengths (S5 states: garter 2.48, seed 1.91;
  early, the long relaxation decides). Continued with pn to the stall rule (continue_run.py, outer 6000): t-garter-12-pn
  (auxetic-yarn-1217190657-k), t-seed-12-pn (-1217191539-k). Commit bc0e44b adds wall seconds ", t N s" to every round / pull-step line
  (GPU benchmark, K's S7 task; t-garter-12-pn was pushed just before it, t-seed-12-pn carries it).
- S6 17 Dec ~19:35 JUDGE PATH ALIGNED (commit b4d3fc8): the web UI Simulate (short_fold.py + sim_suite.py) still ran the old r6c settings
  (ref-scale 0.4, fold-to 0.5, 40 rounds, cut edges, L-BFGS, laptop by default). Now: production guided args (ref-scale 0, --edges turns,
  gain 0, outer 6000 + stall rule, corot-blend), pn on Kaggle CPU (FIRE on GPU), default where = kaggle_cpu; pulls pn, --pull-ties selvedge,
  --rounds 100, neckar, grip 2, step-0 settle at stretch_test defaults. tests/test_simulate_args.py ALL OK. OPEN: this one-job path runs pn
  THROUGH the shell stages (untested; the t-runs used an L-BFGS stage job): t-random-12 will be pushed with pn from the start as the test.
- S6 17 Dec ~19:50: stage jobs t-rib-12 (E 5.484 @20, unravel strict median 0.03 / max 0.39), t-anas-12 (7.934, 0.01 / 1.02), t-jersey-12
  (8.684, 0.06 / 0.73): turns hold so far. pn continuations (outer 6000): t-rib-12-pn (-1217191843-k), t-anas-12-pn (-1217192715-k),
  t-jersey-12-pn (-1217194727-k). Running: garter / seed / rib / anas / jersey -pn (5 of 5). Queue: t-random-12 (pn from the start =
  the pn-in-stages test), t-liu-24.
- S6 17 Dec ~20:00 JUDGED t-rib-12-pn (judge-run): CONVERGED by the stall rule at round 611 (E 5.46315 @21 -> 5.14299, last dE < 1e-6),
  28 min of pn on Kaggle CPU (2.9 s per round; ", t" in the log). SURFACE A/L^2 0.0298 (w 1.176, c 1.191; S5 defective state 0.0300), plan
  0.0309: FLAT, as pre-registered (H-TM: 1x1 rib balanced, no fold). EDGES HOLD: side unravel strict median -0.00, max 0.26 loop lengths
  (S5: 1.01 / 1.99 with tails); picture deliverables/mesh.png: no tails. Migration: median 0.244 mm slid, 353 of 891 crossings lost by the
  tracker (40 %: weak tracking, say so). E is higher than S5's 4.22 because S5's energy fell partly by unravelling. Ratio over jersey:
  waits for t-jersey-12-pn (Singal rib / jersey 0.55). PUSHED p-t-rib-12-course (-1217200046-k): production pull, --rounds 100.
- S6 17 Dec ~20:12: p-t-rib-12-course (-1217200046-k) CRASHED at step 1 (step 0 converged): "SVD did not converge" in corot_apply. Cause
  (my S6 code): turn vertices have no row in fab_axis.csv, so material_coords gave NaN, pull_fraction NaN, the start guess NaN positions.
  Fix: turn vertices take the material position of the nearest course vertex (their welded end); checked on the real folder: 77 turn
  vertices finite, all inside the course-pull jaws (the jaw holds the selvedge). Also restored the "ties dropped" print (my edit had put a
  comment before it; the filter itself ran). Re-pushed as p-t-rib-12-course2 (-1217201148-k).
- S6 17 Dec ~20:45 JUDGED t-garter-12-pn: CONVERGED by the stall rule at round 2866 (E 8.05476 @21 -> 7.86449), ~1.5 h pn. SURFACE A/L^2
  0.0407 (w 1.739, c 0.829: compressed along the wales, as garter), plan 0.0343. Sides hold: unravel strict median 0.03, max 0.95 (S5 2.48 /
  3.70); only the two free corner yarn ends hang out (deliverables/mesh.png). Interior loop spacing: course +26 % (beyond Munden's 10 %).
  Garter / rib = 0.0407 / 0.0298 = 1.37 (Singal: both 0.55 of jersey, so ~1): ratios over jersey wait for t-jersey-12-pn. PUSHED
  p-t-garter-12-course (-1217204409-k).
- S6 17 Dec ~20:50 JUDGED t-jersey-12-pn: CONVERGED by the stall rule at round 1357 (E 8.67792 @21 -> 7.85649). SURFACE A/L^2 0.0479
  (S5 0.0479), plan 0.0207: ROLLED (curl, as pre-registered for jersey). Sides hold: unravel strict median 0.01, max 1.09.
  RATIOS OVER JERSEY (same protocol, all converged, edges intact) vs Singal 2024 cotton (+-0.10): RIB 0.62 (Singal 0.55: INSIDE);
  GARTER 0.85 (Singal 0.55: OUTSIDE, too little compression; S5 0.76 was helped by unravelling). Seed waits. Garter = the correction-round
  candidate (S9 plan). PUSHED p-t-jersey-12-course.
- S6 17 Dec ~21:05: p-t-jersey-12-course broke a "yarn" at grip 0.05 (2.17 N, course yarns 0.02 %): turn -1 of the ROLLED jersey had 4
  vertices in the near jaw and 3 in the far one (nearest-vertex material position, 20:12 fix) and tore. Fix: turn vertices interpolate the
  material position between their two welded course ends (same side): 0 turns across jaws for jersey / rib, course and wale. The running rib
  and garter course pulls have 0 split turns under the old rule: kept. Re-pushed p-t-jersey-12-course2.
- S6 17 Dec ~21:10 JUDGED t-anas-12-pn: CONVERGED by the stall rule at round 2713 (E 7.92317 @21 -> 7.41356). Sides hold (unravel strict
  median 0.03, max 1.69). SURFACE A/L^2 0.0420, plan 0.0229. width_split --fold: fold ratio along the courses 0.573 (Liu 2010 C12-W12
  relaxed 0.58 / 0.41), along the wales 0.070 = OVER-FOLDED: the picture (deliverables/mesh.png) is a crumpled ball, not a Miura sheet.
  NOT matched. H-TM (pre-registered: line rule finds no band -> no fold): falsifier (b) "folds where there is no band": the line-based D1
  misses the diagonal zigzag. S7: why the wales over-fold (shell guide fold path? straight rest yarn?) before trusting any Anas pull.
  PUSHED p-t-anas-12-course anyway (Anas Fig. 14 comparison shows how wrong the shape is).
- S6 17 Dec ~21:45 JUDGED p-t-jersey-12-course2 (course pull, converged t-jersey, turns): 81 grip steps, ALL converged (--rounds 100 works),
  ~35 min. The ROLLED jersey mostly unrolls: force 0.13-0.6 N up to grip 4.0 (tape strain +96 %, plan width -0.7 %); first break at grip
  4.05 = ONE segment of course 7 at 0.30 of the gauge jumping 1.1 % -> 8.7 % strain in one step at 0.61 N total force: a local pinch, not a
  tensile break of the fabric. Singal protocol nu 0.060 (Singal jersey 0.42): NOT matched. S7: pull the jersey with flat jaws
  (--clamp-flat, K's 12-13 protocol) or from a held-flat state as Singal's specimen; and use --fine-step near a jump. PUSHED t-random-12
  with pn FROM THE START (no L-BFGS stage job): the test of pn through the shell stages (web UI path).
- S6 17 Dec ~21:50 JUDGED t-seed-12-pn: CONVERGED by the stall rule at round 3475 (E 7.19333 @21 -> 6.791; 8658 s, 2.5 s / round pn CPU).
  Sides hold (unravel strict median 0.02, max 0.92). SURFACE A/L^2 0.0441, plan 0.0382 (flat-ish, as pre-registered). Interior wale
  spacing +35.9 % (beyond Munden's 10 %). SEED / JERSEY 0.92 (Singal 0.79 +-0.10: just OUTSIDE). PLAIN FOUR, all converged with intact
  edges, ratio over jersey vs Singal: rib 0.62 (0.55, IN), garter 0.85 (0.55, OUT), seed 0.92 (0.79, OUT by 0.03). Garter and seed (the
  patterns alternating along the WALE) compress too little. PUSHED p-t-seed-12-course.
- S6 17 Dec ~23:40 FETCHED p-t-garter-12-course: INVALID PULL. grip_lo 13.17 > grip_hi 5.47 mm (gauge -7.7 mm), force negative, tape eps_long
  6.1 at grip 5.0 with the largest yarn strain 3.5 %: no break to the safety stop. CAUSE: the relaxed pieces TUMBLE rigidly while relaxing
  (no fixed frame), and stretch_test pulls along WORLD x. Proper Kabsch rotation (relaxed course vertices -> their built flat positions):
  garter 118 deg (its courses ran x-reversed: the pull went through the piece), seed 54, jersey 49, Anas 54, rib 13 deg. So the judged
  p-t-jersey-12-course2 (nu 0.06) is ALSO void, and p-rib-12-course2 (13 deg) is nearly unaffected. FIX (commit after 44ea9b1):
  stretch_test --align = rigid proper rotation of positions and the world-frame kb0 together before the pull (no energy term changes:
  no gravity, no fixed frame); test tests/test_align.py ALL OK. After alignment: garter course end-to-end / built 1.04, seed 1.06.
  CANCELLED (S6 permission) p-t-seed-12-course and p-t-anas-12-course (misaligned). PUSHED with --align: pa-t-garter-12-course
  (auxetic-yarn-1217234314-k), pa-t-seed-12-course (-1217234421-k), pa-t-jersey-12-course (-1217234529-k). Anas re-pull waits for a slot (it is over-folded anyway).
- S6 18 Dec ~00:10 JUDGED p-t-rib-12-course2 (course pull of converged t-rib-12-pn, turns, 13 deg tumble, NOT aligned: nearly
  unaffected): 84 grip steps, 56 converged (28 unconverged, mostly during the snap-throughs at grip 1.8-3.5 where the energy FALLS as the
  folded rib opens: the nu-force curve loops there). Gauge 11.76 mm. FIRST BREAK at grip 3.75 (interpolated to 7 %): 20.2 N, 71 segments
  at once at 0.02-0.11 of the gauge = beside the NEAR CLAMP (a jaw break; Singal's specimens are not reported to break at the jaw:
  caveat). Before the break: tape +484 %, plan width -58 % (network -59 %, folds opening -13 %). Singal protocol nu 0.098 (Singal rib
  0.21 +-0.15): INSIDE the band. deliverables (t-rib-12-pn/deliverables): mesh, yarn-length change, strain, graphs, break_force.md.
  PUSHED pa-t-anas-12-course (--align, auxetic-yarn-1218000956-k).
- S6 18 Dec ~00:35 FETCHED pa-t-jersey-12-course (--align: "turned rigidly by 49.4 deg", the fix works on Kaggle): 100 steps ALL converged,
  reached the --max-strain 5 SAFETY STOP with NO break: the rolled jersey's gauge (clamp centroid distance) is only 1.84 mm, so grip 5 =
  9 mm of travel; force 2.2 N, largest yarn strain 0.22 %, tape eps_long +103 %, nu +0.155 at the end (rising), Singal-protocol nu 0.073 so
  far (not the full curve). ARTEFACT: grip 0.30-0.65 force 2000-3500 N with E up to 445 (else ~7.5) and yarn strain 0.02 % = a transient jam
  (energy in contact / bending, not tension); those points must be excluded from the nu fit and checked. CONTINUED as pa-t-jersey-12-course-c
  (--resume --max-strain 40 --step 0.2, auxetic-yarn-1218003514-k). Rolled-gauge caveat: a held-flat (Singal) specimen is the fair test (S7).
- S6 18 Dec ~00:40 JUDGED t-random-12 (pn FROM THE START through the shell stages, no L-BFGS stage job: the web UI path WORKS, no error):
  CONVERGED by the stall rule at round 4566 (E 9.13668 @1 -> 7.36992; dE 0 over the last 29 rounds; 10033 s = 2.2 s / round). SURFACE
  A/L^2 0.0401 (random / jersey 0.84; no Singal value for a random matrix), plan 0.0244 (plan / surface 0.61: not flat). Sides hold
  (unravel strict median 0.00, max 0.22). Interior loop spacing wale +10.8 %, course +12.1 % (Munden 10 %). Edge curl after removing the
  rigid turn (152 deg): top -2.45 R, bottom -2.60 R, sides -5.44 R (small). H-TM (pre-registered: at most a small peak along wales 7-8,
  else no systematic fold): no systematic edge curl; the per-wale fold test (peak at cols 7-8) is NOT done yet (S7: width_split --fold /
  per-wale height). deliverables written (t-random-12/deliverables). PUSHED pa-t-random-12-course (--align --max-strain 40,
  auxetic-yarn-1218003749-k).
- S6 18 Dec ~00:55 H-TM PER-WALE TEST, t-random-12 (scripts/tools/wale_height.py: mean height per wale column after the rigid Kabsch turn
  onto the built frame and the best-fit plane removed). SIGN CALIBRATION on t-rib-12-pn (matrix KP): K columns -0.22 / -0.45 / -0.52 ...,
  P columns +0.52 / +0.51 / +0.44 ... mm, so K-side protrusion = NEGATIVE here. Random (cols 0-12): -1.02 -0.29 +0.71 +1.09 +1.62 +1.45
  -0.11 -1.74 -2.26 -1.00 +0.24 +1.29 +2.03. The pre-registered weak K wale band at cols 7-8 is the DEEPEST K-side excursion (-1.74 /
  -2.26 mm, ~4 x the rib alternation): the predicted peak at 7-8 IS THERE (sign and place). Not predicted: a P-side hump at cols 3-5 (col 5
  is a single 75 % P line, not a band) and the right edge (+2.03). Verdict: H-TM prediction SUPPORTED for t-random-12 (one pattern, one
  run; the edge rise is unexplained).
- S6 18 Dec ~01:05 JERSEY COURSE PULL = NOT JUDGED (artefact found). pa-t-jersey-12-course-c resumed at grip 5.0, one segment broke at
  grip 5.6 (1.4 N, largest strain 0.16 % before the cut: a local pinch) and the tear rule fired at once because the PEAK it compares
  with (3540 N) was the artefact below. THE SPIKE (grip 0.20-0.65 in pa-t-jersey-12-course, also 0.10-0.65 up to 4211 N in the
  unaligned p-t-jersey-12-course2: missed in its ~21:45 judgement, which is void anyway): axis files show course 0 at built x 2.0
  (NEAR clamp) and course 0 at built x 18.9 (FAR clamp) at 0.27 x 2R (below the core 0.68): the rolled jersey (course end-to-end
  0.14 of built) brings its two clamped ends together, and the rigid far jaw drags its yarn THROUGH the near jaw's yarn until they pass
  (E 7.5 -> 445 -> 7.5). Cause = clamping a rolled piece at its material end columns, not fabric physics. S7: jersey course pull with
  the jaws pressed flat first (--clamp-flat; 6.38 caveat: it stalled on a small curled piece) or from a held-flat specimen (Singal);
  and the tear rule must use the peak of the physical force only (a jam peak must not count).
  PUSHED pa-t-jersey-12-wale (--align --max-strain 40, auxetic-yarn-1218004837-k): wale jaws hold whole courses, so the rolled ends cannot meet across jaws.
- S6 18 Dec ~01:12 JUDGED pa-t-jersey-12-wale (wale pull, --align 49.4 deg, converged t-jersey-12-pn): gauge 11.97 mm, 18 steps, 17
  converged, all 16 loaded steps balanced. Force rises smoothly (0.5 N at grip 0.05, 2.5 N at 0.40, 16 N at 0.55, 48.1 N at 0.64). FIRST
  BREAK at grip ~0.645 (interpolated to 7 %): 48.1 N, 10 segments of course 7 at 0.63-0.75 of the gauge = MID-GAUGE (a tensile break,
  not at a jaw); 48 N is ~40 % of the 24 legs x 5.08 N yarn load. Before the break: tape +82 %, plan width -21 %. Singal-protocol nu
  0.372 (WALE; Singal Supp. Table 12 is the course direction, jersey 0.42: no wale benchmark, reported only). stretch_summary
  peak_force_N 57.3 is a cut-round value after the break; the deliverables table uses the first-break 48.1 N. deliverables in
  t-jersey-12-pn/deliverables. FIRST CLEAN 0-TO-BREAK PULL OF THE PROJECT (graphs + break force). PUSHED pa-t-rib-12-wale
  (auxetic-yarn-1218011213-k).
- S6 18 Dec ~01:57 JUDGED pa-t-rib-12-wale (wale pull, --align 12.8 deg): 20 steps, 19 converged, 12 of 18 balanced. Force 0.38 N at grip
  0.2, 2.2 N at 0.6, then steep; FIRST BREAK at grip ~0.83: 47.0 N, 17 segments, most at 0.82-0.97 of the gauge (towards the FAR clamp,
  one at 0.004 = at the near clamp): near-jaw break, caveat. Before the break: tape +98 %, plan width -12 %. Singal-protocol nu 0.126
  (wale; no wale benchmark). Rib break forces: course 20.2 N (jaw break), wale 47.0 N; deliverables t-rib-12-pn/deliverables (both
  pulls in break_force.md). PUSHED pa-t-garter-12-wale (auxetic-yarn-1218015750-k).
- S6 18 Dec ~02:07 JUDGED pa-t-garter-12-course (--align 117.9 deg; replaces the void p-t-garter-12-course): gauge 17.07 mm, 59 steps, 41
  converged, ALL 57 loaded steps balanced. Force 0.31 N at grip 0.25, 1.4 N at 1.0, 4.6 N at 1.5; a load drop 17.0 N (grip 1.68, yarn
  6.9 %) -> 7.0 N (1.80, 3.5 %) with NO break (load shed by a loop slip / snap-through), then FIRST BREAK at grip 1.94: 23.5 N, 2
  segments of courses 7 / 8 at 0.59 / 0.71 of the gauge = MID-GAUGE. Before the break: tape +224 %, plan width -54 %. Singal-protocol nu
  0.233 vs Singal garter 0.56 +-0.15: OUT (low), as the relaxed garter is under-compressed (area 0.85 of jersey vs 0.55): the missing
  wale compression leaves less to open. deliverables t-garter-12-pn/deliverables. PUSHED pa-t-seed-12-wale (auxetic-yarn-1218020749-k).
- S6 18 Dec ~02:40 REVIEW OF D:\suggestions\2026-12-17_turns-verified (ghost session C, 17 Dec 18:16-00:16, laptop only, no Kaggle;
  SUGGESTIONS.md + changes.patch 148 lines + evidence). NOT applied (review only); `git apply --check` on the current main: applies.
  CLAIMS AND VERDICTS:
  (1) Turn yarns verified by a local A/B (8 x 8 garter: side unravel 1.76 -> 0.03 loop lengths): AGREES with S6's Kaggle results; kept.
  (2) GARTER TARGET (physics / benchmark claim, checked in the PDF, auxetic-research): Singal 2024 SI PDF p. 25 Supp. Table 3 (cotton yarn
      per stitch: jersey 12.28, garter 16.05, rib 17.94, seed 17.32 mm), Table 2 (acrylic machine: 11.28 / 10.55 / 16.10 / 15.67 mm;
      the ghost wrote "Table 3" for both), p. 26 Table 5 (area per stitch mm^2: cotton 7.49 / 7.00 / 8.81 / 11.81, acrylic 7.74 / 7.98 /
      8.50 / 10.70), p. 27 Table 6 (5 lace-weight yarns). Recomputed A/L^2 over jersey, garter / rib / seed: cotton 0.55 / 0.55 / 0.79;
      acrylic machine 1.18 / 0.54 / 0.72; alpaca mohair 1.08 / 0.79 / 1.06; blue mohair 1.09 / 0.71 / 0.90; cashmere 0.89 / 0.73 / 0.86;
      bamboo 0.81 / 0.53 / 0.75; lace acrylic 0.89 / 0.68 / 1.03 (the ghost quoted only the two mohair garters: the full spread is
      0.55-1.18, median 0.89). Cotton garter uses 1.31 x jersey's yarn per stitch (other sets 0.93-1.09). The model (equal yarn per stitch
      by construction) gives garter 0.85, rib 0.62, seed 0.92: INSIDE Singal's own spread for all three. CONSEQUENCE: the cotton 0.55 is
      not a robust garter target; NO garter correction round aimed at 0.55 (K's rule: no tuning to a benchmark). Garter nu 0.23 vs 0.56
      stays reported as OUT, with this caveat. T1 (build each pattern at Singal's measured yarn per stitch) uses fabric-specific paper
      data as a run input = a VALIDATION run at most; K to decide (unseeded rule).
  (3) Singal's own yarn model is frictionless, static, one periodic stitch cell (SI p. 31 "does not incorporate effects of friction",
      p. 35 "We do not include friction ... because our simulations are static", p. 30 completely relaxed force-free cell): CONFIRMED.
      The ghost's mu 0 / 0.25 diagnostics (finite piece dissolves at mu 0, leaks at the bind-off / cast-on ties at 0.25) are local small
      tests; mu 0.5 (sourced, Xiong 2026) stays.
  (4) pn in the guided stages stops the rolled jersey's guide one stage earlier (local): noted; t-random-12 (pn from the start) converged
      with intact sides (S6), but its stage tracking was not compared. S7: keep the L-BFGS stage job for production (no change now).
  (5) Anas over-fold comes from the long unguided final relaxation (wale fold 0.54 -> 0.07): plausible, matches S6's numbers; S7 item.
  (6) Rolled jersey cannot be pulled with flat jaws (local: jaws overlap, gauge 1.38 mm, 175-3290 N): AGREES with S6's finding (the
      clamped rolled ends dragged through each other, 0.27 x 2R); proposal: relax with the ends held flat (--bar-ends) before the pull: S7.
  (7) Bugs, each VERIFIED in the current code: sim_suite passed --grip only if != 2.0 while stretch_test defaults to 1.0 (web-UI pulls
      at grip 2 clamped ONE row) -> FIXED here (always passed); deliverables nu_singal took the first numeric "singal" key -> FIXED (by
      name); deliverables force_at_break ignored the pre-cut state -> the ghost's fix (max with force_N_precut) is WRONG: the pre-cut
      state overshoots 7 % (rib wale 78.2 N vs 44.2 N at 7 %); FIXED instead with stretch_report's first_break (interpolated to the
      breaking strain). Corrected break forces: rib course 20.2 N, rib wale 44.2 N (was 47.0), jersey wale 57.0 N (was 48.1), garter
      course 25.0 N (was 23.5). Also added --align to sim_suite.TO_BREAK (web-UI pulls). Tests: test_deliverables, test_simulate_args
      ALL OK (venv).
  (8) Patch items NOT yet adopted (logs only / guard, no physics or default change): RSS MB per outer round, max tie strain per pull step,
      jaw-overlap refusal at step 0. Sound and cheap: S7 applies them (git apply with --exclude=scripts/tools/deliverables.py and
      --exclude=tests/test_deliverables.py, which this commit supersedes; sim_suite hunk now redundant), runs test_tie_strain_log.
  (9) Ghost proposal: close the bind-off / cast-on edges as yarn (Ding 2023 p. 11 spiral; Kaldor 2008 p. 5-6): sourced, same logic as the
      turns; S7 candidate, but the pulls hold the end rows in the jaws, so it matters for relaxation edges, not for the break tables now.
- S6 18 Dec ~02:40 JUDGED pa-t-garter-12-wale (--align 117.9 deg): 35 steps ALL converged, 26 of 33 balanced. Force 0.18 N at grip 0.15,
  2.7 N at 0.75, steep after 0.9; FIRST BREAK at grip 1.17 (interpolated to 7 %): 50.4 N, 2 segments of course 10 at 0.98-0.99 of the
  gauge = AT THE FAR JAW (caveat). Before the break: tape +93 %, plan width -12 %. Singal-protocol nu 0.095 (wale; no benchmark).
  PUSHED t-liu-24 stage job (L-BFGS --outer 20, --edges turns, auxetic-yarn-1218023854-k); next a pn resume (continue_run.py).
- S6 18 Dec ~02:50 FETCHED pa-t-seed-12-wale (--align 53.6 deg): 18 steps, 17 converged, all balanced; force 0.75 N at grip 0.15, 3.3 N at
  0.6, 17.1 N at 0.85 (yarn 2.5 %); in ONE coarse step to 0.90 the pre-cut state reached 10.6 % yarn strain and 64.4 N, then 6 segments
  broke (courses 1-4 at 0.07-0.39 of the gauge, course 10 at 0.94, a selvedge TURN yarn -3 at 0.01: a near-jaw / side tear). The force
  interpolated to 7 % (43.2 N) is UNRELIABLE (true value between 17 and 64 N: the step jumped past the break; --fine-step only starts
  above half the break strain). Singal-protocol nu 0.159 (wale). NOT JUDGED for break force; re-run pa-t-seed-12-wale-f with --step 0.02 (auxetic-yarn-1218025027-k; the first push attempt timed out locally, no kernel was created: checked).
- S6 18 Dec ~03:10 JUDGED pa-t-anas-12-course (--align 53.8 deg; from the OVER-FOLDED t-anas-12-pn, wale fold 0.07): gauge 7.95 mm, 113
  steps, 110 converged, 78 of 111 balanced. NOT AUXETIC: tape nu +0.17 at 10 % strain (Anas Fig. 14: -0.20 at 10 %, 0 at 40 %), falls
  to +0.10 at ~60 %, rises to +0.30; Anas-protocol (grip strain, mid width) nu +0.04 to +0.18, never negative; RMS nu difference vs Fig. 14
  0.122 over 10 points, zero crossing model none vs paper 0.40. The pull mostly unfolds the crumpled ball (force < 2 N to grip 3.0; plan
  width -85 % before the break). FIRST BREAK at grip 4.20: 13.6 N (interpolated to 7 %), 12 segments of course 5 at 0.27-0.36 of the
  gauge (mid-gauge). Singal-protocol nu 0.197. Verdict: the Anas benchmark FAILS from this relaxed state; the cause to fix first is the
  over-fold in the unguided final relaxation (ghost C 5: wale fold 0.54 after the guided stages -> 0.07 after it); S7. deliverables in
  t-anas-12-pn/deliverables.
  PUSHED pa-t-random-12-wale (--align --step 0.02, auxetic-yarn-1218030822-k).
- S6 18 Dec ~03:40 JUDGED pa-t-seed-12-wale-f (--step 0.02 re-run): 56 steps ALL converged, ALL 54 loaded steps balanced. Force rises to
  43 N at grip 0.91, 60 N at 0.93 (with drops at 0.94: load shed), FIRST BREAK at grip 0.976 (interpolated to 7 %, the step bracket now 6.9
  -> 7.1 %): 63.5 N, 2 segments of course 10 at 0.98-1.00 of the gauge = AT THE FAR JAW (caveat). The coarse run's 43.2 N was the
  overshoot artefact. Before the break: tape +113 %, plan width -23 %. Singal-protocol nu 0.150 (wale). LESSON: --step 0.02 for pulls
  whose force climbs steeply (all wale pulls). deliverables t-seed-12-pn/deliverables.
- S6 18 Dec ~03:42 PUSHED t-jersey-12-bar (auxetic-yarn-1218034038-k): the jersey relaxation with its end COLUMNS held flat as knit
  (shell_fold --bar-ends course --bar-rows 2, K's rigid-bar rule of 14 Dec, 6.39), stage job L-BFGS --outer 20, --edges turns; then a pn
  resume and a course pull with --grip 2 (the same columns): the fair jersey course pull (ghost C 6, S6 jersey artefact).
- S6 18 Dec ~03:50 JUDGED pa-t-random-12-course (--align 166.0 deg): gauge 10.90 mm, 84 steps, 71 converged, ALL 82 loaded steps
  balanced. Force < 2 N to grip 2.0 (unfolding), 4.1 N at 2.8, 14.1 N at 3.2; FIRST BREAK at grip 3.31 (interpolated to 7 %): 15.0 N, 20
  segments at 0.17-0.30 of the gauge (mid-gauge side of the near half, not at a jaw). Before the break: tape +678 % (the tape region opens
  far more than the grip strain: the slack sits in the middle), plan width -80 %. Singal-protocol nu 0.176 (course; no benchmark for a
  random matrix). deliverables t-random-12/deliverables. PUSHED pa-t-anas-12-wale (--align --step 0.02) for the break-force table.
- S6 18 Dec ~04:08 JUDGED pa-t-random-12-wale (--align, --step 0.02): 57 steps ALL converged, 45 of 55 balanced; FIRST BREAK at grip 0.994
  (interpolated to 7 %): 46.4 N, 20 segments at 0.03-0.30 of the gauge (inside the gauge, near half; not at a jaw). Before the break: tape
  +117 %, plan width -12 %. Singal-protocol nu 0.124 (wale). Random break forces: course 15.0 N, wale 46.4 N. PUSHED pa-t-rib-12-course
  (--align; replaces the unaligned p-t-rib-12-course2 with 28 unconverged steps).
- S6 18 Dec ~04:18 JUDGED pa-t-seed-12-course (--align 53.6 deg; replaces the cancelled misaligned run): gauge 17.18 mm, 82 steps, 53
  converged, ALL 80 loaded steps balanced. Force < 1.3 N to grip 1.6; load drops without breaks at 2.28 -> 2.36 (14.0 -> 6.2 N, loop slip);
  FIRST BREAK at grip 2.644 (interpolated to 7 %): 23.6 N, 305 segments at once at -0.002-0.06 of the gauge = AT THE NEAR JAW (a jaw
  break, caveat). Before the break: tape +261 %, plan width -65 %. Singal-protocol nu 0.154 vs Singal seed 0.44 +-0.15: OUT (low).
  COURSE nu vs Singal so far (aligned pulls): rib 0.098 (0.21, IN), garter 0.233 (0.56, OUT low), seed 0.154 (0.44, OUT low), jersey
  pending (t-jersey-12-bar). Pattern: the model's course nu is LOW for all three, ~0.3-0.5 x Singal for garter / seed.
- S6 18 Dec ~04:50 FETCHED t-jersey-12-bar (stage job, bars: 671 + 678 points of the end columns held flat): stages ran (stage 2 E 13726,
  shell rms 8.9 R: the shell guide pulls against the bars), round 20 E 13.30 (unbarred t-jersey-12 7.86 at the stall), SURFACE A/L^2
  0.0484, plan 0.0242 (still rolled between the bars). CONTINUED t-jersey-12-bar-pn (pn, outer 6000, same args + --resume, auxetic-yarn-1218044707-k).
- S6 18 Dec ~05:18 JUDGED t-jersey-12-bar-pn: CONVERGED by the stall rule at round 451 (E 13.2846 @21 -> 13.1305; 1360 s, 3.0 s / round
  pn CPU). End columns held flat (bars). SURFACE A/L^2 0.0460, plan 0.0327 (unbarred t-jersey-12-pn: 0.0479 / 0.0207 rolled): the bars
  keep the piece much flatter. Sides hold (unravel max 0.03). Course pull next (grip 2 = the bar columns).
  PUSHED pa-t-jersey-12-bar-course (course pull of t-jersey-12-bar-pn, grip 2 = the bar columns, --align, auxetic-yarn-1218051823-k).
- S6 18 Dec ~05:30 pa-t-anas-12-wale CRASHED at grip 2.24 (112 steps, ALL converged, no break yet, force 8.1 N, yarn 1.4 %): "LLVM
  compilation error: Cannot allocate memory" -> JaxRuntimeError (Kaggle CPU, ~1.5 h into the pull). A memory growth in the long pull
  (like S5's fold leak, fixed there by _ej): S7 applies the ghost C RSS log and checks stretch_test for eager JAX calls. Data so far:
  Singal-protocol nu 0.019 (wale, to strain 2.24). RESUMED as pa-t-anas-12-wale-c (--resume from stretch_state.pkl).
- S6 18 Dec ~05:45 CAUSE OF THE PULL OOM FOUND AND FIXED: relax_solver.energy_function (stretch_test force(): 4 calls per pull step, for
  the central-difference grip reaction) evaluated the EAGER _energy, the same pattern S5 fixed in energy_parts (eager calls re-compile
  _polar's while_loop each time and keep the code: LLVM "Cannot allocate memory"). Now the jitted _ej. Checked: same value as energy_parts
  (94.2225886967088 both, small 3-course sim), 20 repeated calls fine; tests/test_stretch_resume.py ALL OK (re-run now that claude-2f's
  laptop job has ended: CLAUDE.md task 1 complete). The running resume pa-t-anas-12-wale-c (pushed before the fix) may crash again
  after ~110 steps; long pulls pushed from now on carry the fix.
  CANCELLED pa-t-anas-12-wale-c (pushed before the fix; S6 permission); RESUMED as pa-t-anas-12-wale-c2 with the fix (auxetic-yarn-1218053231-k).
- S6 18 Dec ~06:25 JUDGED pa-t-anas-12-wale-c2 (resume from step 112 WITH the jit fix: 26 more steps, no crash, 139 in total ALL
  converged; 73 of 137 balanced). FIRST BREAK at grip 2.596 (interpolated to 7 %): 29.3 N, 1 segment of course 1 at 0.04 of the gauge
  (near-jaw, caveat). Before the break: tape +149 %, plan width -36 %. Singal-protocol nu 0.022 (wale; Anas Fig. 14 is course only).
  Axis files of steps 0-2.24 copied from pa-t-anas-12-wale (cp -n) so stretch_report sees the whole curve (a resumed pull writes only its
  own steps: S7 could make stretch_report read the source folder). Anas break forces: course 13.6 N, wale 29.3 N.
- S6 18 Dec ~06:30 PUSHED t-anas-12-bar (auxetic-yarn-1218062543-k): the Anas relaxation with its end columns held flat (--bar-ends course --bar-rows 2, K's 14 Dec bar rule, 6.39), stage job L-BFGS --outer 20, turns; tests whether held ends stop the over-fold of the unguided final relaxation (t-anas-12-pn wale fold 0.07).
- S6 18 Dec ~07:12 FETCHED t-anas-12-bar (stage job): bars 667 + 685 points; 10 stages accepted (yarn <= 6.5 %, shell rms 5.7 R at fold 1.0),
  round 20 E 13.57, SURFACE A/L^2 0.0453, plan 0.0379 (plan / surface 0.84: NOT crumpled at this point; t-anas-12 without bars was also
  open after its stages, the crumpling came in the long final relaxation). CONTINUED t-anas-12-bar-pn (pn, outer 6000, auxetic-yarn-1218071125-k).
- S6 18 Dec ~07:42 JUDGED pa-t-jersey-12-bar-course (course pull of t-jersey-12-bar-pn, grips = the flat bar columns, pushed before the
  jit fix but finished: 125 steps, 71 converged, ALL 124 balanced). Gauge 8.31 mm (the bars are flat but the rolled middle draws them to
  8.3 mm vs 19 mm built). No jaw jam this time (force stays < 0.6 N to grip 4.8: the roll between the bars opens; largest yarn strain 1.00 %
  flat = the bar-held rows' pre-strain); then steep: 3.0 N at 5.2, 24.8 N at 5.4, FIRST BREAK at grip 5.52 (interpolated): 270 segments at
  once at 0.01-0.10 of the gauge = AT THE NEAR JAW (caveat), ~40 N. Before the break: tape +393 %, plan width +7 % (WIDENS: the unrolling
  roll adds width). Singal-protocol nu 0.040 vs Singal jersey 0.42 +-0.15: OUT (low). The bars stop the jam but not the rolling of the
  middle, so the measured cross-contraction is dominated by unrolling. S7: compare with Singal's specimen state (their jersey was
  measured relaxed and flat? check Methods p. ~19) before deciding the jersey protocol.
  Singal SI checked (PDF pp. 17, 19-20): toothed 3-D-printed clamps on opposite ends, pins near the waist; NO mention of curl / blocking / pressing the jersey flat. Open for S7: specimen size vs our 12 x 12 (in a small piece the edge roll dominates the waist).
- S6 18 Dec ~07:50 PUSHED t-jersey-24-bar (auxetic-yarn-1218074256-k): SIZE TEST of the jersey course nu, 24 x 24 jersey (tiles 12), same inputs and flat end bars as t-jersey-12-bar; stage job L-BFGS --outer 20, then pn resume and a course pull. Hypothesis: in a 12 x 12 piece the edge roll dominates the waist; a larger piece moves nu towards Singal's 0.42 (FALSIFIED if 24 x 24 also gives nu < 0.15).
- S6 18 Dec ~07:46 JUDGED t-anas-12-bar-pn: CONVERGED by the stall rule at round 594 (E 13.2304; 1271 s). SURFACE A/L^2 0.0456, plan
  0.0414 (plan / surface 0.91); sides hold (unravel median 0.00). width_split --fold: courses 0.969, wales 0.829 (t-anas-12-pn without
  bars: 0.573 / 0.070 = crumpled). THE BARS REMOVE THE CRUMPLING: the over-fold of t-anas-12-pn was the free ends rolling up in the long
  relaxation. The fold that remains is mild, along the wales (Anas's fabric folds; H-TM had predicted NO fold for Anas: line rule, no
  band; a wale fold 0.83 counts against "no fold" mildly). Rigid-Miura estimate from these ratios nu -0.46 at small strain (an upper
  bound on auxeticity; Anas Fig. 14 -0.20 at 10 %). PUSHED pa-t-anas-12-bar-course (course pull, grips = bar columns, --align, jit fix, auxetic-yarn-1218074549-k).
- S6 18 Dec ~08:30 K'S PULL-METHOD CHECK (doc "Pull test method check", claude.ai artifact 13YuCykdJ4gQj24Ngr8TX8) APPLIED to the nu
  extraction, no new runs. (1)+(2) NEW CENTRE-LINE PROTOCOL in stretch_report (alongside the Singal-protocol fit, which stays): width
  across the pull between the centre lines of the SECOND stitch line in from each side (courses by id for course pulls, wale columns for
  wale pulls), averaged over the MIDDLE THIRD along the pull (outer lines and clamp rows left out); axial = clamp-to-clamp strain; BOTH
  zeroed at the FIRST LOADED step (tared force > 1 % of the scaled 30 N cap, UNSOURCED threshold; the strain taken up before it =
  unrolling / slack, reported); linear fit to the cap before the first break (Singal SI pp. 19, 38; Poincloux 2018). Output
  report_summary.json 'centre_line', nu_centre.csv. (3) TARGETS CHECKED in the PDF: Singal SI p. 38 "nu_yx and nu_xy via linear fits to
  data sets Sx and Sy" (Sx = force along the rows = COURSE pulls): course pulls vs nu_yx, wale pulls vs nu_xy. Cotton Supp. Table 12
  (p. 43; the doc could not reach it): nu_yx jersey 0.420, garter 0.561, rib 0.205, seed 0.435; nu_xy 0.412, 0.177, 0.289, 0.165. The
  AREA targets 0.55 / 0.55 / 0.79 ARE traced: A/L^2 = area per stitch (Table 5, p. 26) / yarn per stitch^2 (Table 3, p. 25); the doc's
  0.93 / 1.18 / 1.58 are RAW area ratios, which mix in the different yarn per stitch of each cotton sample (garter 1.31 x jersey) and
  cannot be compared with a model built at equal loop length: targets kept as A/L^2 (with the S6 caveat that 0.55 is the outlier of
  Singal's 7 yarn sets). RE-READ of the 12 finished pulls (Singal-protocol / CENTRE-LINE nu; first-load grip strain):
  | pull | dir | Singal-protocol | centre-line | first load at grip | Singal cotton | verdict (centre-line, +-0.15) |
  |---|---|---|---|---|---|---|
  | p-t-rib-12-course2 | course | 0.098 | 0.158 | 0.60 | 0.205 | IN |
  | pa-t-garter-12-course | course | 0.233 | 0.261 | 0.21 | 0.561 | OUT (low) |
  | pa-t-seed-12-course | course | 0.154 | 0.324 | 0.63 | 0.435 | IN (was OUT) |
  | pa-t-jersey-12-bar-course | course | 0.040 | -0.067 | 2.14 | 0.420 | OUT (rolled middle) |
  | pa-t-rib-12-wale | wale | 0.126 | 0.120 | 0.07 | 0.289 | OUT (low by 0.17) |
  | pa-t-garter-12-wale | wale | 0.095 | 0.138 | 0.17 | 0.177 | IN |
  | pa-t-seed-12-wale-f | wale | 0.150 | 0.154 | 0.03 | 0.165 | IN |
  | pa-t-jersey-12-wale | wale | 0.372 | 0.092 | 0.07 | 0.412 | Singal-protocol IN; centre-line UNRELIABLE (2nd wales sit inside the side rolls, 1.56 mm apart vs ~14 mm built) |
  | pa-t-random-12-course / -wale | c / w | 0.176 / 0.124 | 0.420 / 0.135 | 1.29 / 0.07 | - | no benchmark |
  | pa-t-anas-12-course / -wale-c2 | c / w | 0.197 / 0.022 | 0.493 / 0.117 | 1.10 / 0.14 | Anas Fig. 14 course | over-folded source (superseded by the bar run) |
  Reading: zeroing at first load moves the course pulls with long slack (seed 0.63, random 1.29, Anas 1.10 grip strain before load) UP
  towards the benchmarks; the wale pulls (little slack) barely change. 5 of 7 plain-pattern pulls now inside Singal's band (+-0.15) where
  the protocol is valid. Limits: the centre line is wrong for rolled sides (jersey); the 1 % first-load threshold is UNSOURCED; one run
  each. Not done here (doc items 5-6): rigid guided clamps instead of --align (a code change), size check (t-jersey-24-bar running).
  Anas citation for K's doc: Anas et al. 2022, Adv. Mater. Sci. Eng. 2022, 1896634, doi:10.1155/2022/1896634 (open access, in the claude folder).
- S6 18 Dec ~08:32 JUDGED pa-t-rib-12-course (--align 12.8 deg; the protocol-correct rib course pull; pushed before the jit fix but
  finished): 81 steps, 31 unconverged, 70 of 80 balanced. FIRST BREAK at grip 3.767: ONE segment of COURSE 0 (the cast-on edge course) at
  0.955 of the gauge, 6.6 N (interpolated) = an edge-course break near the far jaw. Singal-protocol nu 0.045, CENTRE-LINE nu 0.024 (first
  load at grip 0.60) vs Singal rib nu_yx 0.205: OUT (low). The unaligned twin p-t-rib-12-course2 (13 deg tilt) gave 0.098 / 0.158 and a
  20.2 N jaw break: the rib course pull is NOT ROBUST (same relaxed state, a 13 deg rigid turn and a different start guess -> nu 0.02 vs
  0.16, break 6.6 vs 20.2 N); 31 / 28 unconverged steps in both, during the rib's snap-through opening. Replaces course2 in the table:
  plain-pattern pulls inside Singal's band (centre-line, valid protocol) now 4 of 7 (garter wale, seed wale, seed course; jersey wale
  by the Singal protocol). S7: rib course needs converged steps through the snap-through (more rounds per step or --step 0.02) before any
  verdict; the edge course 0 breaking first says the cast-on edge (a tie, not yarn, ghost C 9) concentrates load.
  PUSHED pa-t-rib-12-course-r2 (--rounds 200, --align, jit fix, auxetic-yarn-1218083135-k).
- S6 18 Dec ~08:55 FETCHED t-liu-24 (stage job, L-BFGS, turns; ~6 h on Kaggle CPU for the 24 x 24 stages): stages 1-8 accepted, stage 9
  UNDONE (yarn 7.06 % > 7 %): the guide stops at 0.80 of the shell path; round 20 E 34.83. Rigid turn only 2 deg. Aligned extents 11.7 x
  29.9 x 10.0 mm (built ~38 x 28): course end-to-end 0.16 of built = a tight ACCORDION across the wales; width_split --fold: courses 0.149,
  wales 0.989 (Liu 2010 relaxed 0.581 / 0.411, which is which not stated: the model folds much TIGHTER; after stages only, not converged).
  H-TM (pre-registered 17 Dec ~19:00: K wale bands 0-1, 10-13, 22-23 = peaks on the K side; P bands 4-7, 16-19 = valleys; period ~12):
  wale_height.py (sign calibrated on rib: K side negative): -3.76 -2.35 -0.83 +0.53 +2.01 +3.35 +3.29 +1.90 +0.41 -1.11 -2.65 -3.83 -3.27
  -1.88 -0.44 +0.92 +2.42 +3.77 +3.73 +2.43 +0.91 -0.64 -2.14 -2.80 -2.28 (cols 0-24): K-side extremes at 0, 11, 23; P-side at 5-6, 17-18;
  period 12 = the prediction in PLACE, SIGN and PERIOD (stage-job state; to be re-checked after the pn relaxation). CONTINUED t-liu-24-pn (auxetic-yarn-1218085507-k).
- S6 18 Dec ~10:15 BREAK-FORCE REPORTING (K, "do both now"): (1) FORCE PER UNIT WIDTH: stretch_report 'strength' = force / nominal width,
  nominal width = stitches across x 25.4 mm / (CPI for a course pull, WPI for a wale pull), i.e. the judge's densities (strip tests quote
  N per 50 mm, ISO 13934-1; the model's own relaxed plan width at step 0 is recorded beside it: e.g. rib wale 9.4 mm vs nominal 19.0 mm).
  (2) PEAK FORCE AFTER THE FIRST BREAK: production pulls (sim_suite.TO_BREAK) no longer carry --stop-at-break: they run on to the tear;
  the tear rule (force < tear_frac 0.05, UNSOURCED, x peak) now takes the peak from the last step BEFORE the first yarn break on, so a jaw-jam
  spike earlier cannot end the pull (first try "since the break" failed tests/test_stretch_rupture: when every yarn breaks in one step the
  post-cut force is ~0). Peak = max(force at the first break, post-cut step forces); pre-cut states (a yarn past 7 %) are left out.
  deliverables break_force table: + width_nominal_mm, force_at_break_N_per_cm, peak_force_N, peak_force_N_per_cm, grip_strain_at_peak,
  torn_at_grip_strain. The graphs still run 0 -> first break (deliverable 4). Tests: test_deliverables, test_simulate_args (venv),
  test_stretch_rupture, test_stretch_resume ALL OK; synthetic continued pull checked by hand (peak 70 N after 6 breaks, torn at 0.94). Commit 989c5c6.
  RE-READ, first break per unit width (12 x 12, nominal widths 13.9 mm course / 19.0 mm wale): rib course2 14.6 N/cm, rib wale 23.2;
  garter 18.1 / 26.5; seed 17.0 / 33.3; jersey bar course 30.9, jersey wale 29.9; random 10.8 / 24.3; Anas 9.8 / 15.4 N/cm
  (x 5 = N per 50 mm strip: 49-167 N). No published strip value for these knits (K's method check): not validated.
  PUSHED pa-t-garter-12-course-pk (auxetic-yarn-1218101143-k, --hours 8): resume of pa-t-garter-12-course from its first-break checkpoint,
  same args without --stop-at-break, on to the tear -> peak force. The other 11 pulls continue the same way as slots free (S6 / S7).
- S6 18 Dec ~10:40 BREAK-FORCE CHECK (K via another session: "check actual tensile strength, it varies around 100 kgs at break i think";
  "lower count or higher count doesnt guarantee increase in strength"). Count-free check = fabric force / ONE yarn's break load
  (model: 5.08 N = 8.60 cN/tex x 59 tex, Nagarajan & Ramachandran 2018 Table 6), against the ideal where every load-bearing yarn in the
  cross-section breaks together (course pull: 1 yarn per course = 12 x 5.08 = 61 N; wale pull: 2 legs per wale = 24 x 5.08 = 122 N):
  first break = jersey 8.4 / 11.2 yarns (70 / 47 % of ideal, course / wale), seed 4.6 / 12.5 (39 / 52 %), garter 4.9 / 9.9 (41 / 41 %),
  rib 4.0 / 8.7 (33 / 36 %), random 2.9 / 9.1 (24 / 38 %), Anas 2.7 / 5.7 (22 / 24 %).
  Published (Jovanović, Penava, Vrljičak 2023, Tekstil 72(2), ISO 13934-1 50 mm strips): cotton single jersey 20 tex, 140 g/m2: 137 N
  (transverse, 155 %) and 190 N (82 %). No densities / tenacity in the paper; with ~15 cN/tex (3 N per yarn, UNSOURCED) and ~90 courses /
  ~70 wales per 50 mm (UNSOURCED estimate from 140 g/m2 and a typical 2.7 mm loop) the same ratio is ~46 / 63 yarns = ~50 / ~45 % of ideal.
  VERDICT: the model's jersey shares load across its yarns at least as well as the real jersey at its PEAK (70 / 47 % vs ~50 / ~45 %,
  estimate). The low newtons come from the SPECIMEN WIDTH (12 stitches = 13.9 / 19.0 mm vs a 50 mm strip of ~70-90 stitches), not from
  clamp pile-up or the tear rule. Per 50 mm the model jersey is 155 / 150 N, the same order as the published 137 / 190 N for a lighter
  20 tex jersey. The patterns with low ratios (Anas, random course, rib) are the ones to watch: several first breaks sit AT the jaw
  (garter wale, seed both, jersey bar course), a jaw break lowers the measured strength in real tests too (ISO 13934-1 discards jaw breaks).
  100 kg (981 N) per 50 mm strip is NOT reachable for this yarn: the ceiling with EVERY yarn at its break load is 220 N (course,
  43 courses at 22 CPI) / 320 N (wale, 2 x 31.5 wales at 16 WPI); even the published heavier double-face fabric is 444 N. 100 kg fits a
  grab test of a heavy fabric or a woven, not a knit strip. K is right that count alone does not set strength (tenacity, twist and
  density change with count). The model yarn tenacity 8.60 cN/tex is at the low end for ring-spun cotton (typical ~15, UNSOURCED): the one
  input that would raise every force in proportion; kept (sourced), flagged for K.
- S6 18 Dec ~11:00 YARN TENACITY REPLACED (K: "the 100 kg i said was wrong. use sourced values. if sourced constant bad, then get better
  source"). The old 8.60 cN/tex = Nagarajan & Ramachandran 2018 (IJCRT, a weak venue) 10.69 cN/tex for carded Ne 10 x Assefa's twist
  ratio 0.804 taken from a 16 tex yarn. BETTER SOURCE: IS 13683:2006 (BIS, ring spun grey cotton yarn, superior type), Table 1 p. 2:
  carded single yarn >= 59 tex (<= 10s) yarn tenacity MIN 13.5 cN/tex (IS 1670 test), read from the rendered table (the text layer is
  garbled). The old value was BELOW this minimum. Corroborated: Behera 2001 measured 14.51 cN/tex (21.6 tex cotton ring); Uster SE 586
  p. 17: tenacity hardly depends on count. NEW yarn_defaults.YARN_TENACITY = 13.5 cN/tex -> Ne 10 break load 7.97 N (was 5.08, x 1.57);
  STANDARD E = axial_modulus() = 1762.0 MPa (was 1122.5), bend share 0.0170 (EI unchanged). Runs relaxed before keep E 1122.5 on resume
  (relax_job stores E). ASSUMPTION: the judge's yarn meets the standard at its own twist (a very low knitting twist could be weaker).
  The IS breaking-elongation row (printed "Max" 5.2 %) is NOT used: BREAK_STRAIN 7 % stays (Xiong Fig. 7a; Nagarajan 6.25 %).
  Tests: test_yarn_defaults (E 1762.03, 7.97 N) - its one other failure (ref_scale CONFIG) and test_force_api's 2 failures are the SAME on
  HEAD before this change (pre-existing, not from it); test_relax_job_resume_spacing ALL OK.
  CONSEQUENCE: every break force so far (5.08 N yarn) is SUPERSEDED; final pulls re-run with 13.5 cN/tex and on to the tear (peak force).
  New pull folders pb-<pattern>-12-<dir> = copies of the converged relaxed folders. Cancelled (S6 permission) pa-t-garter-12-course-pk
  (8.60, superseded before it produced a result). Expected order of the new forces (estimate only): first break x ~1.5 of the old (the yarn
  stretch dominates near break; contact and bending do not scale) -> jersey ~230 N per 50 mm (published 137 / 190 N, 20 tex lighter jersey).
  PUSHED pb-t-garter-12-course (auxetic-yarn-1218102118-k, --hours 12): first FINAL pull (13.5 cN/tex, on to the tear) from t-garter-12-pn, course, same pull args as pa-* without --stop-at-break.
- S6 18 Dec ~11:20 YARN TENACITY BY COUNT (K: "not only for ne 10, find appropriate strengths for all counts from ne 0.1 to ne 300").
  yarn_defaults.yarn_tenacity(ne) = IS 13683:2006 Table 1 (carded single yarn) band minimum by tex: >= 59 tex (<= Ne 10) 13.5; 36.9-53.7
  (Ne 10-16) 14.0; 29.5-34.7 (Ne 17-20) 14.5; 20.3-28.1 (Ne 21-29) 15.0; 15.1-19.7 (Ne 30-39) 15.5; 10.9-14.8 (Ne 40-54) 16.5; finer 17.0
  cN/tex (bands assigned by their lowest tex, so in-between counts such as Ne 10.5 take the finer band). SOURCED range Ne 5-140 (Uster
  SE 586 Fig. 1 p. 5, the count axis of 100 % cotton ring yarn). OUTSIDE it the end band is HELD and the run log says EXTRAPOLATED:
  Ne 0.1 (5.9 kg per km) and Ne 1-4 are not single ring yarns (plied / rotor / rope); Ne 141-300 are rare fine combed yarns (the
  standard's combed Table 2 goes to "75s and finer", not used: the judge gives no carded / combed flag; carded = the conservative value).
  stretch_test --yarn-tenacity now defaults to the count in meta.json (prints the source line); 0 = off; a resume with another strength
  is refused (E is in the checkpoint cfg). SHORTCUT: STANDARD E (relaxations) stays the Ne 10 value 1762 MPa for every count (yarn strain
  in a relaxation is ~0.05 %: shape effect negligible); the PULL uses the count's own E. Test: test_yarn_defaults new check PASS (the
  pre-existing ref_scale failure unchanged); test_stretch_rupture, test_stretch_resume ALL OK. pb-t-garter-12-course (Ne 10) unaffected: 13.5.
- S6 18 Dec ~11:30 JUDGED pa-t-anas-12-bar-course (course pull of the BAR relaxation t-anas-12-bar-pn, 8.60 cN/tex yarn, stopped at the
  first break): 59 points, first break at grip 2.37 in course 6 at 0.27-0.36 and 0.77-0.81 of the gauge (mid-gauge, both halves), no snag.
  nu (tape) vs Anas 2022 Fig. 14: +0.06 at 10 % (Anas -0.20), +0.02 at 22 %, +0.02 at 41 % (Anas 0), +0.21 at 102 % (Anas +0.19); min +0.012.
  NOT AUXETIC: the small-strain dip is missing (the over-folded pull gave +0.17 at 10 %: the bar relaxation is closer but still positive);
  the large-strain value matches. Singal-protocol nu 0.297, centre-line 0.391. Before the break: tape length +274 %, plan width -76 %,
  height range 5.39 -> 1.22 mm (folds fully opened). First break 28.1 N (old 5.08 N yarn: SUPERSEDED for force) = 20.3 N/cm.
  PUSHED pb-t-jersey-12-wale (auxetic-yarn-1218104537-k, --hours 12): final pull, 13.5 cN/tex, to the tear, from t-jersey-12-pn.
- S6 18 Dec ~12:20 t-jersey-24-bar stage job ended (L-BFGS, outer 20, E 48.10 -> 45.83, still falling; max yarn strain 1.16 %; stage exit 2 = fold check, as in t-jersey-12-bar). NOT judged (unconverged). PUSHED t-jersey-24-bar-pn (auxetic-yarn-1218122047-k): pn resume, outer 6000, --hours 12, same physics args (E stored 1122.5 in the relaxation; pulls use the by-count tenacity). Then a course pull (pb-, to the tear).
- S6 18 Dec ~13:05 JUDGED pb-t-jersey-12-wale (final pull, from t-jersey-12-pn; tenacity 13.5 cN/tex by count -> yarn break load 7.97 N; run to the tear). FIRST BREAK 3.8 N (1.99 N/cm) at grip 0.45: ONE segment at 0.087 of the gauge, course -3 (next to a clamp), while the fabric is still slack (force 2.9-3.8 N over grip 0.40-0.45): a local over-strain near the grip, not the fabric failing. The fabric then jams and carries PEAK 81.3 N = 42.7 N/cm = 213 N per 50 mm at grip 0.66 with that 1 break; mass failure at 0.67 (+13 breaks), 0.73 (+34), 0.75 (+26); TORN at 0.80 (0.86 N, 80 breaks). Load sharing at the peak 81.3 / (24 legs x 7.97 N) = 43 % (old yarn 47 %). Same order as Jovanovic 2023 jersey wale 190 N per 50 mm at 82 % (20 tex, finer yarn; not the same fabric: a plausibility check only). nu (wale pull): Singal protocol 0.372, centre-line 0.282; tape before the first break: length +59 %, width -17 %. Deliverables (mesh, length change, strain, graphs, break_force) in pb-t-jersey-12-wale/deliverables. VERDICT: the strip strength of this config is the PEAK (ISO 13934-1 maximum force); the first-break number is grip-sensitive and is reported with that flag.
- S6 18 Dec ~13:07 PUSHED pb-t-garter-12-wale (auxetic-yarn-1218130653-k) from t-garter-12-pn, final-pull args (wale, --max-strain 40 --step 0.02, --hours 12).
- S6 18 Dec ~13:08 JUDGED pa-t-rib-12-course-r2 (old yarn; nu only, force superseded). Course pull of rib to the first break at grip 3.80: tape length +474 % before the first break, width -5.4 %; nu Singal protocol 0.039, centre-line 0.057 vs Singal Supp. Table 12 rib 0.21 +- 0.15 -> at / below the low edge. First load only at grip 0.60 (slack taken up), 8 of 35 points above 0.5 of the force cap not equilibrated (imbalance up to 1.19). VERDICT: NOT a valid rib course result: the 1x1 rib unfolds across far beyond a real rib (unrealistic extension), so the course nu is dominated by unfolding. Rib course robustness stays an S7 item (rigid clamps / more rounds per step / relaxation depth).
- S6 18 Dec ~13:10 PUSHED pb-t-jersey-12-bar-course (auxetic-yarn-1218131001-k) from t-jersey-12-bar-pn, final-pull args (course, --hours 12).
- S6 18 Dec ~13:30 (K, relayed: "make sure yarn strength is still partially decided by yarn twist multiple"): FOUND it was NOT: the 11:00 change to IS 13683 dropped the old Assefa twist ratio, so tenacity depended on count only. RESTORED as a factor: tenacity = IS 13683 Table 1 band(Ne) x twist_factor(alpha_e), alpha_e = TPI / sqrt(Ne) from meta (structure.tpi) or --tpi. Factor = Assefa & Govindan 2024 Table 1 p. 65 strength (16 tex cotton ring, TF 3.2 / 3.6 / 4.0 / 4.4: 1.52 / 1.72 / 1.95 / 1.89) over its value at 3.2: 1 / 1.132 / 1.283 / 1.243 (rises to an optimum, then falls; Uster SE 586 Fig. 18 p. 14 same shape, Ne 30 peak ~1000 /m = alpha_e 4.6). Reference 3.2 = 1 because IS 13683 leaves twist to buyer and seller (clause 4.1.1) while its minimum binds hosiery yarn too (clause 5.1), and knitting yarn is spun at the low end (Assefa lowest 3.2; Uster SE 586 p. 15 carded knitting <= 3.9): the minimum is taken to hold at the lowest knitting twist (ASSUMPTION). Outside 3.2-4.4: end segment extended, EXTRAPOLATED (TM 2.0 x 0.61, TM 5 x 1.18); floor 0.05 UNSOURCED. The project's TPI 10.12 at Ne 10 (alpha_e 3.2) gives 13.5 cN/tex unchanged: the running pb-* pulls and the STANDARD E 1762 are unaffected; a judge's TM 4.0 gives 17.3 cN/tex (9.75 N per Ne 10 yarn). Tests: test_yarn_defaults new check PASS (2 pre-existing FAILs unchanged on HEAD), test_stretch_rupture / resume ALL OK.
- S6 18 Dec ~13:45 DEFINITIONS (K, S6, verbatim): "when i mean unseeded, i mean a random pattern guided by the shell. when i mean seeded, i mean a pattern with existing real life data so it gets guided by both shell and data." So UNSEEDED = shell-guided, no fabric data (the production pipeline: judge inputs -> defaults -> baseline mesh -> shell guide -> yarn relaxation); SEEDED = shell-guided PLUS real measured data of that fabric (e.g. Singal's yarn per stitch, Liu's measured geometry). SUPERSEDES the older wordings above (6.63 "no shell guide"; 16 Dec 13:40 redefinition, l. ~1938; 6.64 "seeded = shell guide + measured CPI / WPI as the build" is consistent only in its data part). T1 (build at Singal's measured yarn per stitch) = a SEEDED run by this definition: K to decide.
- S6 18 Dec ~13:55 ADOPTED ghost C patch item (8) (D:\suggestions\2026-12-17_turns-verified\changes.patch, excluding deliverables / test_deliverables / sim_suite, superseded in S6): RSS MB per outer round in relax.log (relax_solver.rss_mb; warns of a memory leak hours before an OOM), max_tie_strain per pull step in stretch_curve.csv and the log (relax_solver.tie_strain_max: the break check sees yarn segments only, so an edge tie past 7 % is now visible), and a refusal at step 0 when the jaws overlap (rolled piece clamped flat). Logs and a guard only: no physics or default change; running Kaggle jobs keep their pushed code. Tests: test_tie_strain_log, test_stretch_rupture ALL OK; test_stretch_resume skipped (a local solver job of the ghost session was running; it passed before this change); py_compile OK.
- S6 18 Dec ~15:42 FETCHED pb-t-jersey-12-bar-course (final pull, tenacity 13.5): ran to the --max-strain DEFAULT 5.0 (grip) with NO break: force < 0.5 N throughout (peak 0.48 N at grip 2.5, 0.08 N at 5.0), largest yarn strain 1.00 % flat (the bar-held rows' pre-strain), 100 of 100 steps balanced, late steps unconverged. Same as pa-t-jersey-12-bar-course (old yarn), which only stiffened past 5.2 and broke at 5.52: the 12 x 12 rolled middle unrolls first. Centre-line nu 0.099, Singal 0.068 (vs 0.42: OUT, unrolling dominates; known). CAUSE of the stop: the final-pull args for course lacked --max-strain (default 5.0). FIX: course pulls get --max-strain 40 too (PLAN updated). CONTINUED pb-t-jersey-12-bar-course-c (--resume --max-strain 40, auxetic-yarn-1218154358-k). Force results NOT judged until it tears.
- S6 18 Dec ~15:55 pb-t-jersey-12-bar-course-c REFUSED to resume (exit at start, no kernel time lost): the twist factor (13:30) makes the default tenacity at TPI 10.12 = 13.501 (alpha_e 3.2003), so E differed from the checkpoint by 1e-4 and the exact settings check refused. FIX (stretch_test): a --resume without --yarn-tenacity keeps the resumed run's own tenacity from its stretch_summary.json (as relaxations keep their stored E). py_compile OK, test_stretch_rupture ALL OK, test_stretch_resume skipped (ghost local job). RE-PUSHED as pb-t-jersey-12-bar-course-c2 (auxetic-yarn-1218155445-k). The -c folder is a failed attempt (kept; not deleted).
- S6 18 Dec ~16:03 JUDGED t-jersey-24-bar-pn (24 x 24 jersey, flat end bars, pn resume): SETTLED by the stall rule at round 1245 (E 45.80 @21 -> 44.43; 13091 s; largest yarn strain 1.00 %). SURFACE A/L^2 0.0496 (12 x 12 jersey 0.0479-0.0484: same within 4 %), plan A/L^2 0.0306 (courses 6-17), L 6.066 mm. CONVERGED. PUSHED its course pull pb-t-jersey-24-bar-course (auxetic-yarn-1218160413-k; final-pull args + --max-strain 40, --hours 12): the size test of the jersey course nu (hypothesis 07:50: nu moves towards 0.42 in the larger piece; FALSIFIED if < 0.15).
- S6 18 Dec ~16:12 JUDGED pb-t-jersey-12-bar-course-c2 (jersey course final pull, resumed from 5.0, tenacity 13.5 kept): force < 0.7 N to grip 5.1 (the rolled middle unrolls), then steep and LINEAR 5.3-5.52 (~2.3 N per 0.01 grip). FIRST BREAK at grip 5.52 (interpolated to 7 %): 67.3 N = 48.6 N/cm = 243 N per 50 mm; 270 segments at once, ALL course 0 at 0.007-0.10 of the gauge = THE NEAR-JAW ROW (caveat, same as pa-t-jersey-12-bar-course). Reloads linearly to PEAK 82.5 N = 59.5 N/cm at 5.63, then 810 + 810 + 270 ... breaks, TORN at 5.71 (3240 segment breaks counted). Load sharing at the peak 82.5 / (12 x 7.97 N) = 86 %: the load runs through whole courses that straighten fully before breaking, at the jaw row. Before the first break: tape +393 %, plan width +7 % (unrolling widens). nu: Singal protocol 0.042, centre-line -0.069 (vs 0.42 +- 0.15: OUT; unrolling dominates). VERDICT: force numbers REPORTED WITH THE CAVEAT that the jersey course break is at the clamp row (a grip-sensitive number, like the wale first break); nu OUT. The 24 x 24 pull (running) tests whether size fixes the roll. Deliverables in pb-t-jersey-12-bar-course-c2/deliverables.
- S6 18 Dec ~16:14 PUSHED pb-t-seed-12-course (auxetic-yarn-1218161345-k) from t-seed-12-pn, final-pull args + --max-strain 40.
- S6 18 Dec ~16:35 REVIEW OF D:\suggestions\2026-12-18_anas-sign (ghost session D, 13:34-16:30, laptop only, real code on copies of results). VERDICTS:
  (1) ANAS FIG. 14 REPRODUCED FROM ONE STATE (stretch-bar-anas12-t6-d05: the S5-era fold-bar state built from Anas's Table 6 inputs 16 tex =
      Ne 36.9, TPI 18, CPI 34, WPI 19, ds 0.5 R), pulled locally with today's production pull: VERIFIED from its nu_protocols.csv against
      data/benchmarks/anas2022_fig14 (Anas protocol = grip strain, mid width): -0.30 / -0.17 / -0.07 at 0.10 / 0.20 / 0.30 vs Fig. 14 -0.20 /
      -0.15 / -0.08, RMS 0.062 (recomputed here); sign and trend match. Caveats: one LOCAL pull to grip 0.38 only (not a Kaggle result, not to
      the break); the state's own S5 relax.log confirms "stage 9 undone (7.03 % > 7 %): the fold stops at 0.80 of the shell path" (an accident
      of that run, not a chosen setting).
  (2) Ghost's pattern over 8 states: the fold depth at the start of the pull decides the sign (fold ratio across <= 0.46: folds close, nu > 0;
      >= 0.57: folds open, nu < 0). S6's production Anas states (Ne 10 / CPI 22 / WPI 16 defaults, 0.46 and 0.39) close their folds: matches
      S6's results (pa-t-anas-12-bar-course +0.06 at 10 %). A pattern over 8 states, not a law; plausible mechanism (width_split: 80 % of the
      narrowing of S6's pull is fold closing). Anas's counts on TODAY's stage-job pipeline also close (+0.22..+0.34): the inputs alone are not enough.
  (3) INPUT QUESTION (for K): Anas's CPI 34 / WPI 19 are counts of the knitted fabric. Under THE GOAL the judge enters CPI / WPI, so entering
      Anas's published specs is a judge input, not fabric geometry seeding (K 18 Dec: seeded = guided by real-life data of the pattern); my
      reading: UNSEEDED with Anas's inputs. Default inputs (Ne 10 / 22 / 16) build a different fabric (loop 6.27 vs Anas 3.8 mm). K to confirm.
  (4) S7 (needs Kaggle; no free slot now): re-pull stretch-bar-anas12-t6-d05's relaxed state FRESH with the final-pull args to the tear
      (pb-anas-t6-course); then test the fold-guide fraction (--fold-to 0.8) with Anas's inputs on today's pipeline, pre-registered by the
      fold-depth rule (2). No tuning: --fold-to is a recipe knob, so a 0.8 result is reported as a sensitivity, not as the default.
  (5) Garter at 1.33 x loop length (T1-8, pre-registered): A/L^2 0.0431 vs 0.0410 (x 1.05): the model's garter area scales with L^2; consistent
      with S6's decision (no garter correction aimed at Singal cotton 0.55). Noted.
  (6) PATCH ADOPTED: TPI 10.1 (= 3.2 sqrt(10) rounded, alpha_e 3.194) was flagged EXTRAPOLATED; 0.01 tolerance on the FLAG only (value at
      TPI 10.1: 13.47 cN/tex, -0.2 %), stale E comments 1122.5 -> 1762. tests/test_twist_flag.py ALL OK; test_yarn_defaults: the two
      pre-existing FAILs only (ref_scale CONFIG, Simulate API defaults; both on HEAD).
- S6 18 Dec ~17:00 K DECISIONS: (1) Anas's published values (16 tex, CPI 34, WPI 19) count as UNSEEDED judge inputs (K: "such values do not change poissons ratio that much"): the Anas benchmark may be run with them; note the ghost's own 8-state table shows the inputs alone do NOT flip the sign (fold depth does) - consistent with K. (2) A PRECOMPUTED library on Kaggle is acceptable for the final deliverable; K speeds it up for judges later. (3) K: "just build me the success": S7-S10 drive every cell of the pattern set to a judged result (relaxation, nu, final pull to the tear, force at first break and peak).
- S6 18 Dec ~17:15 PETIT PLI (K asked: research it myself; web search, standard mode, two queries, press only, no paper read): London infant-clothing company (founder Ryan Mario Yasin, RCA, Imperial aeronautical engineering), garments "grow" 6-36 months by permanent origami-style PLEATS; press (2017-2021: Dyson Award, WEF, Smithsonian, Red Dot) calls the fabric auxetic (negative Poisson's ratio, expands in two directions) and describes a ripstop / waterproof recycled-plastic SHELL fabric, patent pending. NOT FOUND: any statement that it is a weft KNIT, and K's "330 tests" figure (no source). So the premise "they use our weft knitted mechanism" is UNVERIFIED: their growth looks pleat-based (a fold mechanism), which may still relate to our fold / H-TM work but is not our knit. Possibly relevant literature seen: arXiv 2607.07713 "Folding-Driven Auxetic Weft Knit Textiles with Integrated Capacitive Sensing" (2026; min nu -0.2 to -0.7 for some unit cells; NOT read: S7 check it against Singal / Liu), Ugbolue 2009 WO patent on auxetic fabric structures. ADVICE changed: before contacting, K confirms from Petit Pli's own site / patent whether the garments are knitted; contact only if so (or ask them that first).
- S7 18 Dec ~19:07 SESSION 7 START (10 sessions total). Crons: GPU benchmark 19 Dec 02:05 (K's task), ghost delivery check D:\suggestions 05:02, handover 19 Dec 18:07.
  GPU NOTE: Kaggle has retired the P100 (CLI help: 'NvidiaTeslaP100' accepted but runs on a replacement); the GPU lane is T4 x2. The solver runs in float64
  (relax_solver jax_enable_x64), and T4 FP64 throughput is 1/32 of its FP32 (NVIDIA T4 datasheet: 8.1 TFLOPS FP32), so a GPU gain is expected only where the
  work is memory-bound and large (Liu 24 x 24), not on 12 x 12 pulls. The 02:05 benchmark measures it on production work.
- S7 18 Dec ~19:10 PUSHED pb-t-seed-12-wale (auxetic-yarn-1218191035-k) from t-seed-12-pn, final-pull args (wale, --max-strain 40 --step 0.02, --hours 12).
- S7 18 Dec ~19:25 JUDGED pb-t-garter-12-wale (final pull, from t-garter-12-pn, tenacity 13.5 cN/tex, 7.97 N yarn): 116 steps (92 converged), equilibrium
  imbalance median 0.06 / largest 0.17, 42 of 62 steps balanced. FIRST BREAK = PEAK 86.4 N = 45.4 N/cm = 227 N per 50 mm at grip 1.173 (2 segments, course 10,
  at 0.98-0.99 of the gauge = next to the far clamp: clamp-row caveat as in jersey); torn at grip 1.70. Before the break: tape length +92 %, plan width -11.8 %;
  width split: network across -22.9 %, folds opening -0.5 % (fold ratio 1.00 -> 0.99: the garter wale pull does not unfold). nu WALE: Singal protocol 0.103,
  centre-line 0.150 (pa-t-garter-12-wale old yarn: 0.095 / 0.138: same within 0.012). No published wale benchmark (Singal Supp. Table 12 is course only):
  reported, not judged against a paper. Garter wale 45.4 N/cm vs jersey wale 42.7 N/cm (first break 3.8 N there was a near-clamp slack segment; peaks compared).
  Deliverables: webui/results/t-garter-12-pn/deliverables (break_force.csv, mesh, strain, yarn length change, graphs).
- S7 18 Dec ~19:15 PUSHED pb-t-rib-12-course (auxetic-yarn-1218191506-k) ON THE KAGGLE GPU (T4, --solver pn, --hours 2), from t-rib-12-pn, final-pull args (course,
  --max-strain 40). WHY NOW: this week's GPU quota (reset 12 Dec; ~6 h left after g1 / k15, HANDOVER_2026-12-16 l. 268) EXPIRES at the 19 Dec 02:00 reset, so
  these hours cost nothing (K 18 Dec: the 30 h must not go to waste, nor to throw-away runs). It is a production pull (the next pb-* in the list) and the
  first pn-GPU run ever (a crash now costs leftover hours, not the new quota). A 2 h cap stops before the end: the state resumes (--resume) on CPU or GPU.
- S7 18 Dec ~19:20 CPU BASELINES for K's GPU benchmark (scripts/tools/cpu_baselines.py -> scripts/tools/cpu_baselines.csv, 60 runs, ', t N s' log deltas;
  t is cumulative per process, resets = resumes): pn-CPU relaxation 12 x 12 (4.8-6k vertices) median 2 s per outer round (p10-p90 1-4 s, integer-second
  resolution); pn-CPU 24 x 24 (t-jersey-24-bar-pn, 19.6k vertices) 9 s per round (p90 16 s; x 4.5 the 12 x 12 cost for x 4 the vertices); L-BFGS-CPU
  12 x 12 ~70 s per round, 24 x 24 ~295 s per round (an L-BFGS round does up to 300 iterations; per-round cost is not per-energy-drop); pn-CPU pull
  12 x 12 median 52 s per grip step (--rounds 100). Older logs without ', t' (all g-*): summary seconds include the shell and fold stages (pn rows ~20 x
  too high): not used. Energy drop per hour depends on the stage; compared only at a matched stage when the GPU logs land.
- S7 18 Dec ~20:00 DELIVERABLE 3 AT EVERY PULL STEP (task 5, sonnet subagent, reviewed): deliverables.py pull_strain_png writes <pull>_strain_steps.png/.csv: fabric
  strain per stitch (against the BUILD, so step 0 already shows the relaxation shrinkage: garter -0.23, jersey -0.14) and yarn axial strain l/l0 - 1 painted on
  the DEFORMED yarn at grip 0, 25/50/75 % of the first-break grip, first break, peak (one plane, one colour scale per field). At the first break: garter wale
  fabric median +0.15, yarn median 2.0 %, max 6.8 % (wale legs carry it); jersey wale (clamp break at 3.8 N) yarn median 0.07 %, at its peak 1.5 % (max 6.4 %).
  scripts/tools/break_table.py -> docs/BREAK_FORCE.csv/.md (all pb-* with a report; a -c / -c2 resume supersedes its parent). tests/test_deliverables.py ALL OK.
- S7 18 Dec ~20:32 FETCHED t-liu-24-pn (Liu 24 x 24, pn resume): stopped by the session budget at outer round 3519 (41345 s), NOT by the stall rule:
  E 34.756 (round 21) -> 33.287 (220) -> 33.194 (1020) -> 32.997 (2220) -> 32.698 (2820, a burst of rearrangement 2220-2820) -> 32.6765 (3519); last 400
  rounds ~7e-7 relative per round, but bursts recur. ~12 s per round (24 x 24 pn). The budget stop wrote fold_checkpoint.npz (phase final, k 3519) and
  relax.log only: relaxed_axis.csv is still the 08:55 stage-job file, so measure_relaxation / wale_height of this folder = the STAGE state (A/L^2 0.0441):
  NOT judged. CONTINUED as a race from the identical round-3519 state: t-liu-24-pn-c (pn, CPU, --hours 12, auxetic-yarn-1218203318-k) and t-liu-24-pn-gf
  (FIRE, GPU, --hours 2): the GPU push was REFUSED ("Maximum weekly GPU quota of 30.00 hours reached": pb-t-rib-12-course took the last leftover hours; it
  still runs). The refused push left an EMPTY dataset auxetic-yarn-1218203544 (K: delete with the other empty ones, task 9). t-liu-24-pn-gf is pushed by
  the 02:07 cron after the reset (--hours 3): FIRE-GPU vs pn-CPU from the same start = the benchmark at a matched stage.
- S7 18 Dec ~21:00 CORRECTION to the 19:25 pb-t-garter-12-wale entry: "no published wale benchmark" was WRONG. S6's nu re-read table (6.63, S6 ~08:40) gives
  Singal cotton WALE nu (rib 0.289, garter 0.177, seed 0.165, jersey 0.412). pb-t-garter-12-wale centre-line 0.150 / Singal-protocol 0.103 vs 0.177 (+-0.15): IN.
- S7 18 Dec ~21:03 JUDGED pb-t-garter-12-course (final pull, from t-garter-12-pn, 13.5 cN/tex): 50 of 50 loaded steps balanced (imbalance median 0.00, max 0.02).
  Waist at step 0 (7.1 vs 11.1 mm at the jaws). FIRST BREAK 23.4 N = 16.9 N/cm = 84.5 N per 50 mm: 9 segments of course 7 at 0.53-0.61 of the gauge = MID-GAUGE
  (a real fabric break, not a clamp row). PEAK 46.6 N = 33.6 N/cm at grip 2.10 after 14 breaks; torn at 2.33. Before the break: tape length +220 %, plan width
  -54 %; width split: network across -61.7 %, folds OPENING +26.2 % (fold ratio across 0.67 -> 0.85): the garter ridges unfold as it narrows. nu COURSE:
  centre-line 0.325, Singal protocol 0.262 vs Singal cotton 0.561 (+-0.15, low edge 0.41): OUT (low by 0.09; pa-t-garter-12-course was 0.261 / 0.233), with the
  S6 caveat that Singal's garter 0.55-0.56 is the outlier of its 7 yarn sets (0.55-1.18). Deliverables refreshed (t-garter-12-pn/deliverables), docs/BREAK_FORCE.*.
- S7 18 Dec ~21:05 PUSHED pb-t-rib-12-wale (auxetic-yarn-1218210422-k) from t-rib-12-pn, final-pull args (wale, --step 0.02, --max-strain 40, --hours 12).
- S7 18 Dec ~21:30 SELVEDGE TURNS QUESTION (K: "the selvedges look wonky, it looks like it is prohibiting curling and holding back the fabric, fixed at the same
  position; do we really need it?" K also: side unravelling of ~1 loop length is natural (K's by-eye estimate, not measured)). MEASURED (S5 g-* knitted ties
  WITHOUT turns vs S6 t-* WITH turns, same pattern and loop length):
  | pattern | SURFACE A/L^2 no turns / turns | plan A/L^2 | curl rot-robust top / bottom / sides (x R) | unravel median: touches / interlooping (loops) |
  | jersey | 0.0479 / 0.0479 | 0.0202 / 0.0207 (both ROLLED) | -1.41 +2.18 -0.11 / -1.59 +0.56 +0.32 | -0.04 / 0.94 -> -0.06 / 0.01 |
  | garter | 0.0363 / 0.0407 | 0.0271 / 0.0343 | -6.2 -16.3 +26.6 (tails) / -7.1 -8.1 -0.7 | 0.36 / 2.48 (max 3.70) -> 0.03 / 0.03 |
  | rib | 0.0300 / 0.0298 | 0.0303 / 0.0309 | - | - |
  | seed | 0.0443 / 0.0441 | 0.0402 / 0.0382 | - | - |
  READING: (1) the turns do NOT measurably prohibit curl or change the relaxed area of jersey / rib / seed (same within 1-5 %); garter differs because
  without turns its edge stitches unravel (strict measure 2.5 loops). (2) Not fixed: turn yarns are unpinned (pinned only if their whole course is) and
  move with the fabric; their look is the UNSOURCED build shape (a half circle bulging out of the edge, length pi/2 x course gap, joined by 2R welds).
  (3) HOLDING BACK in pulls: a turn has fixed length pi/2 x chord, so it goes taut when the edge course gap grows by ~57 % (pi/2 - 1) and then acts as a
  rope along the side. First breaks of the 7 wale pulls: 6 in course yarns (seed 10, rib, random, Anas 1, jersey pa 7, garter 10), 1 in a TURN
  (pb-t-jersey-12-wale: turn -3 at 3.8 N with the fabric slack; S6 read it as 'course -3 next to a clamp': it is a selvedge turn yarn). The peak
  (81.3 N) is after it. ACTION: A/B pull of the same relaxed jersey without turns (stretch_test --no-turns: no turn yarns, no edge ties = cut sides,
  free to unravel) vs pb-t-jersey-12-wale (with): if the curves / nu / peak differ beyond the first-break blip, drop the turns in pulls.
- S7 18 Dec ~21:45 CODE stretch_test --no-turns (sonnet subagent, reviewed): the pull loads no selvedge turn yarns and no edge ties (cut sides); kb0 = the
  course rows of the checkpoint (turn rows come after the courses); recorded in stretch_summary 'no_turns', a resume refuses a mismatch. Load-only check on
  t-jersey-12-pn: 11 turns dropped, kb0 4891 -> 4836 rows = the first rows of the kept kb0. Default off: production unchanged. A/B folder
  pb-t-jersey-12-wale-nt (13 relaxed files of t-jersey-12-pn) waits for a slot (CPU full; GPU after the 02:00 reset): same args as pb-t-jersey-12-wale + --no-turns.
- S7 18 Dec ~22:15 CURL / ZIGZAG REVIEW (K looked at old runs: "target-S000001" (8 Dec) curls far too little: folds but straight peaks and valleys,
  not the snake-like curl of the real fabric; Miura runs show no zigzag; "target-shellrun" (10 Dec) curling looks good). The web names are inherited
  meta ids: target-S000001 = fold-S000001-k7/k8/k9 (Pattern 1 3 x 3 tiled, 48 x 60), target-shellrun of 10 Dec 16:05 = fold-P1strip-48x20-s2 (the strip).
  scripts/tools/heightmaps.py (height with the best-fit plane removed, shell.npz vs relaxed yarn) -> docs/img/S7_heightmaps_shell_vs_yarn.png,
  docs/img/S7_heightmaps_anas_zigzag_24_vs_12.png. FINDINGS:
  (1) fold-S000001-k9: the SHELL curls strongly and snake-like (height range 21.6 mm); the YARN is straight parallel ridges (17 mm) because k9 was the
      HALF FOLD (0.5 of the shell path) by design: a yarn-follows-shell gap, not missing shell physics. The strip (yarn to 0.80 of the path, then a
      150-round settle, NOT converged) keeps the curl (18.4 mm on a ~20 mm wide strip). K's real Pattern 1 sample is strip-like (marker region ~1.6
      length / width, 6.9 above), so the strip is the comparable run.
  (2) ZIGZAG NEEDS >= 2 PERIODS: the Anas zigzag at 24 x 24 (fold-AnasZigzag-24x24-c1-s2: 2 periods of the 12-wale zigzag) shows CHEVRON folds in the
      shell AND the yarn; at 12 x 12 (one period: t-anas-12-pn, t-anas-12-bar-pn, miura-anas12-d10-m-g0) the shell gives straight bands + edge curl
      and the yarn follows (miura-*: diagonal straight bands). A plausible cause of the Anas SIGN gap (production 12 x 12 not auxetic; ghost D: fold
      depth decides the sign): the 12 x 12 piece cannot form the Miura-like zigzag. Hypothesis, not yet tested.
  ACTIONS (queued, first free slots): (a) t-anas-24-pn: Anas zigzag 24 x 24 (2 x 2 tiles of the 12 x 12 matrix, Anas's counts = unseeded judge inputs,
      production args) -> relax -> course pull vs Fig. 14 (pre-registered: chevron folds; auxetic at 10 % if the folds are deep at the pull start,
      by ghost D's rule). (b) Strip check: does today's production pipeline (pn to the stall rule, turns, ref 0) keep the strip's snake curl after
      full convergence, or was it a guided remnant? (P1 strip 48 x 20, pn, ~10-15 h; GPU candidate). Liu 24 x 24 already has 2 periods.
- S7 18 Dec ~21:35 FETCHED pb-t-rib-12-course (pn on the Kaggle GPU: manifest devices cuda:0, cuda:1 = T4 x2, jax 0.11.1; FIRST pn-GPU run, no crash).
  Stopped by the 2 h cap (status timeout, 7156 s) at grip 3.000, 60 steps, NO break, force 0.085 N, tape length +390 %: the rib still unfolds across
  (as pa-t-rib-12-course-r2: +474 % before its first break) = the known invalid rib course cell; state saved (resume possible), NOT judged.
  BENCHMARK pn-GPU vs pn-CPU, SAME pull (rib course 12 x 12, --rounds 100), median s per grip step: grip 0-1: GPU 11 vs CPU 16-17 (pa-t-rib-12-course,
  -r2); 1-2: 12 vs 18-19; 2-3: 96 vs 192-254 (more GPU steps hit the 100-round cap, converged 0.10 vs 0.35-0.45: so per round the GPU is >= 2 x).
  -> pn-GPU ~1.5-2 x a Kaggle CPU slot on a 12 x 12 pull despite float64 on a T4 (the solve is dominated by sparse / gather work, not FP64 flops; the
  sparse LU runs on the host). DECISION: the GPU is worth using for production pn work (plan rule > ~1.5 x: met), and every GPU slot is EXTRA capacity
  beyond the 5 CPU slots; the 24 x 24 jobs (Liu, Anas 24) should gain more. FIRE-GPU still to be measured (Liu race at 02:07).
- S7 18 Dec ~22:45 ANAS SIZE SERIES (K: "this might also explain why 24 x 24 is not auxetic; maybe larger repeat for Anas"). The old 24 x 24 zigzag
  (fold-AnasZigzag-24x24-c1-s2, 12 Dec) formed chevrons but folded mainly one way (fold ratio courses 0.972 / wales 0.714, 6.29: a rigid Miura of that
  shape is fully open at 2.9 % course strain); its folded-clamp pull was only -0.02 at 1.0 R (resolution caveat, 6.44). Anas's specimen holds ~5-6 zigzag
  periods each way (50 mm at WPI 19 / CPI 34, ESTIMATE from the counts; specimen size to be checked in Anas 2022). PLAN: 12 (t-anas-12-bar-pn, judged
  +0.17) / 24 (t-anas-24-bar-pn, CPU ~04:00) / 36 (t-anas-36-bar-pn, pn-GPU at 02:07, 3 x 3 periods), everything else identical (Ne 10 / 22 / 16,
  production args, bars): size is the only variable. PRE-REGISTERED: if size decides, the course fold ratio falls with size (deeper chevrons across the
  courses) and the course nu at 10 % grip falls from +0.17 towards Anas's -0.20; FALSIFIED if the 36 x 36 still folds one way (course ratio > 0.9).
- S7 18 Dec ~22:10 PUSHED t-anas-24-bar-pn (auxetic-yarn-1218220956-k, CPU, --shellfold, --hours 12): Anas size series, 24 x 24.
- S7 18 Dec ~22:15 JUDGED pb-t-seed-12-course (final pull, from t-seed-12-pn, 13.5 cN/tex): 68 of 68 loaded steps balanced (imbalance median 0.00, max 0.01).
  FIRST BREAK 30.0 N = 21.7 N/cm = 108 N per 50 mm: 8 segments of course 5 at 0.75-0.79 of the gauge (inside the gauge, not a clamp row). PEAK 40.0 N =
  28.8 N/cm at grip 2.88 after 661 breaks; torn at 2.98. Before the break: tape length +244 %, plan width -78 %; width split: network across -40.9 %,
  folds -2.8 % (fold ratio across 0.98 -> 0.96: seed stays flat). Slack taken up to grip 0.63 before the first load. nu COURSE: CENTRE-LINE 0.420 vs Singal
  cotton seed 0.435 (+-0.15): IN (pa-t-seed-12-course 0.324); Singal protocol 0.201 (protocol counts the slack). Deliverables t-seed-12-pn/deliverables, BREAK_FORCE.
- S7 18 Dec ~22:55 JUDGED t-liu-24-pn-c (Liu 24 x 24, pn CPU continuation from round 3519): CONVERGED by the stall rule at round 4488 (E 32.6765 -> 32.6389
  in 8111 s; RSS 990 MB). SURFACE A/L^2 0.0495 (L 6.184 mm), plan 0.0020 (a tight accordion). Fold ratios (width_split --fold): along the courses 0.094,
  along the wales 0.615 (Liu 2010 C12-W12 relaxed 0.581 / 0.411, which is which not stated): the model folds TIGHTER than Liu's fabric along the courses.
  Rigid Miura with these ratios: nu -1.65 at small course strain, -0.94 at 0.33 (Liu theory -1.96 / -1.10; measured -0.50). H-TM (pre-registered 17 Dec
  ~19:00: K wale bands 0-1, 10-13, 22-23 peaks on the K side, P bands 4-7 / 16-19 valleys, period ~12): wale heights K-side extremes at cols 0 (-3.38),
  11 (-4.44), 22-23; P side at 5 (+3.74) and 17 (+3.98): SUPPORTED in place, sign and period (as at the stage state). Sides hold (unravel strict median
  -0.03, max 1.01). Migration: slide median 0.34 mm, 46 course pairs matched (tracking loses crossings in the tight folds). Interior spacing change
  wale 7.4 %, course 5.7 % (Munden band 10 %). PUSHED its course pull pb-t-liu-24-course (auxetic-yarn-1218225556-k, CPU, final-pull args, --hours 12).
  FIRE RACE CANCELLED: t-liu-24-pn-gf (never pushed; folder kept) would now only benchmark (K: no throw-away runs). FIRE-GPU is estimated from the
  existing FIRE GPU logs (12 Dec k15 / g1 / k12_g32co) instead; the GPU at 02:07 runs production pn work: the --no-turns A/B pull and t-anas-36-bar-pn.
- S7 18 Dec ~23:56 JUDGED pb-t-seed-12-wale (final pull, from t-seed-12-pn, wale, step 0.02, tenacity 13.5 cN/tex). nu: centre-line 0.155, Singal protocol 0.151 vs Singal cotton seed WALE 0.165 (+-0.15): IN (both protocols). Before the first break: tape length +113.5 %, plan width -23.5 %; width split at grip 0.98: network -32.0 %, folds opening +9.9 % (fold ratio across 0.82 -> 0.90). FIRST BREAK at grip 0.98 (interpolated to 7 %): 99.9 N = 52.4 N/cm = 262 N per 50 mm, 2 segments of course 10 at 0.98-1.00 of the gauge (a body course next to the far clamp, not a selvedge turn yarn). PEAK 111.6 N = 58.6 N/cm at grip 1.00 (stretch_report; stretch_summary peak_force_N 123.6 N counts the post-break transient, the report value is used); TORN at 1.17. Equilibrium: imbalance median 0.02, largest 0.07; 54 of 54 steps balanced. VERDICT: DONE (nu IN; strength reported; first break near the far clamp - same clamp-row caveat as the other wale pulls). Deliverables in t-seed-12-pn/deliverables; docs/BREAK_FORCE.csv now 6 rows.
- S7 18 Dec 23:58 PUSHED pb-t-random-12-course (auxetic-yarn-1218235803-k, CPU, final-pull args, --hours 12) into the freed seed-wale slot (S7 SLOT QUEUE item 2). pb-t-random-12-wale prepared (13 relaxed files from t-random-12), waits for the next slot.
- S7 19 Dec ~00:57 JUDGED pb-t-rib-12-wale (final pull, from t-rib-12-pn, wale, step 0.02, tenacity 13.5 cN/tex). nu: centre-line 0.119, Singal protocol 0.129 vs Singal cotton rib WALE 0.289 (+-0.15, low edge 0.139): OUT, low by 0.02 (old-yarn pa-t-rib-12-wale 0.120 / 0.126: same within 0.003, so the yarn change did not move it). Cause, measured by width_split at grip 0.85: the network narrows -30.2 % but the 1x1 rib folds open across +18.9 % (fold ratio across 0.77 -> 0.92), net plan width only -17.0 %: fold opening cancels 40 % of the narrowing. Same mechanism as the rib course over-extension (pa-t-rib-12-course-r2): the relaxed rib folds are deeper than Singal's fabric and open under load. Before the first break: tape +104.9 %, width -15.9 %. FIRST BREAK at grip 0.85: 92.6 N = 48.6 N/cm = 243 N per 50 mm, 9 segments: 7 of body course 10 at 0.93-1.00 of the gauge (next to the far clamp) and 2 of turn yarn -10 (selvedge turn of course 9) at 0.90-0.92. PEAK 98.6 N = 51.8 N/cm at grip 0.87; TORN at 0.97. Equilibrium: imbalance median 0.01, largest 0.26; 37 of 48 steps balanced. VERDICT: strength DONE (clamp-row + turn-yarn caveat); nu OUT (low by 0.02). Deliverables in t-rib-12-pn/deliverables; BREAK_FORCE 7 rows.
- S7 19 Dec 00:58 PUSHED pb-t-random-12-wale (auxetic-yarn-1219005823-k, CPU, final-pull args wale --step 0.02, --hours 12) into the freed rib-wale slot.
- S7 19 Dec ~02:30 GPU BENCHMARK (K's task; production runs and existing logs only, no throw-away runs). GPU push at 02:07 REFUSED ("Maximum weekly GPU quota of 30.00 hours reached"): the weekly quota had not reset yet (believed to reset Saturday 00:00 UTC = 05:30 IST: UNVERIFIED); retry 05:35. The refused push left one more empty dataset (auxetic-yarn-1219020708; delete needs K's OK).
  Table (wall time on Kaggle; per-vertex normalised; sources: scripts/tools/cpu_baselines.csv, fold_stage_log.csv of the 12 Dec FIRE GPU runs, S7 21:35 rib-course pn-GPU):
  | solver / device | run (vertices) | guided fold, all stages | per vertex | final relaxation, per outer round | pull step |
  |---|---|---|---|---|---|
  | FIRE / GPU (12 Dec; GPU model not logged) | fold-S000001-k15-s1 (98 161) | 7.82 h (10 stages; stage 10 shell rms 0.21 R, strain 3.98 %) | 0.29 s | 1-3 rounds before the cap: ~1.5-5 h per round (ESTIMATE from the round count) | - |
  | FIRE / GPU (12 Dec; GPU model not logged) | fold-Anas2022lines-48x48-g1-s1 (94 060) | 3.38 h (8 stages; strain rule stopped at 0.80) | 0.13 s | same, 1-3 rounds | - |
  | pn / CPU | 12 x 12 patterns (4 800-5 900) | 26-528 s for stages 1-6 | 0.005-0.10 s | median 2-4 s | 16-19 s (rib course) |
  | pn / CPU | t-jersey-24-bar-pn / t-liu-24-pn (19 500-19 900) | 2 335-7 995 s (Liu: 8 stages) | 0.12-0.40 s | median 9 s | - |
  | pn / GPU (T4 x2, S7) | pb-t-rib-12-course pull (5 585) | - | - | - | 11-12 s (1.5-2 x a CPU slot) |
  | L-BFGS / CPU | 12 x 12 (4 800-5 900) | - | - | median 41-90 s (t-*: 66-154 s) | - |
  | L-BFGS / CPU | 24 x 24 (19 600-20 000) | - | - | median 269-321 s | - |
  Reading: (1) final relaxation, the part that sets the turnaround: pn-CPU 2-9 s per round vs L-BFGS-CPU 41-321 s per round (20-35 x fewer seconds; pn also converged every 12 x 12 pattern, L-BFGS converged none within 12 h). FIRE-GPU did 1-3 rounds per 12 h session at ~95 k vertices; even scaling pn-CPU from 20 k to 95 k vertices by (95/20)^1.5 ~ 10 x (sparse LU fill, ESTIMATE) gives ~1.5 min per round vs hours. (2) guided fold: FIRE-GPU 0.13-0.29 s per vertex lies inside pn-CPU's pattern spread (0.005-0.40 s): no clear winner per vertex, but FIRE runs a fixed 1 000 steps per sub-step with no convergence test, pn solves each sub-step to tolerance. (3) pn on the T4 GPU is 1.5-2 x a CPU slot per pull step (measured, same pull).
  Caveats: the FIRE runs are 12 Dec code on a GPU whose model the logs do not record (Kaggle now gives T4 x2), different patterns and 5-20 x more vertices than any pn run; no equal-budget same-input race was run (K's rule: no throw-away benchmark runs; the planned Liu FIRE race was cancelled when Liu converged on pn). Round times for FIRE are estimated from round counts, not timed.
  DECISION: pn is the production solver on both devices; FIRE is retired for production. GPU slots carry pn work (2 extra slots at 1.5-2 x CPU speed): the selvedge A/B pull and t-anas-36-bar-pn at 05:35, then queue items (rib course resume, strip check). L-BFGS stays only as a fallback (--macro modes).
- S7 19 Dec ~02:15 JUDGED t-anas-24-bar-pn (Anas size series, 24 x 24 = 2 x 2 zigzag periods; CPU pn, --shellfold, bars): CONVERGED by the stall rule at round 1459 (E 52.88 -> 45.052; last 200 rounds -0.02 %; 13 760 s = 3.8 h, RSS ~1.1 GB). SURFACE A/L^2 0.0477 (12 x 12: 0.0456), plan 0.0363 (12 x 12: 0.0414; plan / surface 0.76 vs 0.91 = more folded). Fold ratios (width_split --fold): along the courses 0.879, along the wales 0.918 (12 x 12: 0.969 / 0.829): the fold moved from the wales into the courses and now runs BOTH ways. Height map (docs/img/S7_heightmaps_anas_bar_12_vs_24.png, local): two CHEVRON ridges (V shapes, height range 9.2 mm) where the 12 x 12 had straight bands (4.5 mm). PRE-REGISTERED test (22:45): course fold ratio falls with size: SUPPORTED at 24 (0.969 -> 0.879); the falsifier is the 36 x 36 (course ratio > 0.9), pending on the GPU. Rigid Miura from these ratios: nu -0.19 at small course strain (12 x 12: -0.46 from a one-way fold that a pull opens at once; a rigid estimate only, not a pull). Sides hold (unravel strict / loose max 0.03 loops). Loop spacing interior wale 4.4 %, course 2.2 % (Munden band 10 %).
- S7 19 Dec 02:15 PUSHED pb-t-anas-24-bar-course (auxetic-yarn-1219021501-k, CPU, final-pull args, --hours 12) into the freed slot. PRE-REGISTERED: course nu at 10 % grip below the 12 x 12 bar pull (+0.17) and towards Anas Fig. 14 (-0.20 at 10 %); falsified for the size hypothesis if >= +0.17.
- S7 19 Dec ~04:11 FETCHED pb-t-jersey-24-bar-course (jersey course pull, 24 x 24 bar relaxation): Kaggle status "cancelled" = the 12 h session cap (pushed 16:05), not a Claude cancel; the checkpoint was saved at grip 4.75, UNBROKEN, force 2.2 N (largest yarn strain 1.00 %). 95 of 95 steps balanced (imbalance median 0.00, max 0.01). At step 0 the middle is a deep waist (11.5 mm vs 26.0 mm at the jaws, ratio 0.44; fold ratio across 0.39 = rolled). First load only at grip 2.91 (0.26 N): the course pull first unrolls. Width split at 4.75: network -29.1 % x folds closing -13.7 % (fold ratio across 0.39 -> 0.34), plan width -38.8 %. nu COURSE: CENTRE-LINE 0.513 (57 points, strain 0-1.07 after the first load) vs Singal cotton jersey 0.42 (+-0.15): inside the band; Singal protocol 0.040 (counts the 291 % slack). Pre-registered size test (falsified if < 0.15): NOT falsified - the 12 x 12 gave -0.069 / 0.042. CAVEAT: the fit runs to only 2.3 N of the 23.2 N force cap: nu is read in the low-force regime while the edges are still rolled, so NOT judged final until the pull loads the fabric. PUSHED the resume pb-t-jersey-24-bar-course-c (auxetic-yarn-1219041241-k, CPU, --resume --max-strain 40, --hours 12) 04:13.
- S7 19 Dec ~05:00 GHOST E REVIEW (D:\suggestions\2026-12-18_solver-speed; local only, ghost jobs stopped - no python process running). Claims checked against the code: (1) EXACT SPEEDUPS (friction_args anchor update vectorised with in-order x, y, z sums; set_corot repeat skipped at the same positions; build_contacts vectorised with the same closest-pair-per-cell / first-on-ties / first-appearance rule; corot_args A built once; frame rotations reused): -26 % per round at 24 x 24 (ghost CONTROLLED measurement, not re-measured here). (2) STRICT-RULE BUG FIX (relax_state.run): the strict |dE| < tol test settled on ONE quiet round of a wobbling energy; now it must hold stall_rounds (3) rounds in a row: runs stop later, never earlier; pulls do not use rs.run (stretch_test has its own steps), so pulls are unchanged. (3) Opt-ins, default OFF: shell_fold --final-solver, env AUX_PASS_ALL=1 (path changes, K's call; NOT used in production). (4) Round lines now end with "largest move x R". ADOPTED (patch applied on 3b942e7; 14 tests run one at a time, ALL OK: the 5 new tests test_friction_anchor_vec (difference exactly 0), test_corot_repeat, test_build_contacts_vec, test_rot_reuse, test_strict_rounds; existing test_pn_solver, test_yarn_corot_inside, test_corotate_drivers, test_friction_frame, test_yarn_corotate, test_slip_ext, test_solver_parity_corot (303 s), test_stretch_resume (33 s; the S6-skipped test now passes), test_deliverables). The ghost's recipe gain (-26 / -55 %) compares against the OLD two-job path (20 capped L-BFGS rounds + pn resume); S7 production already runs pn from round 1, so that gain does not apply to it. Next-lever list (Anderson acceleration of the pass loop, lazy Hessian, cheaper assembly, force-residual stop rule) noted for a later solver session; not started (THE GOAL first).
- S7 19 Dec ~05:00 FINDING (found while checking ghost E's note that pn in the stages trips the 7 % strain cap): the shell guide stopped EARLY in several production relaxations (fold_stage_log.csv, last stage reached / shell rms at the stop): t-anas-24-bar-pn 0.20 (1.87 R), t-jersey-24-bar-pn 0.10 (7.6 R), t-jersey-12-bar-pn 0.30 (10.8 R), t-jersey-12-pn 0.40 (4.7 R), t-liu-24-pn 0.80 (3.5 R); full 1.0: garter, rib, seed, random, t-anas-12-bar-pn (but shell rms 5.7 R at the end). Each stop is the 7 % yarn-strain guard ("stage N undone"). CAVEAT for t-anas-24-bar-pn (judged 02:15): its chevrons formed mainly in the FREE relaxation after a 20 % guided start, not by following the shell; the size result stands as measured, the guide's share is small. Open question for S8 (method): does the strain guard stop the guide too early for curling / zigzag pieces (jersey, Anas), and would L-BFGS stages (ghost C: pn stages trip the cap one stage earlier on jersey) carry the guide further? Not a default change now.
- S7 19 Dec ~04:56 JUDGED pb-t-random-12-wale (final pull, from t-random-12, wale, step 0.02). No published benchmark for this random matrix (a judge-style unseeded input): nu centre-line 0.138, Singal protocol 0.127 - inside the span of the plain patterns' wale pulls (rib 0.119, seed 0.155, garter 0.150, jersey 0.282-0.372). Width split at grip 1.00: network -40.7 % x folds opening +28.3 % (fold ratio across 0.65 -> 0.83), plan width -23.9 %. FIRST BREAK at grip 1.00: 73.1 N = 38.4 N/cm = 192 N per 50 mm, 32 segments of body courses 3 and 7 at 0.12-0.30 and 0.70-0.75 of the gauge: INSIDE the gauge (no clamp-row caveat). PEAK 75.4 N = 39.6 N/cm at grip 1.14 after 42 breaks; TORN at 1.24. Equilibrium: imbalance median 0.05, largest 0.82 (1 of 21 points above half the force cap not equilibrated); 40 of 53 steps balanced. VERDICT: DONE (strength, graphs; nu reported, no benchmark exists). Deliverables t-random-12/deliverables; BREAK_FORCE 9 rows.
- S7 19 Dec 04:58 PUSHED pb-t-rib-12-course-c (auxetic-yarn-1219045757-k, CPU, --resume --max-strain 40, --hours 12): rib course resumed from grip 3.0 (force 0.085 N, tape +391 %, 0 breaks: still unfolding; S7 SLOT QUEUE item 3) to reach the first break and peak force.
- S7 19 Dec 05:37 GPU quota reset confirmed (the 02:07 refusal was before the weekly reset; a push at 05:37 IST succeeded). PUSHED on the GPU (T4 x2, pn, code with the ghost E exact speedups 65b1f55): pb-t-jersey-12-wale-nt (auxetic-yarn-1219053706-k, --hours 8): K's selvedge A/B, the jersey wale final pull with --no-turns (cut sides, no turn yarns, no edge ties) vs pb-t-jersey-12-wale (first break 3.8 N in turn yarn course -3 near a clamp, peak 81.3 N, nu centre-line 0.282 / Singal 0.372). t-anas-36-bar-pn (auxetic-yarn-1219053817-k, --shellfold, --hours 12): Anas size series 36 x 36 (3 x 3 periods), args identical to 12 / 24 (size the only variable; the pre-registered falsifier: course fold ratio > 0.9). Watch item: whether its guide also stops early (24 x 24 stopped at 0.20).
- S7 19 Dec ~06:30 JUDGED pb-t-rib-12-course-c (rib course final pull, resumed from grip 3.0; 12 x 12, from t-rib-12-pn). The rib unfolds across to the end: tape length +473.7 % before the first break, plan width +12.1 % (fold ratio across 1.00 -> 0.97 at the break = fully opened). nu COURSE: centre-line -0.001, Singal protocol 0.028 vs Singal cotton rib 0.21 (+-0.15): OUT (same as pa-t-rib-12-course-r2: 0.057 / 0.039). FIRST BREAK at grip 3.76: 11.6 N = 8.34 N/cm = 41.7 N per 50 mm, 1 segment of course 0 (the end row) at 0.955 of the gauge (clamp-row caveat). PEAK 54.2 N = 39.1 N/cm at grip 4.15 after 307 breaks; TORN at 4.30 (3089 breaks). Equilibrium: imbalance median 0.02, largest 1.11 (2 of 24 points above half the force cap not equilibrated); 80 of 84 steps balanced. VERDICT: strength REPORTED WITH CAVEATS (end-row first break; a 474 % extension before the first break is far beyond a real 1x1 rib, so the force-extension path is not realistic); nu OUT. Diagnosis stands from S6 / rib wale: the relaxed rib folds open freely under load (no resistance from the fold); for S8: check the rib relaxed fold depth vs Singal (rib area ratio 0.55 over jersey) and whether the course pull needs rigid clamps. Deliverables t-rib-12-pn/deliverables; BREAK_FORCE 10 rows (-c supersedes the parent).
- S7 19 Dec 06:31 PUSHED pb-t-anas-24-bar-wale (auxetic-yarn-1219063132-k, CPU, final-pull args wale --step 0.02, --hours 12): the Anas wale cell from the 24 x 24 relaxation (chevrons; the 12 x 12 has straight bands only), pairs with the running pb-t-anas-24-bar-course.
- S7 19 Dec ~07:31 JUDGED pb-t-jersey-12-wale-nt = K's SELVEDGE A/B (same relaxed state t-jersey-12-pn, same args, + --no-turns: 55 turn rows dropped, no edge ties = cut sides; pn on the GPU). vs pb-t-jersey-12-wale (with turns):
  | | with turns | no turns |
  |---|---|---|
  | first break | 3.8 N = 2.0 N/cm at grip 0.45, 1 segment of TURN yarn course -3 near a clamp | 79.8 N = 41.9 N/cm at grip 0.68, 9 segments of body course 2 at 0.05-0.17 of the gauge + 1 of course 10 |
  | peak | 81.3 N = 42.7 N/cm at 0.66 | 79.8 N = 41.9 N/cm at 0.68 (-2 %) |
  | torn at | 0.80 | 0.95 |
  | nu Singal protocol / centre-line | 0.372 / 0.282 | 0.413 / 0.749 (Singal cotton jersey WALE 0.412 +-0.15) |
  | width split at the break | network -32.3 % x folds OPENING +27.7 % (fold ratio across 0.11 -> 0.15) | network -39.8 % x folds CLOSING -17.3 % (0.10 -> 0.08) |
  | equilibrium | - | 36 of 36 balanced, imbalance 0.00 |
  READING: (1) the turn yarns cause the early, spurious first break (a turn goes taut at ~57 % edge strain along the wales; S7 analysis): without them the first break is the fabric's own (= peak, in a body course). (2) Strength is unchanged (peak -2 %). (3) The turns hold the rolled sides OPEN in a wale pull (K: "holding back the fabric"); without them the jersey sides roll in further as it narrows, so the Singal-protocol nu (waist width) goes 0.372 -> 0.413 (Singal 0.412), while the centre-line width (2nd stitch line in from each side) also follows the rolling side and reads 0.749 (above the band). Both reported; the protocol that matches Singal's measurement is the waist one (Singal Methods: pins at the narrowest waist).
  DECISION (K's question "do we really need it", 18 Dec): NOT IN PULLS. From now every new final pull runs --no-turns (cut sides, as a strip cut for ISO 13934-1); first-break numbers that sat in a turn yarn (jersey wale 3.8 N; rib wale 2 of 9 segments) are superseded or flagged. S8 queue: re-pull the judged wale cells --no-turns where a turn took part in the first break (rib wale) and, for consistency, the others as slots allow (cheap: 1-2 h each). Relaxations KEEP the turns for now (they do not change curl or area for jersey / rib / seed; they prevent garter unravel 2.48 -> 0.36 loops strict; already converged states). Not a tuning: the change removes a construction artefact (the turn yarn's straight rest shape and 2R tension ties are not a real selvedge; UNSOURCED whether Singal's specimens had knitted selvedges).
  GPU timing (same pull, different code and edges): pn-GPU 62 s per step median (no turns, ghost E code) vs pn-CPU 43 s (with turns): here the GPU was 1.4 x SLOWER per step (rib course S7: GPU 1.5-2 x faster). pn-GPU speed is not a constant: it depends on the step's Newton work; the GPU slot still adds capacity.
- S7 19 Dec 07:33 PUSHED t-p1strip-48x20-pn (auxetic-yarn-1219073314-k, GPU, --shellfold, production args with --edges turns, no bars, --hours 12): STRIP CHECK (queue item 4; K liked the snake curl of target-shellrun = fold-P1strip-48x20-s2, 10 Dec FIRE, unconverged). PRE-REGISTERED: the yarn keeps the curl if the guide is not stopped early by the 7 % guard; FALSIFIED (curl lost on convergence) if the relaxed yarn height range (heightmaps.py, plane removed) < 9.2 mm = half of s2's 18.4 mm (shell 13.0 mm).
- S7 19 Dec ~08:00 CORRECTION to the 02:30 benchmark DECISION (K: "FIRE was a major breakthrough: a shell in 5 s on the GPU vs 11 min with L-BFGS on the CPU; remove FIRE or a FIRE + pn hybrid on the GPU?"). FIRE is NOT removed: (1) the SHELL stage keeps FIRE (every shell_settings.json has solver fire; shell_run.py); the 02:30 decision covered only the YARN final relaxation. (2) A FIRE + pn hybrid needs no new code since ghost E's patch: shell_fold --solver fire --final-solver pn = FIRE for the guided fold stages (many cheap parallel steps, far from equilibrium), pn for the final rounds (Newton: fast near the minimum); relax_solver reads SOLVER at each call, so the switch takes effect after the stages. Reason to test it beyond speed: in the old FIRE GPU runs the guide went further (S000001 60 x 48: all 10 stages; Anas lines: 0.80) than in the S7 pn-stage runs (jersey 0.10-0.40, Anas 24: 0.20; 7 % guard) - different patterns, so not proven. PLAN: next free GPU slot runs t-anas-24-bar-hyb (same inputs as t-anas-24-bar-pn, --solver fire --final-solver pn): compare guide fraction reached, time to the same energy, and the relaxed state (fold ratios, height map). A production candidate (more of the guide = closer to the method), not a throw-away benchmark.
- S7 19 Dec ~08:10 K: "rather than focusing on faster solvers, get results first; I will have the ghost try faster solvers". The FIRE + pn hybrid test (08:00) is DROPPED from the Kaggle queue and left for the ghost (ready to try with no code change: shell_fold --solver fire --final-solver pn; compare guide fraction, time to equal energy, state). Kaggle slots carry result runs only: the --no-turns wale re-pulls (rib first), Anas 36 pulls when it converges, course re-pulls (PLAN S7 SLOT QUEUE v2).
- S7 19 Dec 11:05 JUDGED pb-t-liu-24-course (auxetic-yarn-1218225556-k, CPU, with turns; relaxed t-liu-24-pn-c, converged): hit the 12 h Kaggle cap at grip 10.75 UNBROKEN (216 steps; force 3.4-4.8 N, still rising; largest yarn strain 0.4 % of the 7 % break). Gauge only 6.1 mm (the relaxed Miura is pleated shut along the course). Tape length +1961 %, plan width -55.5 %: the pull pleats open and then draws yarn through, it does not widen. Width split at grip 10.75: network across -56.2 %, folds across -16.7 % (fold ratio 0.90 -> 0.75 = the cross folds CLOSE, no Miura opening). nu: early steps eps_trans -0.009 at eps_long +1.14 (nu ~ +0.008); centre-line protocol +0.459; Singal protocol +0.001. Liu 2010: -0.50 at 33 %. VERDICT: OUT (sign; near zero, not negative). Force at break: NOT YET (deliverable 5 missing for this cell). Deliverables in t-liu-24-pn-c/deliverables; BREAK_FORCE 12 rows (Liu row without a break). NEXT: pb-t-liu-24-course-c prepared (copy without png / kaggle.json; resume with the same args + --resume, keeps turns so the physics matches) - queued FIRST for the next CPU slot because the cell has no break force at all; the nu verdict will not change with the continuation.
- S7 19 Dec 11:03 PUSHED pb-t-rib-12-wale-nt (auxetic-yarn-1219110316-k, CPU, --stretch --hours 12, final-pull wale args + --step 0.02 --no-turns; from t-rib-12-pn): queue v2 item 1 (rib wale first break had turn-yarn segments). Folders pb-t-garter/seed/random-12-wale-nt prepared (13 relaxation files each).
- S7 19 Dec 11:30 JUDGED t-anas-36-bar-pn (auxetic-yarn-1219053817-k, GPU T4 x2, pn, --shellfold, bars; Anas size series 36 x 36 = 3 x 3 zigzag periods): SETTLED by the stall rule at round 2183 (E 117.23 -> 95.957; last 100 rounds -0.005 %; 19 626 s = 5.5 h; RSS ~2.5 GB). The guide stopped EARLY at 0.10 of the shell path (largest yarn strain 7.54 % > 7 % guard; 24 x 24 stopped at 0.20: the shell-guide early-stop finding of 05:00 holds, worse with size). SURFACE A/L^2 0.0488 (24: 0.0477, 12: 0.0456), plan 0.0380. Fold ratios (width_split --fold): along the courses 0.898, along the wales 0.920 (24: 0.879 / 0.918; 12: 0.969 / 0.829). Height map (docs/img/S7_heightmaps_anas_bar_12_24_36.png, local): the YARN shows three stacked CHEVRON (zigzag) ridges across the width, height range 13.1 mm (24: two chevrons, 9.2 mm; 12: straight bands, 4.5 mm); the shell shows straight wavy bands (12.0 mm): the zigzag comes from the yarn level, not copied from the shell. PRE-REGISTERED falsifier (22:45, course ratio > 0.9 at 36 = falsified): NOT FALSIFIED, but only just (0.898); the course ratio did not keep falling (0.969 -> 0.879 -> 0.898): the fold is two-way from 24 on and about the same depth. Rigid Miura from these ratios: nu -0.18 at small course strain (estimate, not a pull). Sides hold (unravel strict / loose max 0.03 loops); loop spacing interior wale 4.6 %, course 2.6 % (Munden band 10 %). NEXT: pb-t-anas-36-bar-course / -wale folders prepared (13 files; final-pull args, --no-turns per the selvedge decision: NOTE the 24 x 24 pulls run with turns, so the 24 -> 36 nu comparison carries that difference; the jersey wale A/B moved the Singal-protocol nu by 0.04). Queue: next CPU slot pb-t-liu-24-course-c, next slot after that pb-t-anas-36-bar-course (the auxetic sign test), then the wale -nt consistency pulls.
- S7 19 Dec 11:15 PUSHED pb-t-garter-12-wale-nt (auxetic-yarn-1219111536-k, GPU, --stretch --hours 12, final-pull wale args + --step 0.02 --no-turns): queue v2 item 2 in the freed GPU slot.
- S7 19 Dec 12:10 JUDGED pb-t-random-12-course (auxetic-yarn-1218235803-k, CPU, with turns; relaxed t-random-12): hit the 12 h cap at grip 4.39, not torn. Waist at step 0: 0.79. FIRST BREAK at grip 3.24: 24.9 N = 17.9 N/cm (2 segments, body course 4 at the far clamp row, gauge 0.997-0.999 = a clamp-row break, caveat as jersey 12 course); PEAK so far 27.9 N = 20.1 N/cm at grip 3.87 after 57 breaks (may rise later). nu: Singal protocol 0.178, centre-line 0.463 (no benchmark for the random matrix; both POSITIVE, not auxetic). Width split at grip 3.23: plan width -88.3 % = network -58.3 % x folds closing -72.0 % (fold ratio across 0.90 -> 0.25). Deliverables in t-random-12/deliverables; BREAK_FORCE 13 rows. No continuation (the cell has its first-break force; the peak is a lower bound).
- S7 19 Dec 12:01 PUSHED pb-t-liu-24-course-c (auxetic-yarn-1219120051-k, CPU, --stretch --hours 12, course final args + --resume, with turns as the parent): continuation of the Liu course pull to its first break.
- S7 19 Dec 13:00 FORCE AT BREAK, JAW BREAKS (K: "why are you idle" -> side work). Standard: ASTM D5034-21 (grab test; D5035 strip by a secondary summary) DISCARDS a specimen that "breaks at the edge of or in the jaws" (ISO 13934-1 text paywalled, not checked). Two judged course pulls had their first break at a clamp row, so their "force at break" was a jaw artefact. NEW scripts/tools/break_sites.py: every broken body-yarn segment located per step (a cut keeps the vertex order in axis_grip*.csv: a broken segment is longer than l0 x 1.07), material gauge fraction as stretch_test; jaw zone = 5 % of the gauge at each end (UNSOURCED). Force at an in-gauge break interpolated to the 7 % breaking strain between the previous step and the pre-cut state (as stretch_report for the first break). CHECK: it reproduces every run-recorded first break (place and course), and where the first break is already in the gauge the force equals the run's (garter course 23.41 N, jersey wale -nt 79.84, rib wale 92.59, random wale 73.10, seed course 29.99). Turn yarns are not in axis_grip*.csv (body yarns only). deliverables.break_row (BREAK_FORCE) gains first_break_at_jaw, first_gauge_break_N, _N_per_cm. RESULT (N/cm, first break -> first break inside the gauge): random course 17.95 JAW -> 13.04 (after the jaw breaks; peak 20.15); garter wale 45.37 JAW -> 37.51; seed wale 52.44 JAW -> 62.08 (above the post-cut peak 58.57: the pre-cut state carries more load than the settled step); rib course 8.34 JAW -> 23.48; jersey wale 1.99 (turn yarn) -> 46.26 body (the -nt pull 41.91); jersey 12 bar course 48.57: the whole edge course 0 broke in one step (0.007-0.993 of the gauge), same force. Reading: in the wale pulls the jaw breaks come 1-2 steps (0.02-0.03 grip) before the in-gauge break, at a similar load; in the random course the jaw breaks came first and weakened the strip. A clean number for jaw-break cells needs grips that do not concentrate load (pending task 4: rigid guided clamps) or the -nt re-pulls already queued. Tests: test_yarn_defaults 18 PASS (2 stale expectations fixed: the web UI and SimBody default ref_scale 0 = production since S6; STANDARD ref_scale 0.4 in yarn_defaults left as the library default, Sonnet subagent).
- S7 19 Dec 13:45 JUDGED pb-t-rib-12-wale-nt (auxetic-yarn-1219110316-k, CPU, 2.1 h; --no-turns; relaxed t-rib-12-pn). nu: Singal protocol 0.353, centre-line 0.321; Singal wale rib 0.289 +-0.15: IN (with turns, pb-t-rib-12-wale: 0.119, OUT). The selvedge turns held the rib's sides and kept it from narrowing: the second cell after jersey wale where removing them moves nu onto the benchmark. Width split at grip 0.95: plan width -45.6 % = network -38.3 % x folds closing -11.8 % (fold ratio 0.76 -> 0.67). STRENGTH: first break 63.6 N = 33.4 N/cm at grip 0.96 = the PEAK; torn at grip 1.04 (tear rule). The break and the tear run along course 1 beside the NEAR CLAMP (gauge -0.007 to 0.069; break_sites: 24 of 41 segments in the jaw zone) = a JAW TEAR (ASTM D5034 would discard it): 33.4 N/cm is a lower bound of the fabric strength (with turns: 48.6 N/cm first break in the far-clamp rows). Rib wale cell: nu IN, strength = jaw tear (needs the rigid-clamp fix for a clean number). Deliverables in t-rib-12-pn/deliverables (both rib wale pulls); BREAK_FORCE 14 rows.
- S7 19 Dec 14:15 JAW TEARS, CAUSE AND S8 OPTIONS (planning, nothing run). Jaw-zone first breaks so far: random course, garter wale, seed wale, rib course, rib wale -nt (5 of 11 judged pulls). Clamps (stretch_test grip_sets): the end rows (grip 2 x pitch) are held in all three directions, the far set moves rigidly, so the clamp line stops the narrowing while the body next to it narrows: a stress concentration at the jaw edge, as in a real tester (where jaw breaks are a known nuisance and are discarded: ASTM D5034-21). The model makes it worse in one way: our specimens are SHORT for their width (12 x 12 stitches: gauge about equal to or shorter than the width), while a strip test uses a long strip (ISO 13934-1: about 50 mm wide with a 200 mm gauge, 100 mm for very stretchy fabrics; FROM MEMORY, TO VERIFY before use), so the clamp constraint reaches the whole gauge, nu included. OPTIONS for S8: (1) keep the specimens, report the first in-gauge break (done, BREAK_FORCE) and flag jaw tears (cheap; the honest minimum). (2) Longer pull specimens (e.g. 12 wide x 36 long, gauge:width ~ 3-4) for the final pulls: one new relaxation per pattern (~4 h CPU each, as the 24 x 24) + pulls; removes most of the clamp effect on both nu and strength; cost ~ 2 sessions of slots for 5 patterns. (3) Clamp rows free across the width (roller-type grips): not how ISO jaws work, so not preferred. Recommendation: (1) now; (2) for the cells whose verdict hangs on it if S8 slots allow, decided at S8 start with the Anas results in.
- S7 19 Dec 13:55 JUDGED pb-t-garter-12-wale-nt (auxetic-yarn-1219111536-k, GPU; --no-turns; relaxed t-garter-12-pn; download truncated twice on a flaky link, third fetch complete). nu: Singal protocol 0.030 (Singal wale garter 0.177 +-0.15: IN at the low edge), centre-line 0.352 (above the band); the two protocols differ by 0.32 because the garter takes up slack to grip 0.48 before any load (Singal's clamp-mark strain counts it, the centre line does not). With turns (pb-t-garter-12-wale): 0.150. Width split at grip 1.57: plan width -34.8 % = network -26.9 % x folds closing -10.8 % (fold ratio 0.94 -> 0.84); the garter ridges keep their height (3.45 -> 3.47 mm). STRENGTH: first break 54.9 N = 28.8 N/cm at grip 1.58 = the PEAK, torn at 1.59; the first break is IN THE GAUGE (course 7, 0.60-0.75 of the gauge; 4 segments of course 10 near the far jaw in the same step): a clean break (with turns: 45.4 N/cm first break at the jaw, 37.5 N/cm first in-gauge). Without the edge turns the strip is weaker by ~23 % on the in-gauge break (the turns add load paths at the sides). Deliverables in t-garter-12-pn/deliverables; BREAK_FORCE 15 rows.
- S7 19 Dec 13:41 PUSHED pb-t-anas-36-bar-course (auxetic-yarn-1219134109-k, CPU, --stretch --hours 12, course final args + --no-turns; the first push attempt at 13:11 timed out in the dataset upload after 1800 s: it MAY have left an empty dataset, slug not printed). 13:42 PUSHED pb-t-anas-36-bar-wale (auxetic-yarn-1219134218-k, GPU, wale args + --step 0.02 --no-turns). Slots: CPU 5/5 (jersey 24 course -c, Liu course -c, Anas 24 course + wale, Anas 36 course), GPU 2/2 (strip check, Anas 36 wale).
- S7 19 Dec 14:40 CHECK of the 14:15 note: ISO 13934-1:2013 strip size NOT verified (free previews show the contents only); its scope is "mainly applicable to woven textile fabrics" (ISO / iTeh catalogue page), so it is a weak guide for knits. For the S8 specimen decision use the benchmark's own specimen: Singal 2024 Methods / SI (31 stitches across, clamp-mark strain; read the length and aspect from the paper, auxetic-research skill) rather than the ISO strip.
- S7 19 Dec 15:00 SPECIMEN SIZE, DECIDED (answers the 14:15 / 14:40 notes): Singal et al. 2024 (Nat. Commun. 15, 2622), Methods (PDF p. 16): the machine-knit samples "each contained 32 rows and 32 columns", clamped on opposite ends with toothed 3-D printed clamps (p. 17; pins tracked, force to 30 N, NOT pulled to break). The benchmark specimen is SQUARE, as ours (12 x 12, 24 x 24). Longer strips (option 2) would move the model AWAY from the benchmark protocol for nu: DROPPED. Jaw-edge concentration is part of Singal's own test too. Decision: keep square specimens; report the first break inside the gauge (break_sites) and flag jaw tears (option 1). Size remains a lever: Singal's 32 x 32 vs our 12 x 12 (the jersey 24 x 24 course pull tests it). Strength has no Singal benchmark (no breaks there): the force at break stays a model prediction with the jaw flag.
- S7 19 Dec 14:35 JUDGED pb-t-anas-24-bar-course (auxetic-yarn-1219021501-k, CPU, WITH turns; relaxed t-anas-24-bar-pn; hit the 12 h cap at grip 1.99). Waist at step 0: 0.64. nu (tape, per step): grip 0.05 +0.116, 0.10 +0.209, 0.15 +0.139 (tape strain 0.094), 0.25 +0.049, 0.35 +0.023 (minimum), 0.6 +0.054, 1.0 +0.171, 1.5 +0.316; Singal protocol 0.353, centre-line 0.719. PRE-REGISTERED (02:15): course nu at 10 % grip below the 12 x 12 bar pull (+0.17), towards Anas Fig. 14 (-0.20 at 10 %); falsified if >= +0.17. RESULT: +0.209 at 10 % grip: FALSIFIED (at 10 % TAPE strain +0.14, below +0.17, but the wording was grip). Never negative at any step; the minimum +0.02 sits at grip 0.35 where the force is still ~0.2 N (slack region). Anas's negative course nu is NOT reproduced at 24 x 24 by this pipeline (folds close across under the pull: fold ratio 0.87 -> 0.49). Caveats: this run used the shared start CPI 22 / WPI 16, not Anas's published counts (CPI 34, WPI 19 = K's unseeded judge inputs, 18 Dec), and kept the selvedge turns. STRENGTH: NO yarn break: the force peaked at 38.4 N (13.9 N/cm of the 27.7 mm nominal width) at grip 1.85 and fell to 21.2 N by grip 1.99: loops pulled out / slipped (not a yarn break). Deliverables in t-anas-24-bar-pn/deliverables; BREAK_FORCE 16 rows (force = the peak, no first break). Open for S8: the Anas 36 pulls (no turns) answer the size question at 3 periods; Anas's own counts (CPI 34 / WPI 19) are the obvious next lever for the sign.
- S7 19 Dec 14:18 PUSHED pb-t-seed-12-wale-nt (auxetic-yarn-1219141800-k, CPU, wale args + --step 0.02 --no-turns) into the freed slot.
- S7 19 Dec 14:50 PREPARED t-anas-12-bar-t6-pn (queued FIRST for the next free slot, above the -nt consistency pulls): the Anas 12 x 12 bar relaxation on TODAY's production pipeline (pn, ref_scale 0, gain 0, edges turns, bars) with ANAS'S PUBLISHED INPUTS (Ne 36.91 = 16 tex, TPI 18, CPI 34, WPI 19; K 18 Dec: unseeded judge inputs). Why: every Anas run on today's pipeline used the shared start Ne 10 / CPI 22 / WPI 16 and gave POSITIVE course nu (12: +0.17, 24: +0.21 at 10 % grip); the only state that gave Fig. 14's sign (fold-bar-anas12-t6-d05: -0.056 at 10 %, zero at 0.40) had Anas's inputs AND older physics (ref_scale 0.4, gain 1, E 1122, outer 80). This run separates the two. PRE-REGISTERED: if the inputs drive the sign, its course final pull (--no-turns) gives nu at 10 % grip < 0 (Anas -0.20); if >= +0.10, the inputs alone do not (the older physics did), and the Anas sign becomes a physics question (fold depth at the pull start, ghost D). Push args: production relaxation args with --ne 36.91 --tpi 18 --bar-ends course --bar-rows 2.
- S7 19 Dec 16:19 JUDGED pb-t-jersey-24-bar-course-c (auxetic-yarn-1219041241-k; Kaggle "cancelled" = 12 h cap, not a Claude cancel): grip 4.75 -> 6.95, UNBROKEN, force 7.08 N (2.6 N/cm), largest yarn strain 1.5 %; 139 of 139 steps balanced. nu COURSE: CENTRE-LINE 0.546 (101 points after the first load at grip 2.91, 0.26 N) vs Singal cotton jersey 0.42 +-0.15: IN BAND (edge of it); Singal protocol 0.076 (counts the 291 % unrolling slack before the first load): OUT. Width split at 6.95: network across -40.3 % x folds opening -55.0 % (fold ratio across 0.39 -> 0.17), plan width -73.1 %; tape region height range 11.10 -> 2.83 mm (the roll is pulled flat). Pre-registered size test (falsified if nu < 0.15): NOT falsified on the centre-line; on the Singal protocol 12 x 12 and 24 x 24 both stay low (0.04-0.10 -> 0.076) because the rolled jersey takes up ~290 % grip travel before it carries load. CAVEAT: the fit still reaches only 7.1 N of the 23.2 N cap. No break: deliverable 5 for jersey course stays the 12 x 12 bar c2 cell (48.6 N/cm in gauge). NOT continued: a second 12 h resume for a size test that is already answered would hold a CPU slot the queue needs (Anas inputs, random wale -nt, course -nt re-pulls); listed as low priority. Freed slot: PUSHED t-anas-12-bar-t6-pn (auxetic-yarn-1219161921-k, CPU, --shellfold --hours 12, Anas inputs Ne 36.91 / TPI 18 / CPI 34 / WPI 19, pre-registered 14:50) at 16:19. Deliverables: webui/results/t-jersey-24-bar-pn/deliverables; BREAK_FORCE 16 rows.
- S7 19 Dec 16:30 PREPARED course re-pulls without selvedge turns (13 relaxation files each, matched by relaxed_axis.csv hash to the relaxations the turned course pulls used): pb-t-garter-12-course-nt <- t-garter-12-pn, pb-t-seed-12-course-nt <- t-seed-12-pn, pb-t-random-12-course-nt <- t-random-12, pb-t-jersey-12-bar-course-nt <- t-jersey-12-bar-pn. Queue after pb-t-random-12-wale-nt (PLAN S8 step 4). Reason: the A/B (REPORT_NOTES 07:31) moved wale nu by 0.04-0.23 when turns were removed; the course cells (garter 0.325 OUT, jersey 12 rolled) were all pulled with turns.
- S7 19 Dec ~17:00 GHOST F DELIVERY (D:\suggestions\2026-12-19_outer-accel; local CPU, no Kaggle). Read and checked (evidence/pull_fire.txt, pull_a2.txt). (1) LAZY HESSIAN (--pn-lazy 8; Doikov, Chayti & Jaggi 2023, ICML): relaxations -20 to -32 % wall time, same rounds (Anas 12 / 24) or close rounds and the same folding (garter); in a PULL it moved the path (Anas 12 nu at grip 0.10: 0.070 vs 0.154): RELAXATIONS ONLY. (2) Anderson acceleration of the outer rounds (--outer-accel): -57 to -64 % on Anas 12 with the same state, but the GARTER reached the same energy FLAT instead of FOLDED: NOT for production. (3) Hazards for K: (a) --settle-rounds 400 starts the plastic set by round count, so a run that stalls before round 400 gets none (opt-in --settle-at-stall); the ghost's control shows the plastic set does not change the Anas 12 pull nu; (b) fold_checkpoint.npz does not store the friction anchors, so every resume (-c runs) re-anchors contacts and kinks the path (Anas 24: E 45.3812 continuous vs 45.3669 resumed). Not fixed (schema change). (4) K's FIRE + pn HYBRID (--solver fire --final-solver pn), Anas 12, n = 1: FIRE stages follow the shell guide to 0.80 (pn stages stop at 0.20 on the 7 % guard, pending 4); relaxed state more folded (folds 0.903 / 0.819 vs 0.952 / 0.882); course pull tape nu +0.005 / -0.008 / -0.030 / -0.021 at grip 0.10-0.40 vs +0.154 / +0.122 / +0.114 / +0.124 pn-guided. Caveat: tiny forces (0.04 N at grip 0.10), tape measure only, grip <= 0.40. ADOPTED: the patch (git apply, clean on 2d3d38c; every option opt-in and inert by default; tests/test_anderson_outer.py ALL OK; the ghost ran test_strict_rounds, test_pn_solver, test_solver_parity_corot, test_stretch_resume on the patched code). PREPARED t-anas-12-bar-hyb (shell_settings = t-anas-12-bar-pn's; only the stage solver differs) for the next GPU slot. PRE-REGISTERED (before any Kaggle result): its course pull nu at 10 % grip <= 0 = the guide depth sets the Anas sign (ghost D's rule) and FIRE stages become the Anas recipe (reason: the method's own guide is followed further, not a tuned value); >= +0.10 = the ghost's local result does not carry to Kaggle. This is a second single-factor test beside t-anas-12-bar-t6-pn (inputs); both against the pn-guided baseline +0.17. Speed itself stays the ghost's (K 08:10).
- S7 19 Dec 17:20 JUDGED t-anas-12-bar-t6-pn (auxetic-yarn-1219161921-k, CPU, Anas inputs Ne 36.91 / TPI 18 / CPI 34 / WPI 19 on today's pipeline): SETTLED by the stall rule at round 1955 (E 1.764 -> 1.32419; 2802 s; largest yarn strain 0.87 %; plastic set beyond yield 0.000 %). Shell guide stopped at 0.10 (7 % guard, as every pn-stage run; pending 4). SURFACE A/L^2 0.0436, plan 0.0349 (courses 3-8); L 3.878 mm. Fold ratios: courses 0.894, wales 0.828 (Ne 10 baseline t-anas-12-bar-pn: 0.952 / 0.882 per ghost F): DEEPER folds both ways. Rigid Miura estimate from these ratios nu -0.46 at small course strain (estimate, not a pull). FAILED CHECK: median interior wale spacing changed 15.3 % (> Munden 10 %); sides hold (unravel max 0.00 loops); 0 pass-throughs. CONVERGED. PUSHED its course final pull pb-t-anas-12-bar-t6-course-nt (CPU, --stretch --hours 12, final course args + --no-turns) per the 14:50 pre-registration.
- S7 19 Dec 18:08 PUSHED pb-t-anas-12-bar-t6-course-nt (auxetic-yarn-1219175134-k, CPU). The first attempt (17:25) timed out in the dataset upload after 1800 s and MAY have left an empty dataset (slug not printed; delete needs K's OK). Slots at handover: CPU 5/5 (Liu course -c, Anas 24 wale, seed wale -nt, Anas 36 course, Anas inputs course pull), GPU 2/2 (strip check, Anas 36 wale). S7 ends.
- S8 19 Dec 18:35 K: ANAS ORIENTATION WRONG. "you have been making a big mistake of turning it 90 degrees rotated. Instead the TM axis should be in the wale direction. This is also called Miura-ori." Our Anas matrices (rows = courses, build_knit) put the TM axis on the COURSES (6.19: 16 / 24 course lines, 0 wale lines), so every Anas cell so far (12 / 24 / 36, t6 inputs) is rotated 90 degrees. Fix = transpose the Anas matrix (TM axis along the wales). CANCELLED on K's order ("garbage"; Claude-started, allowed by K S7): pb-t-anas-12-bar-t6-course-nt (-1219175134-k), pb-t-anas-24-bar-wale (-1219063132-k), pb-t-anas-36-bar-course (-1219134109-k), pb-t-anas-36-bar-wale (GPU, -1219134218-k). All earlier Anas verdicts (incl. the 24 course +0.21 'pre-reg FALSIFIED') are VOID: wrong orientation. Next step on K's instruction.
- S8 19 Dec 18:52 PUSHED (K 18:45: "work on this"; Anas the right way round, selvedge removed): t-anas-12-w-pn (auxetic-yarn-1219184653-k, CPU) and t-anas-24-w-pn (-1219184808-k, CPU): Anas zigzag matrix TRANSPOSED (TM lines: course 4 -> 0, wale 0 -> 4; >= 75 % one type), Anas inputs Ne 36.91 / TPI 18 / CPI 34 / WPI 19, production relaxation (pn, knitted edges, NO turns, NO bars). pb-t-garter-12-course-nt (-1219184918-k, CPU) and pb-t-jersey-12-bar-course-nt (-1219185141-k, GPU; its CPU attempt 18:50 hit "5 CPU sessions" and may have left an EMPTY dataset auxetic-yarn-1219185026 for K to delete): course pulls without the selvedge turns (final course args + --no-turns).
- S8 19 Dec 19:00 CORRECTION (mine): the 18:52 Anas pushes used --edges knitted (tie-only sides). That brings back the S6 EDGE-ESCAPE defect (6.63 S6 17 Dec: with the straight rest yarn the edge stitches slip out of tie-only sides; real knitting is one continuous yarn that turns at the selvedge, Kaldor 2008 p. 3, Ding 2023 p. 11). Every production relaxation (jersey, rib, garter, seed, random, Liu) used --edges turns. CANCELLED both after ~10 min (-1219184653-k, -1219184808-k) and RE-PUSHED with --edges turns: t-anas-12-w-pn auxetic-yarn-1219190234-k, t-anas-24-w-pn auxetic-yarn-1219190335-k (CPU, 12 h cap). READING OF K's "remove that selvedge": the PULLS run with cut sides (a tensile specimen is cut from fabric; S7 A/B: the turns held the sides and gave a spurious early break), so stretch_test now defaults to --no-turns (new --turns opts back in; a --resume of a pull made with turns, e.g. pb-t-liu-24-course-c, needs --turns, else the resume guard stops it). Relaxations keep the turns (else the edge stitches escape). The web UI's pull (sim_suite TO_BREAK) now matches the judged production pull: + --max-strain 40, wale --step 0.02, clamps as folded (StretchBody clamp_flat default 10 -> 0).
- S8 19 Dec ~19:05 NEW TEST "Poisson's Ratio" (K 18:45: biaxial auxeticity without a pull; the uniaxial pull stays as "Uniaxial Test"): scripts/tools/fold_poisson.py (+ tests/test_fold_poisson.py, PASS). Per axis, unfolding strain eps = full / folded - 1; secant ratios folded -> fully open: nu_x = -eps_y / eps_x (pull along the courses), nu_y = -eps_x / eps_y (pull along the wales), nu_area = (1 - (1 + eps_A)/(1 + eps_p))/eps_p with eps_p the larger axis strain. FOLDED = one chord per PATTERN REPEAT (smallest period of the stitch matrix: rib 2 x 1, garter 1 x 2, seed 2 x 2, jersey 1 x 1, Anas / Liu / random 12 x 12), FULL = path through every half-stitch sample, both over the same span; samples = one-stitch x one-course yarn averages on a half-stitch grid. Why these choices (measured, S8): (1) a global plan length counts ROLL as fold (jersey 12 'fold ratio' 0.117 = the rolled tube); the chord over one repeat sees a fold but bends only ~p^2/(24 r^2) on a roll; (2) one sample per stitch sits on the slopes of garter's 2-course accordion and misses it (y 0.015); two samples per stitch see it (0.44 to 0.53); (3) raw half-stitch samples see the knitted loop's own 3-D shape as fold (plain jersey 0.28 / 0.36 false); the one-stitch average removes it (synthetic check exact) and the flat build's residual is divided out. NOISE FLOOR 0.07 = largest unfolding strain on plain jersey (no knit / purl change, so no fold), measured: t-jersey-12-pn 0.069 / 0.015, t-jersey-24-bar-pn 0.021 / 0.064. A ratio is given only when its pull-axis strain >= 0.07. Curl flag: pattern repeats < 2 times along an axis, or repeat chords turn > 20 deg (UNSOURCED flag, changes no value). By construction the fold-only ratios are <= 0 or undefined (unfolding never shortens a line): PPR can only come from the yarn network, i.e. the Uniaxial Test. Baseline lengths / areas (flat build at the judge's CPI / WPI) are reported beside them, not used.
  FIRST RESULTS on the existing relaxations (eps x / eps y; ratios): jersey 12: 0.069 / 0.015, no fold, none defined (x roll flagged). Rib 12: 0.299 / 0.004 -> nu_x -0.01, nu_area -0.02 (accordion across the wales only: opens the width, nothing along: NOT biaxially auxetic). Garter 12: 0.006 / 0.443 -> nu_y -0.01, nu_area -0.02 (accordion along the wales only; y roll flag, chord turn 22 deg). Seed 12: 0.027 / 0.051, below the floor (flat). Random 12: 0.554 / 0.232 -> nu_x -0.42, nu_y -2.39, nu_area -0.46 BUT one repeat = curl counted (not a result). Liu 24 (t-liu-24-pn-c): x 3.61 = rolled (curl counted), not a result. Anas 36 OLD (rotated) orientation: 0.088 / 0.150 -> nu_x -1.71, nu_y -0.59, nu_area -0.66 (folds both ways: biaxially auxetic even rotated; the transposed runs decide the real Anas value).
- S8 19 Dec ~19:10 UNIAXIAL PROTOCOL = SINGAL'S TEST (K 18:45: "make sure it is properly tuned against results which are arrived from the exact test we did"). Read Singal 2024 SI pp. 16-19 (text dump of the ghost's pdftext copy): cotton samples 31 x 31 stitches (Taitexma; p. 16); level rig, toothed clamps, dynamometer ZEROED, stretched "from a relaxed configuration" to 30 N in 1-3 min; a FIRST FULL RUN IS DISCARDED "to break apart initial fiber connections and handling bias", then the fabric is "reset to their initial resting length and briefly stretched in their transverse direction", 5 min wait (p. 17); strains: clamp marks along, waist pins across, nu from linear fits (pp. 19, 36, 38). Our 'Singal protocol' started from the ROLLED relaxed piece, so its unrolling (length up at ~zero force) entered the fit. NEW in stretch_report (report_summary.json 'singal_preconditioned'): the same strains, cap and fit, both re-zeroed at the first loaded step (FIRST_LOAD_FRAC 1 % of the cap, UNSOURCED, the centre-line protocol's origin) = the cheap analog of the preconditioning run (unloading not simulated, K 16 Dec). Applied to EVERY judged pull before reading the verdicts against the benchmark; now the headline nu of the Uniaxial Test (UI shows it first, the old one second).
  RE-REPORTED (local analysis; preconditioned / old rolled start / centre-line; Singal T12 cotton nu_yx course, nu_xy wale, +-0.15): jersey 24 course 0.403 / 0.076 / 0.546 vs 0.420 -> IN (was OUT); jersey 12 course (c2) -0.005 / 0.042 / -0.069 vs 0.420 OUT (rolled middle; 12 too small, 24 answers); jersey wale -nt 0.437 / 0.413 / 0.749 vs 0.412 IN; garter course 0.332 / 0.262 / 0.325 vs 0.561 OUT (-0.23; -nt re-pull running); garter wale -nt 0.133 / 0.030 / 0.352 vs 0.177 IN (was IN only at the edge); rib course (c) 0.031 / 0.028 / -0.001 vs 0.205 OUT (-0.17); rib wale -nt 0.368 / 0.353 / 0.321 vs 0.289 IN; seed course 0.341 / 0.201 / 0.420 vs 0.435 IN; seed wale 0.159 / 0.151 / 0.155 vs 0.165 IN; random course 0.497, wale 0.144 (no benchmark); Liu course: first load at grip 222.8 (unphysical: resumed-pull step bookkeeping, stretch_report does not yet read the source folder of resumed pulls) -> NOT judged. SCORE: 6 of 9 benchmarked cells IN (jersey 24 course, jersey wale, garter wale, rib wale, seed course, seed wale), OUT: jersey 12 course (size), garter course, rib course.
- S8 19 Dec ~19:12 WEB UI (sonnet subagent, reviewed): buttons "Poisson's Ratio" (POST /api/results/<id>/poisson -> fold_poisson.run, seconds, local geometry only) and "Uniaxial Test" (= the old "Induce force to break"); the fabric details text ends with "--- Poisson's Ratio ---" (repeat, folded / full / baseline lengths and areas, NPR x / y / area, curl flag) and "--- Uniaxial Test ---" (nu preconditioned / rolled start / centre line, first break and peak in N and N/cm). Pull defaults = production (clamp_flat 0 in the API and the page's Defaults, which sent 10 before). tests/test_poisson_api.py 9 PASS; test_parse_scripts OK; test_force_api 2 FAIL and test_api 1 FAIL identical on HEAD (pre-existing, not from this change).
- S8 19 Dec 19:15 PRE-REGISTERED SIZE TEST (rib and garter course cells OUT; jersey course OUT at 12 -> IN at 24; Singal specimens 31 x 31, SI p. 16): t-rib-24-pn and t-garter-24-pn prepared (same matrix, 2 x 2 base x 12 tiles = 24 x 24, Ne 10 / CPI 22 / WPI 16, production relaxation with selvedge turns; push --shellfold the t-anas-24-bar-pn way without bars). Prediction: their course pulls (production pull, cut sides) give the preconditioned Singal nu within +-0.15 of Singal (rib 0.205, garter 0.561). FALSIFIED if either stays outside the band (then size is not the cause, look at the course mechanics). Pushed when a slot frees (CPU 5/5 now incl. pb-t-seed-12-wale-nt, -1219141800-k, S7 14:18, missing from the CLAUDE.md table; failed pushes left EMPTY datasets auxetic-yarn-1219185026, -1219190637, -1219191231 for K to delete).
- S8 19 Dec 19:35 DELETED on K's explicit instruction ("delete the empty datasets yourself", 19:30): 8 orphan Kaggle datasets, each checked first to have NO kernel (kernels status: not found; they hold the ~13 MB upload of a push whose kernel was refused or never created): auxetic-yarn-1219185026, -1219190637, -1219191231 (S8 "5 CPU sessions" refusals), -1215203038, -1215203201, -1215203339, -1215204325, -1219020708 (CLAUDE.md pending task 6). Not deleted: datasets of cancelled kernels (-1219184653, -1219184808 and the 4 cancelled Anas pulls): not empty, not asked.
- S8 19 Dec 19:45 FETCHED t-p1strip-48x20-pn (GPU, -1219073314-k): hit the 12 h cap ('cancelled') at outer round 3483, E 54.7101 flat over the last rounds (moves 0.022 R), state 'relaxing': NO relaxed_axis.csv written, NOT judged. Needs a short --fold --resume continuation (low priority, side check). PUSHED t-rib-24-pn (GPU, auxetic-yarn-1219194356-k) into the freed slot: the pre-registered size test (19:15).
- S8 19 Dec 20:10 RESEARCH (K 19:50: is the fold test the right way to measure biaxial auxeticity; random gave -1.0; why no positive nu for jersey / rib; report BEFORE changing anything). Sources: K's folder (Luan 2023, Mahadevan 2026, Poincloux 2018, Tiritoglu 2021, Liu 2010) + web (Schenk & Guest 2013 read via PMC; searches for biaxial / bursting / areal Poisson's ratio of auxetic fabrics found NOTHING that defines or measures one). FINDINGS: (1) The measured standard is a uniaxial pull with tracked marks, nu = -eps_trans / eps_axial as a function of strain (Liu 2010, Singal 2024, Mahadevan 2026 Eq. 13: minimum -0.2 to -0.7 at 10-20 %, then rising as the network contracts; Anas Fig. 14 the same shape). (2) The closest published no-pull method is Luan 2023 Eq. 4: secant from the folded fabric to a SINGLE JERSEY of the same stitch density; it overestimates the NPR against a pull (-1.28..-1.81 vs -0.92..-1.22) and is called an upper limit. Its reference (jersey), unlike ours (the fabric's own surface), lets a fabric come out positive. (3) Rigid-origami theory (Schenk & Guest): the sign of the in-plane nu is set by HOW the folds couple, not by how much they can open: Miura (one coupled mode) always negative, egg-box (both directions folded independently) POSITIVE. Our fold test assumes every fold in BOTH directions opens fully during a pull along one axis, i.e. Miura-type coupling; for independently folded patterns (random, seed, an egg-box) that is wrong: random's -0.42 / -2.39 (K's -1.0 = equal fold reserve both ways) is a ratio of fold reserves, not a Poisson's ratio; my egg-box self-check (asserting -1) encodes the wrong assumption. (4) Positive nu of jersey / rib is a YARN-NETWORK effect (Poincloux 2018: conserved yarn length per stitch, l = c + delta w, geometric nu 0.46 for jersey); opening a fold never shortens a line, so a fold-only test is <= 0 by construction. (5) nu_area was my own construction: no source; it inherits the same coupling assumption. (6) Under an equibiaxial (bursting-type) load Poisson's ratio is not defined (both axes driven); 'biaxially auxetic' in the literature = negative nu in BOTH uniaxial directions, or an area gain vs force. CHECKS (measured, local): lengths and areas are internally consistent (rib area full 200.2 vs product of full lengths 202.4; folded 153.4 vs 155.1; garter 224.7 / 226.0, 154.1 / 155.9); rigid Miura with Liu 2010 Table 1 angles: our secant gives course-pull nu -0.502 vs Liu measured -0.50 at 33 % (tangent at the start -1.96): the secant is consistent with Miura kinematics. Luan-type reference (relaxed jersey t-jersey-12-pn, same inputs, surface lengths): rib course pull +0.06 (Singal 0.205), garter wale pull +0.22 (Singal 0.177), seed wale pull +1.18 (Singal 0.165; the sim seed is 16 % WIDER than jersey: suspect relaxation), random -0.71 / -1.41. NO CODE CHANGED; options reported to K.
- S8 19 Dec 20:05 JUDGED pb-t-seed-12-wale-nt (auxetic-yarn-1219141800-k, CPU, S7 14:18; wale final args + --step 0.02 --no-turns; relaxation t-seed-12-pn): nu preconditioned Singal 0.255 / rolled start 0.236 / centre line 0.313 vs Singal 0.165 (+-0.15) -> IN (with turns: 0.159 / 0.151 / 0.155: cut sides raise the wale nu by ~0.1, as rib wale did). First yarn break INSIDE the gauge (course 6, gauge 0.46-0.64, 30 segments) at grip 1.24: 52.3 N = 27.5 N/cm = 137 N per 50 mm, = peak; torn at 1.27 (with turns: 52.4 N jaw tear -> 62.1 N/cm gauge break: the turn yarns carried load). CAVEAT: grip-force imbalance median 0.11, largest 0.22 (16 of 67 steps not at rest): a less balanced pull than the course pulls (0.00). Deliverables written (t-seed-12-pn/deliverables); docs/BREAK_FORCE.csv now carries nu_singal_pre (the uniaxial headline) beside nu_singal. FREED CPU SLOT -> t-garter-24-pn (auxetic-yarn-1219195559-k, CPU, 12 h): the pre-registered size test (19:15).
- S8 19 Dec 21:20 JUDGED pb-t-jersey-12-bar-course-nt (auxetic-yarn-1219185141-k, GPU, course final args + --no-turns; relaxation t-jersey-12-bar-pn): nu preconditioned -0.024 / centre line -0.116 vs Singal 0.420 -> OUT (same as with turns, -0.005): the 12-wide jersey course cell stays out with cut sides; the size (24: 0.403 IN) is the cause, not the selvedge. The first load comes only at grip strain 2.27 (0.146 N): 227 % of near-zero-force take-up (unrolling of the rolled piece) before the fabric carries load = K's 'unfolding phase'. Waist ratio 0.63 at step 0. First gauge break at grip 5.66, course 0 (edge course), gauge 0.05 (next to a jaw): 67.3 N = 48.6 N/cm (with turns 48.6 N/cm: unchanged), peak 81.4 N = 58.8 N/cm, torn 5.84; equilibrium balanced (imbalance 0.00). CLAMPS WITHOUT TURNS (K 21:00 question): no slip or jaw tear in the course pull; first break 0.05 of the gauge from a jaw (edge course). GPU slot -> pb-t-random-12-course-nt (READY folder, course final args + --no-turns).
- S8 19 Dec 21:40 K'S METHOD (K 21:15, recorded as K wrote it, then my design): (1) under load a folded fabric has TWO PHASES: UNFOLDING (very low force, large strain, NPR appears; even jersey has an initial NPR from its curl) and AFTER UNFOLDING (yarns locked, steep force rise to the break). (2) For one setting (count, TPI, CPI, WPI) every pattern has its OWN unfolding phase but (K's assumption, to be validated) the SAME after-unfolding phase. (3) JERSEY REFERENCE: a good-sized jersey of the same settings in a FOUR-SIDED CLIP TEST: many small clips dot the perimeter, clipped where the fabric lies (folded, at different heights); first every clip moves to the AVERAGE height (folds removable), then all clips move outward at the same rate, direction by position: side centre straight out (0 deg), corners at 45 deg, linear in between. Gives the jersey's three NPRs (x, y, area), traverse, force, work (force x distance), the point where unfolding ends and the force there; CACHED per setting. (4) The fabric's own unfolding phase from the cheap geometric fold test (= what the 'Poisson's Ratio' button computed: an NPR at the unfolding phase only). (5) STRAIN GRAPH for the user: mechanical work (N m or kgf m) against NPR x, y, area: unfolding segment from the fabric's fold test, after-unfolding segment from the cached jersey biaxial. (6) Separate Uniaxial and Biaxial tests remain; the uniaxial clamps follow the same principle (clip as it lies, level to the mean height, then pull).
  DESIGN (mine, S8): BIAXIAL = stretch_test --direction biaxial (same energy, contact, friction, breaks, checkpoint). Clips = one per edge stitch / course (edge points within half a pitch of the built edge), rigid groups; direction per K's rule (angle linear in the distance from the side centre, +-45 deg at the corners). Clip drive = constant rate of extension (displacement control: the standard of tensile testers, ISO 13934-1; the solver is displacement-driven), reactions measured: total generalized force conjugate to the traverse = dE/ds for all clips moved together along their directions (central difference with friction, as the uniaxial force), plus per side; WORK = sum of F ds (J = N m; kgf m = /9.80665). Strains of the interior (middle half both ways) in plan against the RELAXED state (before levelling): nu_x, nu_y, nu_area as in the fold test. PHASE BOUNDARY: the remaining fold reserve of the current state (fold_poisson on the current positions) falls below the 0.07 noise floor on both axes -> 'after unfolding'; force, work and traverse there recorded. CAVEAT (stated before the runs): with all clips driven at the same rate the ratio of the two strains is partly SET BY THE BOUNDARY (a square piece pulled equally both ways cannot do much else), so the biaxial NPR is not a free material response; the informative outputs are the phase boundary, force, work and area gain. K's ASSUMPTION (2) is testable: pre-registered check = one non-jersey biaxial with the same settings (rib or garter 24) whose after-unfolding force-traverse curve should match the jersey's within 20 % (UNSOURCED tolerance; our uniaxial break strengths per width differ up to ~2x between patterns, 16.9-48.6 N/cm, which argues against it).
- S8 19 Dec 21:31 CANCELLED pb-t-random-12-course-nt (-1219212008-k, GPU, pushed 21:20, ~10 min in; lowest priority: random has no benchmark) to free the GPU for the BIAXIAL SMOKE TEST bx-smoke-jersey-12 (auxetic-yarn-1219213034-k, GPU, --hours 1): t-jersey-12-pn relaxed, stretch_test --direction biaxial, --max-strain 0.1, --step 0.05, --level-stages 2 (code check of the new lane before the long jersey 24 reference runs). Random course -nt re-pull goes back to the queue (folder READY, kaggle.json kept as kaggle.cancelled-s8.json).
- S8 19 Dec 21:50 CODE (K 21:15 "also fix the uniaxial test to use this principle"): the uniaxial jaws are CLIPS now: each jaw's points grouped into clips of one stitch across (material transverse position), clipped where the fabric lies, every clip moved vertically to the AVERAGE clip height of both jaws in --level-stages stages (default 5, each solved with the jaws fixed), then the usual settle and pull. Default ON for every new pull (UI and Kaggle); --level-stages 0 = the clamps held as folded (all pulls before S8); a --resume of a pre-S8 pull needs --level-stages 0 (and --turns if it had turns), else the cfg guard stops it. Not used with --clamp-flat (jaw plates). rec['level'] records clips and the height spread before / after (lost if a run is resumed inside the settle phase: minor). Untested on a real fabric yet (no laptop sims): the next uniaxial push is its first run.
- S8 19 Dec 21:47 K 21:40 (before sleeping; recorded): (a) unfolding WORK differs between jersey and fabric: the unfolding FORCE is the same (constant), the DISTANCE differs; the after-unfolding work is the same for one setting. (b) The fold test gives only the END value of the unfolding NPR; the unfolding CURVE has the jersey's shape, scaled from 0 to the fabric's end value over the fabric's unfolding work. (c) Pick the jersey's unfolding end EXACTLY; the transition from the fabric's unfolding to the jersey's after-unfolding is the hard part. (d) K's logic: once every fold is removed and the loops are locked, every fabric of the setting is the same, whatever the pattern. K: cancel any Claude-started Kaggle run not needed; commit and push regularly; decide everything myself.
  ACTION: CANCELLED t-garter-24-pn (-1219195559-k, ~1.8 h in; the uniaxial size test, now secondary) and PUSHED t-jersey-24-pn (auxetic-yarn-1219214524-k, CPU, 12 h): the jersey reference of the Ne 10 / CPI 22 / WPI 16 setting (24 x 24, no bars). t-jersey-24-anasin-pn goes into the GPU slot of the biaxial smoke test when it ends.
- S8 19 Dec 21:52 K's METHOD, WORKED OUT (scripts/tools/two_phase.py rewritten, tests/test_two_phase.py PASS on two synthetic runs with known answers; stretch_test biaxial rows now carry e_stretch / e_bend / e_contact and the summary the band lengths of the FLAT BUILD 'reference_built'). The reasoning, step by step:
  (1) JERSEY UNFOLDING END. K suggested matching the jersey's fold test with its biaxial values; for jersey the fold test finds NO folds by construction (curl is excluded on purpose), so that match is degenerate. Primary rule instead: the crossover from bending- to stretching-dominated deformation (Ding et al. 2023, arXiv:2307.12360, J-shaped knit curve: bending energy dominant, then stretching dominant): the first step in which more than half of the external work is stored as yarn stretching energy (and the next two steps too). The switch step MIXES the regimes: share = a (1 - phi) + b phi (a, b = shares of the steps before / after), phi = the work fraction after the switch; with K's constant unfolding force the work before the switch = F x distance, so the switch is placed exactly inside the step (synthetic: switch at 4.3 mm recovered exactly; a linear interpolation of mid-step shares gave 4.09-4.1). Cross-checks recorded: knee of a continuous two-segment fit of force vs traverse; the geometric end (folds left < 0.07).
  (2) THE LOCKED STATE IS THE COMMON STATE. K: after unfolding all fabrics of a setting are the same. Every pattern of a setting is built on the SAME as-knit grid (judge's CPI / WPI), so the locked state is placed in that frame: lambda = jersey band length at its boundary / the same bands in the flat build (x, y, area).
  (3) FABRIC UNFOLDING END (fixes the transition K flagged): (1 + eps) = lambda x as-knit / folded, both from the fabric's unfolding test (fold_poisson baseline_mm / folded_mm). The unfolding phase of a folded fabric = opening its folds AND moving its loops to the locked state (what the jersey does in its own unfolding), so its end strain is relative to the LOCKED state, not to the fold test's 'full' surface. NPR x / y / area at the end of unfolding from these strains: they can now be POSITIVE (a pattern longer than the locked state along one axis) as well as negative - the answer to K's 19:50 question why rib / jersey never came out positive.
  (4) UNFOLDING WORK (K 21:40): force per mm of clipped edge = the jersey's mean unfolding force over its as-knit perimeter (same for the setting); x the fabric's as-knit perimeter x the fabric's own traverse to the locked state (max over the axes of (lambda x as-knit - folded)/2; both sides move, all clips at one rate).
  (5) UNFOLDING CURVE (K 21:40): the jersey's NPR curve over tau = work / unfolding work, normalised by its end value and scaled to the fabric's end values (fallback when the jersey's end value is near 0 or the shape is wild: its area-gain progress; else linear).
  (6) JOIN: strains CHAINED, not pasted: (1 + eps_total) = (1 + eps_unfolding_end) x L_jersey(s) / L_jersey(boundary) (finite strains multiply, Kroener-Lee style), so the NPR curve is continuous at the join; work = fabric unfolding work + jersey work after its boundary x force scale (perimeter ratio) x traverse scale (size ratio); force at break = jersey's x perimeter ratio. Kawasaki & Ono 1968 (J. Text. Mach. Soc. Japan 14, 122; abstract via search) collapse knit tensile curves of different loop lengths onto one master curve by a strain shift: the same idea as reusing the after-unfolding curve. UNSOURCED / ASSUMED: the 0.5 'dominant' split (definition), the shape-fallback bounds (0.05, [-0.5, 1.5]), K's assumption (2) still to be validated by one non-jersey biaxial run.
- S8 19 Dec 22:05 JUDGED t-anas-12-w-pn (auxetic-yarn-1219190234-k, CPU; Anas zigzag TRANSPOSED, TM axis along the wales, Anas inputs Ne 36.91 / TPI 18 / CPI 34 / WPI 19, selvedge turns): "fold done (settled)" at outer round 5174 (state file says 'failed' = exit code, as t6 before), E 0.957679 -> 0.770773 (last 400 rounds -0.003 %). SHAPE: ROLLED INTO A TUBE along the courses: x extent 16.04 (built) -> 5.75 mm, z 0.41 -> 8.13 mm (PCA sd 0.94 / 1.86 / 2.05 mm); SURFACE A/L^2 0.0534, plan 0.0323. Fold test: one pattern repeat in a 12 x 12 piece -> curl counted on both axes (x 3.39, y 0.49 unfolding strain): NOT an Anas result. At Anas's fine count the 12 x 12 piece is only 14.7 x 8.2 mm and rolls whole; t-anas-24-w-pn (2 repeats, running) decides.
- S8 19 Dec 22:06 PUSHED t-jersey-24-anasin-pn (auxetic-yarn-1219215833-k, CPU, 12 h): the jersey reference at Anas's inputs (24 x 24, Ne 36.91 / TPI 18 / CPI 34 / WPI 19) into the slot of t-anas-12-w-pn.
- S8 19 Dec 22:20 BIAXIAL SMOKE TEST 1 (bx-smoke-jersey-12, -1219213034-k, GPU, 610 s, exit 0): the lane RUNS end to end (clips 12 / 12 / 13 / 13, levelling, step 0, one pull step, outputs fetched) but the LEVELLING TORE THE FABRIC: the relaxed 12 x 12 jersey is rolled, its edge clips sit mm above / below the average, and 2 stages with the clips fixed in all three coordinates stretched the yarn to 727 % (forces +-2400 N per side; 159 breaks at the first step). FIX (both modes, committed): while levelling a clip holds only its HEIGHT (in-plane free: the edge unrolls as under a hand), stages = max(--level-stages, ceil(largest height change / R)) so no clip moves more than one yarn radius per stage; clips fully fixed for the pull. Also seen: the jersey's fold reserve is below the floor from the start (x 0.069, y 0.015): the geometric phase rule calls a jersey 'after unfolding' at once, as predicted at 21:52; two_phase.py uses the energy crossover. PUSHED bx-smoke2-jersey-12 (-1219221856-k, GPU, 2 h, --max-strain 0.3 --step 0.03 --fine-step 0.01 --level-stages 5).
- S8 19 Dec 23:55 BIAXIAL SMOKE TEST 2 JUDGED (bx-smoke2-jersey-12, -1219221856-k, GPU, 3444 s, exit 0): levelling STILL TORE the rolled 12 x 12 jersey: 14 stages (<= 1 R each), but the largest yarn strain rose by a steady 54 % per stage (27 % -> 724 %), 49 breaks at the first step, forces up to 13 kN: not a result. CAUSE: each clip (one stitch of edge points) moved RIGIDLY by its own mean height change; at the corners a bottom clip and a left clip differ by up to 4.5 mm (the course and wale edges roll opposite ways), so an edge yarn segment (~0.64 mm) shared by the two clips was stretched by 0.35 mm per stage (= 54 %). FIX (both modes): every clip POINT moves to the average clip height in equal stages (stages = max(--level-stages, ceil(largest point height change / R))); the height gap between any two clip points then only shrinks, never grows (the limit of K's "many small clips"). Pushing smoke 3 (same args) failed: GPU weekly quota 30 h reached (resets Fri night IST); its empty dataset -1219235427 deleted (kernel not found, K's standing OK). Smoke 3 goes to the first free CPU slot.
- S8 20 Dec 00:15 JUDGED pb-t-liu-24-course-c (-1219120051-k, CPU, with turns, ended at the 12 h cap 00:06; Kaggle shows "cancelled" for a capped session): grip strain 12.35 (1235 %), NO break (largest yarn strain 1.15 %, force 7.5 N); the first load (0.24 N) comes only at grip 2.23 (223 % slack taken up: unrolling / unfolding). nu: Singal protocol 0.001; PRECONDITIONED 0.443; centre-line 0.510. Liu 2010: -0.50 at 33 % -> OUT (positive sign). Not continued: a uniaxial pull of this rolled 24 x 24 Liu piece does not reach the break in 12 h and its sign is positive in every protocol; the fold test (Unfolding Test) + K's two-phase method is the measure for Liu now. Smoke 3 (bx-smoke3-jersey-12, per-point levelling) PUSHED to the freed CPU slot: -1220000832-k, 00:08, --hours 3.
- S8 20 Dec 01:20 BIAXIAL SMOKE 3 JUDGED (bx-smoke3-jersey-12, -1220000832-k, CPU, 4000 s): per-point levelling FIXED the corner tear: stages 1-5 of 15 kept the largest yarn strain < 0.1 % (spread 4.53 -> 3.23 mm); from stage 6 (spread < 3 mm) the rolled 12 x 12 jersey's edge rolls were pressed flat through their own layers and the yarn reached 292 % (46 breaks at the first pull step, forces 1e4 N): still not a result. FIX: STOP AT RESISTANCE, the rule the uniaxial jaw plates already use (clamp_flat: "the pressed end resists (stacked layers); locked there"): a levelling stage that stretches any yarn past half the break strain (3.5 %) is undone and the clips stay where they are (recorded as level_stop: stage, strain, spread left); same guard in the uniaxial clip jaws. The 12 x 12 jersey is the worst case (relaxed width 4.4 of 9.5 mm built: rolled to a tube); the 24 x 24 references roll less in proportion. PUSHED smoke 4 (bx-smoke4-jersey-12, -1220011755-k, CPU, 2 h, same args).
- S8 20 Dec 02:05 BIAXIAL SMOKE 4 JUDGED (bx-smoke4-jersey-12, -1220011755-k, CPU, 1000 s): stop-at-resistance WORKS: levelling stages 1-5 clean (yarn < 0.1 %), stage 6 would have reached 16 % -> undone, spread left 3.23 mm; step 0 clean (yarn 0.04 %, 10.4 N). BUT the first pull step (0.25 mm) broke 50 segments, ALL at the course ends (left / right clips; segment position 0.00-0.02 or 0.98-1.00 along the course; strain 15-18 %). Cause: every edge point within half a pitch was clipped, so a course end that spans two neighbouring left clips (pull directions 7 deg apart by K's fan rule) had no free yarn between them: 0.25 mm x sin 7 deg = 0.03 mm on a 0.18 mm segment = 17 %. FIX: a clip grips only the MIDDLE HALF of its stitch (CLIP_COVER 0.5, UNSOURCED numerical choice; real clip / pin biaxial rigs leave free fabric between grips), so neighbouring clips are joined by free, slack yarn. test_biaxial extended (PASS). PUSHED smoke 5 (bx-smoke5-jersey-12, CPU, 3 h, --max-strain 0.4).
- S8 20 Dec 02:35 BIAXIAL SMOKE 5 JUDGED (bx-smoke5-jersey-12, -1220014652-k, CPU, 480 s): the clip gaps WORK (step 1: 1 break, was 50; force 4.6 N); levelling stopped at stage 7 of 15 (9 %), spread left 3.0 mm. NEW failure: the contact energy, 0.12 relaxed -> 31.8 after levelling -> 70 -> 183 at steps 3-4 (bottom side 1.6-1.9 kN), yarn 6-7 %, torn at step 5 (0.59 mm). Cause: a clip held only the edge yarn, which in a rolled edge is the CORE of the roll; levelling and the pull dragged that core through the roll's own outer wraps. A real clip closed on a rolled edge pinches all its layers. FIX: JAW CAPTURE (stretch_test.jaw_capture): at the start each clip also takes every free point in its jaw = the clip's extent along the side x (from the fabric's outermost point in that strip inward by one stitch pitch, and at least as far inward of the core as the roll reaches outward of it), all heights; levelling then moves each clip with its captured layers RIGIDLY to the average height (the free gaps between clips take up the differences; stop at resistance guards the rest). test_biaxial: a synthetic rolled edge is captured whole (PASS). PUSHED smoke 6 (bx-smoke6-jersey-12, CPU, 3 h).
- S8 20 Dec 02:25 BIAXIAL SMOKE 6 JUDGED (bx-smoke6-jersey-12, -1220020745-k, CPU, 214 s): the jaw capture took 2992 of the 4860 points (the rolled 12 x 12 is a tube: almost all of it lies within a stitch of an edge, and the symmetric "roll reaches as far inward as outward" rule reached across it); levelling stage 1 -> 67 % (undone), step 1: 521 breaks. Verdict: the 12 x 12 jersey (relaxed width 46 % of built) is NOT a testable biaxial specimen; K asked for a GOOD-SIZED jersey. FIX: jaw = one stitch pitch deep from the fabric's outermost point in the clip's strip, at least to the clip's own points (no symmetric reach). Smoke moves to a 24 x 24 jersey: PUSHED bx-smoke7-jersey-24bar (source t-jersey-24-bar-pn, relaxed, plan/surface width 0.73; bar ends along the courses; -1220021844-k, CPU, 5 h).
- S8 20 Dec 05:50 JUDGED pb-t-garter-12-course-nt (-nt = no selvedge turns; CPU, 38 800 s, TORN at grip 2.35, 1863 breaks): nu COURSE preconditioned 0.355 / Singal protocol 0.276 / centre-line 0.356 vs Singal garter course 0.561 +-0.15 -> OUT (0.06 below the band; with turns 0.332: removing the turns moved it +0.02). Strength: first break 26.1 N = 18.8 N/cm at grip 1.76 AT THE JAW (8 segments, course 4, gauge -0.005..0.048); FIRST IN-GAUGE break grip 1.91, course 6, gauge 0.39, 25.45 N = 18.3 N/cm; peak 39.9 N = 28.8 N/cm at grip 2.19 (41 breaks). 230 of 1852 breaks within 5 % of a clamp. Deliverables written (t-garter-12-pn/deliverables), docs/BREAK_FORCE regenerated. Garter course stays OUT at 12 x 12; the size test (t-garter-24) is the remaining check. Freed slot: PUSHED pb-t-random-12-course-nt (-1220053947-k, CPU, 12 h, production pull --no-turns; first production pull with the S8 clip-jaw levelling default --level-stages 5, stop at resistance).
- S8 20 Dec 06:40 JUDGED t-rib-24-pn (size test relaxation, GPU, -1219194356-k, 6000 outer rounds = cap): E 22.9797, last 100 rounds -0.0009 (relative 4e-7 per round < 1e-6: STALLED by the project rule = converged); largest yarn strain 0.01 %. SURFACE A/L^2 0.0240 (w 0.878, c 1.303 mm; plan 0.0241: flat, no curl). Ratio over the 24 x 24 jersey (t-jersey-24-bar-pn surface 0.0496; same inputs, with end bars; t-jersey-24-pn pending): 0.48 vs Singal cotton rib 0.55 +-0.10 -> IN. Unfolding Test: course unfolding strain 0.825 (11 repeats; the rib's wale-wise ridges closed up: w 0.878 vs as-knit 1.59), wale 0.003; nu_x -0.003, nu_area -0.007 (y below the floor: no wale fold): the rib has a one-axis fold, so its unfolding NPR is ~0 (as expected for a 1-D corrugation: Schenk & Guest 2013). Course pull folder pb-t-rib-24-course-nt PREPARED (13 relaxation files); waits for a CPU slot (GPU weekly quota used up).
- S8 20 Dec 07:10 FETCHED t-anas-24-w-pn (Anas zigzag TRANSPOSED, TM lines along the wales; CPU, -1219184808-k): 12 h cap ('cancelled') at outer round 3230 in the final phase; the SHELL GUIDE RAN THE WHOLE PATH this time (stage 10/10, fold 1.00, shell rms 5.9 R; the un-transposed Anas 24 stopped at 0.20); E 3.48164, last 229 rounds -0.0007 (relative 9e-7 per round: at the stall rule), largest yarn strain 0.01 %. No relaxed_axis.csv yet (capped before writing). NOT judged. PUSHED the continuation t-anas-24-w-pn-c (-1220070629-k, CPU, --fold --resume, same physics args, 6 h): it should stall at once and write the relaxed state; then Unfolding Test, H-TM check and the pulls.
- S8 20 Dec 07:35 BIAXIAL SMOKE 7 JUDGED (bx-smoke7-jersey-24bar on t-jersey-24-bar-pn, -1220021844-k, CPU): 98 clips; the WORLD-position jaw capture took 5761 extra points (the piece is curled: clip height spread 10.1 mm); levelling stage 1 -> 77 % (undone); step 1 (0.50 mm) -> 548 breaks, ALL in courses 0-9 across the whole width (bottom side 1.3 kN): the jaws on a curled piece swallowed the bottom region into rigid clips pulling in different directions. Not a result. DECISION: drop the world-position jaw; a clip = the first 2 stitch pitches in from its side in MATERIAL coordinates (CLIP_DEPTH 2, as the production uniaxial --grip 2, whose material clamps work), middle half of each stitch along the side (CLIP_COVER 0.5), rigid per clip in levelling (stop at resistance) and pull. A rolled edge is made of those rows, so the roll is held whole without any world-space guess. test_biaxial updated (PASS). PUSHED smoke 8 (bx-smoke8-jersey-24bar, -1220072618-k, CPU, 5 h).
- S8 20 Dec 09:20 K (09:05): "since we hold and expand biaxially on four sides, it is still considered wrongly auxetic even though it isn't; the only thing separating auxetic and non-auxetic this way is the force: a non-auxetic builds up heavy load before tearing, an auxetic gives way to open; calculate the NPR this way." AGREED: with every clip moving out, eps_x and eps_y are both imposed positive, so -eps_y/eps_x < 0 for ANY fabric (the strain-ratio NPR of the biaxial test was meaningless by construction). NEW (stretch_test --probe, default 0.005 of the half size): at every biaxial state two TANGENT PROBES (the force route of biaxial membrane testing, MSAJ/M-02, Uhlemann et al. 2011): move the x sides out by +-h with the y sides held but free to slide along x (roller clips), relax, read the change of the normal force on every side; the same for y. Q[a][b] = d sigma_b / d eps_a (sigma = side force / side width, eps_a = 2h / L_a); nu_xy = Q21/Q22, nu_yx = Q12/Q11 (the reaction on the HELD sides: a jersey pulls harder on them -> nu > 0; an auxetic goes slack on them -> nu < 0, K's criterion), E_x, E_y uniaxial tangent moduli, B = equibiaxial modulus, nu_area = 1 - (E_x + E_y)/(2B) (isotropic: B = E/(1 - nu), so = nu; an auxetic is easy to open both ways, Reid 2018 / dimpled sheets). Friction anchors and kb0 restored after each probe (no history). Cost: 4 extra solves per step. tests/test_biaxial.py: isotropic nu = 0.42 and -0.40 and an orthotropic case recovered exactly (PASS). two_phase.py: the after-unfolding segment now uses the probe NPRs as tangents chained onto the fabric's unfolding end (secant NPR continuous at the join; tangent columns kept); without probes it falls back and SAYS the values are not valid; test_two_phase extended (PASS). CANCELLED bx-smoke8-jersey-24bar (-1220072618-k, superseded: no probes); PUSHED bx-probe1-jersey-24bar (-1220090943-k: CRASHED at start, --probe clashed with the uniaxial --probe flag; renamed --biax-probe; my anchor-save edit had also commented out the Lc / D definitions - found by a static undefined-name check; REPUSHED as bx-probe2-jersey-24bar, -1220091315-k, CPU, 10 h). PASS criterion (pre-registered): jersey force NPR nu_xy (course pull) > 0 and within Singal 0.42 +-0.15 after unfolding; a negative jersey NPR falsifies the probe set-up.
- S8 20 Dec 09:40 JUDGED pb-t-random-12-course-nt (-1220053947-k, CPU, 13 700 s, TORN at grip 3.25, 45 breaks; first production pull with the S8 clip-jaw levelling: 26 clips, stages 1-3 clean, stage 4 -> 9.6 % undone (stop at resistance), spread 3.12 -> 2.60 mm). nu COURSE preconditioned 0.507 / Singal protocol 0.163 / centre-line 0.488 (no benchmark for random; with turns 0.178 / 0.463). Strength: first break 22.4 N = 16.2 N/cm at grip 3.01 at the FAR JAW (gauge 0.95-0.99); FIRST IN-GAUGE break grip 3.23, course 3, gauge 0.15, 30.8 N pre-cut = 22.2 N/cm; peak 29.2 N = 21.1 N/cm. Deliverables (t-random-12/deliverables) and docs/BREAK_FORCE regenerated. Freed slot -> pb-t-rib-24-course-nt (size-test pull).
- S8 20 Dec 10:10 JUDGED t-jersey-24-pn (the Ne 10 / CPI 22 / WPI 16 jersey reference, 24 x 24 no bars; CPU, -1219214524-k, 6000 rounds = cap, 42 200 s): E 33.105, last 500 rounds -0.0013 (relative 8e-8 per round: STALLED = converged; largest move 0.044 R); shell guide stopped at 0.20 (7 % guard, as noted 05:00 S7). SURFACE A/L^2 0.0495 (w 1.607, c 1.134), plan c 0.584: the piece is ROLLED along the courses (plan/surface 0.43). Rib 24 / jersey 24 = 0.0240 / 0.0495 = 0.485 vs Singal 0.55 +-0.10 -> IN. PUSHED its force-probe biaxial bx-probe-jersey-24 (CPU, 12 h, --max-strain 0.6, --biax-probe 0.005) in parallel with bx-probe2 (bar jersey) to save a day; if probe2 shows a defect this one is cancelled.
- S8 20 Dec 10:15 Unfolding Test on t-jersey-24-pn: eps x 0.055 (below the 0.07 floor), y 0.093 FLAGGED CURL (the roll along the courses is counted as a wale "fold"): nu_y -0.59, nu_area -0.63 for a plain jersey = a ROLL artefact, not auxeticity. Caveat for K: the geometric unfolding test cannot tell a roll from a fold when the roll is large (curl flag is shown); the force-probe NPR is the arbiter.
- S8 20 Dec 10:45 KAGGLE UPLOADS BLOCKED since ~09:30: three pushes (pb-t-rib-24-course-nt twice, bx-probe-jersey-24 once) timed out in `kaggle datasets create` (1800 s each); no dataset was created after 09:13 (checked: no orphans); the CLI answers other calls in 2 s. Retrying bx-probe-jersey-24 first. FETCHED t-jersey-24-anasin-pn (jersey reference at the Anas inputs Ne 36.91 / TPI 18; CPU, 12 h cap at outer round 4365): E 3.28665, last 365 rounds -0.0025 (relative 2e-6 per round > 1e-6: NOT stalled), no relaxed state written: NOT judged. Continuation folder t-jersey-24-anasin-pn-c PREPARED (phase final, note added); push after the upload problem clears.
- S8 20 Dec 11:00 K (10:50): "all fabrics that curl are NPR in a way, but how much work it takes to remove that NPR is the thing; the average or some other formula should match the overall average Poisson's ratio and give the textbook results." ADOPTED, PRE-REGISTERED BEFORE ANY RESULT: WORK-WEIGHTED MEAN NPR nu_W = (integral of nu dW) / (work spanned), from the relaxed state to the first yarn break (fold_poisson.work_average; trapezoids, gaps skipped). Biaxial runs: over the FORCE-probe NPRs (biaxial_summary.json nu_work_average, pnu_xy / pnu_yx / pnu_area); two_phase: over the combined curve (two_phase.json nu_work_average + unfolding_work_share). Criteria (not tuned afterwards): jersey nu_W within Singal 0.42 +-0.15; Anas negative (Anas Fig. 14 -0.20 at 10 %). Rationale: unrolling a curl is bending-dominated (low force, little work), the locked phase is stretching-dominated (Ding et al. 2023), so a work weighting counts each phase by what it costs. Tests: test_fold_poisson (work_average), test_two_phase PASS.
- S8 20 Dec 11:20 UPLOAD BLOCK SOLVED: every push carried a 61 MB code.tar, 60 MB of it the gitignored local build output scripts/run_knit/ (fab_tube.obj 36 MB, fab_axis.csv 24 MB; never read on Kaggle); on a slower uplink 72 MB no longer fit the 1800 s create timeout. yarn_kaggle.py now skips /run_knit in code.tar (dataset 12 MB; the first push after the fix went through in seconds). PUSHED bx-probe-jersey-24 (-1220110649-k, CPU, 12 h; NOTE: no nu_work_average in its summary? - it was pushed AFTER the 11:00 change, so it has it), pb-t-rib-24-course-nt (-1220111500-k, CPU, 12 h, size-test pull), t-jersey-24-anasin-pn-c (-1220112450-k, CPU, 8 h, --fold --resume).
- S8 20 Dec 11:30 K (11:05): "all fabrics are actually NPR if they curl, but are documented otherwise because until now they were not simulated this way to use the curl; tests had to remove the curl, so we are truly novel." CHECK (2 web searches, auxetic-research rule): SUPPORTED IN PART. (1) The literature treats curl as a measurement ERROR and removes it: auxetic knits tested between acrylic plates (arXiv 2607.07713), curl in the tester "undermines" PR accuracy (Tiritoglu et al. 2021), Singal discards the first loading (SI p. 17). (2) The NPR of weft-knit auxetics itself comes from organised loop curl (Luan et al. 2023 p. 2). (3) No source found that treats a plain jersey's edge unrolling as auxetic or weights it by work: the work-weighted NPR over the curl + locked phases appears NEW (not proven novel by 2 searches). CAVEAT to keep in the write-up: edge curl is a SPECIMEN effect (it lives at the free edges), so its share of the work-weighted NPR falls as the piece grows (perimeter / area); the size of the specimen must be stated with every number, and the textbook value is the large-piece limit.
- S8 20 Dec 12:00 WEB UI: the Biaxial Test block of the fabric details now shows the FORCE NPRs (work-weighted mean to the first break, and the last row's tangent values) and labels the pull's strain ratios as "not an NPR when all four sides are pulled"; /state carries nu_work_average, level_stop, pnu_*. FIXED a test failure from my S8 21:50 two_phase rework: boundary() read r['s_mm'] / r['work_J'] / r['force_N'] directly (KeyError on an old-format curve) -> .get; the API test's fake jersey cache lacked meta.json (two_phase.cache copies it) -> fixture fixed. test_biaxial_api ALL OK, test_poisson_api, test_two_phase, test_biaxial, test_fold_poisson PASS.
- S8 20 Dec 12:40 K's THESIS (K 12:30; K: "take this claim as proven"): with knits and purls only (no tucks / misses), a purl IS a knit loop seen from the back: every knit / purl pattern of one setting (count, TPI, CPI, WPI, stiffness) is the SAME set of loops (same yarn per loop, same interlooping), only their face differs. Every loop curls; in single jersey all curls point one way, so the curl shows only at the edges (roll); in a knit / purl pattern the curls alternate and show THROUGHOUT the fabric as folds: the folds ARE the curl. Remove the curl and all patterns of a setting are the same fabric: the after-unfolding (locked) phase is common to the setting (one large cached jersey per setting), and a pattern's unfolding is the same loops uncurling (same force per loop as the jersey, its own distance). CONSEQUENCES ADOPTED: (1) a jersey's edge roll is its unfolding phase, NOT an artefact (the 10:15 "roll artefact" wording is withdrawn); roll and fold both count. (2) Size: the pattern's curl lives in every repeat and the Unfolding Test measures per repeat (size-independent); the jersey reference is large. (3) The work-weighted NPR formula (weighting / end point) MAY BE CALIBRATED once, on the jersey reference against Singal 0.42 (K's explicit decision, overriding CLAUDE.md's no-tuning default for this formula only); rib / garter / seed then are PREDICTIONS checked against Singal T12 and reported as such. (4) The non-jersey biaxial run becomes a demonstration figure, not a gate. (5) Sensitivity of the jersey result to probe size and clip depth to be reported. (6) The write-up states the thesis with its supporting argument (purl = back of a knit loop: textbook source to add).
- S8 20 Dec 12:20 JUDGED bx-probe-jersey-24 (force-probe biaxial on t-jersey-24-pn, relaxed start; -1220110649-k, 3100 s): FAILED. The relaxed 24 x 24 jersey's edges are ~10 mm ROLLS (clip height spread 10.3 mm); levelling stopped at stage 2 (6.3 %); step 1 (0.50 mm) -> bottom side 2.9 kN, 7 breaks; every probe refused (a yarn passed 7 % in the probe: the state was already near break); TORN at 1.16 mm. Cause (same as smokes 5-7): the clips hold the roll CORE and pull it out through the roll's own wraps; nothing in the model unrolls the edge first. A lab operator unrolls the edge by hand, then clips. NEW --biax-start built: the piece starts FLAT AS KNITTED (material positions Pb), clips fixed there, the interior relaxes around them, no levelling (already flat); then the pull with force probes. By K's thesis (12:40) the jersey's edge roll is its unfolding phase; this test supplies what follows it (loop straightening, then the locked phase). The relaxed jersey's surface spacing (w 1.607, c 1.134 mm) is close to the built one (1.588, 1.155), so the flat start barely changes the interior. CANCELLED bx-probe2-jersey-24bar (-1220091315-k; same rolled start, superseded). PUSHED bx-flat-jersey-24 (-1220121217-k, --biax-probe 0.005) and bx-flat-jersey-24-p2 (-1220121658-k, --biax-probe 0.0025: the probe-size SENSITIVITY check), both CPU 12 h, --step 0.02, --max-strain 0.6.
- S8 20 Dec 12:35 JUDGED t-anas-24-w-pn-c (Anas zigzag TRANSPOSED = TM lines along the wales, K 18:45; continuation -1220070629-k, ran to outer round 6000): E 3.47069 (3.48164 at the resume; -0.0057 between rounds 5230 and 5730, then flat): near the stall rule, NOT strictly stalled (a late rearrangement) - accepted as relaxed for the pulls, flagged. SURFACE A/L^2 0.0450 (w 0.995, c 0.679); PLAN w 0.165, c 0.511 (A/L^2 0.0056): the courses are pleated / rolled to a quarter of their surface length. Unfolding Test: eps x 2.886 (folded 3.66 mm vs as-knit 16.05 mm per line), y 0.414, area 3.614; CURL flagged on both axes; nu_x -0.143, nu_area -0.065 (nu_y -6.98: the x-unfolding dwarfs the y one). SIGN NEGATIVE, as Anas (Fig. 14: -0.20 at 10 %); the un-transposed Anas 24 gave +0.21 (pre-reg falsified) - K's transposition (TM along the wales, Miura-ori) turns the sign. Caveat: the x fold is deeper than Anas's photographs suggest (plan 23 % of surface): the curl flag is on. PUSHED its course pull pb-t-anas-24-w-course-nt (-1220123055-k, CPU, 12 h, production pull --no-turns).
- S8 20 Dec 13:05 JUDGED t-jersey-24-anasin-pn-c (jersey reference at the Anas inputs Ne 36.91 / TPI 18; continuation -1220112450-k): STALLED at outer round 5290 (E 3.28512, flat over the last 300 rounds) = converged. SURFACE A/L^2 0.0583 (w 1.156, c 0.750); plan 0.0339 (rolled). Anas 24 transposed / this jersey = 0.0450 / 0.0583 = 0.77. PUSHED its flat-start force-probe biaxial bx-flat-jersey-24-anasin (CPU, 12 h, --biax-start built --biax-probe 0.005): the after-unfolding reference of the Anas setting.
- S8 20 Dec 13:30 K (13:15): "every fabric has the edge-curl removal and fold removal phase, so a small auxetic phase exists in all fabrics including rib and jersey - logical, supports the thesis; how do we find the OVERALL auxeticity, what formula?" FORMULA (fold_poisson.auxeticity; two_phase.json overall_auxeticity, biaxial_summary.json overall_auxeticity): OVERALL AUXETICITY nu_bar = (1 / W_b) integral_0^W_b nu_t dW, nu_t = the TANGENT NPR (response to each extra bit of work), W_b = work at the first yarn break; plus AUXETIC WORK SHARE = fraction of W_b spent while nu_t < 0, and AUXETIC STRENGTH = (1 / W_b) integral min(nu_t, 0) dW. Unfolding phase: at constant force (K) work grows with strain, so the work mean of the tangent over the unfolding equals its end secant value EXACTLY whatever the curve's shape -> a block nu_end x W_unf; locked phase: the jersey's probe tangents x their work steps. CHANGED: two_phase averaged the plotted SECANT curve (history counted twice) -> now the tangent, consistent with the biaxial summary. Why work, not strain: the curl / fold phase has large strain at low force; a strain weighting (= the end-to-end secant) over-counts it, the work counts each phase by the energy the fabric absorbs. Calibration (K 12:30): end point and integrand fixed once on the jersey vs Singal 0.42. Tests: test_fold_poisson (step, zero crossing), test_two_phase (nu_end W_unf + 0.4 (W_b - W_unf)) / W_b, test_biaxial_api ALL OK. The three flat-start runs on Kaggle were pushed before this change: their overall auxeticity is computed locally from biaxial_curve.csv.
- S8 20 Dec 13:50 K: DEADLINE EXTENDED for the new (biaxial) logic: the final session ends 25 Dec 2026 18:00 = 13 SESSIONS IN TOTAL (S8 ends 20 Dec 18:00; S9-S13 one per day, each ending 18:00 on 21-25 Dec). THE GOAL deliverable 4 now also covers the biaxial NPR (two-phase work-NPR graph, overall auxeticity). Updated: CLAUDE.md (goal, deadline, sessions), docs/PLAN_7DAY.md header, the session-handover and project-completion skills, memory. FORMULA DERIVATION (K 13:45 "how did you get that formula"): any overall NPR = integral of nu x weight / integral of weight; strain weight -> the end-to-end secant (textbook); WORK weight -> each phase counted by the energy it absorbs (K's requirement); integrand = TANGENT (a secant already averages its history); at constant force dW = F ds, so integral nu_t dW / W = integral nu_t d eps_x / eps_x = -eps_y,end / eps_x,end = nu_secant: THE TEXTBOOK SECANT IS THE CONSTANT-FORCE SPECIAL CASE of the work-weighted measure; they differ only because the force is low while curls / folds open and high once the loops lock. Pieces sourced / standard (tangent vs secant, W = integral F ds, probe constants: MSAJ/M-02); the combination is ours (no published source found).
- S8 20 Dec 15:30 K (15:20): "unfolding takes place on x and y, but one axis unfolds earlier: it is already in the after-unfolding phase while the other is still unfolding; find a fix." CAUSE (code): the biaxial pull was DISPLACEMENT-driven, every side moved the same distance per step, so an axis whose folds / roll open over a shorter distance was then stretched in its locked phase while the other still unfolded (its force built up on one axis only); the phase flag waited for both, and two_phase charged the whole perimeter with the LONGER axis's traverse. FIX (sourced: biaxial testing runs at set warp / weft LOAD RATIOS, MSAJ/M-02 via Uhlemann et al. 2011): EQUAL-TENSION DRIVE, load ratio 1:1 (stretch_test --biax-control tension, now the default; tension_split): each step the side moves (hx, hy) are chosen from the latest probe stiffness so that the edge tensions (side force / side width, N/mm) of x and y are equal after the step, the larger move = the step. An axis that has finished unfolding is stiff, so at the low unfolding tension it barely moves and WAITS; both axes enter the locked phase together, as in a load-controlled tester. Work = sum over the axes of the conjugate force x its own move. Rows now carry s_x_mm / s_y_mm, tension_x / y_N_mm, phase_x / phase_y, drive. two_phase.py: (a) unfolding work PER AXIS = edge tension x (y size x x elongation + x size x y elongation), each axis over its own distance (was: whole perimeter x the longer traverse); the jersey's edge tension from its own per-axis moves; (b) axis_lock: the knee of each jersey axis's edge force against its own move, as work; > 10 % of the unfolding work apart (UNSOURCED reporting threshold) -> warning (displacement run -> rerun with tension). Within the unfolding the two axes share one progress variable (K's thesis: one set of loops uncurling, seen along two axes), so they end together by construction. Tests: test_biaxial (tension_split: balance after the step, locked axis waits, infeasible step holds the tenser axis, no stiffness -> equal moves), test_two_phase (per-axis work, axis-lock knees 2 vs 6 mm flagged, equal knees not), test_fold_poisson, test_biaxial_api ALL OK. KAGGLE: CANCELLED bx-flat-jersey-24-p2 (-1220121658-k, Claude-started; probe-size sensitivity of the displacement drive = the path being replaced); PUSHED bx-tension-jersey-24 (auxetic-yarn-1220152833-k, CPU, 12 h): the Ne 10 / CPI 22 / WPI 16 cache jersey (t-jersey-24-pn, flat start, probe 0.005) with the equal-tension drive. bx-flat-jersey-24 (displacement) keeps running as the A/B: if its axes lock apart and the tension run's do not, the fix is shown; the cache uses the tension run. Pre-registration for the tension run = the jersey criteria of THESIS.md 4 plus axis_lock lag < 10 %. (Commit c26713e says 'K 16:00': the request came at 15:20.)
- S8 20 Dec 16:00 JUDGED bx-tension-jersey-24 (-1220152833-k, CPU, 985 s): the EQUAL-TENSION DRIVE WORKED as designed: step 0 (flat start) edge tensions x 0.0154 / y 0.0232 N/mm -> step 1 moved x only (0.333 mm, y 0) -> x 0.0423 / y 0.0343 N/mm (the linear prediction overshot: the jersey stiffens). But step 1 cut 8 yarn segments, ALL at the four CORNERS (courses 0-1 and 22, 1-2 stitches from the course ends, where the bottom / top clips meet the side clips; largest yarn strain after the cuts 1.5 %), and the run was declared TORN at once by a TEAR-RULE BUG: the flat start carries a NEGATIVE total force (-1.67 N at step 0, -0.66 N at step 1: the fan-direction side forces of left / right are negative), so 'force < 5 % of the peak' held with a negative peak. Not a tear: the load was rising. FIX (c.f. commit): the rule needs a positive peak; under the equal-tension drive it watches the edge tensions (t_x + t_y). Corner breaks: also check the displacement A/B (bx-flat-jersey-24, same x moves at step 1) when it lands; if both break at the corners it is the clip layout (fan directions: a corner clip moves 0.707 of a side-centre clip), not the drive; report as clip (jaw) breaks (ASTM D5034-21 discards them). RE-PUSHED fresh: bx-tension-jersey-24b (auxetic-yarn-1220155503-k, CPU, 12 h, same args).
- S9 20 Dec 18:07 SESSION 9 START (ends 21 Dec 18:00; wind-up reminder 21 Dec 17:07). 5 CPU jobs running (CLAUDE.md STATE). Setting keys checked: rib 24 / garter / seed / random = ne10_tpi10.12_cpi22_wpi16 = bx-tension-jersey-24b and bx-flat-jersey-24; Anas t-anas-24-w-pn-c = ne36.91_tpi18_cpi34_wpi19 = bx-flat-jersey-24-anasin. fold_poisson.json already present for all five patterns. The bx runs write biaxial_summary.json (only overall_auxeticity is missing) -> two_phase.py --cache works; nu_bar computed from biaxial_curve.csv.
- S9 20 Dec 18:30 DELIVERABLES REGENERATED (deliverables.py, all finished pulls per relaxed folder; pulls matched to relaxations by relaxed_axis.csv md5, since fold_source.json source_run is the Kaggle path) for t-garter-12-pn, t-anas-24-bar-pn, t-jersey-12-pn, t-jersey-12-bar-pn, t-jersey-24-bar-pn, t-liu-24-pn-c, t-random-12, t-rib-12-pn, t-seed-12-pn; RESULTS_SUMMARY.csv refreshed (76 runs). break_force.csv now lists pb-* pulls only (the old pa-* rows were dropped; pa-* folders unchanged). Missing report files (stretch_report not run): pb-t-jersey-12-bar-course-c, pb-t-rib-12-course. FOUND: pb-t-seed-12-course-nt was prepared S7 but NEVER PUSHED; the seed course 0.42 in CLAUDE.md is the TURNED pull pb-t-seed-12-course -> queued for the next free CPU slot.
- S9 20 Dec 19:10 WRITE-UP FIRST DRAFT docs/WRITEUP.md (517 lines: intro, background + K's thesis, method, benchmarks, uniaxial results, biaxial PLACEHOLDER, limits, references; ~25 UNSOURCED marks listed in it). Contradictions it found, resolved: (1) the CLAUDE.md JUDGED nu columns are mixed (several rows give Singal / centre-line, not preconditioned); the write-up takes all three columns from BREAK_FORCE + REPORT_NOTES (jersey 24 course preconditioned 0.403 IN). (2) Production relaxations use --edges TURNS (fold_source.json of t-jersey-24-pn, t-rib-24-pn, t-anas-24-w-pn-c; S8 19:00 correction); the CLAUDE.md push command said knitted -> fixed. (3) PRE-REGISTERED (before the cache lands): overall auxeticity is judged PER AXIS - nu_bar_x vs Singal T12 course (0.420 / 0.561 / 0.205 / 0.435), nu_bar_y vs wale (0.412 / 0.177 / 0.289 / 0.165), nu_bar_area no benchmark (THESIS.md sec. 4 updated). (4) The +-0.15 band has no recorded source (T12's own SDs are 0.003-0.02): it is the project's acceptance band, stated as such. (5) PARAMETER_TABLE stale rows (E 1122 -> 1762 MPa, page default count, ref_scale 0.4 -> 0 production) -> to fix. (6) BREAK_FORCE still lists the VOID un-transposed Anas row pb-t-anas-24-bar-course (kept in the file, excluded from the write-up).
- S9 20 Dec 19:00 GHOST G REVIEW ADOPTED (D:\suggestions\2026-12-20_thesis-review, changes.patch applied; 7 tests PASS: test_biaxial, test_two_phase, test_two_phase_tare, test_work_nu, test_fold_poisson, test_stretch_singal, test_stretch_report; every option opt-in). A1 CORNER BUG VERIFIED here (ghost corner_check, static clip layout, no simulation): t-jersey-24-pn and t-jersey-24-anasin-pn-c, clip_groups as pushed = 6 segments joining clips of two sides + 4 one-free-vertex bridges; --clip-corner 2 = 0 + 0 (98 -> 82 clips). Same layout as bx-tension-jersey-24 (8 corner breaks at step 1, S8 16:00) -> 24b would give an artefact first break at step 1.
  CANCELLED (Claude-started, K's standing permission; reason = corner bug, all same clip layout): bx-tension-jersey-24b (-1220155503-k), bx-flat-jersey-24 (-1220121217-k; the displacement A/B, moot: the S8 step-1 tear was the corners), bx-flat-jersey-24-anasin (-1220125804-k).
  PUSHED 19:06-19:07 (CPU, --hours 12): bx-cc-jersey-24 (-1220190600-k; THE CACHE JERSEY Ne 10 / CPI 22 / WPI 16, relaxed_axis = t-jersey-24-pn) and bx-cc-jersey-24-anasin (-1220190645-k; = t-jersey-24-anasin-pn-c), production biaxial args + --clip-corner 2 --biax-probe-reset (A4: friction anchors restored before every probe solve, so -h does not start from the +h slip; ghost: anchors carried shift nu 5-18 %; a measurement fix, mu 0.5 kept). pb-t-seed-12-course-nt (-1220190727-k; its 19 Dec push had FAILED, never retried) with the final course args.
  A6 UNIAXIAL OVERALL AUXETICITY (stretch_report.work_nu = -int F d eps_T / int F d eps_L on the preconditioned strains; pre | to first break | without the last 10 % of work | to the 30 N cap): jersey 12 bar course -nt -0.024 | -0.50 | -0.56 | -0.70; jersey 24 bar course 0.403 | 0.335 | 0.359 | 0.335; jersey wale -nt 0.437 | 0.217 | 0.273 | 0.370; garter course -nt 0.355 | 0.250 | 0.258 | 0.320; garter wale -nt 0.133 | 0.193 | 0.176 | 0.627; rib course -c 0.031 | -0.339 | -0.354 | -0.339; rib wale -nt 0.368 | 0.230 | 0.346 | 0.409; seed course (turns) 0.341 | -0.524 | -0.572 | 0.416; seed wale -nt 0.255 | 0.530 | 0.510 | 0.482; random course -nt 0.507 | 0.260 | 0.291 | 0.400; random wale (turns) 0.144 | 0.244 | 0.202 | 0.249; Liu course -c 0.443 | 0.482 | 0.515 | 0.482. The work-weighted value depends strongly on the end point (seed course flips sign); report it with its end point beside the Singal fit.
  RISKS RECORDED, NOT ADOPTED (they bear on K's thesis, which is not re-argued; for K and the write-up limitations): B1 machine-knit rib / seed carry +41-46 % yarn per stitch (Singal SI Table 3) and the model's builds +13 / +22 % (bridge through the thickness) vs thesis 2 "same yarn per loop" (holds for hand knitting, Singal SI Table 2); C1 a local 12 x 12 rib vs jersey biaxial (ghost RUN D) did not show a common locked phase; C2 local end-to-end two_phase (12 x 12, uncalibrated) RMS 0.365 vs Singal, course-wale sign order 1 / 4; A5 unfolding work by energy (dE flat - relaxed: jersey 5.0, garter 4.4, seed 11.7, rib 12.2 N mm at 12 x 12) contradicts "same unfolding force per loop as the jersey" for rib and seed. Null model: constant nu 0.30 scores 7 / 8 inside +-0.15 -> report RMS / r / signs as well as the IN count. TO ADOPT when judging: two_phase.tare (A2, zeroed dynamometer, Singal SI p. 17); the ASTM jaw-break rule for biaxial first breaks at the clip rows (A3).
- S9 20 Dec 19:20 K: "I think we wasted a day doing this thesis. Record this, but do not use it anymore." -> THE CURL THESIS AND THE BIAXIAL TWO-PHASE / OVERALL-AUXETICITY DELIVERABLE ARE SHELVED (docs/THESIS.md kept as a record with a SHELVED header; CLAUDE.md goal item 4 = uniaxial NPR graphs only). Why it did not pay (for the record): S8 spent the day on the thesis method; every biaxial run carried the clip-corner bug (artefact breaks at step 1); the ghost's local tests found its central claims at risk (yarn per stitch differs by pattern in machine knitting, no common locked phase at 12 x 12, unfolding work differs 2.4 x, end-to-end RMS 0.365 vs Singal); and the work-weighted overall auxeticity flips sign with its end point on the project's own pulls. CANCELLED (no longer needed): bx-cc-jersey-24 (-1220190600-k) and bx-cc-jersey-24-anasin (-1220190645-k). KEPT from the S9 patch: --clip-corner / --biax-probe-reset (opt-in, unused now), stretch_report.work_nu (an extra column, not a benchmark). PUSHED 19:18-19:19 in the freed slots: pb-t-anas-24-w-wale-nt (-1220191837-k) and pb-t-random-12-wale-nt (-1220191909-k), final wale args + --no-turns --step 0.02.
- S9 20 Dec 19:40 K (19:30): shelved the thesis because of the +41-46 % machine-knit yarn per stitch (Singal SI Table 3) - Claude should have caught it on 20 Dec from a source already in SOURCES.md (lesson: check every new claim against the held sources before building on it). K: "4 sessions left; we need UNIAXIAL AND BIAXIAL NPR no matter what (biaxial: nu_x, nu_y, nu_area)". DECISIONS: (1) the Unfolding Test (fold_poisson.py) is SHELVED AS AN NPR MEASURE (a strain ratio of two shrinkages: any fabric that shrinks on both axes reads auxetic; ill-conditioned, ghost G sec. 3(4)); kept only as a fold-depth descriptor. (2) BIAXIAL = each pattern's OWN biaxial clip run (no jersey cache), NPR from the force probes (probe_constants: nu_xy = Q21/Q22, nu_yx = Q12/Q11, nu_area = 1 - (E_x + E_y)/(2B), orthotropic plate constants) at every step to the first break; EQUAL-DISPLACEMENT drive (equibiaxial strain; the equal-tension drive did not balance at 12 x 12, ghost G: x 6.5 % / y 0.2 % at step 3) + --clip-corner 2 + --biax-probe-reset; tare and the jaw (clip-row) break rule applied in the report. Ghost RUN C (local, 12 x 12 jersey, same physics): first break at step 6 in 753 s -> cheap. Specimens: jersey / rib / garter / seed / random 12 x 12 (the uniaxial relaxations), Anas transposed and Liu 24 x 24.
  CANCELLED pb-t-random-12-wale-nt (-1220191909-k; lowest value, re-queue later) for the pilot. PUSHED bx-jersey-12 (-1220192501-k, CPU, 12 h cap; = t-jersey-12-pn): "--direction biaxial --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 0.6 --step 0.02 --fine-step 0.01 --biax-start built --biax-probe 0.005 --biax-control displacement --clip-corner 2 --biax-probe-reset". READY (same args, relaxed_axis identical to source): bx-rib-12, bx-garter-12, bx-seed-12, bx-random-12, bx-t-anas-24-w, bx-liu-24. Pre-registered for the pilot: clean steps to a first break (0 corner breaks at step 1), probes converge, nu_x / nu_y / nu_area finite at >= 3 steps before the first break.
  UNIAXIAL NPR SCORE (Singal's own estimator = preconditioned least-squares fit, 8 Singal cells; jersey course from the 24 bar piece): RMS 0.111, r 0.71, IN 6 / 8; constant-nu baseline (0.333) RMS 0.136, IN 5 / 8; Singal's own simulation RMS 0.073 (T12 p. 43). Course - wale order: garter, rib, seed SAME sign as Singal; jersey opposite but Singal's gap is 0.008 (equal within their SD). Largest misses: garter course -0.206, rib course -0.174 (both low).
- S9 20 Dec 20:30 CORRECTION (mine, K pointed it out): our builder DOES compute yarn per stitch per loop from its neighbours - build_knit.py = Wadekar et al. 2020 8 unit cells, each half-stitch cell chosen by the left / right neighbour type (build_knit.py:216-221), sourced; the relaxation then migrates yarn between neighbouring loops (deliverable 2). Measured (12 x 12, Ne 10 / CPI 22 / WPI 16, mm per stitch built / relaxed): jersey 6.13 / 6.07, garter 6.04 / 5.98, rib 6.95 / 6.86 (+13 %), seed 7.41 / 7.29 (+21 %), random 6.51 / 6.43. Singal's +41-46 % (SI Table 3) is at one MACHINE setting with each fabric relaxing to its OWN density (area per stitch jersey 7.49, rib 8.81, seed 11.81 mm^2, SI Table 5); our patterns are all built at ONE CPI / WPI, so the gap is the density input, not the builder. Withdrawn: my 20:10 statement "our builder underestimates per-pattern yarn length". Open (inference, untested): part of the garter / rib course misses may come from simulating every pattern at one CPI / WPI (Singal gives only the product CPI x WPI per pattern, not the split). loop_grade.py (opt-in, UNSOURCED, conserves each section's total) is off in production.
  SINGAL CODE (MIT, github.com/sabetta/stitch-by-stitch; cloned to the scratchpad, read only): fabric_simulations/ (periodic one-stitch cell, Bezier elastica + core-shell contact, scipy SLSQP, stitch_length and core_radius as inputs, transverse cell size free; stress from dE/d(cell size)); data/uniaxial_experiments/experimentData/*.h5 = RAW cotton runs (force + tracked pins per frame, 4 patterns x 2 directions, 5-6 videos each) -> full experimental NPR curves for the uniaxial benchmark; data/Yarn_compression (xls), Yarn_bending.
- S9 20 Dec 20:50 SINGAL FULL-CURVE BENCHMARKS (scripts/tools/singal_benchmarks.py on the raw .h5 runs of github.com/sabetta/stitch-by-stitch; runs 2..n, run 1 = initialisation discarded; clamp-mark axial strain, left / right pins transverse): run-wise linear-fit nu reproduces Supp. T12 within 0.04 (course / wale: stockinette 0.438 / 0.421 vs 0.420 / 0.412; garter 0.597 / 0.213 vs 0.561 / 0.177; rib 0.195 / 0.250 vs 0.205 / 0.289; seed 0.456 / 0.204 vs 0.435 / 0.165). Written: data/benchmarks/singal2024_cotton_<pattern>_<course|wale>.csv (eps_long, secant nu, force_N, nu_sd per 0.02 bin; protocol grip_marks). The experimental secant nu is NOT constant: it rises from ~0.1-0.2 at small strain (garter wale crosses zero at 0.07).
  FIRST FULL-CURVE SCORE (stretch_report --benchmark, model drawn with the grip_marks protocol, RMS of secant nu over the paper's strain range): rib course 0.111, garter wale 0.135, seed wale 0.202, seed course (turns) 0.293, rib wale 0.333, garter course 0.421, jersey course (24 bar) 0.446, jersey wale 0.497. NOT YET A VERDICT: the model's grip strain includes the take-up of the rolled / folded piece (our pulls run to grip strain 1-7, Singal's to 0.2-1.9), so the strain origins differ; next: match the strain origin (zero at the first load, as Singal's preconditioned runs) before judging the curves.
- S9 20 Dec 21:10 FULL-CURVE SCORE ON MATCHED STRAINS (stretch_report: new protocol 'singal' = the preconditioned clamp / waist strains, zero at the first load, the strains of singal_preconditioned; report_summary.json singal_curve {rms, bias, points, strain_range}; the Singal CSVs now carry '# protocol: singal'). RMS of secant nu over Singal's strain range / mean model - paper: rib course 0.072 / +0.064; seed wale 0.122 / -0.074; seed course (turns) 0.130 / -0.060; garter course 0.213 / -0.196; garter wale 0.231 / -0.215; rib wale 0.235 / +0.208; jersey course (24 bar) 0.294 / -0.269; jersey wale 0.451 / -0.429. Reading: the experimental secant nu is HIGH at small strain and falls (jersey wale 0.67 at 3 % -> 0.52 at 15 %); the model's width hardly moves at first and catches up, so the fitted SLOPES agree (jersey wale 0.437 vs 0.412) while the early secant curve does not. Biggest shape misses: jersey (both), garter (both low), rib wale (high). This is a model result, measured, not explained yet (candidates: no preconditioning cycle in the model, the 12 x 12 size vs 31 x 31, edge roll at the waist).
- S9 20 Dec 21:40 K (21:20): "maybe it narrows late because of the edge curl that has to come out first; others don't". CONFIRMED in our data: pb-t-jersey-12-wale-nt grip 0 -> 0.10: plan width change ~0 (-0.5 % to -0.07 %) while the piece's height range falls 4.84 -> 4.46 mm (12 x 12, ~19 mm wide: a strong edge roll) = the roll opening widens the piece as the pull narrows it; the width falls only after. Singal's counted runs start uncurled: after the discarded first run the fabric is "reset to their initial resting length and briefly stretched in their transverse direction", 5 min rest (SI p. 17). Our 'preconditioned' fit only RE-ZEROES the strains at the first load; it does not take the curl out.
  NEW (stretch_test --uni-start built, opt-in; tests test_stretch_singal / test_biaxial / test_stretch_report pass): the uniaxial piece is laid FLAT as knitted (curl out = Singal's transverse stretch), the jaws close on the flat ends, the step-0 settle with free sides lets the curl return as far as friction allows (= the 5 min rest); same code as the biaxial built start. PRE-REGISTERED A/B (next free CPU slots): pb-t-jersey-12-wale-flat and pb-t-garter-12-course-flat = the production final pulls + --uni-start built. Hypothesis SUPPORTED if, against singal2024_cotton_<cell>.csv on the singal protocol: full-curve RMS falls (jersey wale 0.451 -> < 0.30; garter course 0.213 -> lower) AND the early secant nu (eps 0.03-0.07) rises toward the paper's (jersey wale 0.64-0.67); NOT supported if the early curve is unchanged (then the curl is not the cause). Report the step-0 height range of both starts.
- S9 20 Dec 21:55 CURL vs FULL-CURVE ERROR (local, production pulls): step-0 height range / curve RMS / bias: jersey 24 bar course 11.1 mm on 38 mm (first load only at grip 2.91) / 0.294 / -0.27; jersey 12 wale 4.8 mm on 19 mm / 0.451 / -0.43; garter course 4.4 / 0.213 / -0.20; garter wale 3.5 / 0.231 / -0.22; rib course 3.5 / 0.072 / +0.06; seed course 2.9 / 0.130 / -0.06; seed wale 6.9 / 0.122 / -0.07; rib wale 2.1 / 0.235 / +0.21. The curled cells (jersey, garter) carry the large NEGATIVE bias = consistent with the curl-out A/B; rib wale (flat, bias +) is a separate cause (open). du Pasquier 2025 (biaxial benchmark): no code / data released (arXiv v3 has no availability statement; equibiaxial curves only as figures, Fig. 4 course; wale in an SI not linked) -> digitise Fig. 4 from the held PDF when the per-pattern biaxial runs exist.
- S9 20 Dec 21:05 K: "deadline is Christmas for code completion; perfection before then" -> CODE FREEZE 23 Dec 18:00 (end S11); S12 = final production runs on frozen code for every cell; S13 = tables, figures, write-up (PLAN_7DAY).
  RIB WALE (+0.21 bias) FROM SINGAL'S RAW DATA: their rib pulled along the wales starts AUXETIC: secant nu -0.40 (3 %), -0.32 (9 %), -0.11 (15 %), +0.02 (21 %), +0.15 (33 %), +0.18 (51 %); garter wale crosses zero at 7 %. The T12 single fit (0.289) hides it. Our rib wale narrows from the start (fold ratio across 0.76 -> 0.67: folds close). Singal's counted runs start from a fabric stretched across before the run (SI p. 17) = what --uni-start built emulates -> pb-t-rib-12-wale-flat added to the A/B (pre-registered: early secant nu at eps 0.03-0.09 turns negative or falls clearly below the relaxed start's, and full-curve RMS < 0.235).
- S9 20 Dec 21:10 CANCELLED pb-t-anas-24-w-wale-nt (-1220191837-k; least urgent, will be re-pulled with the final start) for the A/B; PUSHED pb-t-jersey-12-wale-flat (final wale args + --no-turns --step 0.02 --uni-start built). Queued A/B: pb-t-garter-12-course-flat, pb-t-rib-12-wale-flat; then bx-rib/garter/seed/random-12, bx-t-anas-24-w, bx-liu-24 after the pilot.
- S9 20 Dec 23:05 JUDGED pb-t-jersey-12-wale-flat (A/B, --uni-start built = Singal reset, curl out; same wale args otherwise): full-curve vs Singal raw stockinette wale (protocol singal, strain 0.03-0.21, 10 pts) RMS 0.050, bias +0.016 (relaxed start: RMS 0.451, bias -0.429) -> PRE-REGISTRATION (RMS < 0.30, early nu toward 0.64-0.67) SUPPORTED, by a factor of 9 in RMS. Fit nu 0.425 / preconditioned 0.432 / centre-line 0.470 (Singal T12 wale 0.412: IN). Step-0 height range 1.99 mm (relaxed start 4.8 mm). First break 82.7 N = 43.4 N/cm at grip 0.572, in gauge (0.15-0.28 of the gauge, course 3), torn 0.640. Meaning: the jersey wale miss was the protocol (we pulled the curled piece; Singal pulls a reset, curl-free piece), not the yarn physics. Waiting for garter course / rib wale A/B before switching production; PUSHED pb-t-garter-12-course-flat (-1220230003-k, 23:00) into the freed slot.
- S9 20 Dec 23:40 JUDGED pb-t-rib-24-course-nt (rib 24 x 24 size test; hit the 12 h cap at grip 3.55, Kaggle status "cancelled" = cap, not us): NO yarn break; force peaked 3.09 N at grip 3.4 then fell (loops slipping, not a break); first load only at grip 1.377 (rib unfolding taken up first). nu: Singal fit 0.133 (T12 rib course 0.205: IN), preconditioned 0.472 / centre-line 0.495 (OUT); full curve vs Singal raw rib course RMS 0.230, bias +0.224 (rib 12 bar: RMS 0.072). PRE-REGISTRATION (S8 19:15, rib course IN at 24 = size effect): NOT SUPPORTED on the full curve; 24 x 24 is worse than 12 and gives no force at break inside 12 h. Rib course stays at the 12 bar size. PUSHED pb-t-rib-12-wale-flat (-1220233530-k, 23:35; A/B 3 of 3).
- S9 21 Dec 00:40 pb-t-anas-24-w-course-nt (12 h cap at grip 13.9; status "cancelled" = cap): NOT A VALID ANAS TEST. Over Anas's whole range (grip 0-1.0) the force stays ~0.003-0.01 N and nu ~0 (|nu| < 0.006): the grips travel without loading the piece; first load (0.24 N) only at grip 11.8; no yarn break. The 0.129 RMS vs Anas Fig. 14 is zero vs Anas's small values, not agreement; the sign at 10 % is NOT tested (model ~0, Anas -0.20). Height range 6.67 mm at step 0 (deep folds). Cause OPEN (S10): gauge reference on a heavily shrunk transposed piece and/or slack take-up; candidates: --uni-start built (if the flat-start A/B holds), or the grip-width strain zeroed at first load as Anas's pre-tension. PUSHED pb-t-garter-12-wale-flat (-1221003912-k, 00:39; copy of the garter relaxed set, production wale args + --uni-start built) = production candidate if the A/B holds.
- S9 21 Dec 01:55 JUDGED pb-t-seed-12-course-nt (re-push of the failed 19 Dec seed course -nt): Singal fit nu 0.263 (T12 seed course 0.435: OUT by 0.02), preconditioned 0.421 (IN), centre-line 0.477; full curve vs Singal raw seed course RMS 0.133, bias -0.033 (29 pts, 0.05-0.61). First break 28.3 N = 20.4 N/cm in gauge (0.58-0.75, course 3-4), peak 21.4 N/cm, torn grip 2.89. Slack take-up to grip 0.49 before first load. PUSHED pb-t-seed-12-course-flat (-k, 01:55; relaxed set from bx-seed-12, course args + --no-turns --uni-start built) = production candidate.
- S9 21 Dec 02:00 JUDGED pb-t-rib-12-wale-flat (A/B 3, --uni-start built): EARLY AUXETIC START NOW APPEARS: run's own secant nu (zero at step 0, flat start) -0.62 at 1.8 %, -0.50 at 3.6 %, -0.20 at 5.9 %, -0.09 at 8.6 %, crossing zero ~10 %, 0.28 at 25 % (Singal raw rib wale: -0.40 at 3 %, -0.38 at 7 %, -0.17 at 13 %, crossing ~21 %); relaxed start had NO negative part (narrowed from the start). Scored protocol (preconditioned, zero at first load = grip 0.022): RMS 0.258, bias +0.230 (relaxed start 0.235 / +0.208): the RMS criterion FAILS; the negative part is too short (crosses at ~10 % not ~21 %) and the later nu is too high. Fit nu 0.466 / precond 0.484 (T12 rib wale 0.289: OUT). First break 64.9 N = 34.1 N/cm in gauge (0.70-0.96, courses 8-9), torn 0.89. PRE-REGISTRATION: PARTLY SUPPORTED (sign of the start right, size wrong). Rib wale positive bias stays an OPEN model gap (not curl).
- S9 21 Dec 02:05 PUSHED pb-t-jersey-12-bar-course-flat (-1221015347-k; relaxed set t-jersey-12-bar-pn, course args + --no-turns --uni-start built): the most curled course cell (relaxed-start 12 bar -nt OUT, rolled middle).
- S9 21 Dec 03:15 JUDGED pb-t-garter-12-wale-flat (--uni-start built): full curve vs Singal raw garter wale RMS 0.134, bias -0.087 (39 pts, 0.05-0.81) vs relaxed start 0.231 / -0.215 = IMPROVED (RMS -42 %). Fit nu 0.044 (T12 0.177: IN, at the edge), precond 0.072, centre-line 0.383. Run's own secant: -0.10 at 5.5 %, crossing ~17 % (Singal: -0.02 at 3 %, crossing ~7 %): early dip too deep / long. First break 76.3 N = 40.1 N/cm at gauge 0.04-0.27 (courses 2-3, near-clamp quarter but inside the gauge), torn 0.76. PUSHED pb-t-seed-12-wale-flat (-k, 03:15; bx-seed-12 relaxed set, wale args + --no-turns --step 0.02 --uni-start built).
- S9 21 Dec 03:35 JUDGED pb-t-garter-12-course-flat (A/B 2): full curve vs Singal raw garter course RMS 0.083, bias +0.010 (28 pts, 0.07-0.61) vs relaxed start 0.213 / -0.196 -> PRE-REGISTRATION (RMS < 0.213) SUPPORTED. Fit nu 0.224 (T12 0.561: OUT) - the fit runs to 11.6 N, which the model reaches only at strain 2.86; Singal's piece reaches 30 N at strain 0.61. FORCE GAP (shape-only comparison): model force at eps 0.4 / 0.6 = 0.40 / 0.62 N (x 31/12 = 1.0 / 1.6 N) vs Singal 4.3 / 24.6 N: the model course direction is far softer and jams near eps 1.5-2 instead of ~0.6. Not the same fabric (Singal: pearl cotton 3/2, their knit density; ours: Ne 10 defaults, CPI 22 / WPI 16), so force is not benchmarked; nu shape is. First break 30.3 N = 21.9 N/cm at gauge 0.33-0.42 (course 7), peak 41.1 N/cm, torn 2.52.
- S9 21 Dec 03:35 DECISION (pre-registered rule, S9 20 Dec): --uni-start built ADOPTED as the production uniaxial start. A/B: jersey wale 0.451 -> 0.050, garter course 0.213 -> 0.083, garter wale 0.231 -> 0.134 (extra), rib wale 0.235 -> 0.258 (auxetic start now present, too short). Basis is protocol, not tuning: Singal counts runs on a reset, curl-free piece (SI p. 17). sim_suite TO_BREAK = CLAUDE.md final pull + --no-turns --uni-start built (tests test_sim_suite / test_simulate_args / test_biaxial_api / test_stretch_view pass, project venv). Re-pulls with the flat start: running jersey 12 bar course, seed course, seed wale; PUSHED pb-t-rib-12-course-flat (-1221033012-k, 03:30); still to push: random course / wale, Liu 24 course, Anas 24 course.
- S9 21 Dec 04:30 JUDGED pb-t-jersey-12-bar-course-flat (production flat start): full curve vs Singal raw stockinette course RMS 0.174, bias +0.172 (27 pts, 0.07-0.59) vs relaxed start (24 bar) 0.294 / -0.269: RMS better, bias now POSITIVE (model narrows more than Singal on the course). Fit nu 0.272 (T12 0.420: IN at the edge), precond 0.296, centre-line 0.286. Step-0 height range 4.49 mm (flat start, settle with free sides lets it roll back partly). FIRST BREAK AT THE CLAMP (courses 0-1, gauge 0.007-0.05 / 0.96): 58.8 N = 42.4 N/cm is a JAW break, not a fabric strength; peak 52.3 N/cm, torn 2.47. PUSHED pb-t-random-12-course-flat (-k, 04:30; bx-random-12 relaxed set).
- S9 21 Dec 06:40 K DIRECTIVE (supersedes the 03:35 adoption): "Singal doesn't care about [curl] because the fabric he used didn't fold [K's reading; note: Singal's pieces do curl and are reset by a transverse stretch before counted runs, SI p. 17, so their counted values are AFTER-CURL values either way]; for us it is vital. We read from the BEGINNING [curled relaxed piece], not from flat only. The thesis still stands; only 'all fabrics are equal [= jersey] after unfolding' is removed: all fabrics are NPR until their curl is removed. When comparing to Singal compare only the values after the curl is removed, and tune them so the earlier stages are right too." + "use the same work-done idea: two phases, unfold and after unfold; only their similarity with single jersey was disproven." ACTIONS: sim_suite TO_BREAK back to the curled start (--no-turns kept; tests pass); CLAUDE.md command likewise; --uni-start built kept as the after-curl Singal reference. Two-phase split for uniaxial pulls being coded in stretch_report (boundary = energy crossover, Ding 2023, as two_phase.boundary; work-weighted NPR per phase + overall; Singal full-curve score re-zeroed at the boundary).
  CONNECTION (S9 data): the flat start helped the CURLING patterns (jersey, garter) but not rib (wale RMS 0.235 -> 0.258): the relaxed rib is LOWER (height 2.05 mm) than the flat-laid rib (2.80 mm, re-folds while loaded): rib's z-folds are its structure, not edge curl, so laying rib flat removes the structure, not curl. In the curled jersey wale pull the height never falls to the flat piece's (2.25 mm at the break vs ~1.2-1.4 flat): under wale tension jersey keeps its curl to the break, so its after-curl comparison needs the reset (flat) reference, as Singal did.
  TUNING NOTE: CLAUDE.md "never tune a default to hit a benchmark: fix the physics, source it" vs K's "tune them perfectly": done as ONE recorded calibration of a physical input on the after-curl values (K's explicit instruction, like the S8 one-time jersey calibration), not per-pattern; first step = compare like-for-like: Singal's fabric (pearl cotton 3/2, their stitch density) differs from our Ne 10 defaults (force 4-15x lower in our garter course at equal strain).
- S9 21 Dec 07:15 UNIAXIAL TWO-PHASE SPLIT coded (stretch_report: uniaxial_two_phase; boundary = energy crossover of two_phase.boundary, Ding 2023, stretching energy recomputed from the saved axes with the solver's Hooke term, EA 113.9 N; commit d8901d2; tests pass). RESULTS (boundary grip strain, phase 1 / 2 / overall work-NPR from step 0, phase-1 work share): jersey wale -nt 0.615 (break 0.68): 0.371 / 0.192 / 0.211, 47 %; garter course -nt 1.70 (break 1.76): 0.213 / 0.983 / 0.192, 78 %; rib wale -nt 0.86 (break 0.96): 0.683 / -0.211 / 0.223, 37 %; jersey wale FLAT 0.507 (break 0.58): 0.769 / 0.847 / 0.546, 44 %.
  READING: the energy crossover sits just before the first break in every pull, the FLAT one included (no curl there, still 44 % of the work before it): it marks the bending -> stretching switch (loop jamming), i.e. K's "unfold" phase in the wide sense (folds + curl + loop take-up), not curl removal alone. CURL ITSELF (edge deviation from the interior plane, measure_curl.dev, in yarn radii R, top / bottom edge): garter course -nt 8.1 R at step 0, still 4-5 R at grip 1.7 (flat start: 1-2 R throughout); jersey wale -nt 1.0-1.3 R at step 0, 2-3 R near the break (edges roll more under wale tension); rib wale -nt 0.1-0.6 R throughout (rib does NOT curl). So in a pull from the curled piece the curl is NOT removed before the first break for jersey wale and garter course; phase 2 is a short lock-up stub (1-2 Singal points: after-unfolding score uninformative).
  CONSEQUENCE for K's rule "compare Singal only after the curl is removed": the curl-removed state is reached only by a reset, as Singal does (SI p. 17); our analog = the --uni-start built (flat) pull. So: PRODUCTION deliverable = curled-start pull with phase 1 / phase 2 / overall work-NPR; SINGAL COMPARISON AND CALIBRATION = the curl-free pull of the same relaxed fabric vs Singal's full curves: the flat start for curling patterns (jersey, garter, seed: edge curl > 1 R at step 0, UNSOURCED threshold), the relaxed start for rib (no curl). Current after-curl scores: jersey wale 0.050, garter course 0.083, garter wale 0.134, jersey course 0.174, rib wale (relaxed) 0.235, rib course (relaxed) 0.072; seed pending.
- S9 21 Dec 08:30 K (07:20, 07:40): "curl isn't just edge curl: structural change causing loop migration is caused by internal curl energy, so even rib curls" + "when work done (per distance) increases steeply you have moved to the next phase: removing folds and curls is easy, so the work stays small". IMPLEMENTED: boundary = the FORCE KNEE (= the work-rate knee; two_phase.knee, continuous two-segment fit of force vs traverse); energy crossover kept as cross-check. Singal's curves are split at THEIR OWN force knee the same way (paper_two_phase), and the after-curl comparison is per-phase WORK-WEIGHTED nu (the re-zeroed small-strain secant was noise: RMS 0.8-2.4 on 1-10 points; dropped). The flat-start data agree with K: laying rib / seed flat made them WORSE (rib course 0.072 -> 0.485, jaw break; seed wale 0.122 -> 0.345): flattening removes their internal curl, the mechanism itself.
  RESULTS (relaxed / curled start; model / Singal): knee strain | phase-1 work-nu | phase-2 work-nu
  jersey wale 0.75 / 0.13 | 0.358 / 0.485 | 0.428 / 0.349;  garter course 2.14 / 0.49 | 0.301 / 0.595 | 0.881 / 0.972;  garter wale 2.27 / 0.59 | 0.283 / 0.215 | 0.373 / 0.387;
  rib wale 1.14 / 0.41 | 0.526 / 0.286 | 0.525 / 0.201;  seed wale 1.32 / 0.45 | 0.471 / 0.210 | 1.824 / 0.306;  seed course 2.65 / 0.49 | 0.313 / 0.489 | -5.29 (degenerate: a near-break stub) / 0.525.
  READING: AFTER UNFOLDING the model matches Singal within 0.01-0.09 for jersey wale, garter course and garter wale; rib wale and seed wale are too high. THE BIG GAP IS PHASE 1 LENGTH: our knee strain is 3-6x Singal's (Singal's fabric locks at 0.13-0.59, ours at 0.75-2.65), at similar knee force (ours 7-11 N on 12 stitches, Singal 6-10 N on 31). Known cause candidate: our yarn is looser in its loops (built loop length / yarn diameter ~18 vs Singal's pearl cotton ~9-13, REPORT_NOTES l. ~1691): more yarn to straighten before the loops lock. This is the tuning target K asked for (phase 1 / earlier stages), and it needs Singal's FABRIC as input (their yarn diameter and stitch density), not our Ne 10 defaults: next = a Singal-inputs relaxation + pull (as the Anas-inputs run).
- S9 21 Dec 09:15 JUDGED (flat-start, for the record) pb-t-seed-12-wale-flat: full curve RMS 0.345 / bias +0.221 (relaxed 0.122 / -0.074): WORSE; fit 0.347; first break 64.4 N = 33.8 N/cm mid-gauge. pb-t-rib-12-course-flat: RMS 0.485 / +0.419 (relaxed 0.072): WORSE; first break 76.8 N = 55.4 N/cm AT THE JAW (course 0). Flattening rib / seed removes their internal curl (K 07:20).
- S9 21 Dec 09:15 SINGAL-FABRIC CALIBRATION RUNS PUSHED (K: tune the after-curl values so the earlier stages are right): Singal 2024 Supp. Table 3 p. 25: jersey yarn per stitch 12.28 mm, in-fabric yarn diameter 1.31 mm (L/d 9.4); ours at Ne 10 / CPI 22 / WPI 16: 6.13 mm / 0.364 mm (L/d 16.8) -> our loops carry ~1.8x more yarn per diameter = the long phase 1 (knee strain 3-6x Singal's). Inputs: Ne 1.102 (536 tex; Neckar free radius 0.655 mm = Singal's 1.31 mm caliper diameter at default twist 3.36 TPI, packing 0.262), CPI 9 / WPI 7.6 = the densest jersey the Wadekar builder accepts at this yarn (9.5 / 8 and Munden-based 10.3 / 8.7 fail to clear contacts), built yarn per stitch 17.95 mm (L/d 13.7: tighter than ours, still looser than Singal's 9.4; Singal's dissected length of a crimped yarn and a caliper diameter of a flattened yarn both bias their L/d low: open). t-jersey-12-singalin (-1221071213-k) and t-garter-12-singalin (-1221071236-k), production relaxation args with --ne 1.102. Then pull both from the CURLED start and compare knee strain / phase work-nu with Singal.
- S9 21 Dec 10:20 D:\suggestions CHECK-IN (K asked): NEW package 2026-12-21_adversarial-audit (ghost H, 32 findings, read-only copy). changes.patch applied cleanly to main 7ce5175 (made on b47e1cf; `git apply --check` clean); 17 tests ALL OK (test_cut_rule, test_singal_pattern, test_yarn_kaggle_code, test_api, test_force_api, test_clamp_flat, test_deliverables, test_stretch_report, test_stretch_singal, test_two_phase, test_sim_suite, test_stretch_view, test_runview, test_simulate_args, test_biaxial_api, test_yarn_kaggle_tile, test_kaggle_controller). ADOPTED (bug / reporting / opt-in only; physics defaults unchanged): A22 corotation skipped when the rest curvature is zero (exact, ghost A/B bit-identical, -19 % per round); A31 --cut-rule weakest (OPT-IN, default still 'all'); A20 peak includes at-break states; A25 / A31 / A14 caveat columns in break_force.csv; A29 fabric strain along the surface (crease no longer reads as -29 % compression); A21 web-UI overlays Singal's same-pattern curve; A08 relaxed CPI / WPI printed; A23 kaggle.json records the code commit, A26 pn refused on GPU; A33 meta.json fallback; A14 balanced-only fit; A36 / A37 reliability fields (phase2_points_under_cap, ill-conditioned flag, knee on the capped window, geometric curl marker); citations / PARAMETER_TABLE fixes (values unchanged); 3 stale tests fixed.
  ACCEPTED, CLAIM RETRACTED (A37, verified here on a copy of pb-t-jersey-12-wale-nt): S9 08:30 "after unfolding the model matches Singal within 0.01-0.09 (jersey wale, garter course, garter wale)" does NOT stand: only 1 of 10 model phase-2 points lies under Singal's scaled 30 N window; the phase-2 work-nu changes with the start (curled / flat 0.43 / 1.09, 0.37 / 1.91, 0.88 / 3.03, ghost copies). On the SAME force window the jersey-wale knee is 0.582 (curled) vs Singal 0.130: still ~4.5x, so the 'loose loops' (L/d) reading stands and is the calibration target. stretch_report's Singal two-phase line now prints the capped knee, the phase-2 points under the cap and the ill-conditioned flag. A36 accepted as wording: the energy crossover is Ding's bending -> stretching (jamming onset), not curl removal; K's boundary is the force (work-rate) knee anyway; curl removal is shown by the geometric curl marker (not flat before the break in curled pulls).
  NOT ADOPTED NOW (K decides; DECISIONS_FOR_K.md D1-D10): break strain 7 % vs sourced 4-5 % at alpha_e 3.2 (D1), tenacity band (D2), friction 0.5 vs Ute 0.18-0.22 (D3; ghost E3: mu 0.25 flips jersey-wale flat nu to -0.39), cut rule default (D4; recommend --cut-rule weakest for S12 final pulls: break sites become meaningful, first-break force unchanged), Munden check scope (D5), per-cell specimen size to Singal's aspect (D6 recipe), Anas orientation (D7), rest shape (D8), yield in relaxation (D9), contact ds (D10). Note: the 10:03 cron prompt said the curl thesis stays shelved; K's newer directive (06:40) restored the two phases, which governs.
- S9 21 Dec 10:40 JUDGED pb-t-seed-12-course-flat (flat-start reference): Singal-protocol nu 0.131 (precond 0.124), RMS vs Singal seed course 0.153 / bias +0.090 (curled start -nt: 0.133): no gain; first break 18.1 N = 13 N/cm at course 0 (jaw); two-phase phase 2 ill-conditioned (-10.3). Flat start helps only the edge-curling jersey / garter (as rib / seed 09:15).
- S9 21 Dec 10:40 t-jersey-12-singalin / t-garter-12-singalin FAILED in 274 s: shellfold flat start pre-clear capped at 20 rounds (closest axes 0.042 -> 0.243 x 2R, still rising) -> exit 'axes closer than the blocked threshold'. Added shell_fold --preclear-rounds (numerical, default 20 unchanged); re-pushed as t-jersey-12-singalin-r2 (auxetic-yarn-1221101013-k) and t-garter-12-singalin-r2 (-1221101035-k) with --preclear-rounds 300, else identical args.
- S9 21 Dec 10:40 JUDGED bx-jersey-12 (biaxial pilot, 12 h cap = 'cancelled' at timeout, 39 steps): pre-registration PASSED: steps 0-5 converged and break-free, 0 breaks at step 1, probes converged, force NPR finite at 6 steps before the first break. First break step 6 (biaxial grip strain 0.10, 24.3 N, 60 segments); probe nu before the break: xy 0.14-0.40, yx 0.04-1.44, area 0.08-0.48 (positive: jersey not auxetic biaxially); work-average xy 0.307 / yx 0.363 / area 0.250. Caveat: x-edge force negative (piece pushes on the x clips) to step 3. Next: same BIAX args on bx-rib-12, bx-garter-12 (slots free now), then seed, random, Anas, Liu.
- S9 21 Dec 10:45 K: the ghost (adversarial audit) is still working; its 07:03 package is provisional. Re-check D:\suggestions at 18:00 for the final version.
- S9 21 Dec 10:55 BIAXIAL PUSHES: bx-rib-12 / bx-garter-12 were first pushed with --biax-control tension (stale CLAUDE.md command) at 10:11 / 10:12, CANCELLED by me within 2 min (Claude-started; the passed pilot and the S8 plan use --biax-control displacement) and re-pushed with the pilot's exact args: bx-rib-12 auxetic-yarn-1221101255-k, bx-garter-12 -1221101333-k. Running now: these two, pb-t-random-12-course-flat, t-jersey-12-singalin-r2, t-garter-12-singalin-r2.
- S9 21 Dec 11:30 RUN LEDGER (K: "we are running too many tests; analyse all runs, record them, use what we can, run only if required; make it a skill"): scripts/tools/run_inventory.py -> docs/RUN_INVENTORY.md (363 run folders: kind, date, key args, headline result, Kaggle state, REPORT_NOTES mentions, USE verdict from docs/run_verdicts.csv). Review: DEAD 263 (prototype / shell-fold / n1 / g / val / miura / smoke eras), SUPERSEDED 56 (pa-*, pb-* with turns, pre-rotation Anas, capped relaxations continued), KEEP 19 (t-*-pn production states, pb-*-nt production pulls, rib course c, jersey 24 bar c, Liu c, bx-jersey-12), REFERENCE 15 (flat series, rib 24, Anas course nt, jersey 12 bar nt), READY 6 (random wale nt, Anas wale nt, bx seed / random / Anas / Liu), RUNNING 4. CANCELLED pb-t-random-12-course-flat (Claude-started, auxetic-yarn-1221042246-k): random has no Singal benchmark and the flat series already gave its answer (helps jersey / garter only) -> no decision depended on it. New skill run-ledger (local): gate before every push (reuse KEEP / REFERENCE, deliverable named, pre-registered decision), ledger updated after every push / verdict. Missing production cells: random wale (READY), Anas wale (READY), rib course from the curled start without turns (only the -c with turns exists; judge whether a -nt rerun changes any decision before pushing), biaxial seed / random / Anas / Liu.
- S9 21 Dec 12:12 PUSHED pb-t-random-12-wale-nt (auxetic-yarn-1221121137-k; run-ledger gate: READY row, the only missing random cell, deliverables 4-5; no benchmark, no decision hinges on it beyond completing the set). session-handover skill now keeps the run ledger (start review + end-of-session wrap-up).
- S9 21 Dec 12:40 K DECISIONS on ghost H's D-list: (D4) "do 1": stretch_test --cut-rule DEFAULT is now 'weakest' (one break per yarn piece per cut round; first-break force unchanged, break sites / peak / tear become meaningful; old runs resumed record the switch in cut_rule_changes). (D1) "make yarn breaking strain dynamic to count and tpi": yarn_defaults.break_strain(ne, tpi) = Assefa & Govindan 2024 Table 1 p. 65 elongation vs twist multiplier (16 tex: 4.82 / 4.56 / 4.27 / 3.99 % at 3.2 / 3.6 / 4.0 / 4.4) x Nagarajan 2018 Table 6 count slope (Ne 10 6.25 %, Ne 16 5.99 % at TM 4.4 -> eps ~ tex^0.0904); flagged EXTRAPOLATED outside alpha_e 3.2-4.4 / Ne 10-37, clamp 2-10 % UNSOURCED. Ne 10 default: 5.42 % (was 7 %; E in the pull 1762 -> 2276 MPa since E = tenacity x tex / (A eps_b); break LOAD unchanged). Anas inputs (Ne 36.91 TPI 18, alpha_e 2.96): 4.97 % (extrapolated twist); Singal-fabric Ne 1.102: 6.62 % (extrapolated count). Honest gap: at Ne 10 TM 4.4 the formula gives 4.49 % vs Nagarajan's measured 6.25 % (two mills; the twist curve is Assefa's). stretch_test --break-strain default None -> by count / twist from meta.json; a resume keeps the run's own (older runs: 7 %). RELAXATION unchanged (STANDARD E and strain limit still use the old constant: yarn strains in relaxation are < 1 %, so the relaxed states stay valid). CONSEQUENCE: every production pull made before today (7 %, cut 'all') is superseded for the final numbers -> re-pull the KEEP cells from their relaxed states with the frozen code (S11-S12, after K's friction answer). tests: test_yarn_defaults (2 new checks) + 13 suites ALL OK. (D7) report BOTH Anas orientations: prepared t-anas-24-o-pn (original orientation = t-anas-24-w-pn matrix transposed back, same Anas inputs and args); queued FIRST for the next free slot (all 5 busy); then its course + wale pulls and the transposed wale pull (pb-t-anas-24-w-wale-nt). Pre-registered (Anas Fig. 14, course): -0.20 at 10 %, 0 at 40 %, +0.19 at 100 %; whichever orientation reproduces the SIGN at 10 % is reported as matching, both reported.
- S9 21 Dec 12:55 K DECISIONS (2nd): "do the best for friction" -> mu 0.5 -> 0.2 = Ute 2016 Table 6 direct cotton RING yarn-on-yarn 0.18-0.22 (CTT, ASTM D3412), midpoint; the project rule (source the physics, never tune to the benchmark) picks the direct measurement over Xiong's fibre-fibre fit even though S9's best Singal match (jersey wale flat RMS 0.05) was at 0.5 (ghost E3: at 0.25 that cell's nu went 0.47 -> -0.39). Caveats recorded in yarn_defaults: dynamic value (static usually higher, UNSOURCED); vertex contact at ds = R adds 0.2-0.35 x normal load of sliding barrier (A12) -> effective model friction > 0.2. "For strain drop the tpi and count thing and use the best value" -> break_strain(ne, tpi) REMOVED; BREAK_STRAIN 0.07 -> 0.0625 = Nagarajan & Ramachandran 2018 Table 6 (Ne 10 carded ring, ASTM D2256, 500 mm), the only held measurement on our count and class (at TM 4.4; Assefa's twist trend says no lower at 3.2). E (relaxation and pull) 1762 -> 1973.5 MPa; break load unchanged (7.97 N at Ne 10). Cut rule 'weakest' stays default. Tests: 19 suites ALL OK (test_yarn_defaults E check updated). PARAMETER_TABLE / CLAUDE.md defaults updated.
  CONSEQUENCE (run-ledger): every relaxed state and pull is OLD PHYSICS -> kept as REFERENCE (= a free friction / breaking-strain sensitivity: mu 0.5 / 7 % vs mu 0.2 / 6.25 %). CANCELLED (Claude-started, old physics): bx-rib-12, bx-garter-12, t-jersey-12-singalin-r2, t-garter-12-singalin-r2, pb-t-random-12-wale-nt. PUSHED production relaxations, new physics, production args (--outer 6000): t-jersey-12-m2 (auxetic-yarn-1221123444-k), t-garter-12-m2 (-1221123505-k), t-rib-12-m2 (-1221123527-k), t-seed-12-m2 (-1221123547-k), t-random-12-m2 (-1221123607-k). READY (next slots): t-anas-24-w-m2, t-anas-24-o-m2 (both Anas orientations, Anas inputs), t-liu-24-m2, t-jersey-12-singalin-m2, t-garter-12-singalin-m2. Then per pattern: course + wale pulls from the curled start, biaxial (pilot args), deliverables. Old 12 x 12 relaxations took 0.5-2.4 h (pn resume), 24 x 24 12 h + continuation.
- S9 21 Dec 14:20 NEW-PHYSICS RELAXATIONS (mu 0.2, 6.25 %): t-garter-12-m2 and t-random-12-m2 CONVERGED (stall rule: energy flat to 1e-5 over the last rounds; 1769 / 1646 rounds, 45 / 58 min). JUDGED (SURFACE A/L^2, measure_relaxation): garter 0.0313 (old mu 0.5 twin t-garter-12-pn 0.0407, -23 %); random 0.0311 (old t-random-12 0.0401, -22 %). Lower friction lets the loops close further: garter SURFACE CPI 38.8 vs 30.6 old, plan A/L^2 0.0090 vs 0.0343 (a much deeper course fold / curl). FRICTION SENSITIVITY: mu 0.5 -> 0.2 shrinks the relaxed area ~22 % on both. Garter/jersey ratio vs Singal 0.55 waits for t-jersey-12-m2 (running). PUSHED (run-ledger gate: missing deliverable cells garter course / wale on new physics; Singal garter course 0.56 +-0.15 compared after the phase-1 knee; pre-registered: phase-2 work-NPR in band = IN, else OUT with the A37 conditioning flag): pb-garter-12-course-m2 (auxetic-yarn-1221142013-k) and pb-garter-12-wale-m2 (auxetic-yarn-1221142047-k), production args from the curled start. Random pulls wait (priority: Singal patterns > Anas > Liu > random).
- S9 21 Dec 15:25 NEW-PHYSICS RELAXATIONS (2nd batch) JUDGED. ALL CONVERGED (stall rule, energy flat over the last rounds): t-jersey-12-m2 (2672 rounds, E 0.915 vs old mu 0.5 twin 7.856), t-rib-12-m2 (2630, E 2.563 vs 5.143), t-seed-12-m2 (4831, E 6.200 vs 6.791). Lower friction lets bending energy run out of the loops: FRICTION SENSITIVITY (mu 0.5 -> 0.2): yarn slid through crossings median jersey 0.44 -> 0.73 mm, rib 0.24 -> 0.33 mm; SURFACE A/L^2 rib 0.0298 -> 0.0384, seed 0.0441 -> 0.0421, garter 0.0407 -> 0.0313, random 0.0401 -> 0.0311. JERSEY ROLLS (top edge rot-robust +27.6 R vs +0.6 old): its SURFACE A/L^2 0.2387 is a roll artefact, NOT a relaxed-area result; interlooping HELD (measure_unravel loose rule: max 2.06 loops at the top free end; the strict tracker loses 520 of 616 built crossings to migration, so its 11-loop figures are tracking loss, not unravelling). The Singal area ratios (garter/jersey 0.55) cannot be read from a rolled jersey: comparison moves to the pulls (after-curl values), as K's thesis already says. Rib curls too (top +11.1, bottom -8.9 R; K: internal curl).
  GARTER WALE PULL pb-garter-12-wale-m2 REFUSED at step 0 (stretch_test guard: jaws overlap, inner gauge -2.34 mm): at mu 0.2 garter folds into an accordion along the wales (plan CPI 108.8 vs 35.9 at mu 0.5), so 2-row jaws on the end courses overlap. FIX (existing method, K 14 Dec rigid bars = how a tester's jaws hold the ends): t-garter-12-bw-m2 READY = production relaxation + --bar-ends wale --bar-rows 2 (end courses held at their flat width/height, free along the pull; the interior still curls), then its wale pull. Garter course pull (pb-garter-12-course-m2) is running normally.
  PUSHED (run-ledger gate: missing new-physics deliverable cells with Singal benchmarks; pre-registered: phase-2 work-NPR after the force knee within Singal T12 +-0.15 = IN, with the A37 conditioning flag): pb-jersey-12-course-m2 (auxetic-yarn-1221152104-k), pb-jersey-12-wale-m2 (-1221152135-k), pb-rib-12-course-m2 (-1221152211-k), pb-rib-12-wale-m2 (-1221152247-k). NEXT as slots free: seed course / wale pulls, t-garter-12-bw-m2, Anas w / o, Liu, random pulls, singalin, biaxial.
- S9 21 Dec 16:20 THREE MORE PULLS REFUSED AT STEP 0 (jaws overlap): pb-jersey-12-course-m2 (inner gauge -3.22 mm), pb-jersey-12-wale-m2 (-4.68 mm), pb-rib-12-wale-m2 (-0.47 mm); with garter wale (-2.34 mm) that is 4 of 6 judged cells. CAUSE: at mu 0.2 the curled pieces roll / fold further (jersey top edge +27.6 R), so the 2-row jaws on the end rows overlap along the pull. A real tester does not clamp a rolled end: the operator lays each end flat in the jaw, the rest of the piece stays curled. DECISION (no new code; K 14 Dec rigid-bar method): production pulls whose curled start is refused are run from a relaxation with the END ROWS ON FLAT BARS (shell_fold --bar-ends wale|course --bar-rows 2 = the jaw rows, held at their as-knit width and height, free along the pull; the interior still curls, so phase 1 = unfolding is still read). One relaxation per pattern x direction: t-jersey-12-bw-m2 PUSHED (auxetic-yarn-1221162058-k), t-jersey-12-bc-m2, t-rib-12-bw-m2, t-garter-12-bw-m2 READY. Rib course and garter course pulls are running (not refused). PUSHED: pb-seed-12-course-m2 (auxetic-yarn-1221162006-k), pb-seed-12-wale-m2 (-1221162038-k) from the curled seed (if refused: seed bar relaxations too). Cost: +4 relaxations of ~1 h each; Anas / Liu wait one more check.
- S9 21 Dec 16:55 (K: "check kaggle now"). JUDGED pb-garter-12-course-m2 (first new-physics pull to finish; curled start, mu 0.2, 6.25 %, cut rule weakest): first yarn break 25.8 N = 18.6 N/cm (1 segment, course 3, gauge 0.97 = next to the far jaw), peak 60 N = 43.3 N/cm after 4 breaks, torn at grip 5.0. TWO-PHASE (force knee at grip 4.30, 6.73 N): phase 1 (unfolding the accordion) work-nu -0.006 = NOT auxetic (K's thesis "every fabric NPR until its curl is out" is NOT shown for garter course here; reported as is); phase 2 work-nu 1.77 but ILL-CONDITIONED (A37 flag: 3 points under the scaled 11.6 N cap, 5 % strain span; linear fit -4.56 on 4 points) -> no Singal comparison possible (Singal garter 0.56): NOT JUDGED vs Singal. Possible snag at the break (two axes 0.66 x 2R inside the stiff core). Old mu 0.5 twin pb-t-garter-12-course-nt: first break 18.3 N/cm in gauge, peak 28.8: strength unchanged at first break, peak doubled.
  pb-seed-12-wale-m2 REFUSED (jaws overlap -1.80 mm) -> t-seed-12-bw-m2 READY. t-jersey-12-bw-m2 SETTLED (466 rounds, E 13.12 flat, unravel strict max 0.70 loops) -> PUSHED pb-jersey-12-wale-bw-m2 (auxetic-yarn-1221165206-k). PUSHED t-jersey-12-bc-m2 (-1221165230-k), t-rib-12-bw-m2 (-1221165253-k). Running: rib course + seed course pulls (curled start, not refused). READY: t-garter-12-bw-m2, t-seed-12-bw-m2, Anas w / o, Liu, random pulls, singalin.
- S9 21 Dec 17:10 HANDOVER (end of session 9). Running (5): pb-rib-12-course-m2, pb-seed-12-course-m2, pb-jersey-12-wale-bw-m2 (pulls), t-jersey-12-bc-m2, t-rib-12-bw-m2 (bar-ends relaxations). Curled-start pulls on the new physics: 5 of 8 refused at step 0 (jaw overlap) -> bar-ends relaxation per pattern x direction. READY queue: t-garter-12-bw-m2, t-seed-12-bw-m2, Anas 24 w / o, Liu 24, random pulls, singalin, biaxial. Ghost final package not yet checked (S10 step 1).
- S9 21 Dec 17:57 GHOST FINAL PACKAGE READ (K: "read the ghost suggestions yourself before handing over"; D:\suggestions\2026-12-21_adversarial-audit, 17:27-17:45). CRITICAL A45, VERIFIED HERE: every mu 0.2 production relaxation FAILED its own post-run check (state.json 'failed'; interior wale spacing jersey +225 %, rib +42.5 %, seed +39.7 %, random +19.3 %, garter +18.2 %; band 10 %, Munden / Spencer p. 281) while fold_summary.json says 'settled' - I read the solver status and missed it. The ghost's side views (evidence\extra\side_t-jersey-12-m2.png, viewed here) show jersey and rib at mu 0.2 as TANGLES, not fabric; its same-commit mu-only A/B (jersey 6x6, 300 rounds each) gives unravel max 3.50 loops at mu 0.2 vs 0.09 at mu 0.5. RETRACTED: my 15:25 reading "interlooping held; the strict unravel figures are tracking loss" - a chord can only shorten when a piece rolls, so +225 % spacing is real distortion. Also A46: Ute 2016 Table 6 yarn-to-YARN is 0.18 (ring 0.1811); 0.20-0.22 is yarn-to-METAL, so the "0.18-0.22 midpoint 0.2" behind K's choice came from a mis-read (the ghost's own A10, retracted). No held source gives a STATIC cotton yarn-yarn value; the model's lagged Coulomb friction uses mu as the stick limit, and a dynamic value there lets loops slide that a real fabric holds at rest.
  ACTION NOW: cancelled pb-rib-12-course-m2 (source is a tangle). Left running (sensitivity only, NOT production): pb-seed-12-course-m2 (seed is still a fabric), t-jersey-12-bc-m2, t-rib-12-bw-m2, pb-jersey-12-wale-bw-m2 (bar-ends; t-jersey-12-bw-m2 passed its checks because the bars hold the ends). The friction value is K's physics decision: NOT changed in the last minutes of S9. S10 step 1 = decide it (recommendation below), apply the ghost's changes.patch (pull gate a1da704: refuse a failed / unravelled source; ledger d1275aa: state.json over solver status; Ute citation 05e998e), then re-run relaxations.
  RECOMMENDATION for K: mu 0.5 for relaxation and pulls (Xiong 2026 FE fit, scan 0.2-0.6; p. 17: 0.4 suffices for locking; the only held value that keeps the model knit intact), with 0.18 (Ute dynamic yarn-yarn) as the documented lower bound; breaking strain 6.25 % and cut rule weakest stay. Also open from the ghost: A44 (one start method for all cells; bar ends at the RELAXED width, record the bar reaction), A47 (report the protocol spread; a cell whose protocols disagree in sign = 'undetermined'), D11 friction band, D6 specimen aspect recipe.
- S10 21 Dec 20:15-20:25 FRICTION DECIDED BY K: "revert to 0.5 friction". yarn_defaults.STANDARD mu 0.2 -> 0.5 (Xiong et al. 2026, Materials 19, 560: cotton fibre-fibre FE fit to ring-yarn tensile tests, mu 0.4-0.6 within 2-4 %, Fig. 11); PARAMETER_TABLE updated; the S9 0.2 (Ute 2016 dynamic yarn-yarn 0.18) is now the documented lower bound / friction sensitivity. Breaking strain 6.25 % (Nagarajan), E 1973 MPa, cut rule weakest STAY. Ghost H changes.patch applied (stretch_test source gate: pulls refuse a state.json-failed or unravelled (> 1 loop) source unless --accept-failed-source; biaxial probe asymmetry fields; run_inventory reads state.json; Ute citation corrected to yarn-to-yarn 0.18); tests test_yarn_defaults / test_source_gate / test_run_inventory_state / test_biaxial_probe_e2e / test_cut_rule pass. Commit 50c4703.
  KAGGLE: fetched t-jersey-12-bc-m2, t-rib-12-bw-m2, pb-seed-12-course-m2 (mu 0.2 = sensitivity only, REFERENCE); CANCELLED pb-jersey-12-wale-bw-m2 (Claude-started; mu 0.2 jersey family destroyed by A45, friction reverted: no deliverable needs it).
  RUN-LEDGER GATE: every production cell (THE GOAL 1-5) lacks a mu 0.5 / 6.25 % / E 1973 relaxed state (old mu 0.5 states have E 1762 and garter / seed / random failed their checks) -> PUSHED production relaxations m3 (production relax args, --outer 6000): t-anas-24-w-m3 (auxetic-yarn-1221201912-k, Ne 36.91 Anas inputs, 12 h cap), t-jersey-12-m3 (-1221201937-k), t-garter-12-m3 (-1221202000-k), t-rib-12-m3 (-1221202023-k), t-seed-12-m3 (-1221202046-k). PRE-REGISTERED: a state is a production start only if state.json is not 'failed' AND cut-side unravel strict mean < 1 loop AND the side view shows an intact knit; expected (old mu 0.5 twins): jersey / rib pass; garter / seed may fail the Munden spacing check, whose band is plain jersey (ghost D5) -> if so, they are judged on unravel + side view and pulled with --accept-failed-source, recorded. READY next: t-random-12-m3, t-anas-24-o-m3, t-liu-24-m3.
- S10 21 Dec 21:11 JUDGED t-rib-12-m3 (mu 0.5 production relaxation): CONVERGED (stall rule: E 5.07122 -> 5.07121 over the last 166 rounds; 1766 rounds, ~50 min). SURFACE A/L^2 0.0246 (mu 0.2 twin 0.0384, old mu 0.5 / E 1762 twin 0.0298). Cut-side unravel strict mean 0.07 loops (max 1.37), loose median -0.05: interlooping held. Side view (PCA plane; scratch render): flat, intact rib with the knit / purl zig-zag. state.json 'failed' ONLY on the Munden interior course spacing (+12.0 % vs the 10 % band, which is plain jersey: ghost D5) -> production start, pulled with --accept-failed-source as pre-registered (recorded in source_gate.json). PUSHED pb-rib-12-course-m3 (auxetic-yarn-1221211243-k, production pull args, curled start; Singal 0.21 +-0.15 after curl; pre-registered: phase-2 work-nu in band = IN, else OUT with the A37 flag). Rib wale READY.
- S10 21 Dec 21:27 JUDGED t-jersey-12-m3 (mu 0.5 production relaxation): CONVERGED (2533 rounds; E 7.74643 -> 7.74642 over the last 150 rounds; ~65 min). state.json PASSED (no check failures, incl. Munden). Unravel strict mean 0.16 loops (max 1.73). Side view: interlooped jersey, curled across the width (PLAN WPI 69.1 vs SURFACE 17.6; the expected jersey edge roll), no tangle. SURFACE A/L^2 0.0448 (old mu 0.5 / E 1762 twin: 7.856 energy, settled). Ratio rib / jersey (surface) 0.0246 / 0.0448 = 0.55 vs Singal cotton 0.55 +-0.10 (judge-run table): IN (one setting, 12 x 12; the jersey surface area is read across its curl). PUSHED pb-jersey-12-course-m3 (auxetic-yarn-1221212832-k), curled start; refused at step 0 (jaw overlap) -> a course bar-ends relaxation (as S9) is the fallback.
- S10 21 Dec 21:39 pb-jersey-12-course-m3 REFUSED at step 0 (jaw overlap: inner gauge -1.952 mm after levelling 26 clips; the mu 0.5 jersey curls across its width as at mu 0.2). PUSHED t-jersey-12-bc-m3 (auxetic-yarn-1221214016-k): production relax args + --bar-ends course --bar-rows 2 (end columns held flat, interior free to curl; S9 method), then its course pull (Singal 0.42 after curl).
- S10 21 Dec 21:40 JUDGED t-garter-12-m3 (mu 0.5): CONVERGED (4544 rounds, E 7.95496 -> 7.95494 over the last 150). Unravel strict mean 0.03 loops (max 0.06). Side view: intact garter, courses lean (accordion), the piece contracts along the wales (SURFACE CPI 28.3 vs 22 as knit; WPI 15.1). state.json 'failed' ONLY on the Munden course spacing (+23.0 %; the band is plain jersey, D5; garter's lengthwise contraction is its known behaviour) -> production start with --accept-failed-source (pre-registered). SURFACE A/L^2 0.0426; garter / jersey 0.0426 / 0.0448 = 0.95 vs Singal cotton 0.55 +-0.10: OUT (the jersey surface area is read across its curl, the same caveat as S9; the area ratio is not used for the NPR deliverable). PUSHED pb-garter-12-course-m3 (auxetic-yarn-1221214133-k; Singal 0.56 after curl).
- S10 21 Dec 21:42 t-seed-12-m3 (mu 0.5) NOT judged: hit the 6000-round cap UNCONVERGED (E per 500 rounds: 7.0866 @4500, 7.0864 @5000, 7.0844 @5500, 7.0777 @6000 = still falling and accelerating; stall rule not met). Intact knit (side view), unravel strict mean 0.06; at the cap the Munden checks fail (wale +25.7 %, course +15.1 %: the piece is still larger than knitted, SURFACE CPI 18.9 / WPI 12.9). CONTINUED: t-seed-12-m3-c (auxetic-yarn-1221214312-k), --resume to outer 12000, same physics args.
- S10 21 Dec 21:58 JUDGED t-jersey-12-bc-m3: CONVERGED (241 rounds, E 12.9494 flat over the last rounds); state.json PASSED; unravel strict mean 0.00; end columns flat on the bars, interior arched across the width (the curl kept between the bars); SURFACE A/L^2 0.0516. PUSHED pb-jersey-12-course-bc-m3 (auxetic-yarn-1221215850-k), production course pull args.
- S10 21 Dec 22:57 JUDGED t-seed-12-m3-c (mu 0.5 continuation): CONVERGED (stall: E 7.05415 -> 7.05414 over the last ~200 rounds; 10419 rounds in all). Intact (side view), unravel strict mean 0.06 (max 0.92). The relaxed seed is LARGER than knitted (SURFACE WPI 12.8 / CPI 18.9 vs 16 / 22; Munden fails +26.8 % wale, +14.9 % course); SURFACE A/L^2 0.0488, seed / jersey 1.09 vs Singal cotton 0.79 +-0.10: OUT (seed's 1x1 knit-purl alternation should shrink it; the model does not). Reported as a model limit; the NPR pulls go on (pre-registered gate: unravel + side view), --accept-failed-source recorded. PUSHED pb-seed-12-course-m3 (auxetic-yarn-1221225748-k).
- S10 22 Dec 00:20 JUDGED pb-jersey-12-course-bc-m3 (mu 0.5, course pull from the course-bars state t-jersey-12-bc-m3; stretch_report --benchmark singal2024_cotton_stockinette_course; deliverables.py -> t-jersey-12-bc-m3/deliverables): 78 steps, torn at grip strain 2.85. The course extends ~2.4 (240 %) at < 3 N (the arch between the bars flattens and the loops open: phase 1, work-nu -0.245, secant 0.135), then jams: force knee at grip 2.45 (tester 3.28), 9.8 N. SINGAL PROTOCOL nu 0.224 (preconditioned 0.284) vs Singal 0.42 +-0.15: IN on the preconditioned value (barely), RMS 0.174 / mean -0.161 over 27 points (strain 0.07-0.59). Phase 2 work-nu -28.8 = ILL-CONDITIONED (A37: 2 points under the scaled cap; eps_long nearly constant while the force rises, eps_trans non-monotone), NOT a result. STRENGTH: first break 60.5 N = 43.7 N/cm (218 N / 50 mm) at grip 2.68, AT THE JAW (courses 2-3 = the grip rows): a strip test discards jaw breaks -> fabric strength is a LOWER BOUND, flagged in break_force.csv. QUALITY: 29 of 60 pre-break steps at the round cap (unconverged steps in the jammed phase). Verdict: KEEP as the jersey course cell, with the flags. Jersey wale pull PUSHED (pb-jersey-12-wale-m3, auxetic-yarn-1222002055-k, curled start).
- S10 22 Dec 00:22 JUDGED pb-garter-12-course-m3 (mu 0.5, curled start; --benchmark singal2024_cotton_garter_course; deliverables -> t-garter-12-m3/deliverables): 90 steps, torn 2.57. nu CURVE vs Singal (preconditioned strains 0.07-0.61, 28 points): RMS 0.077, mean model - paper -0.062 = the closest uniaxial match so far; the Singal-protocol scalar 0.274 (preconditioned 0.326) is below the 0.56 +-0.15 band: OUT on the scalar, IN on the curve (both reported). TWO-PHASE: knee grip 1.91 (tester 2.49), 4.2 N; phase 1 work-nu 0.148 (no NPR while unfolding); phase 2 -8.9 ILL-CONDITIONED (A37: 3 points under the cap) - not a result; overall from step 0 -0.32. STRENGTH: first break 34.7 N = 25.1 N/cm at the JAW (lower bound), peak 58.3 N = 42.1 N/cm after 4 breaks. 23/52 pre-break steps at the round cap. PATTERN SEEN (jersey + garter): first breaks at the jaw rows -> the fabric strength from these pulls is a lower bound; break_force.csv already flags it (first_break_at_jaw). PUSHED pb-garter-12-wale-m3 (auxetic-yarn-1222002258-k).
- S10 22 Dec 00:23 JUDGED pb-rib-12-course-m3 (mu 0.5, curled start; --benchmark singal2024_cotton_rib_course; deliverables -> t-rib-12-m3/deliverables): 186 steps, torn at grip 6.21 (the relaxed rib is narrow: course extension is very large before jamming; knee tester strain 9.1 vs Singal 1.65). PHASE 1 (unfolding) work-nu 0.233 vs Singal 0.217 = MATCH (1 setting). Singal-protocol scalar 0.031 (preconditioned 0.097) vs 0.21 +-0.15: IN on the preconditioned value; curve RMS 0.134, mean +0.048 over 95 points (strain 0.03-1.91). Phase 2 -9.86 ILL-CONDITIONED (A37 flag True although 25 points under the cap) - not a result. SYSTEMATIC (jersey -28.8, garter -8.9, rib -9.9): after the force knee the tape widens again while eps_long barely moves -> phase-2 work-nu strongly negative in every pattern; with eps_long nearly constant the ratio is ill-conditioned by construction; write-up: phase 2 NOT reportable at 12 x 12 (A37), phase 1 + the Singal-protocol curve are the comparison. STRENGTH: first break 20.7 N = 15.0 N/cm at the JAW (grip 5.72), peak 55.8 N = 40.3 N/cm. 69/136 pre-break steps at the round cap. PUSHED pb-rib-12-wale-m3 (auxetic-yarn-1222002452-k).
- S10 22 Dec 02:13 JUDGED pb-rib-12-wale-m3 (mu 0.5, curled start; --benchmark singal2024_cotton_rib_wale): 62 steps, torn at grip 1.05. TWO-PHASE vs Singal rib wale: phase 1 work-nu 0.294 / paper 0.286; phase 2 0.199 / paper 0.201 (A37 flag False, but only 1 model point under the scaled force cap -> INDICATIVE, not a fit); overall 0.099. Singal-protocol preconditioned 0.183; curve RMS 0.179, mean +0.047 (25 points, strain 0.05-0.53). Knee tester strain 1.97 vs paper 0.41 (the relaxed rib is longer / more slack than Singal's preconditioned sample). STRENGTH: first break 66.7 N = 35.0 N/cm IN THE GAUGE (not the jaw) at grip 0.935 = the peak; 16/49 pre-break steps at the round cap. deliverables -> t-rib-12-m3/deliverables (course + wale). PUSHED pb-seed-12-wale-m3 (auxetic-yarn-1222021420-k).
- S10 22 Dec 02:36 JUDGED pb-seed-12-course-m3 (mu 0.5, from t-seed-12-m3-c; --benchmark singal2024_cotton_seed_course): 100 steps, torn 2.91. nu CURVE vs Singal: RMS 0.086, mean model - paper -0.004 over 28 points (strain 0.07-0.61) = MATCH; Singal-protocol preconditioned 0.312 vs 0.44 +-0.15: IN. TWO-PHASE: knee grip 2.00 (tester 3.08), 2.2 N; phase 1 work-nu 0.286 vs paper 0.489; phase 2 -10.0 ILL-CONDITIONED (A37, 8 points) - not a result. STRENGTH: first break 34.9 N = 25.2 N/cm IN THE GAUGE (grip 2.53), peak 35.3 N. 27/60 pre-break steps at the round cap. Note: the relaxed seed is larger than knitted (area OUT, see 22:57) yet its course NPR curve is the best Singal match. PUSHED t-anas-24-o-m3 (auxetic-yarn-1222023739-k; Anas original orientation, Ne 36.91 Anas inputs, 12 h cap).
- S10 22 Dec 03:00 JUDGED pb-garter-12-wale-m3 (mu 0.5, curled start; --benchmark singal2024_cotton_garter_wale): 75 steps, torn 1.23. OUT: phase 1 work-nu 0.001 vs Singal 0.215 (the relaxed garter is an accordion contracted along the wales, CPI 28.6; pulling along the wales first opens it with no width change); phase 2 0.662 vs 0.387 (A37 flag False, 1 point under the cap: indicative only); curve RMS 0.183, mean -0.133 (33 points, strain 0.17-0.81); the tester knee strain 33.3 is an artefact (Singal preconditioning normalises by the near-closed accordion length). STRENGTH: first break 46.8 N = 24.5 N/cm at the JAW (= peak). QUALITY: 45/54 pre-break steps at the round cap (worst so far). deliverables -> t-garter-12-m3/deliverables. PUSHED t-liu-24-m3 (auxetic-yarn-1222030048-k, Liu 24, Ne 10).
- S10 22 Dec 04:21 JUDGED pb-jersey-12-wale-m3 (mu 0.5, curled start, NOT refused - gauge 2.17-12.98 mm; --benchmark singal2024_cotton_stockinette_wale): 103 steps, torn 1.37. OUT: phase 1 work-nu 0.241 vs Singal 0.485; phase 2 0.703 vs 0.349 (A37 flag False, 1 point under the cap: indicative only); Singal-protocol preconditioned 0.200; curve RMS 0.495 (mean -0.492, 7 points, strain 0.09-0.21); knee tester strain 2.5 vs paper 0.13 (the curled jersey unrolls first; Singal's preconditioned sample is flat). STRENGTH: first break 57.9 N = 30.4 N/cm IN THE GAUGE (0.93 of gauge, course 10) = peak; WARNING two yarns pushed through the stiff core at the break (possible snag). 9/40 pre-break steps at the round cap. deliverables -> t-jersey-12-m3/deliverables. RUN-LEDGER GATE bx-jersey-12-m3: no mu 0.5 biaxial exists (old bx-jersey-12 = mu 0.5 pilot on the old relaxation, REFERENCE); feeds GOAL 4 (biaxial NPR x / y / area); pre-registered: probe NPR x, y, area sign over strain 0-0.6; a negative area NPR at any strain = report as auxetic biaxial, else not. PUSHED bx-jersey-12-m3 (auxetic-yarn-1222042148-k, pilot args, displacement control).
- S10 22 Dec 04:50 WEB UI (pending 4): deliverables.py now links each Kaggle pull into <relaxed>/strain/<course|wale>/ (copies report / summary / graphs / maps + SOURCE_PULL.txt; commit 2f36030, Sonnet subagent), so the fabric's Uniaxial Test panel shows the production pulls. Linked jersey (t-jersey-12-m3: course from pb-jersey-12-course-bc-m3, wale), rib, garter, seed (course). VERIFIED through the running UI API (/api/results/<f>/state -> tests.uniaxial.<dir>.two_phase: jersey wale phase 1 0.241, course phase 2 -28.8 ill_conditioned True; rib 0.233 / 0.294; garter 0.148 / 0.001; seed course 0.286) - the index.html line reads exactly these keys; not yet viewed as a rendered page.
- S10 22 Dec 04:58 JUDGED pb-seed-12-wale-m3 (mu 0.5, from t-seed-12-m3-c, --accept-failed-source; --benchmark singal2024_cotton_seed_wale): 64 steps, torn 1.02. nu CURVE vs Singal: RMS 0.129, mean -0.116 over 29 points (strain 0.05-0.61) = close; Singal-protocol preconditioned 0.219. TWO-PHASE: knee tester 1.44 vs paper 0.45; phase 1 work-nu 0.425 vs 0.210 OUT; phase 2 0.900 vs 0.306 NOT COMPARABLE (0 model points under the scaled cap); overall 0.305. STRENGTH: first break 57.0 N = 29.9 N/cm in the MIDDLE of the gauge (course 6; 14 segments, break site uncertain - one course cut twice; force valid); snag warning. QUALITY: 45/47 pre-break steps at the round cap (poorest; equilibrium imbalance median 0.03 is fine). deliverables + UI link -> t-seed-12-m3-c. RUN-LEDGER GATE bx-rib-12-m3: no mu 0.5 rib biaxial; GOAL 4; pre-registered as jersey (area NPR sign 0-0.6). PUSHED bx-rib-12-m3 (auxetic-yarn-1222045927-k, --accept-failed-source: rib Munden-only fail +12 %).
- S10 22 Dec 07:52 t-anas-24-w-m3 (mu 0.5, Anas transposed 24, Ne 36.91) NOT judged: the 12 h Kaggle time cap stopped it at round 5900 of 6000 (t 41070 s, ~7 s/round), UNCONVERGED (E 4.577 start, 3.4933 @1001, 3.4717 @5001, 3.4671 @5900: ~0.1 % per 1000 rounds, stall rule not met); the checkpoint is phase 'final', no relaxed_axis.csv written. CONTINUED as t-anas-24-w-m3-c (auxetic-yarn-1222075334-k; --fold --resume to outer 12000, same physics, 12 h cap; due ~22 Dec 19:53 = S11). Expect t-anas-24-o-m3 (pushed 02:37) to time-cap the same way ~14:37.
- S10 22 Dec 08:15 CODE REVIEW (K: "go through my code and try fixes"; Opus 5.6). Read in full: stretch_test, stretch_report, pn_solver, relax_solver, deliverables, break_sites, run_inventory, two_phase / fold_poisson, yarn_kaggle, sim_suite, short_fold, webui/main.py; shell_fold from the fold stages on. NO physics, solver or default changed; the 8 judged m3 pulls regenerated: largest change 0.01 N. FIXED: (1) web form filled itself with the LAST PRESSED settings saved under old defaults (E 1122, bending 0.0267, yarn set 0.4, fold 0.5, this PC): now offered only while the model defaults are unchanged; (2) the page's Uniaxial / Biaxial Test was refused for rib, garter and seed (source gate A45): sim_suite.munden_only accepts a source that failed ONLY the Munden band with the knit intact, recorded in source_gate.json, all other failures stay refused; (3) a page pull of an older fold used today's bending share with the old E (EI 43 % too low); (4) Cancel left a biaxial Kaggle kernel running; (5) fetch dropped precut_*.csv, material_coords.csv, source_gate.json; (6) a fetched 'job timeout' was overwritten with 'complete' by a later status, and could be deleted by cancel; (7) the ledger never showed a pull's nu or a failed check (read from the wrong file / level); (8) break forces mixed tared and raw (<= 0.2 %); strength label named cut rule 'all' for weakest runs; (9) deliverables.py crashed on a biaxial folder: now linked into strain/biaxial; (10) shell_fold --resume did not check mu; (11) page tooltips gave E 1122.5 MPa / 7 % (now 1973 MPa, IS 13683 minimum 13.5 cN/tex at 6.25 %, Nagarajan). CHECKED IN A BROWSER (headless Chrome, jersey / rib / seed): values and flags shown, no script errors = pending 4 click-through done for the uniaxial panel.
- S10 22 Dec 08:15 PHASE-2 READING (new column phase2_status): NO phase-2 work-NPR of the 12 x 12 pulls can be set against Singal: all four course pulls are ill-conditioned (A37) and all four wale pulls have only 0 or 1 points inside Singal's force window (a slope needs two). The rib wale "0.199 vs 0.201" (02:13) is therefore NOT evidence of a match; phase 1 and the preconditioned Singal-protocol nu are the comparable values.
- S10 22 Dec 08:40 ADVERSARIAL REVIEW of fb055ca (Opus 5.6 agent, read-only) + CORRECTIONS. K 08:20: 15 sessions, code lock 26 Dec 18:00 (end of S14). CONFIRMED by re-running: (a) sim_suite.munden_only (08:15 entry, item 2) accepted 6 UNCONVERGED folders (t-seed-12-m3, t-anas-24-w-pn-c, t-rib-24-pn and their pull copies), because the check list can omit non-convergence: now also requires fold_summary state 'settled' (62 -> 56 folders accepted; the production rib / garter / seed-c m3 still pass). It still accepts intact-by-unravel but crumpled mu 0.2 states (t-garter-12-m2, t-random-12-m2, t-seed-12-m2): no sourced upper limit exists for the Munden miss, so the acceptance is to be shown on the page instead. (b) a page pull stopped by the 12 h cap was never continued (exit 1 read as failure): fixed, tested. (c) BREAK SITE LABELS were set by the first segment in vertex order: pb-rib-12-wale-m3 has 3 of its 5 first-step cuts within 5 % of a jaw (0.008, 0.005, 0.023) and 2 outside (0.061, 0.065), so the 02:13 statement "IN THE GAUGE" is WRONG: it is a mixed break next to the clamp, 35.0 N/cm = a lower bound; pb-jersey-12-course-bc-m3 is 2 of 4 at the jaw. Only jersey wale, seed course and seed wale broke clear of the jaws. (d) four more defects (Cancel erasing a fabric's failed checks, link_pull overwriting page pulls, phase2_status with a missing count, silent acceptance) are with the agents that own those files.
- S10 22 Dec 09:00 COURSE PULLS UNROVE: FORCES AT BREAK WITHDRAWN (found by the independent recomputation agent, confirmed by my own measure and by eye on the saved shapes). All eight m3 pulls reproduce to 3 decimals, but in the four COURSE pulls the loops draw out of one another before the first yarn breaks: share of stitches still looped at the last step before the break jersey 15 %, garter 20 %, seed 56 %, rib 0 % (12 straight yarns); loss passes 5 % at grip strain 1.40 / 1.60 / 2.00 / 3.15. The 25-44 N/cm (and rib 15.0) are the loads of loose parallel yarns, NOT fabric strengths; the phase-2 work-nu of -8.9 ... -28.8 is the bundle springing open once the loops are gone, and jersey's phase-1 -0.245 has the same cause (+0.447 while intact). All four WALE pulls keep 100 % of their loops: they stand. The course nu inside Singal's strain range stands (nothing lost there, except rib: one third by the end of its window). CAUSE: the first and last courses were OPEN in the pull (--no-turns drops the cast-on / bind-off ties of the relaxation). "Weft knitted structures will unrove from the course knitted last unless it is secured, for example, by binding-off" (Spencer 2001, sec. 3.3.1, PDF p. 44; both ends: PDF p. 88). K asked whether the clamps do it: no. The row pairs lose their loops from the outer rows inwards (rib, bottom to top: 5.16 ... 4.25, 1.35: the last-knitted course goes first, then the next, as Spencer describes); the clamps only supply the pull.
- S10 22 Dec 09:00 FIX: THE FIRST AND LAST COURSES CLOSED WITH REAL YARN (relax_solver.edge_yarns, shell_fold --edges bound; stretch_test keeps them). Source: Ding et al. 2023 (arXiv:2307.12360) p. 11 eq. 22, "smooth spiral curves ... equivalent to extra yarns used to cast on and bind off the fabric at the top and bottom boundaries ... to prevent fabric from unravelling", for the same four patterns; Tajiri et al. 2024 p. 5 (helically bent rods; their samples are bound off, p. 2); Liu et al. (rotating rectangles) p. 6 bound off theirs. The edge yarn is the SAME cotton yarn with contact, friction, bending, stretch and break, through every head of the last course and every sinker loop of the first, ends tied to the edge course (Cirio et al. 2015 p. 3). It replaces the inextensible chord ties of the relaxation. Not claimed: a real bind-off is a chain of loops, the spiral is the papers' simplification. UNSOURCED: the yarn length per edge stitch (one loop length of the edge course, as one more course); to be varied. Checked on 7 patterns (jersey, rib, garter, seed, random, Anas, Liu): every edge loop threaded, clearance >= 1.0 x 2R. Report columns edge_force_N / edge_max_strain show what the edge carries. tests/test_edge_yarns.py. If it holds, EVERY state is re-run with it (m4), folding included.
  PRE-REGISTERED for the pilots t-jersey-12-m4, t-rib-12-m4 (production args, --edges bound): (1) relaxation converges, 0 pass-throughs, unravel < 1 loop, both edge courses looped; (2) course pull: >= 95 % of the stitches looped at the first yarn break; (3) the first break is in a fabric yarn, not in an edge yarn; (4) the edge yarns carry < 20 % of the force at the break (2 of 14 yarns = 14 %; UNSOURCED screening value); (5) nu inside Singal's strain range within 0.05 of the m3 value (there the m3 fabric was still intact). Fails (1) or (2): the spiral is not enough, build a chained bind-off. Fails (4): vary the edge yarn length.
  BIAXIAL: bx-jersey-12-m3 and bx-rib-12-m3 cancelled (Claude-started; the pilot broke after 30 min and then pulled a torn piece for 11 h); --stop-at-break now works for biaxial, work of the break step uses the pre-cut force. Stale tests fixed: test_stretch_rupture (7 % typed in; force = Hooke to 1e-9 N), test_stretch_resume (source gate). Other agent findings kept for later: Anas m3 folds were made with TPI 19.44 instead of Anas's 18 (re-run in m4); wale strains use a collapsed gauge between the jaws of a curled piece; the force cap admits points after the first crossing of the cap; resume of a fold loses the friction anchors; free pieces spin, which blocks the stall rule; per-loop length-change colours are noise below ~8 %.
- S10 22 Dec 09:35 FOUR FAULTS FIXED BEFORE THE m4 RUNS (each tested; no physics constant changed). (1) FORCE CAP: Singal pulls "until reaching its maximum force (30 N)" (arXiv:2302.13467v2 p. 17), so their data end at the first crossing; our fits also took later steps whenever the force dipped below the cap again (stretch_report.until_cap). (2) TESTER GAUGE: was the distance between the two NEAREST clamped points, meaningless for a curled piece (garter wale 0.23 mm of 8.8); now jaw centroids minus the grip depth, which is the inner-edge distance of a flat clamped piece (jersey course from flat ends: 10.95 vs 10.53 mm). Effect of (1) + (2) on the m3 pulls, Singal-protocol nu (paper): jersey c 0.283 -> 0.334 (0.420), jersey w 0.200 -> 0.612 (0.412) OUT, rib c 0.095 -> 0.099 (0.205), rib w 0.183 -> 0.353 (0.289), garter c 0.326 -> 0.426 (0.561) now IN, garter w 0.006 -> 0.040 (0.177) now IN, seed c 0.313 -> 0.529 (0.435), seed w 0.219 -> 0.341 (0.165) now OUT; curve RMS better in 3, worse in 5. Not chosen for the outcome: (1) is the paper's protocol, (2) is what a tester measures. No break force changes. (3) RESUME OF A FOLD forgot where the touching yarns had stuck: a 4 + 4 round run now follows an 8 round run to 5e-7 in energy (without the memory 9e-4). (4) STALL RULE: a free piece that only spins or drifts no longer counts as moving (relax_state.own_move); the shape criterion is unchanged. Singal's samples: Taitexma knitting machine, 31 x 31 stitches (p. 16); the paper does not say how the edges were finished.
- S10 22 Dec 09:10 YARN LENGTH CHANGE (deliverable 2) RE-MEASURED. The colours carried each loop's borders by the points where yarns touch; a touching point wanders along the yarn without any yarn changing loops, and that was read as migration. Now a loop's borders are the middles of its sinker loops, located from the steep legs of the loops themselves, the same way in the build and in the relaxed piece (measure_migration.loop_material_shape). Known-answer test: exact for a turned piece, 0.7 % mean and 1.7 % largest error when neighbouring loops differ. m3 interior loops, median |change| (old measure): jersey 1.7 % (5.8), rib 0.45 % (2.2), garter 0.5 % (0.1), seed 0.2 % (0.1); 95th percentile jersey 4.7 % (16.9), rib 1.0 % (11.0), seed 0.9 % (14.8). Reading: relaxation moves almost no yarn between interior loops; the change sits in the edge loops (up to 14-31 %). Any earlier statement about interior migration patterns is WITHDRAWN.
- S10 22 Dec 09:10 CURL AND FOLD AGAINST REAL KNITS (m3 folds; total turning of the loop-centre surface from side to side / bottom to top). Plain jersey must curl "towards the face at the top and bottom and towards the back at the sides" (Spencer 2001, PDF p. 90), and a piece with Nw / Nc below about 2 curls at the sides only (Tajiri et al. 2024 p. 2): model sides 259 deg to the BACK, top / bottom 66 deg to the FACE: right directions, side curl dominant. 1 x 1 rib "lies flat without curl when cut" and "relaxes by approximately 30 per cent compared with its knitting width" (Spencer PDF p. 95): model 0 and 5 deg, width -42 %. Garter -26 % in length, seed +22 % in width: both cupped towards the face by 23-75 deg where a balanced knit should lie flat. Hypothesis to test on m4: the old bind-off / cast-on ties cannot stretch, so a piece that grows is held at its first and last courses and domes.
- S10 22 Dec 09:03 JUDGED t-anas-24-w-m3-c: SETTLED at round 6514 (E 3.46594 -> 3.4652 since the resume), exit 2 = Munden only (wale spacing +14.6 %), unravel strict mean 0.18. Reference only: old edge ties, and TPI 19.44 where Anas gives 18. PUSHED t-garter-12-m4 (auxetic-yarn-1222090254-k, --edges bound). Pre-registered: the piece lies flatter than m3 (sides 51 deg, top / bottom 23 deg towards the face) if the inextensible edge ties caused the cupping; unchanged or larger = the hypothesis is wrong.
- S10 22 Dec 09:27 INDEPENDENT VALIDATION DATA (K: collect it online, by the sourcing rules). New, never used by this project before: (1) Sitotaw 2017 (doi:10.1155/2017/4310782; data/benchmarks/sitotaw2017_cotton_strength.csv): 100 % cotton jersey and 1x1 rib pulled to rupture in both directions. Another count (Ne 28) and no strip width given, so RATIOS are compared, not N/cm. (2) Chang et al. 2026 (arXiv:2611.19317): randomly patterned knit / purl fabrics, machine knitted; they are blocked (wetted and pulled taut), so only qualitative: relaxed patterns become wider than high, whatever the randomness.
  PRE-REGISTERED before any bound-edge (m4) pull exists, no model value to be changed because of them. Real ratios of the peak force: jersey wale / course 1.39; rib wale / course 3.2 (3.4 by Table 7); rib / jersey wale 1.47; rib / jersey course 0.64. Real order of the elongation at break: rib course (297 %) >> jersey course (135 %) > jersey wale (119 %) > rib wale (52 %). PASS = the same order of the four forces and of the four elongations, and each force ratio within 30 % (UNSOURCED band). The m3 wale pulls already miss one: rib / jersey first-break ratio 66.7 / 57.9 = 1.15 against 1.47 (first break, not peak force, and rib broke partly at the jaw).
- S10 22 Dec 09:41 JUDGED the bound-edge FOLD pilots: pre-registered check (1) PASSED for both. t-jersey-12-m4 settled in 1716 rounds (m3: 2533), all checks passed, unravel strict mean 0.12, 0 pass-throughs, SURFACE A/L^2 0.0479 (m3 0.0448; Singal 0.0497), sides 490 deg to the back, top / bottom 101 deg to the face (Spencer's directions). t-rib-12-m4 settled in 1487 rounds, Munden only (wale +15.8 %), unravel 0.11, flat, width -36 % (m3 -42 %; Spencer ~30 %), A/L^2 0.0238 = 0.50 x jersey (Singal 0.55, IN). t-liu-24-m3 also settled (reference, old edges). PUSHED: pb-rib-12-course-m4 (-1222093948-k), pb-rib-12-wale-m4 (-1222094038-k), t-jersey-12-bc-m4 (-1222094015-k; free jersey's course jaws would overlap by 0.48 mm), pb-jersey-12-wale-m4 (auxetic-yarn-1222094134-k). CANCELLED t-anas-24-o-m3 (Claude-started; old edges, wrong twist). Checks (2)-(5) are judged on the course pulls. WRITEUP 4.4 and its references now cite Sitotaw 2017 and Chang et al. 2026.
- S10 22 Dec 09:47 JUDGED t-garter-12-m4 (bound edges): settled in 1281 rounds (m3 4544), Munden only (course spacing +30 %), unravel strict mean 0.13, 0 pass-throughs. Area A/L^2 0.0411 = 0.86 x jersey m4 (m3 0.95; Singal 0.55 +-0.10): closer, still OUT. Length -36 % (m3 -26 %). CUPPING HYPOTHESIS HALF SUPPORTED: side turning 51 -> 28 deg, top / bottom 23 -> 24 deg unchanged, so the inextensible edge ties caused only part of it; the rest is open. PUSHED bx-garter-12-m4 (auxetic-yarn-1222094731-k; biaxial, --stop-at-break, step 0.01 / 0.005, --accept-failed-source). Pre-registered: at least 5 break-free converged steps; report nu_x with its spread, nu_y as unreliable if it scatters as in the pilot; the break force of a clip test is not a fabric strength.
- S10b 22 Dec 10:15 JUDGED t-jersey-12-bc-m4 (bound edges, flat course ends): settled at round 700, no failed checks, unravel strict mean 0.00 (max 0.03), SURFACE A/L^2 0.0518 (free-edge t-jersey-12-m4 0.0479; Singal 0.0497). It is the start of the jersey course pull. PUSHED t-seed-12-m4 (auxetic-yarn-1222101243-k, 10:13; same arguments as t-garter-12-m4). Ledger gate: no bound-edge seed fold exists; it feeds deliverables 1-5 for seed and is the start of bx-seed-12-m4 and the seed pulls. PRE-REGISTERED: settles, no failed checks except the Munden band, SURFACE A/L^2 / 0.0479 inside Singal 0.79 +-0.10, flat. If it does not settle or unroves, no seed biaxial is pushed from it.
- S10b 22 Dec 10:35 JUDGED t-seed-12-m4 (bound edges): settled (552 rounds), unravel strict mean 0.03 (max 0.22), flat (sides 2 deg, top / bottom 8 deg). Failed checks: Munden only (wale spacing +28.4 %, course spacing +18.4 %). SURFACE A/L^2 0.0494 = 1.03 x jersey m4 (0.0479); pre-registered 0.79 +-0.10: OUT. The model seed opens in both directions instead of contracting; cause open (PENDING 3), nothing tuned. PUSHED bx-seed-12-m4 (auxetic-yarn-1222103535-k; same arguments as bx-garter-12-m4), allowed by the pre-registered rule (settled, not unroved). Pre-registered: at least 5 break-free converged steps; report nu_x with its spread, nu_y as unreliable if it scatters; the break force of a clip test is not a fabric strength. Its NPR starts from a state whose area is OUT: say so wherever it is quoted.
- S10b 22 Dec 11:02 JUDGED bx-garter-12-m4 (biaxial, equal displacement, bound edges): PASSED the pre-registered check: steps 1-9 converged without a break (>= 5 asked); first break at step 10, drive 7.5 % (eps x 7.9 %, y 11.9 %, 2 yarn breaks, clip-test force not a fabric strength). Only the zero-strain step 0 is not converged. Force-probe NPR over steps 1-9: nu_x (xy) 0.12 rising to 0.43 at 6 %, then 0.35; nu_y (yx) 0.28 rising steadily to 0.73; area 0.17 to 0.49. Work averages from the run summary (as written, up to the stop): 0.33 / 0.55 / 0.42. Every value is positive: the model garter is NOT auxetic in biaxial tension. Limits: the source area is OUT (0.86 x jersey, Singal 0.55), course spacing +30 %; 12 x 12 sample; not validated against a biaxial experiment.
  PUSHED pb-jersey-12-course-bc-m4 (auxetic-yarn-1222110000-k, 11:00; start t-jersey-12-bc-m4; same arguments as the m3 pull). Ledger gate: replaces the withdrawn m3 break force (deliverables 2-5). Pass criteria: the 09:00 pre-registration (>= 95 % looped at the first break, break in a fabric yarn, edge yarns < 20 % of the force, nu in Singal's range within 0.05 of m3).
- S10b 22 Dec CORRECTION to the 11:02 entry on bx-garter-12-m4: the step-count check passed, but the NPR values are PROVISIONAL and "NOT auxetic in biaxial tension" is WITHDRAWN as a finding. The run's own probe asymmetry (stretch_test.py: 0 = linear, ~1 = the +h and -h force responses disagree; AUDIT A38) is 1.0 for x at all of steps 1-9 and for y at steps 3-9 (0.37 and 0.91 at steps 1-2). The central difference therefore averages two responses that disagree. Cause not known. Candidates to test: the base force is evaluated without a solve, so each probe solve may also release residual force; friction hysteresis; probe size 0.005. bx-seed-12-m4 runs with the same probe: check its asymmetry first. bx-jersey-12 did not record the asymmetry, so its probe NPR is unchecked on this point. No further biaxial push until the cause is understood.
- S10b 22 Dec 12:02 JUDGED bx-seed-12-m4 (biaxial, bound edges): the step-count check passed (steps 2-17 converged without a break; first break at step 18, drive 15.5 %, eps x 19.4 %, y 23.7 %, 6 yarn breaks), but the NPR is NOT USABLE YET. (a) Probe asymmetry is 1.0 for x at every step and for y at all but two: the same fault as bx-garter-12-m4. (b) The opposite edges do not balance in y: bottom 0.43 N against top 3.76 N at step 17, about 9:1, while left and right agree to 0.01 N. A static piece needs equal and opposite edge forces, so either some of the force is not counted at the clips or the state is not in equilibrium. Garter shows it more weakly (4.93 / 6.32 N at step 9). Raw values, provisional: nu_x -0.05 to 0.20, nu_y 0.17 to 1.25; the slightly negative nu_x at steps 3-5 is NOT evidence of auxetic behaviour. Next: find where the missing y force goes and why the +h / -h probes disagree, before any further biaxial push.
  PUSHED pb-garter-12-course-m4 (auxetic-yarn-1222120016-k, 12:00; start t-garter-12-m4; same arguments as the m3 pull). Ledger gate: replaces the withdrawn m3 break force (deliverables 2-5). Pass criteria: the 09:00 pre-registration.
- S10b 22 Dec 12:25 JUDGED pb-rib-12-wale-m4 (bound edges, curled start, torn at grip strain 1.21). Pre-registered pull checks: (2) looped share 1.00 up to the break: PASS; (3) first cuts in course 1, not an edge yarn (edge yarn strain 0.02 %): PASS, but all 7 cuts sit at or beside the near jaw (gauge -0.001 to 0.065), so the force is a LOWER BOUND of the fabric strength; (4) edge yarns 0 N: PASS; (5) Singal-protocol nu, preconditioned, 0.333 against m3 0.353: within 0.05. Curve RMS against Singal rib wale 0.137 (m3 0.234), mean difference +0.004, 26 points, strain 0.03-0.53. First break = peak 56.6 N = 29.7 N/cm (m3 66.7 N = 35.0 N/cm). Grip imbalance / force: median 0.00, largest 0.03.
  WEAK POINTS: 24 of the 57 steps before the break stopped at the round cap (not converged), all of them from grip 0.66 on; report warning of a possible snag (closest axes 0.636 x 2R, below the stiff core); model force knee at strain 1.07 against Singal 0.41; phase-1 work-nu 0.423 against 0.286; phase-2 work-nu -0.43 against +0.201, which rests on those unconverged steps and is NOT evidence of auxetic behaviour. The wale pull was sound with m3 edges too: the decisive check is the rib COURSE pull.
  PUSHED pb-garter-12-wale-m4 (auxetic-yarn-1222121914-k, 12:20; start t-garter-12-m4; rib wale arguments). Ledger gate: garter wale deliverables 2-5 with bound edges; pass criteria as above.
- S10b 22 Dec 12:31 pb-garter-12-wale-m4 REFUSED at step 0: the jaws would overlap by 3.53 mm in the curled state; no pull was run. PUSHED t-garter-12-bw-m4 (auxetic-yarn-1222123037-k; t-garter-12-m4 arguments + --bar-ends wale --bar-rows 2, the documented remedy, as t-jersey-12-bc-m4). Ledger gate: only a mu 0.2 version (m2, DEAD) existed. Expected: settles with no failure other than Munden, and the jaws clear; then the garter wale pull starts from it.
- S10b 22 Dec 12:50 JUDGED t-garter-12-bw-m4: settled, Munden only (course spacing +18.7 %), unravel strict mean 0.03 (max 0.09), SURFACE A/L^2 0.0427. PUSHED pb-garter-12-wale-bw-m4 (auxetic-yarn-1222124814-k, 12:48; rib wale arguments; pass criteria as the rib wale pull).
  BIAXIAL FORCE FAULT, PART 1 EXPLAINED (corrects the 12:02 entry): the top / bottom "imbalance" is not a loss of equilibrium. force_bottom / top / left / right_N in biaxial_curve.csv are forces conjugate to each clip's own FAN direction (clip_groups: 0 deg at the side centre to 45 deg at the corners), not the normal pull on the edge. Evaluated on the saved last states (no solve): seed Fy bottom -0.435, top +0.395, left +0.021, right +0.020 N, free yarn -0.002; garter Fy -1.326 / +1.288 / +0.019 / +0.022, free -0.003 N: balanced. The seed run reports 0.34 / 3.97 N for the same state. The columns tension_x / tension_y_N_mm and the NPR probes use the NORMAL forces. force_N is conjugate to the drive, so the work stands, but it is not an edge load. CONSEQUENCE, NOT FIXED YET: scripts/tools/two_phase.py lines 66 and 125 divide the fan forces by the edge length as if they were tensions; they should use the tension columns (then update tests/test_two_phase.py and test_two_phase_tare.py). Two-phase biaxial results so far are affected.
  PART 2 OPEN (probe asymmetry): by its formula the value is 1 only when the +h and -h slopes have opposite signs, i.e. both probe solves shift the force the same way from the base state. HYPOTHESIS, not tested: the base force is taken without a solve, so further relaxation is common to both probes and cancels in the central difference; the NPR could then be sound. Test on Kaggle: one probe solve at h = 0 as the base, plus h / 2. Until then the biaxial NPR stays provisional and no biaxial run is pushed.
- S10b 22 Dec 13:05 CORRECTION to the 12:50 entry: scripts/tools/two_phase.py has NO tension bug. axis_lock already prefers the tension columns (normal forces) and uses the fan forces only for old files without them, and tare must use the fan forces because the logged work is conjugate to them. No code changed there; two-phase biaxial results are not affected by this point.
  RIB WALE PHASE-2 nu -0.43 EXPLAINED (pb-rib-12-wale-m4): an edge effect. From grip 0.86 to 1.02 the outermost wales come loose at the cut sides and flare out (last wale 3.69 -> 5.18 mm from the centre, its neighbour 3.55 -> 2.74), and the waist width (2nd-98th percentile of all points) counts them. Without the outermost wale on each side the waist narrows, 6.99 -> 4.71 mm.
  BUG FOUND AND FIXED, stretch_report.centre_line_widths, WALE pulls only: the 12 points exactly on the far edge became a 13th column, so the "second line in" on that side was the outermost wale. Every centre-line nu of a wale pull quoted before this entry is wrong; course pulls are not affected. Re-reported (old -> new): rib m4 0.344 -> 0.307, rib m3 0.308 -> 0.265, jersey m3 -3.144 -> 0.419, garter m3 0.304 -> 0.380, seed m3 0.442 -> 0.442. Test added (test_stretch_singal). The waist (Singal-protocol) values and the break forces do not change.
  NEW two-phase work-nu on the centre-line width beside the waist one (report, deliverables table, web page), with the same A37 screen. Phase 2, waist / centre: rib m4 -0.432 / 3.368, rib m3 0.267 / 2.807, jersey m3 1.145 / 2.842, garter m3 1.181 / 0.729, seed m3 1.122 / 0.434: all five flagged ill-conditioned. A 12 x 12 wale pull gives NO reliable phase-2 nu.
  JUDGED pb-jersey-12-wale-m4 (bound edges, torn at 1.06): looped share 1.00 PASS; first cuts in fabric courses 2 and 9, inside the gauge (0.178, 0.959), PASS; edge yarns 0 N PASS; nu pre 0.416 against m3 0.612: check (5) FAILS (limit 0.05). First break = peak 58.1 N = 30.5 N/cm (m3 57.9 N). Against Singal jersey wale: RMS 0.780, bias -0.746, 10 points (m3 0.427 / -0.406): OUT and worse. The rolled sides unroll during the pull (tape width rises to +8 % by grip 0.12), so the model widens where Singal's sample narrows. Only 19 of 41 steps before the break are balanced (grip imbalance / force: median 0.25, largest 0.53; m3 37 of 41) and the report warns of a possible snag: the nu is not reliable, the force only with the 12 % imbalance of the last step.
  PROBE CHECK: stretch_test.probe now solves the base force at h = 0 under the probe's own clip condition and restores the friction history; the probe values themselves are not changed. PUSHED bx-garter-12-m4-probe (auxetic-yarn-1222125929-k, 12:59; start t-garter-12-m4, drive to 4 %, --biax-probe-diag). Feeds deliverable 4 (biaxial NPR). PRE-REGISTERED: if the asymmetry falls below 0.5 at steps 1-4 and nu_x / nu_y with h / 2 are within 0.05 of h, the force-probe NPR of bx-garter and bx-seed is accepted; otherwise it stays provisional and the probe method is changed. Both limits UNSOURCED screening values.
- S10b 22 Dec 13:10 CORRECTIONS to the 13:05 entry on pb-jersey-12-wale-m4: (a) the fitted nu 0.416 is INSIDE the acceptance band of Singal's Supp. Table 12 value (0.412); only the CURVE is OUT (RMS 0.780). The match is not evidence: the model line runs to strain 0.74 where the paper's data stop at 0.21, the model starts negative (-0.46 at strain 0.03, paper +0.67) and 19 of 41 steps are balanced. (b) the break is MIXED by deliverables.strength_status (1 of 2 first cuts at the jaw): 58.1 N is a lower bound.
  FINAL TABLES (pending 6): scripts/tools/final_tables.py reviewed and finished for the bound-edge set (default --tag m4; two-phase values without the edge stitches; runs judged but kept out of the tables are named as such; no score below 3 cells). docs/RESULTS_FINAL.md regenerated: 4 relaxations, 2 wale pulls so far. Regenerate it after every verdict. tests/test_final_tables.py passes, but its check of the report's numbers is SKIPPED, and says so, until docs/WRITEUP.md is rewritten with the generated tables.
- S10b 22 Dec 13:39 REVIEW BY A READ-ONLY AGENT (Opus 5.6, xhigh; K's request). Claims checked here against the logs, code and older notes before acting:
  (1) CONFIRMED: the m4 rib / garter / seed folds started from a BROKEN GUIDE STAGE. Stage 1 left the yarn strained 8.09 / 6.54 / 8.37 % (breaking strain 6.25 %) and was kept, because shell_fold.run_stages exempted stage 1 from the strain guard; stage 2 was undone, so the guide stopped at 0.10 of its path. The L-BFGS stages of 17 Dec (t-rib-12, t-garter-12, t-seed-12) had 0.82 / 0.37 / 1.96 % at stage 1. S7 had decided to keep L-BFGS stages for production (note after line 2258, item 4); later runs used pn for everything. Jersey m4 is not affected (stage 1 at 0.09 %, guide to 0.40).
  (2) CONFIRMED: the garter target 0.55 was already rejected on S6-S7 (line 2258: Singal's other yarns give garter 0.55-1.18, rib 0.53-0.79, seed 0.72-1.06). S10 forgot it. CONSEQUENCE: no physics change for the garter / seed area; the cotton verdicts stay as they are, with the range of all yarns beside them, stated as added after the results were seen. The m4 rib (0.50) is BELOW that range, so its "IN" is flattering. The range in line 1673 (seed 0.75-1.31, garter 0.80-1.09) is wrong against line 2258.
  (3) Reported by the agent, NOT checked here: both wale "snag" warnings come from the clamped rows; the interior rib and seed energies of m4 are 1.5-4 % above the clean-guide runs; the seed biaxial fails a symmetry test of its own constants whatever the garter probe says.
  FIXED: the strain guard covers stage 1 (undone at stage 1 = no guide, printed). FIXED in stretch_test.probe_diag: the h / 2 variant follows the main probe's reset rule, and the forward variants use a base solved at h = 0. CANCELLED bx-garter-12-m4-probe (Claude-started): it could not separate probe size from friction reset.
  PUSHED t-rib-12-m5 (auxetic-yarn-1222133839-k): as t-rib-12-m4 but --solver lbfgs --final-solver pn (numerical, no physics change). PRE-REGISTERED for m5 rib / seed / garter: every kept guide stage below 6.25 % yarn strain; the guide goes beyond 0.10; settled; unravel strict mean < 1; interior energy per stitch not above m4. Accepted on these, NOT on the area. Agent's predictions, for the record: A/L^2 rib ~0.030, seed ~0.044, garter ~0.041. If accepted: rib and seed pulls are repeated from m5; the garter pulls are kept if its area moves by less than 5 %.
  BLIND TEST (Sitotaw), first two bound-edge forces: rib / jersey wale 56.6 / 58.1 = 0.97 against 1.47: OUTSIDE the pre-registered 30 % band (m3 1.15 was inside). Both forces are lower bounds (jaw breaks), and the rib one comes from the faulty m4 fold. Recorded, nothing tuned.
- S10b 22 Dec 13:55 GUIDE STAGE 1 IN THE OTHER FOLDS (largest yarn strain, guide end): jersey m4 0.09 %, 0.40; garter bar ends m4 1.48 %, 1.00: clean. Jersey bar ends m4 6.10 %, 0.10: under the limit, but the same symptom, so it is folded again as t-jersey-12-bc-m5 (READY); its running course pull (pb-jersey-12-course-bc-m4) is kept only if the m5 area moves by less than 5 %. m3: rib 6.26 % and seed 7.85 % at stage 1 (seed guide 0.10): the m3 rib and seed had the fault as well. The garter wale pull (from the bar-ends fold) stands.
  SNAG WARNING of the two m4 wale pulls: CHECKED, not a snag of the pull. The closest axes at the break (rib 0.6363, jersey 0.6279 x 2R) equal the value at the first step exactly. stretch_report now prints a note instead of a warning in that case; m3 rib (0.6918 -> 0.6821) is a real decrease and keeps its old wording.
  FINAL TABLES: default set = m4 and m5 together (run_verdicts.csv decides); Singal's range over all yarns beside the cotton value, named as added afterwards; the friction table compares mu 0.2 (m2) and 0.5 (m3) with the same older edges (it compared bound with old edges before).
  test_biaxial_probe_e2e passes with the corrected probe variants.
- S10b 22 Dec 14:25 JERSEY WALE GRIP IMBALANCE (pb-jersey-12-wale-m4): balanced to grip 0.28; from 0.32 on the two grips differ in most steps, 10 extra solves do not close the gap although each solve reports converged; 6.3 N at the last step before the break (m3: 4.1 N). Cause not found: the per-step solver state is not saved, only the torn state, so it cannot be examined after the run. HYPOTHESIS: the friction anchors and the turned rest curvature are updated after each solve, so the state is at rest for the old set and not for the new one. Reported as an uncertainty: the strength table now gives half the grip difference (jersey wale 58.1 +- 3.1 N, rib wale 56.6 +- 0.7 N).
  WEB PAGE: short_fold.py still folds with --edges turns and --solver pn for the guide stages, i.e. the faulty first stage of the m4 rib / garter / seed folds. To change to --edges bound --solver lbfgs --final-solver pn (with tests/test_simulate_args.py) once t-rib-12-m5 is judged.
  AGENT (Opus 5.6, xhigh, K 14:1x): rewrites docs/WRITEUP.md and checks every citation against the PDFs. Until it reports, no other work writes docs/WRITEUP.md: run final_tables.py with --out on a scratch folder.
- S10b 22 Dec 14:55 JUDGED t-rib-12-m5 (L-BFGS guide stages, pn final): settled at round 2277. Pre-registered: every guide stage below 6.25 % yarn strain PASS (largest 0.54 %); guide beyond 0.10 PASS (1.00); unravel strict mean 0.14 PASS; energy per inner stitch not above m4 MISSED by 1.1 % (41.06 against 40.62 x 1e-3 N mm), while the total energy is LOWER (5.1185 against 5.1530). ACCEPTED as the production state because its guide followed the method without overstraining the yarn; the miss is recorded, not explained. Area A/L^2 0.0249 (m4 0.0238, +4.6 %) = 0.52 x jersey: the agent's prediction (~0.030) was WRONG, so the faulty stage explains only a small part of the rib's narrowness.
  JUDGED pb-garter-12-course-m4: THE CLOSED EDGES HOLD IN A COURSE PULL (first one that does not unrove). Looped share 1.00 up to the break; first break in fabric course 6 in the middle of the gauge (0.455-0.547) at grip 1.40: 24.4 N = 17.6 N/cm; peak 36.3 N = 26.2 N/cm at 1.65; edge yarns 0.00 N; all 40 steps before the break converged, 38 of 39 balanced. nu preconditioned 0.548 against Singal 0.561: IN (m3 0.426, so the "within 0.05 of m3" check fails; the m3 piece unroved). Curve RMS 0.249, bias -0.240 over strain 0.07-0.61: the shape of the curve is still low at small strain. Phase 2 ill-conditioned. The source fold had the faulty guide stage: kept if t-garter-12-m5 moves the area by less than 5 %.
  PUSHED t-seed-12-m5 (auxetic-yarn-1222144833-k) and t-jersey-12-bc-m5 (auxetic-yarn-1222144859-k), criteria as pre-registered at 13:39.
  REPORT AND CITATIONS (agent, Opus 5.6 xhigh): docs/WRITEUP.md rewritten (78 -> 48 KB, ten generated table blocks, 33 references). Checked here: IS 834:2006 Table 1 p. 2 read = 13.0 cN/tex minimum for carded HOSIERY yarn >= 59 tex; the project's 13.5 is IS 13683, a weaving-yarn standard. Yarn load at Ne 10 7.68 N instead of 7.97 N (-3.7 %). The value is NOT changed: K decides. Wording corrected without a change of value: Assefa Table 1 is on p. 64; Behera does not corroborate 13.5; the elongation at low twist is not known to be higher; El Messiry's range. The other page checks are the agent's own and were not repeated here.
- S10b 22 Dec 15:00 WEB PAGE FOLDS NOW LIKE PRODUCTION: short_fold.PROD --edges bound (was turns), Kaggle CPU solver lbfgs stages + pn final (was pn). Evidence: t-rib-12-m5 and pb-garter-12-course-m4. tests/test_simulate_args.py updated, passes. NOT yet done: a full click-through on the page with a new matrix.
- S10b 22 Dec 15:30 YARN STRENGTH 13.5 -> 13.0 cN/tex (K: "it can be 13 cN/tex"): IS 834:2006 Table 1 (hosiery yarn) for every count (yarn_defaults.IS834_CARDED); Ne 10 7.68 N; E 1973 -> 1900 MPa; EI unchanged. NOT a benchmark fit: a better source. Folds made at E 1973 remain valid starts (yarn strain ~0.01 %; a pull sets its own E). Every pull is to be (re)made at 13.0; the four judged m4 pulls stay in the tables until their replacement lands and must not be mixed with 13.0 forces in the write-up.
  WEB FORM (K: optional parameters, defaults otherwise): section "Optional parameters": empty boxes, default in grey; new yarn strength (cN/tex) and yarn breaking strain (%), passed to the fold and to every pull (SimBody.tenacity / break_strain_pct -> sim_suite -> stretch_test); the E box is gone (E follows from the two). Tests: test_simulate_args extended; ten test files pass; page checked in a headless browser.
  JUDGED t-seed-12-m5: settled at 686; guide 1.00 with at most 1.46 % strain; unravel 0.03; area 0.0492 = 1.03 x jersey, UNCHANGED from m4 (0.0494). Energy: total 7.1062 against 7.0841, inner stitches 52.41 against 52.07: both 0.3-0.7 % ABOVE m4, so that pre-registered check is missed. Accepted for the same reason as rib (guide followed without overstraining the yarn). CONCLUSION: the faulty guide stage did NOT cause the seed or rib area; the agent's claim (predictions 0.044 / 0.030) is contradicted for both.
  JUDGED pb-garter-12-wale-bw-m4 (13.5 cN/tex): looped 1.00; first break in course 6 in the gauge (0.487-0.632) at grip 0.91, 61.3 N = 32.2 N/cm; 48 of 48 steps balanced; 46 of 49 steps before the break at the round cap (not converged); nu preconditioned 0.285 against Singal 0.177: IN (0.108); curve RMS 0.652: OUT; phase 2 ill-conditioned.
  CANCELLED (Claude-started): pb-rib-12-course-m4 and pb-jersey-12-course-bc-m4: old folds and old strength, both to be repeated in any case; the edge question is answered by the garter course pull. PUSHED at 13.0: pb-rib-12-course-m5, pb-rib-12-wale-m5, pb-seed-12-course-m5. Pass criteria: looped >= 95 % at the first break, first break in a fabric yarn, edge yarns < 20 % of the force.
- S10b 22 Dec 16:15 K: "a proper simulator which gets me npr and folds very good for any settings". PRIORITY CHANGE: random unseen inputs through the page's own path ("surprise test", ~8 entries, 24 Dec, pass rules first) go before the Liu pulls and the second Anas orientation.
  AUTOMATIC RESCUE (sim_suite --rescue, webui stretch, short_fold --reuse-shell): a page pull refused because the jaws would overlap is folded again with flat ends (same shell guide, --bar-ends <direction> --bar-rows = rows in each jaw) and pulled from there; the refused record is kept as strain/<dir>-refused; refused twice = an error; the page says so beside the result. Tested with stand-ins (test_sim_suite_gate), not yet on a real run.
  JUDGED t-jersey-12-bc-m5: settled at 627, no failed checks, guide to 0.30 (stage 3 at 5.68 %, stage 4 undone), unravel 0.00, area 0.0506 (m4 0.0518). Energy 14.618 against 14.446 (+1.2 %): that pre-registered check is missed, as for rib and seed; accepted for the same reason. PUSHED pb-seed-12-wale-m5 (auxetic-yarn-1222160801-k).
- S10b 22 Dec 16:35 SURPRISE TEST, PRE-REGISTERED before any of its runs (K: any settings). Eight random fabrics drawn once, seed 20261224 (scripts/tools/surprise_inputs.py -> data/surprise_inputs.json): random repeats of 2-6 x 2-6 stitches, Ne 6-30, twist multiplier 3.2-4.0, densities inside the span where the loop builder keeps the yarns outside their stiff core. Entered through the page's own path (build, Simulate, Uniaxial Test in both directions), all defaults, nothing adjusted by hand for one fabric.
  A FABRIC PASSES if (1) it builds without a "Too dense" line; (2) its relaxation comes to rest with an unravelled mean below 1 loop and no yarn passed through another; (3) both pulls reach the first yarn break, the automatic flat-end fold allowed, with >= 95 % of the stitches looped; (4) Poisson's ratio and force are reported for both directions, and the two clamps are balanced in >= 80 % of the steps before the break; (5) the trust lines on the page state every shortcoming that is present. RESULT = passes out of 8, quoted as it falls. The 80 % is an UNSOURCED judgement. A general fault found this way may be fixed; then ALL eight are run again and both counts are reported. It tests completion, NOT accuracy: none of these patterns has a published measurement.
  PAGE CHANGES for it: "How far to trust this result" lines (webui _trust: density against the yarn's stiff core, tested setting or not, came to rest, published pattern or not, settled / balanced steps, looped share, break at a clamp); pattern repeats automatic (each direction to at least 12 stitches; a single number made a 2 x 5 pattern 4 courses high); the form starts at CPI 22 / WPI 16, the tested setting (was 14 / 18). Tests: test_trust, test_auto_repeats. A new combination of yarn and density needs 2 to 4 minutes of loop fitting on the laptop once, then it is stored (scripts/cell_cache).
- S10b 22 Dec 16:40 JUDGED t-garter-12-m5: settled at 2166; every pre-registered check PASSED, energy included (total 7.8197 against 7.8863, inner stitches 62.16 against 62.99): the clean guide found a lower state. Area 0.0383 = 0.80 x jersey (m4 0.0411 = 0.86): -6.8 %, more than 5 %, so both garter pulls are repeated from m5 (needed for 13.0 cN/tex in any case; the wale pull needs flat ends). Cupping 38 / 51 deg remains. PUSHED pb-jersey-12-course-bc-m5 (auxetic-yarn-1222162145-k).
  LOOP BUILDER FAULT FOUND BY THE SURPRISE FABRICS (mesh only, no run yet): the cell fit (Wadekar's 8 cells) never sees the distance between a stitch and its knit / purl neighbour; at some spacings cells 5-8 end with two yarns almost on one another. Smallest distance / 2R of the fresh fits: surprise-1 0.93, -2 0.03, -3 0.09, -4 0.68, -5 0.37, -6 0.94 (-7 and -8 not fitted yet); stiff core 0.71-0.74. FIX (build_knit.rescaled_cells): only when the fit is inside the stiff core, seven stored loop shapes (base_cells.json) are stretched to the setting and the one that clears best on this piece is used; meta.json records it (cells_rescaled). After the fix: -2 0.75, -3 0.79, -4 0.76. surprise-5 reaches 0.72 against 0.738: too tight for its yarn, the page says so, and it FAILS rule (1) of the pre-registered test; the draw and the rule stay. The fix was made before any surprise run. The production settings are not touched (jersey identical to 1e-5 mm; seed keeps its own fit).
  LIMIT: the fit of cells 5-8 is not the same on every machine: the seed mesh built on the laptop and on Kaggle differ by up to 0.29 mm (mean 0.03) and 1.2 % in yarn per loop (7.49 / 7.41 mm); smallest distances 0.734 / 0.741. The page builds on the laptop, the production runs were built on Kaggle. To state in the report as part of the scatter.
- S10b 22 Dec 17:40 JUDGED pb-rib-12-wale-m5, the first FINAL pull (m5 fold, 13.0 cN/tex): looped 1.00 PASS; first break in fabric course 9 PASS, 13 cuts from the far jaw (0.966) into the gauge (0.815), so the force is a LOWER BOUND; edge yarns 0 N PASS. First break 51.5 N = 27.0 N/cm at grip 0.97, peak 53.8 N = 28.3 N/cm. nu preconditioned 0.363 against Singal 0.289: IN; curve RMS 0.172, bias +0.117 over 26 points (m4 0.137 / +0.004: the better m4 fit was not reproduced by the cleaner fold); centre line 0.337. Phase 2 ill-conditioned. 47 of 50 steps balanced; 14 of 51 before the break at the round cap (m4 24 of 57). Against m4 (56.6 N at 13.5 cN/tex): -9 %, of which the yarn strength explains 3.7 %; the rest is the other fold, i.e. scatter between two starts of the same fabric.
  PUSHED pb-garter-12-course-m5 (auxetic-yarn-1222173352-k). Our cost-efficiency agent was cut off by a network failure at 17:24 and resumed at 17:33.
- S10b 22 Dec 17:55 SURPRISE TEST BROUGHT FORWARD to the night of 22-23 Dec, before the Anas fold (K: "no wasted slots"; wants to know tomorrow). ONE DEVIATION FROM THE 16:35 RULES, recorded before any run: the page runs one job at a time and its shell step runs on the laptop, so eight fabrics cannot go through the page itself overnight. They are pushed with the page's own settings and arguments (short_fold.PROD + CPU; repeats, twist and density as typed) in the --shellfold lane, and pulled with sim_suite.TO_BREAK + the page's options; a refused pull gets the flat-end fold the page would make. At least one of the eight is ALSO run through the page from the build to the pulls. Folders t-surprise1-m5 ... t-surprise8-m5 are prepared.
- S10b 22 Dec (evening) CLAMP FORCE ERROR FOUND AND FIXED; corrects the 13:05, 13:10 and 14:25 entries on the unequal clamps. stretch_test.force() took a central difference with h = 1e-3 R; two pressed yarns overlap their stiff core by only about 1e-5 R, so every core contact between a clamped and a free point added up to kc h / 4 = 1.5 N. Proof on saved solver states, no solve: pb-rib-12-wale-m4 last state, h = 1e-3 R gives the logged -0.438 / +1.402 N exactly, the derivative of the same energy gives 0.264 / -0.002 N. The clamps were in balance: jersey wale m4 40 of 40 steps before the break (log 19), m3 40 of 40 (log 37). The friction / rest-curvature hypothesis of 14:25 is WRONG (the rest curvature is 0 in every production run). Corrected first break, wale: jersey m4 58.1 -> 54.6 N, m3 57.9 -> 56.3, garter m3 46.8 -> 48.9, garter bw m4 61.3 -> 61.8, rib m4 56.6 -> 57.2. Poisson's ratios do not change (0.416 -> 0.417). The +- half grip difference of the strength table is withdrawn. Rib / jersey wale 0.97 -> 1.05 (blind test limit 1.47 - 30 % = 1.03; both are lower bounds from superseded folds).
  ROUND CAP: in 183 of 184 capped steps of six wale pulls the fastest point is the free end of a yarn at a cut side; it travels about 28 R per step = 100 rounds x the step bound 0.289 R.
  JERSEY WALE: total turning of the four middle courses 591 deg at rest and 533 deg at the last step before the break (about 590 and 530): the piece does NOT unroll (corrects 13:05). RMS against the paper 0.10 to 0.78 when the strain is zeroed at 1 to 40 % of the force cap.
- S10b 22 Dec 18:10 CLAMP FORCE ERROR, CHECKED BY THE MAIN SESSION AND APPLIED. Own check on two saved solver states, no solve, steps 1e-3 to 1e-8 R: rib wale m4 -0.4380 N / imbalance +1.4019 at 1e-3 R (= the logged row) and 0.2639 / -0.0024 at every step from 1e-5 to 1e-8 R; jersey wale m4 0.4098 -> 0.4094. The offline correction (scripts/tools/fix_grip_force.py --in-place; logged files kept as *_logged) gives the same end values. CORRECTED: rib wale m5 first break 51.5 -> 52.1 N, peak 54.7; jersey wale m4 58.1 -> 54.6 N; garter course m4 24.4 N unchanged; garter wale bw m4 61.3 -> 61.8 N; balanced steps 51 of 51, 41 of 41, 39 of 40, 49 of 49. Poisson's ratios unchanged (0.363 / 0.417 / 0.548 / 0.285). WITHDRAWN: "+- 3.1 N" for jersey and the statement that its ratio is unreliable because of unequal clamps; it stays weak evidence because the piece stays rolled (own measurement: turning over courses 4-7 591 deg at rest, 562 at grip 0.28, 533 at 0.74; width along the surface 16.5 -> 9.5 mm).
  EVERY PULL PUSHED BEFORE 18:00 ON 22 DEC still logs the old force: after fetching, run fix_grip_force.py --in-place on it, then stretch_report.py. New pulls write grip_h into stretch_summary.json and are left alone.
  ALSO APPLIED from the agent (each read here; new and old page tests pass): page wale pulls stop when the force has halved after the peak (--tear-frac 0.5; the peak was unchanged in the 20 saved wale pulls that ran on: the agent's count); the page's Biaxial Test stops at the first break with half steps; a fold cut off at the Kaggle time limit continues by itself; a fabric the pull would refuse is named before a session is spent; hopeless densities are answered in seconds; typed repeats above 8 work; plain error texts; report statements on strength, rolled jersey, clamp levelling, capped steps; no correlation coefficient below 8 cells.
  NOT APPLIED: a local copy of three.js (the page is empty without internet); a limit on the number of stitches (576 took 7 to 13 h; up to 3600 are accepted). OPEN A/B, worth ~0.8 h: garter wale m5 with --rounds 40 --stop-at-break against the normal run; PASS = fitted nu within 0.02, first break within 2 %, every step balanced. 12 judge questions with answers: copied to docs/JUDGE_QUESTIONS.md; items marked (*) need the final values.
- S10b 22 Dec 18:30 SUGGESTIONS OF THE GHOST SESSION (D:\suggestions\2026-12-22_cheaper-runs, FINAL 18:21; K: read before the surprise runs). APPLIED after reading: scripts/kaggle/yarn_pack.py (up to 4 independent jobs side by side in ONE Kaggle session: a job uses about one core, a session has about four; status / fetch work folder by folder; NEVER RUN ON KAGGLE YET), the guard in yarn_kaggle.py, biaxial --resume keeps its own yarn (was refused since the strength changed), --level-rounds (default unchanged). It confirms independently: the clamp-force fault and the step 1e-7 R; --tear-frac 0.5 for wale pulls (0 of 20 finished pulls would lose their peak) and NEVER for course pulls (7 of 20 would).
  ROUND CAP (its count): capped steps took 63 % of the hours before the first break over all pulls, 97 % in garter wale bw m4. The open A/B must run as --rounds 40 --level-rounds 100 --stop-at-break: with 40 rounds alone the jaw levelling goes one stage further and the pull starts from another state. Both arms fit in one packed session.
  REPEAT RUN (its laptop run, jersey wale m4 source, correct force, to the first break): break at grip 0.750 (0.760), force before the first cut 58.9 N (56.9 corrected), extra solves 4 (225); nu differs by up to 0.060 at grip 0.06 and 0.046 from 0.14 on: scatter between two machines, to be stated in the report.
  OPEN IDEAS, untested: --predictor secant; --pn-lazy 8 on relaxations (20-32 % of the pn phase; not for the surprise folds, never for pulls); --balance-tol 0.05.
- S10b 22 Dec 19:15 HANDOVER TO S11. Running: pb-rib-12-course-m5, pb-seed-12-course-m5, pb-seed-12-wale-m5, pb-jersey-12-course-bc-m5, pb-garter-12-course-m5 (all log the old clamp force). Next pushes are prepared as scripts/kaggle/packs/1 to 4 (3-4 jobs per session, dry-run only). Ledger gate for them: surprise folds = the pre-registered test of 16:35; pack 3 = the two missing FINAL wale pulls, the pre-registered A/B and the random fold; pack 4 = Anas w / o and Liu with closed edges, the only patterns with a published auxetic response. --pn-lazy 8 in pack 4 is numerical (same energy) and was not used before in a production fold: compare the final energy per round and the checks with t-anas-24-w-m3-c and t-liu-24-m3 before accepting.
- S10b 22 Dec 19:10 PUSHED the first packed session: auxetic-pack-1222190702-k with t-surprise1-m5 ... t-surprise4-m5 (scripts/kaggle/packs/1, production fold arguments, own Ne and TPI); running at 19:08. Session 10b goes on to 20:30 (K).
- S10b 22 Dec 19:20 JUDGED pb-seed-12-wale-m5 (FINAL, 13.0 cN/tex, clamp force corrected): nu preconditioned 0.558 against Singal 0.165: OUT, the first cell outside +-0.15. Curve RMS 0.389, bias +0.349 over 30 points. Looped 1.00, edge yarns 0 N, every step balanced, but 40 of 43 steps before the break at the round cap. First break = peak 57.2 N = 30.0 N/cm, cuts from the far jaw (1.003 to 0.948): LOWER BOUND. Not an edge effect: the inner wales close evenly (without the two outer wales on each side the waist goes 14.4 -> 6.3 mm); centre line 0.561.
  THE OLD EDGES GAVE 0.341 (pb-seed-12-wale-m3, RMS 0.158: 0.026 beyond the band edge 0.315, so also OUT, but much closer). Difference between the two: the m3 piece rested 4.8 mm high, the m5 piece 1.8 mm, i.e. flat and wide (area 1.03 x jersey against 0.79 in cotton). HYPOTHESIS, not tested: the piece that relaxes too wide has more width to lose. Nothing is tuned; to be stated in the report with the area.
- S10b 22 Dec 19:25 FIRST PACKED SESSION: SIDE BY SIDE WORKS, the jobs did not start their folds. auxetic-pack-1222190702-k: 4 CPUs, 4 workers, each job 88 % of one core, 0.67 GB; all four shell runs finished in 72 to 79 s, then shell_fold refused: (a) "another solver job is running" (the laptop's one-at-a-time rule), (b) "folder not empty" (yarn_pack's own marker file). No fold ran, no result was seen: the surprise test is unaffected. FIXED in yarn_pack: --ignore-busy for folds on Kaggle only; the marker is removed after unpacking. PUSHED AGAIN with the same fabrics and arguments: auxetic-pack-1222191805-k.
- S10b 22 Dec 20:12 END OF SESSION 10b. Running: auxetic-pack-1222191805-k (surprise folds 1-4, 54 min so far; the first try stopped after 9 min), pb-garter-12-course-m5, pb-seed-12-course-m5, pb-rib-12-course-m5, pb-jersey-12-course-bc-m5 (these four log the old clamp force). yarn_pack on Kaggle: four jobs side by side confirmed; finished folds not seen yet. The course pulls run longer than their m3 versions (seed 4.7 h against 3.6, rib 4.8 against 3.0, jersey 3.8 against 2.2); presumably because the pieces no longer unrove. K: the write-up is md files only (plan v5); dropped unless slots are idle: random pulls, Liu pulls, biaxial of random / Anas / Liu. NEW helper scripts/kaggle/packs/pulls_of_folds.py (dry-run only).
- S11 22 Dec 20:25 SUGGESTIONS READ (K; D:\suggestions\2026-12-22_faster-solver, version of 20:15; cheaper-runs was applied at 18:30). NOT ADOPTED: --project (projective integration of the converged tail of a fold; changes.patch applies cleanly to 5174813, code read, off by default). Reasons: it acts on the final part of a fold only, while the hours go into the pulls, for which the package found nothing faster; it refuses --pn-lazy, which pack 4 (Anas, Liu) uses; its gains (3.2 x garter, 1.3 x rib, 1.1 x garter 8 x 8) were timed on production states at the end of their folds with the stall rule off, never on a whole 12 x 12 fold; test_solver_parity_corot is not completed; slots are for result runs. Use it later only if a 24 x 24 fold still has a long tail after its 12 h, after its own trial. Also NOT adopted, as the package itself advises: --move-max (garter 8 x 8 area 8.5 % off).
  TAKEN OVER AS A LIMIT (WRITEUP, limit 9): garter wale pull, grip 0.14 to 0.16, same start: 100 plain rounds give nu 0.0075 and 0.212 N, 40 rounds on another solver path nu 0.023 and 0.192 N at a lower energy (14.365 against 14.561; the package's measurement, evidence/pull_step_*.csv). One step, one fabric. For the 40 / 100 round A/B: its limit of 0.02 in nu is about the size of this scatter, so a pass means equal within the solver scatter, not converged.
- S11 22 Dec 20:30 WEB PAGE AND MD FILES. three.js 0.160.0 is served from webui/vendor (checked: /sim draws a fabric in headless Chrome with every outside address blocked). A yarn fold is limited to 576 stitches (24 x 24) at Build and Simulate, with a plain message; the shell alone keeps 3600. README.md: status of 16 Dec replaced. docs/THESIS.md: the SHELVED banner of 20 Dec was out of date since K 21 Dec 06:40; rewritten short (claim, measure, evidence, limits; full text: scripts/legacy/md/THESIS_2026-12-20.md). Evidence stated there from RESULTS_FINAL: the work-weighted ratio of the first phase is POSITIVE in all five finished pulls (0.19 to 0.66) and in the published curves; negative only for a part of the steps before the knee.
- S11 22 Dec 20:50 CORRECTION of the 20:25 entry (K: "mostly garbage, read it though"; package read a second time with its raw evidence and work log). The value nu 0.023 on the "region solver" path is WITHDRAWN as a measure of our uncertainty: that path was still climbing at its last round (0.016 -> 0.023 over the last 12 rounds), moved points by up to 30 R, its crossings are not recorded, and its author dropped the solver. The start is a 40-round levelled state with 1.13 % yarn strain (production 0.10 %). What stands is the plain solver's own trace of that step: nu 0.0026 after 40, 0.0075 after 100 rounds, still rising (evidence/pull_step_baseline.csv). WRITEUP limit 9 corrected. The remark that the A/B limit of 0.02 equals the solver scatter is withdrawn too; the A/B rule is unchanged.
  --project: also its 3.2 x was measured where the stall rule would already have ended the fold (stall rule switched off), so it saves nothing in a normal fold there; whole-fold test with --move-max failed both of its own limits (1.7 x, area -8.5 %). Decision unchanged: nothing adopted.
- S11 22 Dec 20:50 THE SEVEN TESTS NEVER RUN BEFORE ALL PASS on edba94a (laptop, small synthetic pieces): shell_fold_e2e, shell_newton, stretch_resume, shell_proposer_gate, solver_parity_corot (FIRE 0.1853 against L-BFGS 0.1903 after equal rounds, 0 crossings), tile_kes, yarn_fire.
- S11 22 Dec 21:30 JUDGED pb-seed-12-course-m5 (FINAL, 13.0 cN/tex, clamp force corrected; 5 h 50 min of solver time): nu preconditioned 0.758 against Singal 0.435: OUT, the second cell outside +-0.15 (both seed). Curve RMS 0.175, bias +0.142 over 29 points (strain 0.05 to 0.61); centre line 0.782, so not an edge effect. The cleanest pull so far numerically: 33 of 33 steps before the break balanced, none at the round cap, 100 % looped, 0 pass-throughs. The deviation is therefore not a solver matter. First break 32.1 N = 23.1 N/cm at grip strain 1.49, peak 51.6 N; 2 cuts in the first step, one in the gauge and one at the near jaw: LOWER BOUND. Work-weighted ratio of phase 1 +0.507 (Singal 0.489); no step with a negative ratio; phase 2 ill-conditioned.
  The unroved m3 pull gave 0.31 and a curve RMS of 0.086 (called a MATCH then): that agreement came from a piece that lost its loops and does not count. Same direction of error as the seed wale pull (0.558 against 0.165). Same HYPOTHESIS, not tested: seed relaxes too wide and flat (area 1.03 x jersey, cotton 0.79) and has more width to lose. Nothing is tuned.
- S11 22 Dec 21:23 PUSHED the second packed session auxetic-pack-1222212245-k: t-surprise5-m5 ... t-surprise8-m5 (scripts/kaggle/packs/2; pre-registered test of 16:35). Pack 4 (Anas, Liu; up to 12 h) waits until pack 1 has been fetched complete once.
- S11 22 Dec 21:55 FIRST PACKED SESSION COMPLETE, PACKING WORKS: auxetic-pack-1222191805-k, four folds fetched folder by folder; solver 2285 / 3460 / 4711 / 8738 s; CPU time = 98 to 99 % of the wall time of each job, so every job had a whole core; at most 753 MB each. Time per round 2.3 to 4.5 s against 1.4 to 2.4 s of the single m5 folds; other fabrics, so this is not a measured slow-down. Four jobs per session kept. The session is only fetched when its slowest job ends (surprise-3: 2.5 h).
  SURPRISE TEST, FOLDS 1-4: rules (1) and (2) PASS for all four. At rest by the stall rule after 1046 / 770 / 3879 / 1133 rounds; unravelled mean (strict) 0.12 / 0.09 / 0.13 / 0.08 loops; yarns through each other 0; the guide was followed to the end in all; largest yarn strain 0.02 %. Flagged only by the spacing yardstick (10.4 to 20.2 % against 10 %), as most of the finished standard fabrics. Surface A/L^2 0.0438 / 0.0276 / 0.0365 / 0.0335: no published value exists. Rules (3) to (5) need the pulls. surprise-5 has already failed rule (1).
- S11 22 Dec 21:52 PUSHED the third packed session auxetic-pack-1222215152-k: t-anas-24-w-m4, t-anas-24-o-m4, t-liu-24-m4 (scripts/kaggle/packs/4; up to 12 h, due by 10:00 on 23 Dec; checks before accepting: REPORT_NOTES 19:15).
- S11 22 Dec 22:00 PULLS OF SURPRISE 1-4 PREPARED (scripts/kaggle/packs/5; dry run only; after pack 3). Gap between the inner edges of the jaws, computed on the laptop from the relaxed pieces with stretch_test's own functions, before the clamp levelling: course 5.26 / 1.78 / 1.56 / 3.51 mm, wale 4.05 / 4.65 / -1.75 / 3.26 mm. Calibration: jersey m4 course -0.48 (recorded overlap 0.48), garter m4 wale -0.34 (refused, -3.53 after levelling); levelling takes another 1.8 to 3.6 mm at Ne 10. surprise-3 along the wales would therefore be refused: it is folded with flat ends first, as the page does after a refusal (rule 3 allows it); recorded before any pull. The other seven are pushed as they are.
- S11 22 Dec 22:55 ROUND 22:49: all five Kaggle sessions still running, no free slot. SIDE WORK: four [TO WRITE] lines of docs/WRITEUP.md filled from the finished folds (16 left; they wait for the pulls or are K's).
  CURL OF THE FINAL FOLDS (total turning of the loop-centre surface, neighbouring centres averaged in pairs, median over courses / wales; + = to the back): jersey m4 sides +493, top / bottom -101 deg (Spencer's directions); rib m5 +22 / +12; garter m5 +39 / -52 (stays domed; m4 was -27 / -23, so the side direction is not even stable between two runs); seed m5 +5 / -8. Calibrated on the earlier values: jersey m3 262 / 52 (recorded 259 / 66), garter m3 51 / 24 (51 / 23), garter m4 27 / 23 (28 / 24), seed m4 2 / 7 (2 / 8), rib m3 0 / 4 (0 / 5). The jersey wale entry gives 591 deg for the four middle courses at the start of the pull, by a different count; this one gives 521.
  YARN MOVED BETWEEN LOOPS (yarn_length_change.csv): median first / last course 14.5 / 11.0 / 5.4 / 2.7 % and 100 inner stitches 3.1 / 1.4 / 0.5 / 0.2 % (jersey / garter / rib / seed); largest inner change 14.5 / 15.9 / 6.0 / 1.9 %.
  YIELD LIMIT (1 %) in the folds of the tables: reached only in t-jersey-12-bc-m5 (start of the running jersey course pull), from round 401 for 15 rounds: 23 of 5688 segments set, largest 5.1 %, yarn length per course unchanged. None in the other five m4 / m5 folds (largest strain in t-garter-12-bw-m4 0.46 %, settled before the yield step starts) nor in the eleven runs of the friction table.
- S11 22 Dec 23:55 ROUND 23:49. THREE COURSE PULLS FINISHED, FETCHED, JUDGED (FINAL, 13.0 cN/tex; clamp force corrected with fix_grip_force.py): every standard fabric now has both pulls; the jersey and garter wale values are still the 13.5 cN/tex runs, their final runs are in pack 3.
  pb-rib-12-course-m5: nu preconditioned 0.472 against Singal 0.205: OUT. Curve RMS 0.185, bias +0.168 (70 points, strain 0.05 to 1.43); centre line 0.511. 60 of 60 steps balanced, none at the round cap, 99.9 % looped, edge yarns 0 N, no yarn through another before the break (one after it, grip 3.07). First break 20.9 N = 15.1 N/cm at grip 3.00, peak 40.8 N = 29.5 N/cm. THE BREAK FORCE IS POORLY RESOLVED: in one step of 0.05 (grip 2.96 to 3.01) the largest yarn strain went from 2.1 to 7.7 % and the force from 11.1 to 24.4 N (grips 4.5 N apart before the cut), so 20.9 N is an interpolation inside that jump; the fine steps had not started. Cause of the jump not examined. The piece also stretches far more than the fabric: knee at tester strain 4.0 against 1.65 (it relaxes 43 % narrower than knitted, Spencer about 30 %).
  pb-jersey-12-course-bc-m5 (flat-end fold): nu preconditioned 0.533 against 0.420: IN, but the curve is OUT (RMS 1.002, bias -0.962, 27 points). The middle of the piece starts rolled to 31 % of the width at the jaws and widens while it opens: secant nu -0.48 to -0.60 at first, negative in 18 of the 20 steps before the knee; the published fabric is positive from the start. 100 % looped. First break 23.3 N = 16.8 N/cm at grip 1.36 in the middle of the gauge, peak 46.4 N. 24 of 35 steps balanced: from grip 1.20 on the grips differ by 1.0 to 3.4 N, which 10 extra solves do not close and the corrected force does not remove. The fit of nu stops at 11.6 N, so it uses balanced steps only; the break force carries +-1.6 N. Cause open.
  pb-garter-12-course-m5: nu preconditioned 0.509 against 0.561: IN; curve OUT (RMS 0.418, bias -0.410, 28 points). 42 of 42 balanced, none at the round cap, 100 % looped. First break 26.7 N = 19.3 N/cm at grip 1.55 in the middle of the gauge, peak 44.1 N. Against the m4 pull (other fold, 13.5 cN/tex): nu 0.548 -> 0.509, first break 24.4 -> 26.7 N, peak 36.3 -> 44.1 N although the yarn is 4 % weaker. The scatter between two folds of one fabric is therefore about 10 to 25 % in force, more than the 5 % stated before.
  SCORE, 8 of 8 cells: 5 inside +-0.15 (jersey 2, garter 2, rib wale), 3 outside (rib course, seed 2); RMS 0.213, bias +0.154, correlation 0.40. One constant (0.333) also has 5 inside, with RMS 0.136: THE MODEL IS NOT BETTER THAN A CONSTANT. 7 of 8 values are too high. Work-weighted nu of phase 1: positive in all eight (0.189 to 0.670). Nothing is tuned.
  BLIND STRENGTH TEST (Sitotaw; peak forces, rule of 22 Dec 09:27): rib over jersey along the courses 40.8 / 46.4 = 0.88 against 0.64 (+37 %): OUT. Rib, wales over courses 54.7 / 40.8 = 1.34 against 3.2 (-58 %): OUT. Both come from final runs, so THE TEST IS NOT PASSED, whatever the last jersey pull gives. With the provisional jersey wale pull: jersey, wales over courses 54.6 / 46.4 = 1.18 against 1.39 (-15 %): inside; rib over jersey along the wales 54.7 / 54.6 = 1.00 against 1.47 (-32 %): just outside; order of the forces right, but rib and jersey along the wales are equal within 0.1 N; order of the elongations wrong in the last pair (rib course 3.00, jersey course 1.36, rib wale 0.97, jersey wale 0.76; real jersey wale above rib wale).
- S11 22 Dec 23:50 to 23:52 PUSHED THREE PACKS (ledger gate: rows READY since 19:15 and 22:00): pack 3 auxetic-pack-1222235038-k (pb-jersey-12-wale-m5, pb-garter-12-wale-bw-m5, its 40-round arm -r40, t-random-12-m4); surprise course pulls 1-4 auxetic-pack-1222235113-k; surprise wale pulls 1, 2, 4 and the flat-end fold t-surprise3-bw-m5 auxetic-pack-1222235148-k. 12 h cap about 11:50 on 23 Dec. All 5 slots full; surprise folds 5-8 and Anas / Liu still running.
- S11 23 Dec 00:55 ROUND 00:49: SURPRISE FOLDS 5-8 FINISHED (auxetic-pack-1222212245-k, fetched complete). At rest by the stall rule after 1730 / 2965 / 1966 / 1912 rounds (9730 / 6210 / 4794 / 5904 s); unravelled strict mean 0.07 / 0.11 / 0.18 / 0.10 loops; yarns through each other 0; guide to 1.00; largest yarn strain 0.02 %. Rule (2) PASS for all four; rule (1) PASS for 6, 7, 8 and FAILED for 5 (known since 16:35: too dense for its yarn). ALL EIGHT FOLDS ARE DONE: rule (1) 7 of 8, rule (2) 8 of 8. Spacing yardstick: 7 and 8 inside, 5 (14.6 / 13.7 %) and 6 (10.4 %) beyond. Surface A/L^2 0.0428 / 0.0425 / 0.0420 / 0.0436, no published value.
  CURL (sides, top / bottom, deg; + = to the back): 5 +279 / -77 (mostly knit, rolls like jersey); 6 -41 / -10; 7 +119 / -95; 8 -125 / +3 (rolls to the face; its middle is edge-on in the best-fit plane, so its PLAN spacing means nothing).
  INNER JAW GAPS before levelling, mm: course -1.62 / 6.91 / 6.63 / 1.04, wale 2.30 / 0.91 / 2.47 / 3.17 (surprise 5-8). PLAN, written before any of these pulls: 5 course overlaps already and is pulled from a flat-end fold; every other pull is tried as it is; 8 course and 6 wale are likely to be refused after levelling, so their flat-end folds are made now and used only after a refusal, as the page does (rule 3).
  PUSHED the short session auxetic-pack-1223005142-k (scripts/kaggle/packs/6; about 2 to 3 h): t-surprise5-bc-m5, t-surprise6-bw-m5, t-surprise8-bc-m5 and bx-garter-12-m5-probe. Ledger gate for the last: the biaxial ratios (deliverable 4) are provisional until the probe check of 22 Dec 13:05 passes; no valid check exists (the m4 one was cancelled). PRE-REGISTERED there: asymmetry below 0.5 at steps 1-4 and nu_x / nu_y with h / 2 within 0.05 of h; in addition the +h and -h slopes within 2 : 1. PASS = the garter and seed probe ratios may be reported; FAIL = no biaxial ratio is reported. Next: scripts/kaggle/packs/7 a, then b.
- S11 23 Dec 02:53 ROUND 02:49: TWO SESSIONS FINISHED (packs 3 and 5 wale, fetched complete). A/B 40 AGAINST 100 ROUNDS A STEP (garter wale, same flat-end fold, same start): FAILED. nu preconditioned 0.408 against 0.412 (inside 0.02), first break 86.2 N against 63.2 N (36 %, limit 2 %). Production stays at 100 rounds a step.
  WHAT IT ALSO SHOWS: at one grip strain the force falls as the rounds rise (grip 0.74: 19.1 N with 40, 8.9 N with 100), so a pull whose steps end at the round cap carries too much force. Steps before the first break that ended at the cap: jersey course 0 of 35, jersey wale 0 of 41, garter course 0 of 42, rib course 0 of 60, seed course 0 of 33; GARTER WALE 43 of 48, SEED WALE 40 of 42, RIB WALE 14 of 50 (from grip 0.64); surprise-2 wale 20 of 45 (from 0.42). The five settled pulls stand; the breaking forces of garter, seed and rib wale are NOT shown to be settled and are probably too high.
  CONVERGENCE CHECK, rule written before the runs (scripts/kaggle/packs/8): the three wale pulls again from the same folds with --rounds 300 --level-rounds 100, nothing else changed. SETTLED = first break within 10 % and nu preconditioned within 0.05 of the 100-round run. The 300-round value REPLACES the 100-round value in the tables in every case, whichever way it moves against Singal; where the limits are missed the difference is quoted beside it as the numerical error and the cell is called not settled. Ledger gate: deliverable 5 (force at break); no older run answers it (every wale pull used 100 rounds or fewer).
  REFUSED for overlapping jaws after levelling: pb-surprise1-wale-m5 (inner gap -1.44 mm) and pb-surprise4-wale-m5 (-0.28 mm). Levelling took 5.5 and 3.5 mm (4.05 and 3.26 before it), so the wale pulls of 5 to 8 (0.91 to 3.17 mm) are likely to be refused as well. By rule (3) the flat-end fold follows a refusal: packs 7a (direct tries of 5 to 8, flat-end folds of 1 and 4, course pulls of 6 and 7) and 7b (flat-end folds of 5, 7 and 8, course pull of 5).
- S11 23 Dec 02:57 JUDGED (13.0 cN/tex, pushed after the clamp-force fix). THE LAST TWO STANDARD PULLS:
  pb-jersey-12-wale-m5: nu preconditioned 0.395 against Singal 0.412: IN; curve OUT (RMS 0.862, bias -0.820: it widens first, the fabric does not). 41 of 41 steps balanced and settled, 100 % looped. First break 54.3 N = 28.5 N/cm at grip 0.75, torn in the next step (26.8 N), so 54.3 N is also the peak. Against the m4 pull (same fold, 13.5 cN/tex): 0.417 and 54.6 N.
  pb-garter-12-wale-bw-m5: nu preconditioned 0.412 against 0.177: OUT (the 13.5 cN/tex run was inside with 0.285); curve RMS 0.265 (was 0.652). 48 of 48 balanced, 43 of 48 at the round cap, step 0 not settled, 100 % looped. First break and peak 63.2 N = 33.2 N/cm at grip 0.90; one of three first cuts at the jaw.
  WHY 0.285 BECAME 0.412: same fold file (md5), same protocol, only the yarn 4 % less stiff. The tape rectangle agrees step by step (grip 0.60: length +0.905 and +0.908, width -0.253 and -0.256), but the strain of the narrowest waist, which Singal's protocol uses, differs by up to 0.15 between the two runs and jumps by as much from step to step (m4, from step 0, tester strain 0.08 / 0.15 / 0.23: +0.031 / -0.082 / +0.055). On a piece of 12 wales the waist depends on a few edge stitches. The agreement of the 40- and 100-round ratios within 0.004 is therefore partly chance; the A/B fails on the force in any case. The estimator is Singal's and is not changed. The scatter of nu in this cell is therefore about 0.13, not the 0.06 quoted on 22 Dec for the courses; the band is 0.15.
  SCORE, 8 of 8 final cells: 4 inside +-0.15 (jersey 2, garter course, rib wale); RMS 0.226, bias +0.167, correlation 0.29; one constant (0.333): 5 inside, RMS 0.136. THE MODEL IS WORSE THAN A CONSTANT on this measure. The newer run counts although the older one was inside.
  BLIND STRENGTH TEST, last two ratios: jersey, wales over courses 54.3 / 46.4 = 1.17 against 1.39 (-16 %): inside; rib over jersey along the wales 54.7 / 54.3 = 1.01 against 1.47 (-31 %): outside. Two of four outside clearly, one just outside: NOT PASSED, as on 22 Dec.
  t-surprise3-bw-m5 (flat-end fold): at rest after 847 rounds, unravelled strict mean -0.02 loops, every check passed. t-random-12-m4: at rest after 1511 rounds, unravelled 0.10 loops, spacing check failed (10.8 and 17.8 %); not pulled.
  pb-surprise2-wale-m5 (no published value): 45 of 45 steps balanced, 20 of 45 at the round cap, 100 % looped, nu preconditioned 0.103 (centre line 0.315: the two estimators disagree by 0.2), first break = peak 30.9 N = 23.3 N/cm at grip 0.88 at the near clamp, torn at 0.91. Rule (3) and the balance part of rule (4) met for this direction.
  PUSHED 02:54 auxetic-pack-1223025406-k (packs/7 a: pb-surprise8-course-m5, pb-surprise5 / 6 / 7 / 8-wale-m5, t-surprise1-bw-m5, t-surprise4-bw-m5, pb-surprise6 / 7-course-m5) and 02:55 auxetic-pack-1223025502-k (packs/8: the three 300-round pulls and pb-surprise3-wale-bw-m5). All five slots full.
- S11 23 Dec 03:53 ROUND 03:49: PACK 6 FINISHED (auxetic-pack-1223005142-k, fetched complete). BIAXIAL PROBE CHECK FAILED, narrowly (bx-garter-12-m5-probe; rule of 22 Dec 13:05 and 23 Dec 00:55, steps 1 to 4, all converged, no break).
  Asymmetry below 0.5: passed (largest 0.36). nu with h / 2 within 0.05 of h: nu_x (h; h / 2) 0.126; 0.122 | 0.151; 0.118 | 0.199; 0.177 | 0.288; 0.227: step 4 differs by 0.061: MISSED. nu_y 0.299; 0.299 | 0.359; 0.349 | 0.419; 0.410 | 0.496; 0.495: passed. Slopes +h and -h within 2 : 1: worst pair (Q21, force on the held side) 1.16, 1.42, 1.59, 2.14 at steps 1 to 4: step 4 MISSED; the other three terms stay below 1.7. Steps 1 to 3 meet every limit. The rule covers four steps and was fixed before the run, so the check is FAILED and NO BIAXIAL POISSON'S RATIO IS REPORTED, for garter or for seed (whose m4 run used the older probe with asymmetry about 1).
  What the run shows: with the base force solved at h = 0 the asymmetry of about 1 is gone, as expected on 22 Dec; what is left grows with the extension. With friction switched off inside the probe nu_x would be 0.64 to 1.40, so the probe mainly measures a network held by friction. No new biaxial run is planned: a second check would need a smaller probe and a new rule, and the slots go to the pulls first. Web page: the line for the Biaxial Test now says not to use its ratios.
  FLAT-END FOLDS: t-surprise5-bc-m5 at rest after 1517 rounds, guide stopped at 0.70; t-surprise6-bw-m5 373 rounds, guide stopped at 0.60; t-surprise8-bc-m5 1049 rounds, guide 1.00. Unravelled 0.00 loops in all three. Largest yarn strain 3.67 % (compression), 1.58 and 1.00 %: 10 of 4767, 25 of 5260 and 1 of 5614 segments are above 1 %, all of them in the end rows that the clamps hold. Inner jaw gaps now 4.05 mm (5 course), 6.77 (6 wale), 2.80 (8 course).
  PUSHED 03:51 auxetic-pack-1223035121-k (packs/7 b): pb-surprise5-course-bc-m5, flat-end folds t-surprise5 / 7 / 8-bw-m5, then pb-surprise6-wale-bw-m5 and pb-surprise8-course-bc-m5. The last two are made before the direct tries are known, to save a round; they count only if the direct pull is refused (rule 3). All five slots full.
- S11 23 Dec 06:40 K (06:30): work stops on 31 Dec, final day 1 Jan (20 sessions; code lock 30 Dec 18:00); "proper results"; the BIAXIAL results are wanted again.
  WHY THE PROBE CHECK FAILED (corrects the 03:53 entry, which asked for a smaller probe): the probe moves a side by only 0.042 mm. At step 4 the outward slope of the held side (Q21) is 0.113 N/mm with the full probe and 0.008 with half of it, the inward slope 0.241 and 0.247: one changed end state of about 0.5 % of the side force is enough for that. Smaller probes make it worse. The fault is the size of the signal, not only the friction.
  NEW METHOD, STRIP PULLS (stretch_test --biax-axis x | y; scripts/tools/biaxial_strips.py; tests/test_biaxial_strips.py, test_biaxial_strip_e2e.py): one pair of sides moves out, the other pair keeps its distance and its clips slide freely along the pull (the clip condition of the probe, but a whole pull, loading only). Two pulls, along x and along y, give the four constants at one common extension e: sigma = Q eps with sigma minus its value at step 0 and eps from the interior bands; nu_x = Q21 / Q22, nu_y = Q12 / Q11, nu_area as before. These are secant values from the flat start to e. The combination of the two pulls assumes that they add up; the side ratio of each single pull (held stress / pulled stress) needs no such assumption and is written too.
  RULE, FIXED BEFORE ANY RUN. Four pulls per fabric: x and y, each with steps of 0.01 and of 0.005. (1) A pull counts if it has at least 4 steps before its first yarn break, all of them settled, and, from e = 0.02 on, the normal forces of opposite sides differ by at most 5 % of the change of the pulled pair's force since step 0. (2) The values of the 0.005 pulls are the result, from e = 0.02 to the smaller of the two break extensions. (3) Numerical error at e = largest difference of nu_x or nu_y between the two step sizes: up to 0.05 = reported as it is; 0.05 to 0.15 = reported with that difference as its error; above 0.15 = not reported at that e. (4) The rule holds whatever sign or size the ratios have; no limit refers to a published value. All limits UNSOURCED screening values (0.15 = the band used for the uniaxial ratios). The failed probe check stays failed and is reported as such.
  PILOT: garter (t-garter-12-m5), the fabric that failed. PASS (reported at half or more of the extensions) = the same four pulls for jersey, rib and seed, then Anas w; FAIL = the method is not used for the others. Ledger gate: feeds deliverable 4 (biaxial ratios x / y / area); no strip pull exists.
- S11 23 Dec 07:15 WHY THE POISSON'S RATIOS MISS SINGAL (K: "proper results"; analysis of saved runs and of the paper's raw files, no new run; github.com/sabetta/stitch-by-stitch, MIT).
  (1) HIS SPACINGS, never stated in the paper, follow from the raw files (fabricSize / clampSize of the x and the y sample, scaled with the area per stitch of Supp. Table 5; the clamp comes out as 34 to 38 mm in all four, so the reading is consistent): wale / course spacing in mm: jersey 3.37 / 2.23, garter 3.75 / 1.87, rib 2.82 / 3.12, seed 4.73 / 2.50.
  (2) DIFFERENT FABRICS. His yarn is Ne 1.5 (394 tex; ours 59) and thick for its loops: measured diameter over yarn per stitch 0.077 to 0.107, ours 0.049 to 0.061. At the same force per stitch (0.9 N) his pieces reach only 55 to 80 % of the length per yarn that ours reach, in both directions and all four patterns (taking his free stitches as clamp distance over relaxed spacing, 20 to 26 of 31; with all 31 free it would be 42 to 58 %).
  (3) DIFFERENT START. His jersey pulled along the wales starts with a waist of 0.91 of the clamped width (only the edges curl); our 12-stitch jersey starts at 0.52, rolled into a tube, with 0.079 yarn lengths per stitch against his 0.248. The agreement of that cell (0.395 against 0.412) is therefore a COINCIDENCE and must not be quoted as evidence.
  (4) LOAD. His limit of 30 N on 31 stitches was scaled by stitches only. At equal load per tex (1.74 N instead of 11.6 N on 12 stitches), looked at after the fact: mean difference -0.032 instead of +0.167, RMS 0.231 instead of 0.226, 5 of 8 inside. So the bias comes from the load at which two different yarns are compared; the scatter does not go away. The tables keep the old rule; this is a sensitivity, not a new score.
  CONSEQUENCE: the eight Ne 10 pulls are a comparison with another fabric. The fair test is HIS fabric from the data HE measured. New optional inputs, defaults unchanged (tests/test_measured_yarn.py): build_knit --yarn-diameter, --yarn-compression (his Supp. Eq. 5 as contact law), stretch_test --max-force. The incompressible core is not his fitted value but our rule (count at packing 0.8): 0.321 mm; he fitted 0.31 (jersey), 0.42, 0.405 and 0.43 mm.
  RULE, FIXED BEFORE ANY RUN (scripts/kaggle/packs/10): inputs = pattern, yarn per stitch, diameter, bending stiffness, compression curve (measured in the paper), count (maker), our friction 0.5 and our grid proportion 22 : 16. His spacings and areas are answers and go into nothing. Step 1: 12 x 12 folds, feasibility only. Step 2: 24 x 24 folds and pulls in both directions, 3 rows in each clamp, to 30 N x stitches / 31.
  Reported whatever they are: V1 relaxed wale and course spacing and area per stitch against his (band 15 %, UNSOURCED); V2 Poisson's ratio by the same protocol, band 0.15, score out of 8 and RMS beside the constant (5 of 8, 0.136); V3 clamp strain at the force limit against his (0.59 / 0.21, 0.61 / 0.81, 1.91 / 0.53, 0.61 / 0.61). No input is changed after a result is seen; a code fault found on the way is fixed and all eight are run again. The Ne 10 comparison stays in the write-up beside it, named as another fabric.
  Ledger gate: feeds the validation of deliverables 1 and 4; the only older runs on his fabric (t-*-singalin) used Ne 1.102 to imitate the caliper diameter, our own compression and bending, and failed or were cancelled.
- S11 23 Dec 07:22 WEB PAGE REVIEWED AS A JUDGE (one agent, on a copy of the results; no job started; its diff read and its tests run again here). Main faults found and fixed: each fabric now shows all its final pulls (jersey and garter showed one of two), chosen from docs/run_verdicts.csv; the trust lines name every pull that does not agree with Singal, the score of 4 of 8 against 5 for a constant, and the failed strength test; a missing pull says why it is missing; graphs start at force 0; wrong input is refused with a reason. New tests test_page_final.py and test_page_numbers.py (page against RESULTS_FINAL and the run files, 120 values). Jersey along the wales is called an agreement by chance (07:15). Still open: a click-through with a new matrix from build to pull, other browsers.
  BREAK LABEL CORRECTED (found by the agent, checked on the runs): seed along the wales was called a valid gauge break, although 4 of the 5 yarn segments above the breaking strain lie at the far jaw; the cut rule cuts only the worst segment (at 0.948, just inside the 0.95 limit). New label for that case, applied to all pulls: jersey wale (1 of 19 segments), rib course (1 of 4) and seed wale (4 of 5) become lower bounds. Only jersey course and garter course are breaks clear of the grips. No force changes.
  FOR THE JUDGING DAY: scripts/windows/start_services.ps1 also starts the Kaggle controller, the workstation agent and the analysis jobs; use -NoKaggle -NoAgent -AnalysisCampaigns "" (read in the script, not run).
- S11 23 Dec 07:39 ROUND 07:33: TWO SESSIONS FINISHED EARLY (pack 4, about 9.5 h; pack 8, 4.6 h), fetched complete. PUSHED into their slots: pack 9 auxetic-pack-1223073359-k (07:33; garter strip pulls, biaxial pilot) and pack 10 auxetic-pack-1223073451-k (07:34; Singal's own fabric, 12 x 12 feasibility).
  300-ROUND WALE PULLS (rule of 02:53; 100 rounds -> 300 rounds): garter nu 0.412 -> 0.335, first break 63.2 -> 44.8 N (-29 %), steps at the round cap 43 of 48 -> 22 of 50. Seed 0.558 -> 0.400, 57.2 -> 53.5 N (-6 %), 40 of 42 -> 12 of 42. Rib 0.363 -> 0.354, 52.1 -> 45.0 N (-14 %), 14 of 50 -> 13 of 54. NONE of the three is settled (limits 10 % and 0.05). The 300-round values replace the others in the tables. All steps balanced, 100 % looped, no pass-through. Every change goes downwards, so the true forces are probably lower still.
  SCORE: still 4 of 8; RMS 0.186 (was 0.226), mean difference +0.136 (+0.167), correlation 0.54 (0.29); the constant stays better (5 of 8, 0.136).
  BLIND STRENGTH TEST, ERROR IN MY EVALUATION: the entries of 22 Dec 23:55 and 23 Dec 02:57 compared peak forces in N of pieces with 12 stitches across; these are 19.1 mm wide in a wale pull and 13.9 mm in a course pull (as knitted), while a strip test uses one width cut from the relaxed fabric. The rule of 22 Dec did not name the basis. Both are given; ratio (paper): in N, with the final rib wale pull: jersey wales / courses 1.17 (1.39), rib wales / courses 1.10 (3.2), rib / jersey courses 0.88 (0.64), rib / jersey wales 0.83 (1.47): one of four within 30 %. Per cm of relaxed width (peak N/cm: jersey wale 29.4, course 33.7; rib wale 41.2, course 26.5): 0.87 (-37 %), 1.56 (-51 %), 0.79 (+23 %), 1.40 (-5 %): two of four within 30 %. NOT PASSED in either form; the order of the forces and of the elongations (last pair) is wrong in both.
  ANAS AND LIU FOLDS (closed edges, --pn-lazy 8): all three at rest by the stall rule: Anas transposed 1068 rounds, Anas original 1719, Liu 921. Unravelled mean 0.18 / 0.13 / 0.11 loops, no yarn through another. Anas misses only the Munden band (wale spacing 13.8 and 14.7 %), a yardstick for jersey; Liu misses nothing. Guide complete for Anas, stopped at 0.80 for Liu. Lazy solver accepted: area per yarn length 0.0455 against 0.0447 in t-anas-24-w-m3-c. All KEEP: the auxetic pulls can start.
  SURPRISE-3 WALE (flat-end fold): first break 25.1 N at grip strain 0.69, 37 of 37 steps balanced, 100 % looped: rules 3 and 4 passed; nu 0.806. But all 37 steps ended at the round cap, so the force is probably too high; the page says so.
- S11 23 Dec 07:41 AUXETIC PULLS, RULE FIXED BEFORE ANY RUN (scripts/kaggle/packs/12, the next free slot after the refused surprise pulls). Main test: Anas in the orientation of the paper, pulled along the courses, against Fig. 14 of Anas et al. 2022 (cotton; ratio from jaw extension and width, the strain definitions of the paper): about -0.20 at a strain of 0.1, zero near 0.4, +0.19 at 1.0. The model is called AUXETIC there if the ratio is negative at strain 0.1 and stays negative over at least three steps in a row that are settled and balanced. The MATCH is a separate question: the ratio at 0.1 within 0.15 of the paper, and the change of sign between 0.2 and 0.6 (UNSOURCED limits). The other pulls (Anas transposed both ways, Liu along the wales) have no published curve; they show the sign only. Every result is reported, also a positive ratio. Strain is counted from the curled piece at rest and, separately, from the first loaded step, because the paper does not say how its start was set.
  Ledger gate: deliverables 4 and 5 for the only patterns with a published auxetic response; no final pull of them exists. Inner jaw gaps before levelling: Anas original, courses 13.5 mm; transposed, wales 6.7 and courses 1.9; Liu, wales 14.6. Liu along the courses (0.2) and Anas original along the wales (0.9) would be refused and wait for flat-end folds.
- S11 23 Dec 08:20 BIAXIAL PILOT JUDGED (pack 9, 41 min on Kaggle; garter, four strip pulls to the first break): FAILED by the rule of 06:40. The pull along the wales meets every condition (66 steps, opposite sides within 3.6 %). The pull along the courses does not: steps 1 and 2 did not settle in 100 rounds, and opposite sides differ by more than 5 % below an extension of about 0.08 (a gap of 0.02 N on a force change of 0.06 to 0.2 N) and in the last steps before the break (up to 29 %). The step size is not the problem: halving it changes nu_x and nu_y by less than 0.053 at every extension from 0.02 to 0.28.
  THE COMBINATION OF TWO PULLS IS NOT VALID, whatever the rule says: against the equal pull of the same fold (bx-garter-12-m5-probe) and of the older one (-m4) the stresses of the two strip pulls add up to too little; equal pull over sum 1.03 to 1.5, growing with the extension. nu_x, nu_y and nu_area from Q assume additivity and are therefore NOT REPORTED, also where the pulls pass. (They also break the symmetry of an elastic sheet: Q12 is about 3 x Q21.)
  WHAT ONE PULL MEASURES BY ITSELF: R = stress of the held sides / stress of the pulled sides (above step 0, per width). For a linear sheet R_x R_y = nu_x nu_y. Its sign is the question of this project: R < 0 means that the held sides go slack = auxetic under biaxial load. The step error of R is at most 0.05 from 0.04 to 0.28.
  AMENDED RULE, made after seeing garter and before any other fabric is run: (a) reported are R_x, R_y and R_mean = sign x sqrt(|R_x R_y|), the last one as the value for the area; (b) the conditions of 06:40 are applied at each extension instead of to the whole pull (steps around it settled, sides within 5 %, difference of the two step sizes up to 0.05 as it is, up to 0.15 with its error, above that not reported); (c) 300 rounds a step, so that the first steps can settle; (d) a fabric PASSES if at least half of the extensions from 0.02 to the first break can be used. By this reading the garter pilot still fails (15 of 31); the limits stay. The first rule said that after a failure the method is not used for the other fabrics; I depart from that because the two causes are known and K wants the biaxial result. Garter is the fabric on which the rule was changed, so its new run is no independent test of the rule; jersey, rib and seed are.
  NEXT (first free slots): pack 9 with 300 rounds: jersey + rib, then seed + garter. In the garter pilot, for information: R_x 0.13 to 0.25, R_y 0.23 to 0.31, all positive = no sign of auxetic behaviour of garter under biaxial load.
  PUSHED pack 12 auxetic-pack-1223081557-k (08:15; Anas original along the courses, Anas transposed both ways, Liu along the wales; rule 07:41).
  DRAWING OF THE RELAXED YARN (K: "each node section looks blocky"): the as-knitted mesh was always drawn through a spline, the relaxed one never was; its tube ran straight from solver point to solver point (one per yarn radius; corners 12 to 14 degrees, up to 24). build_knit.smooth_coarse now draws the same spline through the solver's own points (typical corner 8, largest 12 degrees in garter). Drawing only: no position, length or result changes. The 22 final relaxed fabrics were redrawn (scripts/tools/retube.py, which now keeps the edge yarns).
- S11 23 Dec 08:52 ROUND 08:49: SINGAL'S OWN FABRIC, 12 x 12 FEASIBILITY FOLDS (pack 10, 1.2 h, fetched complete). Garter, rib and seed: at rest by the stall rule after 404, 145 and 2226 rounds; unravelled mean 0.07, 0.12 and 0.02 loops; no yarn through another; guide complete. FEASIBLE.
  RELAXED SIZE IN MM, inputs = his yarn data only, grid = our standard proportion (model / measured): seed wale spacing 4.72 / 4.73, course spacing 2.40 / 2.50, area 11.32 / 11.81 mm2 (-4 %); rib 2.52 / 2.82, 3.30 / 3.12, 8.31 / 8.81 (-6 %); garter 4.28 / 3.74, 2.16 / 1.87, 9.24 / 7.00 (+32 %). Seed and rib lie inside the 15 % band, garter outside. The spacings moved far from the grid they were built on (rib wales 3.92 -> 2.52, seed wales 3.53 -> 4.72 mm), so the start does not contain the answer. The verdict V1 is given by the 24 x 24 pieces, as fixed at 07:15; these numbers are for information. With our Ne 10 yarn seed and garter were both outside.
  JERSEY did not start: selvedge_turns found the course ends only 3.5 R apart (it asks for 4 R = two free yarn diameters). His yarn is compressible to 0.49 R, so the yarn of a turn may start pressed. Fixed for every dense fabric: where there is no room it starts closer than 2 R but never inside the stiff core; all other fabrics keep the same geometry (tests/test_selvedge_turns.py). Checked on the built 24 x 24 jersey without a simulation: turns at 0.83, edge yarns at 0.65 of the free diameter, core 0.49.
  NEXT, in this order: 24 x 24 folds of all four; pulls of the three 12 x 12 pieces in both directions as a FEASIBILITY check of the pull with the measured yarn (their ratios are written down but give no verdict; V2 and V3 come from 24 x 24); biaxial seed + garter; repeats of refused surprise pulls.
  PUSHED 08:49 auxetic-pack-1223084941-k: biaxial strip pulls with 300 rounds, jersey and rib (rule 08:20).
