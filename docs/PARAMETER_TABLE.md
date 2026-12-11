# Parameter table (K 2026-12-10 evening, task 77 step 1)

YARN (K 2026-12-10, final): the sample yarn is ONE ring-spun single yarn, Ne 10 (no ply model; the Z/S choice was removed 2026-12-11: no effect). Default twist alpha_e 3.2 -> TPI 10.1, Neckar free radius 0.182 mm, bend 0.06 (frozen; single yarn, no /3).

Every model input, its default, its source, where it appears on the Simulate page, and whether the source is on COTTON RING-SPUN yarn.
"Page" = the Simulate form field id in webui/index.html (fE, fMu, fBend, fRef, fTen, fFoldTo, fWhere), or "no" (code default only).
Values from scripts/yarn_model/yarn_defaults.py unless stated. UNSOURCED = no paper; listed at the end for K.

| Input | Default | Source | Page | Cotton ring-spun? |
|---|---|---|---|---|
| Yarn count | Ne 12 page default (49.2 tex); Pattern 1 runs from 2026-12-10 evening: Ne 10 (59.0 tex) | K's input. K 2026-12-10: the sample yarn is taken as ONE single yarn (not a ply), Z or S twist as the user states on the form, converted to Ne 10 | New-model form | (input) |
| CPI / WPI | 22 / 16 | K's input | New-model form | (input) |
| Yarn twist | alpha_e 3.2 (TPI 11.1 at Ne 12; 10.1 at Ne 10) | Assefa & Govindan 2024, IJFTR 49, Table 1 p. 65 (knitting ring yarns, alpha_e 3.2-4.4) | TPI on the New-model form | YES (16 tex) |
| Free yarn radius R | Neckar packing law, Q 9.61e-8 m^2 tex^-1/2 (Ne 12: 0.164 mm, packing 0.383) | Neckar via Das, NPTEL lec. 7 (carded cotton ring yarn); Tyagi 2010 measured 0.40-0.42 | no | YES |
| Section radius (EA, EI) | Peirce d = 1/(28 sqrt Ne) inch (0.131 mm) | Peirce 1937 (cotton yarn geometry) | no | cotton, spinning not stated |
| Fibre density | 1520 kg/m^3 | cotton fibre (standard; Xiong 2026) | no | YES (fibre) |
| Yarn modulus E | 500 MPa | Xiong et al. 2026, Materials 19, 560: 480-880 MPa for cotton ring yarns; 500 = K's choice in that range | fE | YES |
| Breaking strain | 0.070 | Xiong 2026 Fig. 7a, yarn Y4 36.9 tex (read off the graph, +-0.002); Xiong's yarns stop at 36.9 tex, so 49.2 tex (Ne 12) and 59.0 tex (Ne 10, Pattern 1 from 2026-12-10) are EXTRAPOLATIONS (re-checked 2026-12-10 night: no table of breaking strain in the paper) CHECKED 2026-12-11 at the project's count: Nagarajan & Ramachandran 2018 (IJCRT, Table 6 p. 400), 100 % cotton carded ring Ne 10: 6.25 % at a 500 mm gauge (Uster Tensorapid, ASTM D2256); kept 7 % (50 mm gauge is nearer the mm-long yarn pieces of a fabric; a longer gauge breaks earlier) | no | YES (count now checked: 6.25-7.0 % for gauge 500-50 mm) |
| Bending share bend_scale | 0.06 (FROZEN) | Assefa 2024 KES B of 16 tex jersey via virtual KES; ASSUMES EI ~ tex^2 (EI ~ tex gives ~0.02); Ucar 2000 / Alshukur & Macintyre 2020 upper bound | fBend | YES (16 tex); count scaling ASSUMED |
| Yarn-yarn friction mu | 0.5 | Xiong 2026 fibre-fibre fit to ring-yarn tensile tests; used for yarn on yarn (assumption); J. Nat. Fibers 2022 cotton yarns 0.36-0.52 (abstract only) | fMu | YES (fibre-fibre) |
| Yarn set ref_scale | 0.4 | J. Text. Inst. 45(6) 1954 paper 27 (cotton stress relaxation 30-50 %/day); Nasir et al. 2013 (unravelled yarn crimp) | fRef | cotton, ring-spun NOT stated |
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
| Stretch test: grip band | 1 stitch row (course spacing C) at each end | none (protocol choice) | no | UNSOURCED |
| Stretch test: steps | 0.05 grip strain per solve, 0.01 once a yarn passes half its breaking strain or has broken | numerical | no | UNSOURCED (numerical) |
| Stretch test: markers | MATERIAL marker sets fixed at step 0: points within +-5 % of the gauge around 1/4 and 3/4 of it, width = 2nd-98th percentile of the points between them (followed as the fabric stretches; fixed 2026-12-11, before: spatial bands = grip strain) | mirrors K's tape-mark measurement (data/pattern1_npr) | no | n/a (protocol) |
| Stretch test: grip force | mean of the two grips' reactions, contact friction included; imbalance (sum) recorded per step (2026-12-11) | dE/du by central difference | no | n/a (method) |
| Corotating rest curvature | on (64 neighbours) | principle: Bergou et al. 2008; neighbour count numerical | no | n/a (method) |
| Friction smoothing eps | 0.01 R | numerical | no | UNSOURCED (numerical) |
| Perturbation | 0.02 R | numerical symmetry breaking | no | UNSOURCED (numerical) |
| Stall rule | 1e-6 / 3 rounds / 0.01 R | numerical | no | UNSOURCED (numerical) |
| Fold amount | to the physical limit (guard) | shell (an aid, not a source) | fFoldTo | n/a |
| Shell (kappa, h scales, nu 0.4) | shell2 settings | fitted earlier, not from yarn papers | no | UNSOURCED |
| Munden band (yardstick only) | 10 % | Spencer p. 281 (plain WOOL) | no | NO (wool) |
| Edges | cut (K's sample is cut) | K 2026-12-10 | no | (choice) |
| Sliding (migration) field: tracking window | a built crossing is followed within +- 0.5 x the pair's median built crossing spacing on both courses (measure_migration.TRACK_WINDOW; default match since 2026-12-11, works on folded fabric) | geometric: beyond half a spacing two crossings cannot be told apart | no (field not on the page) | n/a (numerical) |
| Edge spacing p95 (old cut-edge check) | reported only since 2026-12-11 (was a failure above 25 %); the cut-side criterion is the unravelled length (measure_unravel, recorded in fold_summary 'unravel') | K's target (task 77) | no | n/a |
| Sliding (migration) field: end-trim cut-off (in-order method only, --order) | a trimmed crossing match is kept only if its mean slide < 0.25 x the pair's median built crossing spacing (measure_migration.END_TRIM_SLIP) | none | no (field not on the page) | UNSOURCED |
| CPI / WPI of the Pattern 1 runs | 22 / 16 | shell2 run S000001 settings (the project's simulation values); the real sample's CPI / WPI are NOT recorded (data/pattern1_npr/meta.json: null) | New-model form | (input; sample values unknown) |

## UNSOURCED list for K
1. kc_ratio 30 x EA/R (contact penalty: numerical).
2. Yield strain 0.01 (ON in the default fold; secondary cotton-FIBRE source only) and creep time (off).
7. Stretch test: --tear-frac 0.05, grip band 1 row, step sizes.
8. Sliding-field end-trim cut-off 0.25 x crossing spacing.
9. Pattern 1 CPI / WPI 22 / 16: simulation values, the sample's are unknown.
3. Friction smoothing 0.01 R, perturbation 0.02 R, stall rule thresholds (numerical).
4. Shell settings (fitted, not yarn data).
5. Partly sourced, not ring-spun-specific: yarn set 0.4 (cotton, spinning not stated), feeder tension 10 cN, Peirce section radius.
6. Assumptions inside sourced values: bend_scale count scaling (tex^2), mu fibre-fibre used for yarn-yarn, breaking strain extrapolated 36.9 -> 49.2 tex.
