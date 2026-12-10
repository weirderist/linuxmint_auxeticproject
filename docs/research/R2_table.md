# R2: table friction and the piece size at which gravity limits the edge roll (task T2, caveat 7)

Date 2026-12-09. Nothing was simulated. Numbers marked CALC were computed here from files in the repository or from the cited tables.
Marking: [T] = read in the text of the paper, [F] = read from a figure or table image, [W] = web page or abstract only, not the paper, UNSOURCED = no source.

## 1. Friction of cotton knit on a flat surface: NO SOURCED VALUE FOUND

What was found and what it is worth:

| Source | What it gives | Usable? |
|---|---|---|
| Assefa and Govindan (2024), Indian J. Fibre Text. Res. 49, 63-71, doi:10.56042/ijftr.v49i1.9540, pp. 65, 67 [T] | KES (KES-FB3-AUTO-A) MIU of 100 % cotton single jersey, 16 tex, 24 gauge, four twist factors, wale and course directions, 1 mm/s; MIU rises with twist factor (ANOVA p = 0.000, Table 6). The MIU values themselves are only in Fig. 4 (a graph, NOT read: the PDF page could not be rendered here). | Not as a number. Also the counter-surface is the KES steel-wire sensor, not a table, and MIU is dimensionless F/P with P = sensor load. |
| Ajayi (1992), Text. Res. J. 62(1), 52-59 (Fabric smoothness, friction and handle) [W: abstract only] | Stick-slip peaks tied to the number of ribs in knits | Paywalled; no values read. |
| Babaarslan and Kalebek, "Friction coefficient of the spunbond nonwovens" (dergipark) [T] | Inclined-plane method (tan of the slip angle); only polypropylene nonwovens; it cites that fabric-metal friction is lower than fabric-fabric for cotton wovens | Method only. |
| Physics appendix (ecampusontario pressbooks, Appendix A) [W] | cotton on cotton threads 0.3; clean dry wood on wood 0.25-0.5 | Not fabric on table; weak, unattributed. Do NOT use as a source. |
| Aksu (2010), ITU M.Sc. thesis (finger tip on woven fabric) [T] | woven, finger | not applicable |
| Research Square rs-1018429 (sock-skin tribology) [W] | single jersey vs terry socks against skin | not applicable, no numbers read |

Conclusion for item 1: there is no value for knitted cotton on wood / laminate / glass / steel in the open papers I could read, none split by face and back, none split by course and wale. The one directional statement I found (a web-search summary, not read in the paper: the front of a fabric has a higher coefficient than the back in the same direction) was from a woven-fabric study and is not to be used for jersey.
Consequences for the model:
- Keep the table frictionless, or label any table friction UNSOURCED.
- Physical argument (CALC, qualitative, no number): a roll advancing over a table rolls, it does not slide; contact friction acts only on the sliding of the fabric beyond the roll, so for the roll length it is a second-order term. The yarn-yarn mu 0.5 already in `yarn_defaults` (Xiong 2026) is a fibre-fibre inference and must not be reused as fabric-table friction.
- If K wants a number: it must be measured (forbidden by the scope rule) or taken from a paper in `docs/PAPERS_TO_SOURCE.md`. Candidate searches: "KES-FB4 MIU single jersey cotton Fig. 4 values" (open copy of Assefa 2024 is at or.niscpr.res.in, Fig. 4 needs reading by eye).

## 2. Ucar (2000), both parts, read in full (J. Text. Eng. 46(4), 113-117 Part 1 and 118-122 Part 2; copies in P/claude)

### Measurement (Part 2, p. 118-119 [T])
- Cotton plain-knit fabrics laid on a flat surface for one week in standard atmosphere ("dry relaxed"). The surface material is NOT stated.
- Sample 100 cm x 100 cm with the corners cut at 45 degrees to a roughly 40 cm x 40 cm octagon (Fig. 1a); the cut makes each edge curl independently (without it one edge's curl prevents the other's, Fig. 1c).
- Top/bottom curl: the side edges are clamped flat, the top and bottom edges are released with no force; the distance the edge rolls up is measured in the wale direction at 5 points x 5 repeats x 2 edges = 50 values. Side curl: the same with top and bottom clamped (Fig. 1e, 1f).
- "Curling distance is not more than 20 cm" (p. 119), hence the 40 cm cut.
- Loop length by unravelling under about 10 g (Munden, Postle).

### Data (Part 2 Table 1 [F], 12 cotton single jerseys, Ne 20-35)
Top/bottom curling distance 2.34-5.68 cm (mean 4.38); side 7.17-14.82 cm (mean 10.74). In stitches (CALC: Ctb x courses/cm, Cs x wales/cm): top/bottom 55-114 courses (mean 84), side 93-193 wales (mean 136). Courses 14.3-23.6 /cm, wales 11.0-13.8 /cm, loop length 0.233-0.361 cm. These confirm the figures K quoted.

### Moments (Part 1 pp. 114-116 [T], Part 2 Table 2 [F])
- Per single loop, not per fabric width: My = 0.0367 g cm (Ucar Eq. 23) against 0.04 g cm (Postle and Munden 1967, worsted, l/d 17.1, 2 x 44.3 tex); Mx = 0.1896 g cm (Eq. 25) against 0.175 g cm. Units are gf cm (g = gram-force, cm) per loop; 1 gf cm = 9.81e-5 N m.
- They come from Castigliano's theorem on a circular-arc/straight-leg loop (Part 1 Fig. 1) with the loop pushed out of plane by a force Fz; gravity and the yarn weight are neglected for the moments (Part 1 p. 111, "weight of the yarn has been neglected").
- Part 2 Table 2 gives dimensionless M L / B of 1.39-1.79 (My) and 8.19-10.0 (Mx), d/L 0.0375-0.0549.
- CAUTION on use: multiplying Mx per loop by wales per cm gives about 0.024 N m/m, which with a fabric bending rigidity of order 1e-6 to 1e-5 N m (KES, UNVERIFIED order of magnitude) would imply a radius far below a millimetre. So these are local yarn-scale moments at the loop, not the net curl moment per width of fabric. Do not use them as the net drive of the roll.

### Regression and the "mass of the roll" (Part 2 pp. 120-122)
- Eq. 1: Cs = -27.7 + 383.7 d/L + 12.6 My L/B - 8 643 340 Im/My (r^2 = 0.75). Eq. 2: Ctb = 22.6 - 59.6 d/L - 1.83 Mx L/B + 65 882 190 Im/Mx (r^2 = 0.75). B = yarn bending rigidity (g cm^2), Im = 0.5 m d^2 with m the mass of ONE loop curled into a circle of radius d (Fig. 3). The t-test (Table 3) removes Im/My from the side equation (Eq. 3) and d/L from the top/bottom equation (Eq. 4), but Im stays in Eq. 4.
- The balance argument is only verbal (p. 120): "while the mass of the roll increases, the moment of mass inertia of the roll increases, and finally curling stops". NO statics balance, no weight torque, no table is given. Im is a rotational inertia (kg m^2), which has no role in a quasi-static roll; it is a regression variable.
- CALC: Im term size in Eq. 1 is 0.85-2.15 cm (sign negative, shortens the side curl; not significant), in Eq. 2 it is +1.19 to +2.96 cm (sign POSITIVE: a heavier loop would curl farther, opposite to the verbal claim).
- CALC (areal weight reconstructed from Table 1 as loop length x loops/cm^2 x tex; not reported by Ucar): 110-181 g/m^2 (mean 145). Correlation of curl distance with this weight: top/bottom -0.19, side +0.43 over 12 samples. So the data neither show nor exclude that heavier fabric curls less; the 12 samples change loop length, count and density together.
Conclusion: Ucar gives no usable gravity balance. His 2.3-5.7 cm / 7.2-14.8 cm are the experimental curl distances of a fabric that curled under its own weight on a table, i.e. the numbers the model with gravity must reproduce.

## 3. Areal weight of our fabric (CALC, scratch/a_tall_s4/fab_axis.csv)
- 16 courses x 8 stitches = 128 stitches; total axis length 753.58 mm; 5.887 mm of yarn per stitch (axis polyline, tube radius R 0.1641 mm).
- 49.21 tex = 49.21 mg/m, so 0.2897 mg per stitch; stitch footprint 1.5875 x 1.1545 mm = 1.8328 mm^2.
- Areal weight 158 g/m^2 (relaxed-flat build). Typical cotton single jersey 110-180 g/m^2 (Ucar samples reconstructed above); consistent. d/L = 0.3282/5.887 = 0.0557, at the top of Ucar's 0.0375-0.0549: loops of similar geometry (but Ucar's yarns are finer, Ne 20-35 against our Ne 12).
- Weight of a rolled edge per unit width (CALC): sigma g C. With C 55-114 courses = 63-132 mm at our pitch: 10-21 g per metre of edge, 0.10-0.20 N/m; on an 8-wale strip (12.7 mm) 0.13-0.27 g, 1.2-2.6 mN.

## 4. Size at which gravity stops the roll (own estimate; every assumption stated)
Scaling argument (A1: geometrically similar loops, same moduli): scale all lengths by s. Fabric bending rigidity per width B ~ s^3, weight per area sigma g ~ s (tex ~ s^2, loop length ~ s, area ~ s^2), so the gravity length (B/(sigma g))^(1/2) ~ s: the curl distance counted in STITCHES is invariant. Hence Ucar's 55-114 courses (top/bottom) and 93-193 wales (side) transfer to our Ne 12 fabric at the same loop geometry (d/L matches). At our pitch that is 63-132 mm top/bottom and 148-306 mm side (CALC). Caveat: a modelling statement, not a measurement; Ne 12 vs Ne 20-35 and different moduli break strict similarity.
Energy balance for the stop (A2: roll resting on the table, newest layer at height a, outer radius a = sqrt(rc^2 + C t / pi), t layer thickness): rolling in length dx lifts mass sigma dx by about a, cost sigma g a dx; it stops where this equals the release per length of the curl drive, which falls as the layers' radius leaves the natural curvature radius (our tile: 3.1 mm and 5.9 mm). The drive per width is not known for our fabric (Ucar's moments are per loop, see above), so this only gives the scaling C_stop ~ (drive / (sigma g))^2 / t. I do NOT give a stop distance computed from it; use Ucar's measured distances.
Smallest piece in which a gravity-limited roll with a flat bulk could appear (CALC from the distances above):
- Top/bottom curl: the piece must be longer than the roll consumption of both free edges plus a flat bulk, 2 C + flat. With C 55-114 courses and a flat bulk of at least 20 courses (A3: UNSOURCED, a judgement): about 130-250 courses. With ONE free edge (other edge held flat, as Ucar clamps the sides): C + bulk, 75-135 courses.
- Side curl: 2 x 93-193 wales plus bulk: 200-400 wales. Not affordable.
- The width along the roll axis: a strip narrower than Wc ~ 2.5 sqrt(H/kappa) (Guo et al. 2013, about 3.7 mm here per REPORT_NOTES 6.6) twists into a helix, so at least 3 wales are needed; at 4-8 wales a free-sided strip curls across its width as a saddle (our 32 x 8 result, REPORT_NOTES 6.6), as for Ucar's side-clamp problem.

## 5. Cost (assumption: cost proportional to stitch count, 150 rounds)
Kaggle CPU: 8 x 16 = 128 stitches 1.5 h -> 0.0117 h per stitch; 32 x 32 = 1024 stitches would be 12.0 h (agrees with the 8-12 h quoted). A 12 h session therefore holds about 1000 stitches in theory; allow 800 (contact pairs and rounds likely grow faster than linear; the roll needs more rounds: UNVERIFIED).

| Piece | Stitches | Est. h | Affordable? |
|---|---|---|---|
| 4 wales x 130 courses, one free edge, other edge fixed | 520 | 6 | yes, if rounds do not triple |
| 4 x 250, two free edges | 1000 | 12 | no margin |
| 8 x 150 | 1200 | 14 | no |
| side curl, 200 wales x 8 courses | 1600 | 19 | no |

## 6. Cheapest geometry and test proposal
1. Realistic gravity (g = 9.81): top/bottom curl only; strip 4 wales x 130-150 courses (520-600 stitches, about 6-7 h at 150 rounds), top rows held flat (Ucar clamp), bottom free, table face/back (existing --table). Prediction to check: the bottom edge rolls and stops at roughly 55-114 courses (63-132 mm) from the free edge; without gravity (--table off) it rolls to the clamp. Risk: with 4 free-sided wales it can curl crosswise; add a second run with the side wales held at z = 0.
2. Cheaper, mechanism only: scaled gravity. If C_stop ~ 1/g^2 (A2, hypothesis, constant drive; the true drive falls with the layers, so only approximate), g x 4 shortens the stop distance about 16-fold, to 3-7 courses, and an 8 x 16 piece (1.5 h) suffices. Run it at two multipliers (e.g. x3 and x5): the stop distance must fall with g; the ratio tests the scaling before any extrapolation to 1 g. Label the result "scaled gravity, not Ucar's number".
3. Compare in units of stitches, not cm, with Ucar's 55-114 (top/bottom).

## 7. Other curl-distance models
- Kurbak and Ekmen (2008) widthwise curling geometric model (Text. Res. J.): not freely available; a Kanazawa thesis (kanazawa-u.repo.nii.ac.jp record 43904) only says Kurbak described a loop model with elliptical needle/sinker loops and helical legs plus models for widthwise curling and spirality; the citation details were not verified. Could not get; no prediction read.
- Tajiri, Murakami, Kobayashi, Tarumi, Sano, "Curling morphology of knitted fabrics: Structure and Mechanics", arXiv:2410.13307 (copy saved: P/claude/"Tajiri's Curling Morphology of Knitted Fabrics - Structure and Mechanics.pdf"; added to SOURCES.md by the caller, NOT edited here). Read, 8 pages [T]: desktop swatches knitted from cotton on a machine with a 370 g weight hung during knitting (p. 2); three types, side, top/bottom, double curl (Fig. 1, Fig. 5d), set by the numbers of wales and courses Nw, Nc; B-spline rod simulation (stretch, bend, contact, dynamic relaxation, pre-stretch alpha 0.2). It says nothing about gravity, a table, sample weight or curl distance, and "does not agree quantitatively" with the experiments. Gives no curl-distance formula, so no stop prediction.
- Ucar (2000) Eq. 1-4: regression only (r^2 0.72-0.75).

## Could not get
- Any measured friction coefficient (value, face/back, course/wale) of knitted cotton on a table, a wood, laminate, glass or steel surface; Assefa 2024 Fig. 4 MIU values not read (figure only).
- Ajayi 1992 (paywalled); Kurbak and Ekmen 2008 (paywalled); Postle and Munden 1967 and Postle 1968 (not freely found).
- Ucar's surface material and a reported GSM.
