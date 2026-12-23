# Why we do not match Singal (23 Dec 2026, 16:52 to 18:45)
M = measured by him, C = calculated here, G = guess. "Cell" = my infinite, clamp-free periodic stitch with our energy and his measured yarn data (cell.py; fric.py adds Coulomb friction 0.5 without creep).

## 1. Answer
There is not one cause. (a) On his own fabric the loops of garter, rib and seed are too LOOSE in our model: yarn per stitch divided by squashed yarn thickness is too large. Jersey, with the same yarn and code, matches in size, strain and ratio, so the basic physics is sound (confidence about 85 %). Whether his listed yarn length or our thickness is wrong is NOT settled; for garter the listed length is doubtful on his own data. (b) The ratio misses come largely from how we measure: one buckled pull, and on Ne 10 the point where strain starts to count. (c) Our friction creeps: a real code fault, but secondary.

## 2. Causes, ranked
**A. Loops too loose in garter, rib, seed (main cause of the course strain).**
- C, cell without friction at his force limit: yarn per stitch minus stitch length = 6.70 jersey, 6.43 garter, 6.74 rib, 6.39 mm seed: the same for every pattern. From his data: 6.9 jersey, but 9.5-10.0 garter, 8.8-10.5 rib, 9.2-9.7 seed (range = how his free stitches are counted).
- C, jersey cell with friction: strain 0.56 / 0.21 (his 0.587 / 0.219), stitch 5.20 / 2.55 mm (5.34 / 2.71), ratio 0.50 / 0.46 (0.42 / 0.41); frictionless relaxed area 7.03 (7.49).
- A1, yarn length of garter. Model-free: his cotton and acrylic garter samples have the same size at rest (4.05 x 1.65 and 3.92 x 1.74 mm) and at 30 N (6.54 and 6.55 mm), yet Supp. Tables 2 and 3 list 16.05 and 10.55 mm of yarn. Both cannot be right unless the yarns differ greatly in thickness. Garter / jersey length is 0.93 to 1.09 in his 6 other yarns, 1.31 in cotton. Cells: 10.55 mm locks far too early (3.74 mm), 16.05 too late (9.62; 9.19 with friction). At 13.7 mm (diagnostic) strains 0.73 / 0.83 (0.61 / 0.84), but the wale lock is 18 % and the area 14 % too small: my own rule (all within 15 %) was narrowly missed. Confidence that garter's length is wrong: 65 %.
- A2, squashed thickness. His FITTED core in our pulls (diagnostic only): garter strain 1.10 -> 0.74, ratio 0.479 -> 0.516 (0.561); seed 1.23 -> 0.88 (0.61), ratio 0.466 -> 0.430 (0.435). That is 73 % and 56 % of the strain error. In the cell it also gives the garter area (6.98 against 7.00). AGAINST: stitches stay 24-34 % (garter) and 16-24 % (seed) too long; jersey, same yarn, needs no thicker core; his press tests point to a thinner one. Confidence as a real property: 30 %.
- Rib and seed: a shorter yarn would spoil their relaxed areas, which now agree (-6, -4 %). NOT SETTLED.

**B. Seed wale ratio 0.356: a buckle (85 %).** At grip strain 0.63-0.72, on unsettled steps, the waist jumps from -0.05 to -0.25 while the mid-width stays near 0. Up to his strain the same pull gives 0.148 (his 0.165). At mid-width: 0.126.

**C. Standard yarn: zero of strain and small curled piece (75 % for the course pulls).** We count from 1 % of the load cap (FIRST_LOAD_FRAC, marked UNSOURCED); he counts from rest at zero force. Rib course drops 1.16 of grip strain that way. From step 0: 6 of 8 inside, RMS 0.130 (now 4 of 8; 0.190 in my recalculation, 0.186 in the table; constant 0.136). Seen after the results: a sensitivity, not a new score. Ne 10 cells without friction: courses within 0.07 of him in all four (rib 0.17, seed 0.50), wales too high by 0.11 to 0.33. The wale misses are therefore not piece effects.

**D. Friction creeps (fault certain).** Test on one contact with friction_args: it holds to 0.70 mu N and creeps from 0.72 on, so mu 0.5 acts as about 0.35. Real friction matters: seed wale lock 5.50 -> 4.08 mm (his about 4.0), jersey wale strain 0.35 -> 0.21 (0.219). For the course lock it gives only 4 to 7 %.

**E. K's hypothesis: exact test, sample size, protocol.** Your facts check out (no standard, 31 x 31, first run discarded, 5 min rest, shapes agree). His photograph of acrylic garter shows 22 of 31 courses free.
- Course strain: NO. The infinite cell equals the middle of our garter pull (9.62 / 9.63 mm). Our clamp zones stretch LESS than the middle, so more stitches should RAISE the strain (garter about 1.2). His run 1 against his later runs (16 tests): strain at 30 N differs by 2 %.
- Ratios: PARTLY. Preconditioning moves his own ratio by 0.088 RMS. Size, curl and zero explain the seed wale buckle and most of the Ne 10 course misses.
- ASTM D5035 / ISO 13934 are strip tests to break, not his test (from memory, scope not checked): they would not improve this comparison.

## 3. Ruled out, or too small
Clamps, piece size and cut sides for the course strain (cell = pull). Settling (0 course steps at the cap). Fit form (the line with intercept reproduces his printed cotton ratios to 0.03). Force per row and 31 stitches (paper, photograph). Use of the compression law (no double count; missing rho0 is a small factor). Friction as the main cause: even mu 1.5 leaves seed at 8.22 mm, strain 0.96, and 0.5 already makes jersey slightly short. NOT tested: bending stiffness, yarn set.

## 4. Mistakes found
1. "Rib is right" (7.96 / 8.24 mm) is wrong: strain was re-zeroed after 0.35 of slack. The middle is at 11.5 mm; rib locks too late like the others.
2. "Friction is an unlikely cause" is too strong (D).
3. The rule fixed for the 24 x 24 pulls cannot decide: jersey right, garter and seed too long is predicted by a thin core AND by a wrong yarn length.
4. Spacings from the width AT THE CLAMP fail (acrylic garter: 34.7 free courses of 31). One clamp mark of 38.1 mm (my assumption, 1.5 inch; it fits all samples) and the waist width bring six areas within 15 % of his table.
5. The paper: Supp. Table 7 swaps the yarn lengths of rib and seed against Table 3. Its public code leaves out the factor 1/2 in both bending and contact energy, so its model forces are twice those of its equations.
6. Eight cells show little: to beat a constant at 5 % needs RMS below about 0.073. His own fitted model has 0.073 (cotton) and 0.193 (acrylic; constant 0.137).
7. To check: stored energy in the seed pulls is 435 (wale) and 1250 mJ (course) from the same fold; about 33 is expected. Probably crushed yarn in the clamps (G).
8. Mine: the first acrylic cells had too weak a core and were redone. Both mu 0 pulls are unusable as evidence: seed fell apart (no force up to grip strain 40), garter loosened (middle 11.6 mm). Prediction K4 was therefore not tested.

## 5. Fixes and next test
- D: `--friction-law ipc` exists (Li et al. 2020); in the same contact test it holds at 0.97 mu N. It changes all results, so decide before the code lock.
- C: count from rest at zero force (paper p. 17, raw files) on a flat-start piece; fix the rule before the runs, report both.
- B: name the buckle beside the value; do not swap the measure afterwards.
- A2: no source found for a thicker core; do not change it. A1: no correct length is published; only the authors can give it. An estimate independent of his curves: 0.98 x 12.28 = 12.1 mm (ratio of his 6 other yarns), as a labelled sensitivity.
- MOST DECISIVE: garter 24 x 24, courses, at 12.1 mm beside the listed 16.05. Expected: strain 0.65-0.75 against 1.1-1.2, stitch about 5.8 mm (his 6.0-6.5), area too small (about 5 against 7.0). If the strain stays above 0.9, A1 is wrong.
- RUNNING, mine: auxetic-pack-1223182530-k, pushed 18:25, ends by about 19:50. Folders x-why-garter-course-ipc, x-why-seed-wale-ipc, x-why-garter-course-flat, x-why-seed-wale-flat. Predictions: garter flat 1.0-1.2 (below 0.75 = K is right on strain and I am wrong); seed wale flat ratio 0.10-0.25; garter ipc middle about 9.2 mm; seed wale ipc middle 4.1-4.5 mm.
