# Benchmark data from published cotton knit tests (du Pasquier 2025, Singal 2024)

Written 2026-12-12 by Claude (research subagent) for task 77 (comparison of the simulator's force-strain and Poisson's ratio results with published cotton fabrics).
Read-only extraction: every value below is copied from the PDF text with its page number. Page numbers are the PDF page index, which in both files equals the printed page number.
Nothing here was measured by this project. "NOT FOUND" means the value is not in the file that was read; it may exist in a supplement that is not on this machine.

Files read:
- du Pasquier C., Jeong S., Liu P., Williams S., Mnejja N., Okamura A. M., Tibbits S., Chen T. "Multi-level mechanical modeling and computational design framework for weft knitted fabrics", arXiv:2501.07567v3 (21 Oct 2025). Local copy: `Auxetic Work\claude\du Pasquier's Multi-level mechanical modeling and computational design framework for weft knitted fabrics.pdf` (32 pages, main text and appendices only; the Supplementary Information, "SI Sections 1-9", is NOT in this file). The copy `scratchpad\dl_bench\multilevel2501.pdf` is the same file (identical text).
- Singal K., Dimitriyev M. S., Gonzalez S. E., Cachine A. P., Quinn S., Matsumoto E. A. "Programming Mechanics in Knitted Materials, Stitch by Stitch", arXiv:2302.13467v2 (4 Dec 2023); published in Nature Communications 15, 2622 (2024). Local copy: `Auxetic Work\claude\Singal's Programming Mechanics in Knitted Materials, Stitch by Stitch.pdf` (55 pages; the supplementary notes and tables are included).
- `scratchpad\dl_bench\anas2022.pdf`: NOT a PDF. It is a 5.5 kB HTML page titled "Just a moment..." with the text "Enable JavaScript and cookies to continue", i.e. a Cloudflare bot-check page returned instead of the article. Nothing can be extracted from it; Anas et al. 2022 remains unread.

## Terms used

- Course: one row of loops across the fabric width (made by one pass of the yarn). Wale: one column of loops along the fabric length. CPI / WPI: courses per inch and wales per inch (stitch density). Note: Singal et al. also use "WPI" for "wraps per inch", a hand-knitting measure of yarn thickness (turns of yarn laid side by side in one inch); that is NOT wales per inch.
- Technical face: the face of a single jersey on which every stitch appears as a knit (V-shaped) loop. In this project's matrices 1 = knit and 2 = purl as seen from the technical face; rows are courses, the first row is the bottom course (scripts/yarn_model/build_knit.py --matrix).
- Stockinette = jersey = plain knit (all knit). Garter (links-links): courses alternate knit and purl. 1 x 1 rib: wales alternate knit and purl. Seed (moss): knit and purl alternate in both directions (checkerboard).
- Stitch length (loop length): the length of yarn in one loop. "Stitch size setting" on a knitting machine is a machine dial value that controls it, not a length.
- Linear density: tex = grams per 1000 m of yarn; English cotton count Ne = number of 840-yard hanks per pound; tex = 590.5 / Ne. Ply: number of single yarns twisted together; "20/2" conventionally means two singles of count 20.
- Poisson's ratio nu: minus the transverse strain divided by the longitudinal strain under a uniaxial pull. A negative value means auxetic behaviour. Singal et al. write nu_yx for a pull along x (eps_yy = -nu_yx eps_xx) and nu_xy for a pull along y (Singal p. 36).
- Uniaxial test: pulled along one axis, the other edges free. Equibiaxial test: pulled by the same strain along both in-plane axes at once; a cruciform (cross-shaped) specimen is used so that the arms carry the load into a central gauge area. An equibiaxial test gives no Poisson's ratio.
- Stress in N/mm: both papers report fabric "stress" as force per unit width of the loaded edge (not per cross-sectional area).
- NRMSE: normalized root-mean-square error between two curves, here divided by the maximum measured stress.

## 1. du Pasquier et al. 2025 (arXiv 2501.07567)

### 1.1 Samples and test, one table for all cotton samples

| Item | Value | Page |
|---|---|---|
| Fibre / yarn | "a 20-count, 2-ply cotton yarn (Supreme Corporation, 20/2)" | p. 5 |
| Count system | NOT FOUND (the count system is not named). Interpretation only, not stated: if Ne, two Ne 20 singles (29.5 tex each), resultant about 59 tex, i.e. close to Ne 10 but plied | p. 5 |
| Twist (TPI, direction) | NOT FOUND (twist is mentioned only as a cause of anisotropy) | p. 6 |
| Machine | Stoll CMS 330 industrial flat knitting machine; machine gauge NOT FOUND | p. 24 |
| Patterns (cotton) | Jersey, Garter, Rib, Seed. "A Jersey pattern uses identical stitches in each row, Garter alternates rows, Rib alternates columns, and Seed alternates both" | p. 9 |
| Rib width (1 x 1 or other) | NOT FOUND (only "alternates columns") | p. 9 |
| Stitch length | Machine settings 10, 11, 12; "Each stitch has an estimated arc length of 3.9 mm, 4.7 mm, or 5.9 mm for a jersey pattern", estimated from a parameterized geometry fitted to 16x microscopy of 12 stitches (not by unravelling). The text labels the settings "loose, tight, very tight" in that order, but its own later text calls SL 10 the tight one ("tight contact", p. 12, p. 15) and SL 12 the one with "initial slack from longer stitches" (p. 15), and the arc lengths grow from 10 to 12: the printed labels look reversed | p. 9, 12, 15 |
| Benchmark sample | Jersey, cotton, SL 11 ("our benchmark for this work") | p. 7, 16 |
| Pattern variants: which SL | Not stated explicitly; Fig. 4 caption says the benchmark SL 11 jersey cotton "is represented twice", which implies the pattern variants are cotton at SL 11 (inference) | p. 16 |
| CPI / WPI (or courses/wales per cm) | NOT FOUND | - |
| Fabric mass, thickness | NOT FOUND | - |
| Pre-treatment | Specimens washed and dried before testing; preliminary cyclic loading until the response stabilizes (Mullins-like softening noted) | p. 7, 14, 25 |
| Main test (homogeneous) | Equibiaxial, custom biaxial stage, cruciform specimens laser cut so loads act on a 30 x 30 mm gauge area; clamped on all four edges; equibiaxial strain up to 30 %; load cells for force; four markers + digital image correlation (overhead camera) for local strain; 3 specimens, each loaded cyclically 3 times | p. 11, 25 |
| Strain rate (biaxial) | NOT FOUND (in SI Section 4, not in this file) | p. 12 |
| Measured quantity | Reaction force per unit width, sigma [N/mm], in course (X) and wale (Y) versus strain [%]; course direction in the main text, wale direction only in the SI (not available) | p. 11, 12, 14 |
| Lateral strain / Poisson's ratio | Not measured (equibiaxial test). NOT FOUND | - |
| Second test (uniaxial) | Square 50 x 50 mm specimens, half cotton half nylon (heterogeneous) and homogeneous cotton and nylon swatches "of similar dimensions"; uniaxial to 100 % strain in course and in wale; DIC tracks the interface. Gauge length and strain rate in SI Section 5: NOT FOUND | p. 18, 20, 25 |
| Grips (uniaxial) | NOT FOUND (SI Section 5) | - |
| Unravelling note | PET (not cotton) cruciforms unravelled at the corners, so PET was cut square | p. 25 |

### 1.2 Results (cotton)

| Result | Value | Page |
|---|---|---|
| Biaxial sigma-strain curves, course direction: SL 10 / 11 / 12 (Fig. 4A), jersey / garter / seed / rib (Fig. 4B), cotton / nylon / PET (Fig. 4C) | graph only (plot axes: sigma 0 to 0.10 N/mm, strain 0 to 15 % in A and C, 0 to 10 % in B) | p. 16 |
| Benchmark (SL 11 jersey cotton) course and wale curves, experiment n = 3, FE, fit (Fig. 3C) | graph only | p. 11 |
| FE versus experiment error | NRMSE "generally below 5 %"; SL 10: 9.43 % (course) and 12.4 % (wale) | p. 12 |
| Reduced model parameters a, b, theta per SL, pattern, material (Fig. 5) | graph only (log scale for a; theta = 45 deg means equal course and wale stress) | p. 17 |
| Qualitative findings | shorter stitches stiffer (b); pattern changes anisotropy (theta); material changes a and b by more than an order of magnitude | p. 15 |
| Uniaxial cotton and cotton/nylon curves to 100 % (Fig. 6) | graph only (axes: sigma 0 to 0.4 N/mm, strain 0 to 100 %) | p. 19 |
| Breaking load of fabric | NOT FOUND (no test to break) | - |

### 1.3 Yarn mechanical data (cotton 20/2)

| Item | Value | Page |
|---|---|---|
| Strain capacity | "cotton (strain capacity < 10%)" | p. 6 |
| Behaviour | transversely isotropic; transverse stiffness "orders of magnitude lower" than longitudinal | p. 6 |
| Tension test | 50 mm relaxed length, pulled to failure at 0.1 mm/s, Instron 68SC, diameter measured throughout; n = 3 | p. 8, 24 |
| Compression test | pretensioned until the diameter matches the in-fabric diameter, compressed at 0.01 mm/s up to 50 N | p. 24-25 |
| Free and in-fabric diameters d0, dk | defined, values NOT FOUND | p. 6 |
| Axial modulus, breaking load, breaking strain (number) | graph only (Fig. 2C, D) / NOT FOUND as numbers | p. 8 |
| Yarn-yarn friction coefficient | NOT FOUND ("Friction tests showed minimal impact of lubrication") | p. 9 |
| Cotton yield stress | mentioned in the sleeve design, value NOT FOUND | p. 26 |
| FE model | ABAQUS/Standard 2022, 2 x 2 stitch periodic unit cell, C3D10 elements; the stress colour scale of Fig. 3C runs from 6 MPa (tension) to -4 MPa (compression) | p. 10-11, 25 |

## 2. Singal et al. 2024 (arXiv 2302.13467)

Correction to the brief: the cotton samples were made on a knitting MACHINE, not by hand: "We used a Taitexma Industrial Knitting Machine to create four types of fabrics with both the acrylic and cotton yarn" (p. 16); Supplementary Table 3: "All of the samples were made using the knitting machine" (p. 25). Hand-knit samples exist only for the acrylic yarn (Supp. Table 2) and the wool-blend glove.

Axes: "the x- and y-directions are along the rows and columns of the fabric" (p. 4). A row is a course, so x = course direction (across the wales) and y = wale direction. This agrees with the simulation's mirror rule (garter alternates with the row index n along y, p. 29).

### 2.1 Samples and test (cotton yarn, machine knit)

| Item | Value | Page |
|---|---|---|
| Fibre / yarn | "082L Pearl cotton 3/2 (color 1800-13 sapphire) from Halcyon Yarn", 100 % cotton | p. 16 |
| Count (tex / Ne), ply | NOT FOUND ("3/2" is the supplier's designation; no linear density is given). Only size indication: the acrylic and cotton yarns are "large-gauge yarns (9-12 wraps per inch, WPI)" | p. 16 |
| Twist | NOT FOUND (torsional rigidity of "a balanced, spun yarn" called negligible) | p. 4 |
| Machine | Taitexma industrial knitting machine; gauge NOT FOUND; "equal tensions and stitch size settings" for all four fabrics | p. 16 |
| Patterns | stockinette, garter, 1 x 1 rib, seed | p. 16 |
| Pattern rule (simulation) | mirror count f(m, n) = 0 stockinette, n garter, m rib, m + n seed (m = column, n = row) | p. 29 |
| Sample size | 31 rows and 31 columns; size in mm NOT FOUND for cotton (only the acrylic garter sample used for DIC: W0 = 127 mm, L0 = 40 mm) | p. 16, 50 |
| Yarn per stitch L (mm, mean +- sd) | stockinette 12.28 +- 0.59; garter 16.05 +- 0.54; rib 17.94 +- 0.40; seed 17.32 +- 1.10 (smaller copies dissected) | p. 25 (Supp. Table 3) |
| Yarn diameter in the relaxed fabric (mm) | stockinette 1.31 +- 0.11; garter 1.59 +- 0.22; rib 1.38 +- 0.08; seed 1.49 +- 0.14 (caliper) | p. 25 (Supp. Table 3) |
| Area per stitch (mm^2) | stockinette 7.49; garter 7.00; rib 8.81; seed 11.81 | p. 26 (Supp. Table 5) |
| CPI / WPI (or course and wale spacing) | NOT FOUND separately. Only the product follows from the area per stitch (derived here, not stated): stitches per square inch = 645.16 / area = stockinette 86.1, garter 92.2, rib 73.2, seed 54.6. The split into CPI and WPI is unknown | p. 26 |
| Grips | 3D-printed clamps "with several teeth", on two opposite ends; rails keep the setup level and prevent lateral and torsional motion | p. 17 |
| Loading | dynamometer moved by a threaded rod; force applied "until reaching its maximum force (30 N)"; "stretching from a relaxed configuration to maximum extension over 1-3 minutes" (quasi-static); one initialization run discarded; 4 recorded runs; between runs the fabric is reset and briefly stretched transversely, then 5 min rest | p. 16-17 |
| Directions | both x (course) and y (wale) | p. 17 |
| Gauge length | NOT FOUND as a number (longitudinal strain is measured between red dots painted on the two clamps, so gauge = clamp-to-clamp distance L_y,0) | p. 19 |
| Stress definition | sigma_xx = F_x / W_y (or sigma_yy = F_y / W_x), W = fabric width at the clamped edge, unit N/mm | p. 19 |
| Strain definition | eps = (L - L0) / L0; longitudinal from the clamp dots, transverse from two pins at the narrowest "waist" of the sample | p. 19, 36 |
| Poisson's ratio | from linear fits of transverse versus longitudinal strain over each data set | p. 38 |
| Strain at break, force at break | NOT FOUND (tests stop at 30 N, no break) | p. 17 |

### 2.2 Results, cotton yarn (experiment, simulation and reduced-symmetry model)

Young's moduli Y (N/mm, force per width) and Poisson's ratios, Supplementary Table 12 (p. 43); the same experiment and simulation values plus the reduced-symmetry (RS) model are in Supplementary Table 18 (p. 50).

| Fabric | Source | Y_x (course) | Y_y (wale) | nu_yx (pull along course) | nu_xy (pull along wale) |
|---|---|---|---|---|---|
| Stockinette | experiment | 0.122 +- 0.018 | 0.545 +- 0.038 | 0.420 +- 0.003 | 0.412 +- 0.020 |
| Stockinette | simulation | 0.298 | 0.536 | 0.441 | 0.359 |
| Stockinette | RS model | 0.312 | 0.602 | - | - |
| Garter | experiment | 0.051 +- 0.006 | 0.028 +- 0.002 | 0.561 +- 0.006 | 0.177 +- 0.002 |
| Garter | simulation | 0.188 | 0.047 | 0.459 | 0.210 |
| Garter | RS model | 0.099 | 0.052 | - | - |
| Rib | experiment | 0.003 +- 0.005 | 0.046 +- 0.006 | 0.205 +- 0.003 | 0.289 +- 0.006 |
| Rib | simulation | 0.008 | 0.026 | 0.195 | 0.439 |
| Rib | RS model | 0.029 | 0.099 | - | - |
| Seed | experiment | 0.035 +- 0.005 | 0.041 +- 0.003 | 0.435 +- 0.006 | 0.165 +- 0.008 |
| Seed | simulation | 0.107 | 0.180 | 0.359 | 0.168 |
| Seed | RS model | 0.079 | 0.033 | - | - |

All cotton Poisson's ratios are positive: none of these four plain patterns is auxetic.

Nonlinear constitutive fit (Supplementary Equation 14, p. 38): sigma_xx = C0_xxxx eps_xx + C0_xxyy eps_yy + beta_xx [ (1 - alpha_xx eps_xx)^-2 - 1 - 2 alpha_xx eps_xx ], and the same with x and y exchanged. Cotton parameters, Supplementary Table 11 (p. 42), units N/mm except alpha (dimensionless). The table prints the heading "C0_xxyy" twice; the fourth column is C0_yyxx (checked: 0.277 / 0.659 = 0.420 = nu_yx of stockinette, and (1 - 0.412 x 0.420) x 0.147 = 0.122 = Y_x).

| Fabric | Source | C0_xxxx | C0_yyyy | C0_xxyy | C0_yyxx | alpha_xx | alpha_yy | beta_xx | beta_yy |
|---|---|---|---|---|---|---|---|---|---|
| Stockinette | experiment | 0.147 | 0.659 | 0.061 | 0.277 | 1.388 | 2.440 | 0.007 | 0.064 |
| Stockinette | simulation | 0.354 | 0.637 | 0.127 | 0.280 | 1.250 | 2.102 | 0.006 | 0.012 |
| Garter | experiment | 0.057 | 0.031 | 0.010 | 0.017 | 1.225 | 0.700 | 0.020 | 0.021 |
| Garter | simulation | 0.208 | 0.052 | 0.044 | 0.024 | 1.093 | 0.719 | 0.024 | 0.016 |
| Rib | experiment | 0.003 | 0.049 | 0.001 | 0.010 | 0.388 | 1.439 | 0.003 | 0.017 |
| Rib | simulation | 0.009 | 0.028 | 0.004 | 0.006 | 0.393 | 1.243 | 0.002 | 0.007 |
| Seed | experiment | 0.038 | 0.044 | 0.006 | 0.019 | 1.351 | 0.951 | 0.010 | 0.022 |
| Seed | simulation | 0.114 | 0.192 | 0.019 | 0.069 | 1.102 | 1.212 | 0.017 | 0.008 |

Derived here (not stated by the authors): the fitted stress diverges at eps = 1 / alpha, an estimate of the strain at which the stitches jam. Cotton experiment: stockinette 0.72 (course) / 0.41 (wale); garter 0.82 / 1.43; rib 2.58 / 0.69; seed 0.74 / 1.05. These are extrapolations of a fit, not measured limits.

Curves: cotton stress-strain in x and y, experiment band (one standard deviation of 4 runs), simulation points and fit, Supplementary Fig. 6 (p. 21); raw data Supplementary Fig. 7b (p. 22): graph only. Remarks stated in the text: rib is by far the most extensible in x, garter and seed are softer in y (p. 21); cotton stockinette and garter pulled in x show an initial stiff "jammed" response at very low stress (p. 33); fabric stresses reach about 1 N/mm at most (p. 22, stated for the yarn-compression fit range).

### 2.3 Yarn mechanical data (pearl cotton 3/2)

| Item | Value | Page |
|---|---|---|
| Bending modulus B (cantilever under own weight) | 70.8 +- 21.4 mN mm^2 (4 samples) | p. 24 (Supp. Table 1), p. 26 (Supp. Table 4) |
| Compression law (Supp. Eq. 5), probe 5 mm, Zwick/Roell Z010, 30 mm samples | k = 11.49 +- 3.00 mN mm^-2, p = 2.94 +- 0.11 | p. 23-24, 26 (Supp. Table 4) |
| Simulation parameters, cotton (Supp. Table 7): B, k, p, r, r_core, L, r_core/r | stockinette 70, 11.5, 2.9, 0.66 mm, 0.310 mm, 12.28 mm, 0.470; garter 70, 11.5, 2.9, 0.80, 0.420, 16.05, 0.525; rib 70, 11.5, 2.9, 0.69, 0.405, 17.32, 0.587; seed 70, 11.5, 2.9, 0.75, 0.430, 17.94, 0.573. r_core was ADJUSTED to fit the stress curves (mean 53.9 +- 5.3 % of r for cotton) | p. 30 |
| Inconsistency | Supp. Table 7 gives L = 17.32 mm for rib and 17.94 mm for seed; the measured Supp. Table 3 gives rib 17.94 and seed 17.32 (values swapped between the two tables) | p. 25, 30 |
| Axial modulus, breaking load, breaking strain | NOT FOUND (the yarn is modelled as inextensible, p. 4; Methods say a yarn stress-strain relation was measured, p. 16, but no numbers are given) | p. 4, 16 |
| Friction coefficient | NOT FOUND; friction is left out of the simulation, and the authors argue its effect is small (no change over repeated runs) | p. 35-36 |
| Zero-force energy split (simulation) | cotton: stockinette 0.401 J, compression 0.233, bending 0.767; garter 0.254, 0.216, 0.784; rib 0.139, 0.044, 0.956; seed 0.262, 0.172, 0.828 | p. 32 (Supp. Table 8) |
| Simulation method | one periodic stitch cell, inextensible elastica (Bezier curves) + core-shell contact, scipy SLSQP, transverse cell size free (zero transverse force) | p. 26-30 |

## 3. What we can rebuild

The simulator builds a fabric from a knit/purl matrix (build_knit --matrix, 1 = knit, 2 = purl from the technical face, rows = courses, first row = bottom), a yarn count (--ne, single yarn), CPI and WPI; the loop length follows from the built geometry and is not an input. The stretch test (scripts/yarn_model/stretch_test.py) is uniaxial, wale or course, on a finite cut piece.

Matrices (one repeat; both papers describe the same four patterns):

| Pattern | Matrix | Note |
|---|---|---|
| Jersey / stockinette | `1` (or `11/11`) | all knit on the technical face |
| Garter | `1/2` (or `11/22`) | courses alternate |
| 1 x 1 rib | `12` (or `12/12`) | wales alternate; du Pasquier's rib width is NOT FOUND, 1 x 1 is stated only by Singal (p. 16) |
| Seed | `12/21` | checkerboard |

Garter, rib and seed look the same from both faces, so the face convention matters only for jersey.

| Sample | Pattern | Count (Ne) | CPI / WPI | Loop length | Comparable test | Can be built directly? |
|---|---|---|---|---|---|---|
| du Pasquier cotton SL 10 / 11 / 12 jersey | yes | count system not stated (20/2, plied) | NOT FOUND | 3.9 / 4.7 / 5.9 mm (estimated) | equibiaxial only (no Poisson's ratio); uniaxial homogeneous cotton to 100 % only as a graph | No: CPI and WPI missing; the main test is equibiaxial, which stretch_test does not do |
| du Pasquier cotton garter / rib / seed (SL 11 implied) | yes | as above | NOT FOUND | NOT FOUND for these patterns | equibiaxial, course direction only, graph only | No |
| Singal cotton stockinette / garter / rib / seed | yes | NOT FOUND (pearl cotton 3/2, wraps per inch 9-12) | NOT FOUND separately; only CPI x WPI (86.1, 92.2, 73.2, 54.6 per square inch) | 12.28 / 16.05 / 17.94 / 17.32 mm measured | uniaxial, course and wale, toothed clamps, force per width, Poisson's ratio both ways: same kind of test as stretch_test | Pattern yes; yarn count and the CPI/WPI split are missing |

What is missing, and what each gap would need:
1. Yarn count. Neither paper gives tex or Ne in a usable form. du Pasquier's "20/2" is plausibly Ne 20/2 (about 59 tex), which is near the project's Ne 10, but the paper does not say so and the yarn is two-ply. Singal's pearl cotton has no linear density at all; the measured in-fabric diameter (1.31-1.59 mm) is the only size data. Any count chosen for these yarns would be UNSOURCED.
2. CPI and WPI. Neither paper gives them. For Singal, the product CPI x WPI follows from the area per stitch, but not the split; a split from a photograph or from an assumed loop aspect ratio would be UNSOURCED. du Pasquier gives no density data in this file (the SI may).
3. Loop length as an input. Our builder sets loop length through CPI/WPI and the unit-cell geometry; the papers give loop length (Singal measured, du Pasquier estimated). A rebuild would have to choose CPI/WPI so that the built loop length matches, which is an extra step and still needs the CPI/WPI ratio.
4. Plied and pearl yarns. The simulator models one single yarn; both papers use plied yarns (2-ply cotton; pearl cotton 3/2). Bending stiffness differs: Singal measured B = 70.8 mN mm^2 for their yarn, which could be compared with the project's EI only after the yarn is identified.
5. Break. No paper tests to fabric or yarn break in a reported number (Singal stops at 30 N; du Pasquier at 30 % biaxial or 100 % uniaxial; the du Pasquier yarn break is a graph). They can check the low-strain stiffness and the Poisson's ratio, not the force at break.
6. Gauge and grips. Singal measures the longitudinal strain between the clamps and the transverse strain at the waist, whereas stretch_test uses markers at 1/4 and 3/4 of the gauge; a comparison has to use the same marker definition. The cotton sample size in mm and the clamp distance are NOT FOUND.
7. Not auxetic. All four plain patterns have positive Poisson's ratios (cotton, Singal: 0.17 to 0.56). They test whether the simulator gives the right sign and size of nu for ordinary knits; they do not test auxetic behaviour.

Most usable single benchmark: Singal cotton stockinette, uniaxial, course and wale, Y_x 0.122 and Y_y 0.545 N/mm, nu_yx 0.420 and nu_xy 0.412, loop length 12.28 mm (p. 25, 43), provided K accepts an UNSOURCED yarn count and CPI/WPI split for the rebuild.
