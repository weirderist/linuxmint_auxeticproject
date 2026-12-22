# Design and Development of Three-Dimensional Auxetic Knitted Fabrics: an open-source yarn-level simulation of weft-knitted cotton

Final-year project, PSG Polytechnic. Owner: K. Software only (no laboratory work). Open-source tools only.

**Status of this document: FIRST DRAFT, 20 December 2026.** Sections 1 to 5 and 7 are written in full. Section 6 (biaxial and overall-auxeticity results) is a placeholder: it is filled after the cache jersey run `bx-tension-jersey-24b` has been judged (session 9). Section 8 lists only the sources cited in the text. Figures are marked `[FIGURE n]` and are not yet inserted.

**How numbers are labelled in this report.** Nothing in this project is a laboratory measurement. Every Poisson's ratio and force below is a **model result**: a value computed by the project's simulation and by a defined measuring script applied to it. Where the project's own notes say "measured", this report says "model result". Three further labels are used.
- **Small test**: one run on a 12 x 12 stitch specimen (or one 24 x 24 specimen), without repeats. Almost every uniaxial cell in section 5 is a small test.
- **Not validated**: no published value exists to compare with, or the comparison is of a different material or protocol.
- **UNSOURCED**: a number chosen by the project (a numerical device, a screening threshold or a judgement) for which no paper, standard or measurement was found.

---

## 1. Introduction and aim

### 1.1 Problem

A weft-knitted fabric is built from loops of yarn drawn through earlier loops. The loops of one row form a **course**; the loops of one column, one above another, form a **wale**. Its stretch behaviour depends on the order in which the loops are formed (the pattern) as well as on the yarn. This report concerns the **Poisson's ratio** (NPR when negative) of such fabrics. For a pull along one axis, the Poisson's ratio ν is the negative of the ratio of the transverse strain to the longitudinal strain, ν = −ε_trans / ε_long. Most materials narrow when stretched (ν > 0). A fabric with ν < 0 widens when stretched and is called **auxetic**. For strongly nonlinear materials such as knits, ν is not a constant. It changes with strain, and its value depends on how the strains are defined (Smith, Wootton and Evans 1999), so every ν in this report is quoted with its protocol.

Published auxetic weft knits use knit and purl stitches arranged in folded patterns, for example the Miura-ori knit/purl zigzag of Liu et al. (2010) and the rectangle and stripe patterns of Hu et al. (2011). These are mostly measured on wool or on specialist yarns. A designer who wants the behaviour of a given cotton fabric, in a given pattern, count and density, has no open tool that predicts it from the stitch matrix.

### 1.2 Aim

The aim is an open-source simulator that, for the inputs a judge or designer would give, produces a yarn-level prediction of the fabric. The inputs are:
1. the **stitch matrix**: a grid in which 1 = knit stitch and 2 = purl stitch (one entry per loop; rows are courses);
2. the **yarn count** (here English cotton count Ne; Ne 10 = 59.05 tex, where tex is the mass in grams of 1000 m of yarn);
3. the **TPI** (turns per inch: the twist of the yarn);
4. the **CPI** (courses per inch) and
5. the **WPI** (wales per inch) of the as-knitted fabric.

For these inputs the simulator must give the most accurate possible:
1. **Simulated yarn mesh**: the relaxed three-dimensional geometry of every yarn of the fabric.
2. **Yarn-length-change colouring** on that mesh: the change of the yarn length belonging to each loop, caused by yarn sliding from loop to loop. It is followed in **material coordinates**, that is, each yarn point is identified by its position in the as-knitted flat build.
3. **Strain colouring** on the mesh: the per-stitch fabric strain, with the yarn axial strain as a second view.
4. **Strain and Poisson's-ratio graphs** from zero force to the first yarn break, for a uniaxial pull of a bar-gripped specimen, and also the **biaxial NPR** (a two-phase work-versus-NPR graph and the **overall auxeticity**, section 3.4).
5. The **force at break** for each count, CPI and WPI configuration.

Out of scope, by decision of K: plasticity, unloading, damage, shell-only work, periodic-tile work, and stitch types other than knit and purl (no tucks or misses). The model is not a manufacturing-process model: it does not simulate the knitting machine.

### 1.3 What is new, and what is not claimed

Three elements are the project's own combination of existing pieces. They are stated here once so that the evidence in later sections can be read against them.
1. **The pipeline** (section 3.2): a thin-shell guide for the fold of the fabric is used to point a yarn-level model, which is then relaxed by its own energy. The shell is part of the method, but no data for a specific fabric, taken from a paper, is used to seed it ("unseeded").
2. **K's curl thesis** (section 2.4): every knit/purl pattern of one setting consists of the same loops, which curl; removing the curl leaves a locked phase that is common to the setting.
3. **The overall-auxeticity measure** (section 3.4): the work-weighted mean of the tangent Poisson's ratio up to the first yarn break. No published source for this combination was found in two web searches. This is reported as "no published source found", not as "proven novel".

### 1.4 Layout of the report

Section 2 gives the background and K's thesis. Section 3 gives the method. Section 4 describes the published benchmarks. Section 5 gives the uniaxial results. Section 6 (placeholder) will give the biaxial results. Section 7 lists the limitations. Section 8 lists the references.

---

## 2. Background

### 2.1 Weft knitting, knit and purl

In weft knitting a new loop is intermeshed through the head of an old loop. The new loop passes either over or under the head, which "will show a face loop stitch on one side and a reverse loop stitch on the other side" (Spencer 2001, sec. 5.10 to 5.12, p. 43). A plain (single jersey) fabric has face loops on one side and reverse loops on the other. A purl stitch is a loop whose face shows on the other side. A structure that contains both face and reverse loops in the same wale is called a purl structure (Spencer 2001, sec. 7.5, p. 76). In this report **knit** is the stitch coded 1 and **purl** the stitch coded 2. A **setting** means the set of yarn count, TPI, CPI, WPI and yarn stiffness.

Standard patterns used here, each given as a repeat of the stitch matrix, are: **jersey** (all knit), **1 x 1 rib** (knit and purl alternate along the course), **garter** (knit and purl alternate along the wale, one course each), **seed** (knit and purl alternate along both axes) and a **random** matrix. Two benchmark patterns are also used. The **Anas zigzag** is the knit/purl structure of Anas et al. (2022), decoded from their Fig. 1b to a 12 x 12 unit cell, with the band repeat assumed (UNSOURCED, the figure shows one band pair). The **Liu C12-W12** is the structure of Liu et al. (2010), decoded from their Fig. 2 and Table 1 to a 24 x 24 unit cell.

A cut piece of fabric does not lie flat. The cut edges of plain fabric unrove (ravel) unless they are secured, and the piece curls to the face at top and bottom and to the back at the sides (Spencer 2001, pp. 60 to 62). Measured curl of dry-relaxed cotton jerseys reaches 2.3 to 5.7 cm at the top and bottom and 7.2 to 14.8 cm at the sides, for pieces of 55 to 114 courses and 93 to 193 wales (Ucar 2000, Part 2). Fabric dimensions change after leaving the machine by loop shape, not by loop length (Spencer 2001, p. 279), and dry relaxation ends in a friction-restrained state (Spencer 2001, pp. 279 to 280). During knitting the loops carry about 15 to 25 gf per needle from the take-down (Spencer 2001, sec. 22.4, pp. 279 to 280). A real selvedge (side edge) is formed by the same yarn rising to the next course (Spencer 2001, sec. 5.17, p. 45).

### 2.2 Poisson's ratio of knits, and auxetic knits

For plain weft knit the positive ν comes from the yarn network. At conserved yarn length per stitch a geometric ν of 0.46 results (Poincloux, Adda-Bedia and Lechenault 2018, p. 4). The cotton jersey of Singal et al. (2024) has ν of 0.420 (pull along the courses) and 0.412 (pull along the wales), Supp. Table 12, p. 43.

Auxetic weft knits reported in the literature all rely on knit/purl patterns that fold. Liu et al. (2010) report a measured ν of −0.50 at strain 0.33, falling in magnitude to −0.27 at 2.33, for their wool C12-W12 fabric tested along the courses, which they say is the only direction in which it is auxetic (p. 860; Fig. 6, values extracted from the PDF graphics). Hu et al. (2011) report, for rectangle blocks of face and reverse loops tested along the courses, a minimum of about −0.13 at about 120 % strain (read off a graph; an estimate). Anas et al. (2022) report −0.20 at 10 % extension for a cotton zigzag (Fig. 14, digitised from a graph). Mahadevan et al. (2026, arXiv:2607.07713, p. 7) report minima of −0.2 to −0.7 at an applied strain of 0.1 to 0.2 for rib/garter checkerboards of elastomeric yarn. The planar Miura-ori model of Schenk and Guest (2013) gives a negative in-plane ν for a folded sheet. Luan et al. (2023, p. 2) state that the NPR of weft-knit auxetics arises from the organised curling of face and back loops. Rigid-unit geometry predicts an auxetic effect that grows with strain, while measured knits show the opposite trend (Hu et al. 2011, pp. 7 to 10), so loop deformation and slip matter.

### 2.3 Where this work sits among models

Yarn-level simulation of knits has a long line: Kaldor, James and Marschner (2008) simulate knitted cloth at yarn level; Cirio, Lopez-Moreno and Otaduy (2015) use persistent contacts; Sperl, Narain and Wojtan (2021) and Sperl et al. (2022) deform yarn patterns and estimate model parameters from production fabrics; Ding et al. (2023) relax a hierarchical yarn representation before loading; Crassous, Poincloux and Steinberger (2024) show that a jersey of nylon thread has a continuum of rest states bounded by friction. The thin-shell model of Niu, Dion and Kamien (2025) represents knit/purl fold as a sheet with a flat rest metric and a natural curvature per stitch. Wadekar et al. (2020) give the geometric yarn-level model used here to build the first (baseline) yarn mesh.

The project differs from these in its goal: a single pipeline from a judge's stitch matrix and yarn inputs to a relaxed yarn mesh, a pull to the first break and a force-based biaxial NPR, for any knit/purl matrix. It runs only on open-source software and on free batch compute (section 3.6).

### 2.4 K's curl thesis

The statement below is K's thesis, taken as proven by K. It is stated here with its argument, as docs/THESIS.md requires. The report does not argue against it.

1. **Scope.** Only knits and purls are used, with no tucks or misses.
2. **A purl is a knit loop seen from the back** (Spencer 2001, sec. 5.10 to 5.12, p. 43; sec. 7.5, p. 76). So every knit/purl pattern of one setting is the same set of loops, with the same yarn per loop and the same interlooping. Only the side each loop faces differs.
3. **Every loop curls.** In single jersey all curls point the same way, so the curl shows only at the free edges, as **edge roll**. In a knit/purl pattern (rib, garter, seed, Anas zigzag, Liu) the curls alternate, so they show throughout the fabric as **folds**. The folds are the curl.
4. **Remove the curl and every pattern of a setting is the same fabric.** After unfolding, the fabric is in a **locked** phase (the loops are fully drawn, the yarn carries the load, and the force rises steeply), and this phase is common to the setting.
5. **All fabrics that curl are auxetic in their first phase**, including jersey and rib. Removing edge curl and folds opens the fabric in both directions, so every fabric has a small auxetic phase.
6. **Why this is, according to K, novel.** Standard tests remove the curl before measuring. Examples recorded in the project: the specimens of arXiv:2607.07713 are tested sandwiched between acrylic plates; Tiritoglu, Tezel and Kavusturan (2021) treat curl in the tester as a source of error that undermines the Poisson's-ratio measurement; Singal et al. (2024, SI p. 17) discard the first loading run. So the published Poisson's ratios leave out the curl phase. Two web searches found no source that weights the curl phase by work. This is reported as "no published source found".

Two consequences adopted for the method. (i) A jersey's edge roll is its unfolding phase, not an artefact. (ii) One large cached jersey per setting supplies the locked phase of every pattern of that setting, so a new run is needed only for a new setting (section 3.5).

**Caveats stated with the thesis** (docs/THESIS.md section 6). (a) A jersey's edge curl lives at the free edges, so its share of the overall result falls as the piece grows (perimeter over area). The specimen size must be given with every number. (b) The sensitivity of the jersey result to probe size and clip depth must be reported (section 7). (c) The statement that a pattern's loops unfold at the same force per loop as the jersey's is part of the thesis. It has not been measured.

---

## 3. Method

### 3.1 Inputs and defaults

All defaults are listed with their sources in docs/PARAMETER_TABLE.md. Those that carry the results of this report are repeated here. The production yarn is a single (not plied) ring-spun cotton yarn of count Ne 10 unless the judge states otherwise. Twist is given as the twist multiplier α_e = TPI / √Ne; the default 3.2 gives TPI 10.12 at Ne 10. The default CPI and WPI (22 and 16) are the simulation values of the project's own first test pattern; the real sample's values are not recorded (UNSOURCED).

| Quantity | Value used | Source and remark |
|---|---|---|
| Twist multiplier | 3.2 (TPI 10.12 at Ne 10) | Assefa and Govindan (2024), Table 1, p. 65: knitting ring yarns α_e 3.2 to 4.4. The lowest knitting twist is used when the judge gives no TPI. |
| Fibre density | 1520 kg/m³ | Cotton density used with Neckář's law as taught by Das (NPTEL, lecture 7). |
| Free yarn radius | 0.182 mm at Ne 10 (packing density 0.373) | Neckář's packing law, μ^2.5 / (1 − (μ/μ_m)³)³ = Q Z² √T with Q = 9.61e-8 m² tex^-1/2 (carded cotton ring yarn), μ_m = 0.8, as taught in Das (NPTEL, lecture 7; Neckář and Das 2018). Z is twist per metre and T is tex. The value 0.182 mm is checked against the law in this report: radius = ½ √(4T / (π μ ρ)). Tyagi et al. (2010) measured 0.40 to 0.42 packing where the law gives 0.465 to 0.49 (their diameters include hairs), so the law may over-estimate the packing. |
| Contact (compression) law | soft contact up to the free radius, then Neckář's compression law, p proportional to μ³ / (1 − (μ/μ_m)³)³, stiffening to packing 0.8; stiff core at the radius where μ_m is reached, √(μ0/0.8) R, about 0.68 R at Ne 10 | Neckář and Das (2018) via Das (NPTEL). Soft-layer stiffness E_c = 0.78 N/mm²: El Messiry and Eltahan (2023), Table 4, 50 tex cotton ring yarns. The assumption that a pressed yarn keeps its width while it flattens is UNSOURCED. Penalty stiffness k_c = 30 EA/R is a numerical device (UNSOURCED). |
| Section radius for stiffness | Peirce radius, d = 1/(28 √Ne) inch (0.143 mm radius at Ne 10, computed here) | Peirce (1937). Stiffness is computed on Peirce's section, contact and geometry on Neckář's radius: an assumption of the project. |
| Yarn breaking load (tenacity) | 13.5 cN/tex, so 7.97 N at Ne 10 (59.05 tex) | IS 13683:2006, Table 1, p. 2: carded single yarn of 59 tex or coarser, tenacity minimum 13.5 cN/tex. Corroborated by Behera et al. (2001) (14.51 cN/tex, 21.6 tex cotton ring yarn) and by Uster Application Report SE 586, p. 17 (tenacity nearly independent of count). It is a standard's **minimum**, so the model yarn may be weaker than a real yarn that exceeds the minimum. The twist factor for strength follows Assefa and Govindan (2024), Table 1; for counts outside Ne 5 to 140 (Uster SE 586, Fig. 1) the value is EXTRAPOLATED; the floor 0.05 on the twist factor is UNSOURCED. |
| Breaking strain of a yarn segment | 7 % | Xiong et al. (2026), Fig. 7a, yarn of 36.9 tex, read off the graph (about ±0.002) and extrapolated to Ne 10. Check: Nagarajan and Ramachandran (2018), Table 6, p. 400: 6.25 % for carded ring Ne 10 at a 500 mm gauge. Assefa and Govindan (2024), Table 1, give 4.0 to 4.8 % for a 16 tex yarn (50 cm gauge), and IS 13683:2006 prints a maximum of 5.2 %. The project uses 7 % because a 50 mm gauge is nearer the length of yarn pieces in a fabric. See section 7. |
| Axial modulus E | 1762 MPa | Derived: breaking load / (Peirce section × breaking strain) = 7.97 N / (0.0646 mm² × 0.07). It assumes a straight load-elongation line to the break (secant modulus). Before 18 December 2026 the model used 1122.5 MPa (breaking load 5.08 N from Nagarajan and Ramachandran 2018 scaled by an Assefa twist ratio), and runs relaxed with it keep that value on resume. |
| Bending stiffness EI | EI = (500 MPa × 0.06) π R_p⁴ / 4 on Peirce's radius R_p, frozen; the share of the solid rod is 0.0170 at E 1762 MPa | Fabric-level target from Assefa and Govindan (2024), KES-FB2 bending of a 16 tex jersey, through a virtual KES test; assumes EI scales with tex² (UNSOURCED scaling to Ne 10); bounded above by Ucar (2000), Part 1, p. 113 and Alshukur and Macintyre (2020), p. 45. |
| Yarn-yarn friction | Coulomb μ = 0.5, smoothed over 0.01 R (UNSOURCED, numerical) | Xiong et al. (2026), pp. 9 to 10: fibre-fibre friction 0.5 fitted to ring-yarn tensile tests (error under 2 %). Use for yarn on yarn is an inference. Cotton yarns from fabrics: 0.36 to 0.52 (J. Nat. Fibers 2022, abstract only). Dynamic yarn-on-yarn friction of ring yarn is 0.18 (Ute 2016, pp. 60 to 61), a lower reference. |
| Rest shape of the yarn | straight (ref_scale 0) | The stress-free yarn is straight, as in Singal et al. (2024), Poincloux et al. (2018) and Tajiri et al. (2025). The library default of 0.4 (cotton relaxation, J. Text. Inst. 45(6), 1954, paper 27) is not used in production. The rest curvature is rotated with the local frame (corotation; principle: Bergou et al. 2008, sec. 4.1.1). |
| Twist | Not in the energy | A round yarn with free ends sheds its twist, so a twist term would add nothing (reasoning in `relax_solver.py`; the project's own argument). Real knit curl depends on twist direction (Hasani et al. 2014, pp. 1 and 4: Z-twist curls more than S-twist), which the model cannot show. |
| Edges during relaxation | selvedge **turn yarns** (the same yarn turns at the side) | Spencer (2001), sec. 5.17, p. 45; Kaldor et al. (2008), p. 3; Ding et al. (2023), p. 11. Without them, with a straight rest yarn, edge stitches slip out of tie-only sides (REPORT_NOTES 6.63, S6, 17 Dec). |
| Edges during pulls | cut sides (no turn yarns, `--no-turns`) | A tensile specimen is cut from fabric. An A/B test showed that the turn yarns held the sides and gave a spurious early first break (section 5.2). |

### 3.2 Pipeline: from judge inputs to a relaxed yarn mesh

```
judge inputs (matrix 1/2, Ne, TPI, CPI, WPI)
   -> default settings (section 3.1)
   -> baseline yarn mesh (flat build; Wadekar unit cells at CPI / WPI and the Neckar radius)
   -> shell guide (thin-shell fold of the same matrix, Niu et al.)
   -> staged yarn fold toward the shell (10 stages)
   -> final yarn-level relaxation (hold released) until the stall rule
```

**Baseline yarn mesh.** The flat fabric is built from the eight unit cells of Wadekar et al. (2020): Catmull-Rom splines for legs and heads, control points from their Table 1, and the cost function of their equations 2 to 9 with the weights of their Table 5. The inputs they need are the course spacing, the wale spacing and the yarn radius (here from CPI, WPI and Neckář). At CPI 22 and WPI 16 the course spacing is 25.4/22 = 1.155 mm and the wale spacing is 25.4/16 = 1.588 mm. Rest lengths follow the feeder tension (10 cN; a value from a code note on circular machines, with no paper behind it for cotton). A single yarn per course is used, joined at the sides by the selvedge turns.

**Shell guide.** The same stitch matrix is run as a thin elastic sheet (Niu, Dion and Kamien 2025; Niu et al. 2024): a Foppl-von Karman sheet with a flat rest metric and a natural curvature per stitch whose sign follows whether the stitch is a knit or a purl. The parameters are Niu's: sheet Poisson ratio 0.4, thickness h = 0.5 and curvature κ = 1 for a 1.4 x 1.2 stitch, scaled per stitch to the judge's CPI and WPI (docs/PARAMETER_TABLE.md, shell row). The value h = 0.5 is Niu's own fitted tuning value for knitted swatches, not a yarn property. The shell supplies a fold path: the sequence of its own growth equilibria as the curvature rises from 0 to 1.

**Staged yarn fold.** The yarn mesh is moved toward the shell in 10 stages (UNSOURCED number). At each stage: (a) rest lengths are recomputed from the strain of the shell's triangles, so that yarn flows along each course from tension sites to compression sites and every course keeps its total length; (b) the mean position of the yarn points in every stitch cell is weakly held toward the shell (hold 0.005 EA/R, UNSOURCED); (c) short relaxations are run with contact on; (d) a cell whose closest axis distance falls below 0.8 of the yarn diameter freezes its target at the last fraction at which it was clear (the fraction 0.8 is UNSOURCED). Every stage is guarded by the breaking strain of 7 % (Xiong et al. 2026). In some runs the guard stops the guide early (the shell guide of the 24 x 24 jersey stopped at a fold fraction of 0.20). The shell is a partial inspiration for the yarn mesh, not a constraint, and "unseeded" means no value for a specific fabric was taken from a paper.

**Final relaxation.** The shell hold is released and the yarn relaxes under its own energy, E = E_stretch + E_bend + E_contact + friction. E_stretch is Hookean in the axial strain, with a break at 7 % and a steep stiffening guard beyond it (`STRAIN_STIFF`, UNSOURCED). E_bend is the discrete-elastic-rod bending energy (Bergou et al. 2008). E_contact is the Neckář compression contact described above. Friction is Coulomb friction (section 3.1). The production solver is a projected Newton method (positive-semidefinite element Hessians and a line search; Teran et al. 2005; Li et al. 2020, Algorithm 1) with the corotated rest curvature blended in. The earlier solvers were L-BFGS and FIRE (Bitzek et al. 2006), which minimise the same energy.

**Convergence rule.** A relaxation is **converged** when the energy change per outer round is below 1e-6 (relative) for several rounds and the largest point move is below 0.01 R. This stall rule is the project's own (UNSOURCED, numerical). A run that reaches the 6000-round cap with the energy flat by the same rule is reported as **stalled**, and is accepted as relaxed.

**Relaxed states used in this report** (all on the Ne 10, CPI 22, WPI 16 setting except where noted). Surface A/L² is the relaxed surface area per stitch divided by the square of the yarn length per stitch, a dimensionless measure that removes the loop length (measured by `measure_relaxation.py`).

| Relaxed piece | Stitches | Outcome | Surface A/L² | Remark |
|---|---|---|---|---|
| jersey (t-jersey-12-pn) | 12 x 12 | converged, round 1357 | 0.0479 | rolled into a tube along the courses |
| jersey bar (t-jersey-12-bar-pn) | 12 x 12 | converged, round 451 | not recorded here | end columns held flat |
| jersey bar (t-jersey-24-bar-pn) | 24 x 24 | settled, round 1245 | 0.0496 | end columns held flat |
| jersey (t-jersey-24-pn) | 24 x 24 | stalled at the 6000-round cap | 0.0495 | plan/surface 0.43: rolled |
| 1 x 1 rib (t-rib-12-pn) | 12 x 12 | converged, round 611 | 0.0298 | flat |
| rib (t-rib-24-pn) | 24 x 24 | stalled at the cap | 0.0240 | flat; used for the size test |
| garter (t-garter-12-pn) | 12 x 12 | converged, round 2866 | 0.0407 | compressed along the wales |
| seed (t-seed-12-pn) | 12 x 12 | converged, round 3475 | 0.0441 | nearly flat |
| random (t-random-12) | 12 x 12 | converged | not recorded here | no benchmark |
| Liu C12-W12 (t-liu-24-pn-c) | 24 x 24 | converged, round 4488 | not recorded here | wool pattern, cotton project yarn |
| Anas zigzag, transposed (t-anas-24-w-pn-c) | 24 x 24 | near stall at the 6000-round cap, flagged | 0.0450 | Anas inputs; pleated along the courses (folded length 23 % of the as-knit length) |
| jersey at the Anas inputs (t-jersey-24-anasin-pn-c) | 24 x 24 | stalled, round 5290 | 0.0583 | Ne 36.91, TPI 18, CPI 34, WPI 19 |

**Check of the relaxed size against Singal et al. (2024).** The model's relaxed surface area per stitch of plain patterns (the surface is not reduced by roll; the plan area is smaller where a piece rolls) was compared with the caliper-measured plan areas of Singal's cotton samples (Supp. Tables 3, 5 and 6): A/L² of 0.0497 (jersey), 0.0272 (garter), 0.0274 (rib) and 0.0394 (seed), which is 0.55, 0.55 and 0.79 of jersey for garter, rib and seed. The model's ratios to its own jersey are: rib 0.62 and, in the 24 x 24 size test, 0.485 (target 0.55 ± 0.10; inside by the project's tolerance, which is a judgement and UNSOURCED); garter 0.85 (target 0.55; **outside**, the garter is compressed too little); seed 0.92 (target 0.79; outside by 0.03). Singal's other six yarns scatter around these ratios (garter 0.80 to 1.09, rib 0.53 to 0.79, seed 0.75 to 1.31 of jersey), so the relaxed size depends on the yarn. The model jersey, A/L² 0.0479 against Singal 0.0497, agrees. The model yarn (L/d about 18) is looser than Singal's pearl cotton 3/2 (L/d 9 to 13), a mismatch that is not corrected. [FIGURE 1: relaxed meshes of jersey, rib, garter, seed, random.]

**Deliverables from a relaxed state.** `scripts/tools/deliverables.py` writes, from a relaxed folder and its pull: the 3-D yarn mesh, the yarn-length-change field (`measure_migration.py`: built crossings are followed within half the median crossing spacing on both courses; this follows the sliding of yarn at crossings described by Poincloux et al. 2018, p. 4 to 5, and the redistribution of yarn between loops after Shiryaev, Neusius and Orlik 2018), the strain fields at every pull step, the nu and force graphs, and `break_force.csv`. The web UI shows them. The end-trim cut-off of 0.25 crossing spacings in one tracking mode is UNSOURCED. [FIGURE 2: yarn-length-change and strain colouring on one relaxed jersey and one rib.]

### 3.3 Uniaxial bar pull to the first yarn break

**Specimen.** Square specimens of 12 x 12 stitches are the default (about 19.05 mm across the wales and 13.85 mm along them at CPI 22 and WPI 16). Two 24 x 24 specimens are used for size tests. Singal et al. (2024, Methods, p. 16) used square cotton samples of about 31 to 32 stitches, clamped at opposite ends, and pulled to 30 N without breaking; the benchmark specimen is square, as ours. For the jersey course pulls the relaxation holds the end columns flat as knitted ("bar" relaxation, K's bar rule: the stiff straight bar of a tester, REPORT_NOTES 6.43), so that the waist forms against flat ends as in a real test.

**Grips.** Each grip holds the end 2 stitch lines at its end (wales for a course pull, courses for a wale pull) in all three directions. The depth of 2 is the production setting; the default of 1 is UNSOURCED, and the benchmark-like depths of 1.4 (Liu) and 4 (Anas) rows of 24 follow the specimens of those papers (Liu et al. 2010, p. 860; Anas et al. 2022). The far grip is translated. Each step is re-solved until the two grips pull equally (imbalance within 0.1 |F| + 0.02 N; UNSOURCED, numerical), at most 10 extra solves. Step sizes are 0.05 grip strain (0.02 for wale pulls) and 0.01 near a break (UNSOURCED, numerical). Before pulls begin, a rigid turn aligns the specimen (`--align`). Since 19 December (session 8) new pulls first level the clips to the mean height in equal stages and stop at resistance if any yarn exceeds half the breaking strain (3.5 %); only one cell in section 5 (random course) used this. All other cells were pulled with the clamps held as folded.

**First yarn break and force at break.** A yarn segment breaks when its strain reaches 7 %. The **first break** is the first such segment. The force at the first break is interpolated, in the largest yarn strain, to the breaking strain. The pull then runs on to the **tear** (the grip force falls below 5 % of the peak after the first break; the 5 % is UNSOURCED); the **peak force** is the highest force from the first break on. Forces are reported per unit width, N/cm of the nominal width (stitches across × 25.4 mm / CPI for a course pull, or / WPI for a wale pull), which is 13.85 mm for a course pull and 19.05 mm for a wale pull of 12 stitches. A strip test is quoted as N per 50 mm (ISO 13934-1).

**Jaw breaks.** A break within 5 % of the gauge length from a grip (UNSOURCED) is classed as a **jaw break**. A standard grab-test method discards a specimen that breaks at the edge of or in the jaws (ASTM D5034-21, known to the project only through a secondary summary; ISO 13934-1 text not read). The report therefore gives the first break and the first break inside the gauge (`break_sites.py`), and flags jaw tears.

**Three Poisson's-ratio protocols** are applied to every pull. All fit a straight line of transverse against longitudinal strain up to a force cap.
1. **Singal protocol.** Strains from the clamp-mark distance (along) and from the narrowest waist (across); ν is the slope of a linear fit to the cap of 30 N, as in Singal et al. (2024, SI pp. 19, 36 and 38). The cap is scaled by stitches across / 31 (UNSOURCED scaling). It starts from the relaxed, rolled specimen, so slack that is taken up at near zero force (for example the unrolling of a jersey) enters the fit.
2. **Preconditioned Singal protocol (the headline value).** The same strains, cap and fit, with both strains re-zeroed at the first loaded step (a tared force above 1 % of the cap; the 1 % is UNSOURCED). It is the cheap analogue of Singal's discarded first run (SI p. 17), which breaks apart "initial fiber connections and handling bias". The model cannot unload, so it cannot repeat the run.
3. **Centre-line protocol.** The width across the pull is measured between the centre lines of the second stitch line in from each side, averaged over the middle third along the pull; the axial strain is clamp to clamp; both are zeroed at the first loaded step; a linear fit up to the cap. It fails where the sides roll (for example jersey, where the second wales sit inside the rolled sides).

A course pull is compared with Singal's ν_yx, a wale pull with ν_xy (Singal SI p. 38; Sx is the pull along the rows, the courses). The acceptance band is **±0.15** around the benchmark value. The rationale for the width 0.15 is not recorded in the project files (UNSOURCED); it is far wider than Singal's own standard deviations of 0.003 to 0.02.

For the narrowing across the pull, a width split separates the part from the loop network from the part from the opening or closing of folds, 1 + ε_width = (1 + ε_network)(1 + ε_fold) (`width_split.py`, the project's own method). [FIGURE 3: width split for the jersey and the rib.]

### 3.4 Biaxial clip test with force probes, and overall auxeticity

**Why the strain ratio is not the NPR.** When all four sides are pulled outward, both strains are imposed and both are positive, so a strain ratio would call every fabric auxetic. What separates an auxetic fabric is the force: a non-auxetic fabric builds up a heavy load before it breaks; an auxetic fabric gives way and opens. The NPR of the biaxial test is therefore taken from forces. The strain ratios are logged but are not the NPR.

**Specimen and clips.** A 24 x 24 jersey is the reference piece, because a relaxed 12 x 12 jersey is a tube of 46 % of its built width and could not be tested (REPORT_NOTES, smoke tests 1 to 6). The perimeter is held by clips. Each clip grips the first 2 stitch pitches in from its side, in material coordinates, and the middle half of each stitch along the side, so that neighbouring clips are joined by free yarn (clip depth 2 and cover 0.5 are UNSOURCED numerical choices; real pin and clip rigs leave free fabric between grips). The clip moves outward in a direction that depends on its position: 0 degrees at the centre of a side, 45 degrees at the corners, linear in between (K's rule). The **start state is the flat, as-knitted piece** (`--biax-start built`): the edges are unrolled by hand and then clipped. This is necessary because the relaxed 24 x 24 jersey has edge rolls of about 10 mm that tear when clipped (every attempt that clipped the relaxed, rolled edge, the smoke tests 1 to 7 and `bx-probe-jersey-24`, tore yarns during levelling or at the first pull step).

**Equal-tension drive.** The test is driven at equal edge tension in x and y (load ratio 1:1), the way biaxial membrane tests are run at set warp and weft load ratios (MSAJ/M-02-1995, as described by Uhlemann, Stranghöner and Schmidt 2011). At each step the side moves are chosen from the latest probe stiffness so that the edge tensions (side force / side width, N/mm) are equal after the step, and the larger move is the step. An axis that has finished unfolding is stiff and barely moves at the low unfolding tension, so it waits; neither axis is stretched in its locked phase while the other is still unfolding. The earlier displacement-driven version moved every side by the same distance and so loaded one axis in its locked phase too early (K, 20 December).

**Force probes.** At every state, two tangent probes are applied. The sides being moved go out by ±h (h = 0.005 of the half size, UNSOURCED; sensitivity to 0.0025 is pending), while the held sides sit on rollers, free to slide along the probe axis. After relaxation the change of the normal force on every side is read. With σ = side force / side width and ε_a = 2h / L_a, the tangent stiffness matrix is Q_ab = ∂σ_b / ∂ε_a, and

- ν_xy = Q21 / Q22 and ν_yx = Q12 / Q11 (the reaction on the held sides: a jersey pulls harder on them, ν > 0; an auxetic goes slack on them, ν < 0);
- E_x and E_y, the uniaxial tangent moduli, and B, the equibiaxial modulus;
- ν_area = 1 − (E_x + E_y) / (2B). For an isotropic sheet B = E / (1 − ν), so ν_area = ν; an auxetic sheet with ν near −1 easily changes area (Reid et al. 2018).

These are the standard orthotropic plate constants of biaxial membrane testing (Uhlemann et al. 2011). The probes cost four extra solves per step. Friction anchors and rest curvatures are restored after each probe, so no history is carried.

**Overall auxeticity.** Let ν_t be the **tangent** NPR (the response to each extra bit of work), W the mechanical work done on the fabric and W_b the work at the first yarn break. The **overall auxeticity** is

  ν̄ = (1 / W_b) ∫₀^{W_b} ν_t dW.

Two companion measures are reported: the **auxetic work share**, the fraction of W_b spent while ν_t < 0, and the **auxetic strength**, (1 / W_b) ∫ min(ν_t, 0) dW. They are computed by `fold_poisson.auxeticity` (trapezoids; a repeated W value is a step; zero crossings are split linearly) and written to `two_phase.json` and `biaxial_summary.json`.

*Derivation (docs/THESIS.md section 4).* Any overall NPR is of the form ∫ν · weight / ∫weight. Weighting by strain gives the end-to-end secant, which is the textbook value. Weighting by work counts each phase by the energy the fabric absorbs, which is K's requirement. The integrand is the tangent, because a secant already averages its own history. At constant force dW = F ds, so ∫ν_t dW / W = −ε_y,end / ε_x,end = ν_secant: the textbook secant is the constant-force special case of this measure. The two differ only because the force is low while curls and folds open, and high once the loops lock. The pieces (tangent and secant, W = ∫F ds, the probe constants) are standard or sourced; the combination is ours.

*Calibration exception.* K allows the end point and the integrand of ν̄ to be fixed once, on the jersey reference against Singal's 0.42 ± 0.15. This is an exception to the project rule of never tuning a default to hit a benchmark, for this formula only. Rib, garter and seed are then **predictions**, checked against Singal Supp. Table 12 (garter 0.56, rib 0.21, seed 0.44, ± 0.15); the Anas zigzag is expected to be negative (Anas et al. 2022, Fig. 14, −0.20 at 10 %). A biaxial run of a non-jersey pattern is a demonstration figure, not a gate.

*Pre-registered criteria for the jersey* (fixed before the results): the force ν_xy is positive at every step; ν̄ lies within 0.42 ± 0.15; probe sizes 0.005 and 0.0025 differ by less than 0.05; the lag between the two axes locking is below 10 %.

### 3.5 Two-phase curve per pattern

By K's thesis, every pattern of one setting has its own unfolding phase and the same locked phase. The two-phase curve (`scripts/tools/two_phase.py`) combines the two.

**The Unfolding Test** (`scripts/tools/fold_poisson.py`) measures a pattern's unfolding purely from the relaxed geometry, without a pull. For each axis the unfolding strain is ε = (full length / folded length) − 1, computed over one pattern repeat (the smallest period of the stitch matrix: rib 2 x 1, garter 1 x 2, seed 2 x 2, jersey 1 x 1, Anas, Liu and random 12 x 12). The "folded" length is one chord per repeat; the "full" length is the path through every half-stitch sample, over the same span. Samples are yarn averages over one stitch by one course, which removes the loop's own three-dimensional shape (a synthetic check is exact). Secant ratios from folded to fully open are ν_x = −ε_y / ε_x (pull along the courses), ν_y = −ε_x / ε_y (pull along the wales) and a ratio for the area. A ratio is reported only when the pull-axis strain is at least 0.07, the noise floor, which is the largest unfolding strain found on plain jersey (a pattern with no knit/purl change has no fold). The test measures per repeat, so it does not depend on specimen size. It flags curl when a pattern repeats fewer than twice along an axis or repeat chords turn more than 20 degrees (UNSOURCED flag; it changes no value). By construction the fold-only ratios are zero, negative or undefined, since unfolding never shortens a line: a positive NPR can only come from the yarn network.

**The cached jersey.** For every setting one large jersey is measured once in the biaxial clip test (section 3.4) and cached under `data/jersey_biaxial/<setting key>/`. For Ne 10, TPI 10.12, CPI 22 and WPI 16 the setting key is `ne10_tpi10.12_cpi22_wpi16`; rib 24, garter, seed and random share this setting. The Anas inputs (Ne 36.91, TPI 18, CPI 34, WPI 19) form a second setting.

**Joining the phases.**
1. *The jersey's unfolding end* is the crossover from bending-dominated to stretching-dominated deformation (the J-shaped knit curve of Ding et al. 2023): the first step in which more than half of the external work is stored as yarn stretching energy, and the next two steps too. The switch is placed inside the step by mixing the two regimes. The 0.5 share is a definition (UNSOURCED).
2. *The locked state is common to the setting.* Every pattern is built on the same as-knit grid, so the locked state is placed in that frame (band lengths at the jersey's boundary divided by the same bands of the flat build, for x, y and area).
3. *A pattern's unfolding end* is (1 + ε) = λ × as-knit length / folded length, from its Unfolding Test. It is relative to the locked state, so a pattern longer than the locked state along one axis gets a positive NPR, which answers why rib and jersey were not positive in an earlier version.
4. *Unfolding work* is charged per axis: force per mm of clipped edge (the jersey's mean unfolding force over its as-knit perimeter, the same for the setting) × the pattern's own distance to the locked state. The force is the same for every pattern of the setting, which is K's thesis, not a measured result.
5. *The unfolding curve* takes the jersey's NPR shape over the work fraction, normalised and scaled to the pattern's end values.
6. *The join.* Finite strains are chained, (1 + ε_total) = (1 + ε_unfolding end) × L_jersey(s) / L_jersey(boundary), so the NPR curve is continuous at the join. Work is the unfolding work plus the jersey's work after its boundary, scaled by the ratio of perimeters and traverses. The force at break is the jersey's, scaled by the perimeter ratio. The same device of reusing one curve after a strain shift appears in Kawasaki and Ono (1968), who collapse knit tensile curves of different loop lengths onto one master curve (known to the project from an abstract only; the paper is not in SOURCES.md).

Assumptions that are UNSOURCED: the shape-fallback bounds (0.05; [−0.5, 1.5]), the 10 % axis-work difference that triggers a warning, and K's assumption that the locked phase is common, which is to be checked by one non-jersey biaxial run. At the unfolding phase the force is constant by K's statement, so the work-weighted tangent over it equals its end secant value exactly, whatever the curve's shape; the unfolding enters ν̄ as one block, ν_end × W_unf, and the locked phase contributes the jersey's tangents times their work steps.

### 3.6 Computing

All simulations ran on free batch compute (Kaggle): CPU sessions (five slots, a 12-hour cap per session) and, in sessions 6 to 8, GPU sessions (two NVIDIA T4, 30 hours per week) until the quota was used up. No simulation ran on the author's laptop. The code is Python with JAX (exact reverse-mode gradients, double precision), NumPy and SciPy; the web UI is FastAPI with three.js. No commercial solver is used. Typical costs, from the run logs: a converged 12 x 12 relaxation took 28 minutes (rib, 611 rounds at about 2.9 s per round on CPU) to about 2.4 hours (seed, 3475 rounds); 24 x 24 relaxations ran to the 6000-round cap in 12 hours or more; uniaxial pulls took a few hours (2.1 hours for the rib wale, 3.8 hours for the random course), while the 24 x 24 jersey and Liu course pulls reached the 12-hour cap unbroken. The tests directory holds the unit tests for the measuring scripts (for example `test_fold_poisson`, `test_two_phase`, `test_biaxial`); the model and its protocols were not validated against any laboratory test performed by the author.

---

## 4. Validation benchmarks

The benchmarks give the sign, the order of magnitude and the trend that the model should reproduce. None of them uses the project's yarn (Ne 10 cotton ring single) at the project's density, so exact agreement is not expected.

### 4.1 Singal et al. (2024), cotton knits

Singal et al. (2024, Nat. Commun. 15, 2622; arXiv:2302.13467) tested stockinette (jersey), garter, 1 x 1 rib and seed knits of 100 % cotton (pearl cotton 3/2, knitted on a Taitexma machine), about 31 to 32 stitches square (the project's files give both numbers; see section 7), clamped on two opposite ends with toothed clamps, pulled to 30 N after a discarded first run (SI pp. 16 to 17). Strains were tracked by clamp marks along the pull and by pins at the narrowest waist across it, with ν from a linear fit (SI pp. 19, 36, 38). The Poisson's ratios of the cotton samples (Supp. Table 12, p. 43) are:

| Pattern | Pull along the courses (ν_yx) | Pull along the wales (ν_xy) | Acceptance band (±0.15), course / wale |
|---|---|---|---|
| jersey (stockinette) | 0.420 ± 0.003 | 0.412 ± 0.020 | 0.270 to 0.570 / 0.262 to 0.562 |
| garter | 0.561 | 0.177 | 0.411 to 0.711 / 0.027 to 0.327 |
| 1 x 1 rib | 0.205 | 0.289 | 0.055 to 0.355 / 0.139 to 0.439 |
| seed | 0.435 | 0.165 | 0.285 to 0.585 / 0.015 to 0.315 |

All eight values were read from the PDF page (REPORT_NOTES 6.63, S6, 18 December 08:30); standard deviations are recorded in the project files only for jersey. The same source gives the **relaxed size** (Supp. Tables 3, 5 and 6; section 3.2). Singal et al. did not pull to break, so they give no force at break; strength has no benchmark in this report (section 4.5).

### 4.2 Anas et al. (2022), cotton zigzag

Anas et al. (2022, Adv. Mater. Sci. Eng. 2022, 1896634) knitted 16 tex spun cotton (TPI 18, Table 5) on a 14-gauge machine in knit/purl zigzag and line structures and tested 100 x 100 mm effective areas along the courses in 10 mm steps. Their relaxed counts (Table 6) were CPI 34 and WPI 19 for the zigzag, stitch length 0.38 cm. The course NPR of the cotton zigzag (Fig. 14, digitised from the graph, an estimate) is −0.20 at 10 %, −0.15 at 20 %, −0.08 at 30 %, 0 at 40 % and +0.19 at 100 % extension; for the line structure (Fig. 18) it is −0.25 at 10 %. The model inputs are Ne 36.91, TPI 18, CPI 34, WPI 19 and the stitch matrix decoded from Anas Fig. 1b. K's rule, recorded on 19 December, is that the Miura (zigzag) axis lies along the wales; all earlier Anas model results used the matrix rotated by 90 degrees and are void.

### 4.3 Liu et al. (2010), wool Miura-ori knit

Liu et al. (2010) tested 170 x 150 mm specimens (gauge length 150 mm, five marker pairs near the centre) of wool 2/28 Nm on a 14-gauge Stoll machine, along the courses only, "since the fabric only exhibited NPR in this direction" (p. 860). For C12-W12 they report ν of −0.50 at strain 0.33, falling in magnitude to −0.27 at 2.33 and −0.25 at 2.67 (Fig. 6, extracted from the PDF vector graphics). Their rigid-Miura formula (eq. 5) gives a more negative ν than measured. The project's pattern is Liu's 24 x 24 unit cell knitted with the project's cotton yarn, since Liu gives no CPI or WPI; it is a comparable example, so only sign and trend are compared.

### 4.4 Other published values used for context

Poincloux et al. (2018): geometric ν of a plain knit 0.46 (p. 4). Hu et al. (2011): rectangle blocks, about −0.13 at about 120 % strain (graph, estimate). Mahadevan et al. (2026, arXiv:2607.07713): checkerboards of elastomeric yarn, −0.2 to −0.7 at an applied strain of 0.1 to 0.2 (not a cotton benchmark). Jovanović, Penava and Vrljičak (2023): for plain jersey of 20 tex ring-spun cotton, 140 g/m², 50 x 350 mm strips with a 200 mm gauge, a break force of 137 N at 155 % in the course (transverse) direction and 190 N at 82 % in the other direction. The yarn and density are not the project's.

Two sources were added on 22 December 2026 as independent checks and were not used in building the model. Sitotaw (2017, Tables 5 and 6, p. 3) pulled 100 % cotton jersey and 1 x 1 rib to rupture in both directions; the yarn is finer (Ne 28) and the strip width is not stated, so only the ratios between fabrics and directions are compared. Chang et al. (2026, sec. 4) machine-knitted random knit and purl patterns and report that the relaxed pattern becomes wider than it is high whatever its randomness; their fabrics were wetted and dried taut, so the comparison is qualitative.

### 4.5 What the benchmarks can and cannot show

- The specimens differ in size: 12 x 12 stitches here against 31 to 32 square (Singal), and 24 x 24 stitches here (about 18 x 24 mm at the Anas inputs) against 100 x 100 mm (Anas). Edge curl in particular depends on size (section 2.4, caveat a).
- The yarns differ: Singal's pearl cotton is a plied yarn, Liu's is wool.
- The deformation differs: Singal's samples are loaded to 30 N and the first run is discarded; the model pulls to break. The preconditioned protocol (section 3.3) is an approximation to Singal's procedure.
- Strength has no benchmark. The order of magnitude can be compared with Jovanović et al. (2023) only.

---

## 5. Uniaxial results

All rows are single model runs. The uniaxial results are **small tests**: 12 x 12 stitches (one cell at 24 x 24), one relaxation and one pull per cell, no repeats, with specimens smaller than Singal's.

### 5.1 Poisson's ratio of the uniaxial pulls

Production pulls use cut sides (no selvedge turn yarns, label **-nt**), as from 19 December. Rows without -nt were pulled with turn yarns before that decision, and are marked "turns". The verdict is read from the **preconditioned** value against Singal's value ± 0.15 (section 3.3). Where the three protocols disagree about the verdict, this is shown in the last column. The columns are ν by the Singal protocol (rolled start), by the preconditioned protocol (headline) and by the centre-line protocol.

| Cell (pattern, direction, specimen) | Selvedge | ν Singal | ν preconditioned | ν centre-line | Benchmark | Verdict | Protocol notes |
|---|---|---|---|---|---|---|---|
| jersey, course, 12 x 12, bar | -nt | 0.041 | −0.024 | −0.116 | Singal 0.420 | OUT | rolled middle: the first load comes only at grip strain 2.27 |
| jersey, course, 24 x 24, bar | turns | 0.076 | 0.403 | 0.546 | Singal 0.420 | IN | Singal protocol 0.076 OUT (counts 291 % of unrolling slack); centre-line at the upper edge of the band |
| jersey, wale, 12 x 12 | -nt | 0.413 | 0.437 | 0.749 | Singal 0.412 | IN | centre-line above the band, unreliable (rolled sides) |
| garter, course, 12 x 12 | -nt | 0.277 | 0.355 | 0.356 | Singal 0.561 | OUT | 0.056 below the band; with turns 0.332 |
| garter, wale, 12 x 12 | -nt | 0.030 | 0.133 | 0.352 | Singal 0.177 | IN | Singal protocol at the lower edge; centre-line above the band |
| 1 x 1 rib, course, 12 x 12 | turns | 0.028 | 0.031 | −0.001 | Singal 0.205 | OUT | 474 % unfolding before the first break |
| 1 x 1 rib, wale, 12 x 12 | -nt | 0.353 | 0.368 | 0.321 | Singal 0.289 | IN | with turns 0.129 (OUT) |
| seed, course, 12 x 12 | turns | 0.201 | 0.341 | 0.420 | Singal 0.435 | IN | Singal protocol 0.201 OUT (counts 63 % grip-strain slack) |
| seed, wale, 12 x 12 | -nt | 0.236 | 0.255 | 0.313 | Singal 0.165 | IN | centre-line at the upper edge |
| random, course, 12 x 12 | -nt | 0.163 | 0.507 | 0.488 | none | not validated | |
| random, wale, 12 x 12 | turns | 0.127 | 0.144 | 0.138 | none | not validated | |
| Liu C12-W12, course, 24 x 24 | turns | 0.001 | 0.443 | 0.510 | Liu −0.50 at 33 % | OUT | positive in every protocol; no break at grip strain 12.35 |

Sources: docs/BREAK_FORCE.md (Singal-protocol and preconditioned columns), and REPORT_NOTES 6.63 (S7 and S8 entries) for the centre-line values. The Singal band for each row is in section 4.1.

**Reading.** Of the nine cells that have a Singal value, six are inside the band on the preconditioned value (jersey course at 24 x 24, jersey wale, garter wale, rib wale, seed course, seed wale) and three are outside (jersey course at 12 x 12, garter course, rib course); the Liu cell is outside against a different material. Because each cell is one small run with a specimen smaller than Singal's, this should be read as: the model's ν lies within ±0.15 of Singal's value in 6 of the 9 cells, and the model is **not validated** more closely than that. The verdict of four cells depends on the protocol (jersey course 24: Singal protocol OUT; garter wale: centre-line OUT; seed course: Singal protocol OUT; jersey wale: centre-line OUT, but that protocol is unreliable where the sides roll).

### 5.2 Effect of the selvedge turn yarns (A/B)

The same relaxed piece was pulled with and without the selvedge turn yarns. The numbers are Singal-protocol ν (the column available for every pair).

| Cell | ν with turns | ν without turns (-nt) |
|---|---|---|
| jersey, wale | 0.372 | 0.413 |
| 1 x 1 rib, wale | 0.129 | 0.353 |
| seed, wale | 0.151 | 0.236 |
| garter, course | 0.262 | 0.277 |
| garter, wale | 0.103 | 0.030 |
| random, course | 0.179 | 0.163 |

The turns hold the sides open during a wale pull, so cut sides move rib wale and seed wale toward Singal's value; the garter wale moves the other way. The turn yarn goes taut at about 57 % edge strain along the wales and caused the early, spurious first break of the jersey wale with turns (3.8 N). Strength is unchanged for jersey wale (peak 81.3 N with turns, 79.8 N without, −2 %).

### 5.3 Force at break

Forces are per unit nominal width (section 3.3). "Share of ideal" is computed here, not taken from the project's files: the ideal is every load-bearing yarn at its break load (7.97 N) at the same time, 12 yarns in a course pull (one per course) and 24 in a wale pull (two legs per wale), that is 95.6 N and 191.3 N for the 12 x 12 specimen. It is a screening ratio only. The in-gauge value is interpolated to the 7 % strain before the cut, so it can exceed the post-cut peak (random course).

| Cell | Specimen width (mm) | First break (N) | N/cm | Break site | First break in the gauge (N/cm) | Peak (N/cm) | Grip strain at first break | Share of ideal |
|---|---|---|---|---|---|---|---|---|
| jersey, course, bar, -nt | 13.85 | 67.3 | 48.6 | edge course next to a jaw | 48.6 | 58.8 | 5.65 | 0.70 |
| jersey, wale, -nt | 19.05 | 79.8 | 41.9 | in the gauge | 41.9 | 41.9 | 0.68 | 0.42 |
| garter, course, -nt | 13.85 | 26.0 | 18.8 | at a jaw | 18.4 | 28.8 | 1.75 | 0.27 |
| garter, wale, -nt | 19.05 | 54.9 | 28.8 | in the gauge | 28.8 | 28.8 | 1.57 | 0.29 |
| 1 x 1 rib, wale, -nt | 19.05 | 63.6 | 33.4 | jaw tear (24 of 41 broken segments in the jaw zone) | 33.4 | 33.4 | 0.95 | 0.33 |
| seed, wale, -nt | 19.05 | 52.3 | 27.5 | in the gauge | 27.5 | 27.5 | 1.23 | 0.27 |
| random, course, -nt | 13.85 | 22.4 | 16.2 | at the far jaw | 22.2 | 21.1 | 3.01 | 0.23 |
| 1 x 1 rib, course (turns) | 13.85 | 11.5 | 8.3 | end row, at a jaw | 23.5 | 39.1 | 3.77 | 0.12 |
| seed, course (turns) | 13.85 | 30.0 | 21.7 | in the gauge | 21.7 | 28.8 | 2.53 | 0.31 |
| random, wale (turns) | 19.05 | 73.1 | 38.4 | in the gauge | 38.4 | 39.6 | 1.00 | 0.38 |
| jersey, course, 24 x 24 (turns) | 27.71 | no break; 7.1 N at grip strain 6.95 | | | | | | |
| Liu, course, 24 x 24 (turns) | 27.71 | no break; 7.5 N at grip strain 12.35 | | | | | | |

Source: docs/BREAK_FORCE.md. Rows with turn yarns that have an -nt counterpart (jersey course and wale, garter course and wale, rib wale, seed wale, random course) are superseded by the -nt rows; older rows with a 5.08 N yarn are not used. The first in-gauge break of the rib course (23.5 N/cm) comes after jaw-zone breaks, so the force-extension path of that cell is not realistic (next section).

**Discussion of strength.** For a jersey wale pull the break force is 41.9 N/cm, which is 210 N per 50 mm, and for the course pull 48.6 N/cm, 243 N per 50 mm. A published jersey of a lighter yarn (20 tex, 140 g/m²) broke at 137 N per 50 mm in the transverse (course) direction and 190 N in the other direction (Jovanović et al. 2023), so the model is of the same order. This is **not a validation**: yarn, density and specimen differ, and the model specimens are 13.85 to 19.05 mm wide against 50 mm. The grip strain at the first break of the wale pull (68 %) is near the published 82 %, while the course pull of the 12-wide jersey breaks at a grip strain of 565 %, far beyond the published 155 %, because it includes 227 % of near-zero-force unrolling (section 5.4). In the seven -nt rows of the table, four first breaks are flagged at a jaw (jersey course, garter course, rib wale, random course); at session 7 the project counted five of eleven judged pulls with a jaw-zone first break. A jaw tear lowers the number: the in-gauge value is the better estimate, and where the two differ both are given. The model yarn strength is set at the standard's minimum (section 3.1), so the yarn may be weaker than a real one that exceeds the minimum; the sensitivity of the break force to the breaking strain and the tenacity was not tested.

### 5.4 Discussion of the cells outside the band

**Jersey course at 12 x 12 (rolled middle).** The relaxed 12 x 12 jersey rolls into a tube (relaxed plan width 46 % of the built width). The first load comes only at a grip strain of 2.27, at a force of 0.15 N: 227 % of take-up is the unrolling of the piece. The centre-line protocol follows the rolled sides and reads −0.116; the preconditioned value is −0.024. At 24 x 24 the same cell reads 0.403 (and 0.076 by the Singal protocol that counts 291 % of unrolling slack). The selvedge is not the cause (the pull with turns is as far out: preconditioned −0.005). Specimen size is the cause. Under K's thesis the roll is the jersey's unfolding phase, so the uniaxial protocols treat it only as slack and the biaxial and two-phase route (sections 3.4 and 3.5) is the instrument for it.

**1 x 1 rib, course pull.** The relaxed rib is flat, and its wale-wise ridges are closed (surface width 0.878 against 1.59 mm built at 24 x 24). In the course pull the rib unfolds far: the tape length rises by 473.7 % before the first break, while the plan width rises by 12.1 % and the fold ratio across goes from 1.00 to 0.97, fully open. ν is about zero (−0.001 to 0.031) against Singal's 0.205, outside the band. A 474 % extension before the first break is, in the project's judgement, far beyond a real 1 x 1 rib (no published rib breaking extension was compared), so the force-extension path is not regarded as realistic. The first break is at the end row, in the clamp zone. The Unfolding Test of the 24 x 24 rib gives an unfolding strain of 0.825 along the courses and below the floor along the wales: a one-axis corrugation, for which an unfolding ν near zero is expected (Schenk and Guest 2013), here −0.003. The relaxed rib/jersey area ratio at 24 x 24 is 0.485 against Singal 0.55 ± 0.10, so the folded size is acceptable while the unfolding under load is too free. The size-test course pull of the 24 x 24 rib (`pb-t-rib-24-course-nt`) was running at the time of writing; no result is available. (Hypothesis, not tested: the model's rib has no resistance from the closed ridges.)

**Garter, course pull.** ν is 0.355 against 0.561, 0.056 below the band; removing the turn yarns raised it by 0.02 only, so the selvedge is not the cause. The relaxed garter is compressed too little (area ratio to jersey 0.85 against Singal 0.55). It is possible, though not tested, that this under-compression is linked to the low course ν. A 24 x 24 garter size test was pre-registered (REPORT_NOTES, 19 December) but is not in the current job list and has no result.

**Liu C12-W12, course pull.** The pull does not reach the break in 12 hours (grip strain 12.35 with the yarn at 1.15 % of its 7 % limit), and ν is positive in every protocol (0.001 / 0.443 / 0.510 against −0.50 at 33 %). The relaxed Miura-ori is pleated along the courses and the pull pleats open and then draws yarn through; the width split at a grip strain of 10.75 is network −56.2 %, folds −16.7 %. In the model the second fold family of a Miura sheet does not form: the shell guide folds the zigzag one way only, and an energy test of the project found the one-way accordion to have lower energy than the two-way Miura (REPORT_NOTES 6.52, 6.56). No sourced boundary term exists that could tip it: Knittel et al. (2015) report that the fold drive of a knit/purl transition is zero at a diagonal angle (flat at 57 to 59 degrees of stitch-count angle, Section 3.1 of that paper). For Liu, the Unfolding Test and the two-phase method, not the uniaxial pull, is the measure from now on.

**Anas zigzag.** Earlier uniaxial verdicts for Anas are void (wrong orientation, section 4.2). The relaxed transposed 24 x 24 Anas has an Unfolding Test of ε_x 2.886 along the courses and ε_y 0.414 along the wales, with ν_x = −0.143 and ν_area = −0.065, a negative sign as in Anas Fig. 14, and with the curl flagged on both axes (the folded length per line is 3.66 mm against 16.05 mm as knitted, 23 %). The uniaxial course pull of this piece, `pb-t-anas-24-w-course-nt`, was running at the time of writing, and the Anas wale pull is ready but not run.

---

## 6. Biaxial and overall-auxeticity results (PLACEHOLDER)

To be filled after the cache jersey `bx-tension-jersey-24b` has been judged (session 9). At the time of writing five Kaggle CPU jobs were running: `bx-flat-jersey-24` (displacement-driven A/B), `bx-tension-jersey-24b` (equal-tension drive, the cache jersey of the Ne 10 setting; the first attempt, `bx-tension-jersey-24`, showed that the drive worked but cut eight yarn segments at the four corners and was stopped at step 1 by a tear-rule bug that has since been fixed), `bx-flat-jersey-24-anasin` (jersey at the Anas inputs), `pb-t-anas-24-w-course-nt` and `pb-t-rib-24-course-nt`.

### 6.1 The cache jersey

To fill: force ν_xy, ν_yx and ν_area against work (graph); the pre-registered checks of section 3.4 (ν_xy > 0 at every step; ν̄ within 0.42 ± 0.15; lag between the axes locking below 10 % in the equal-tension run against the displacement-driven A/B; probe 0.005 against 0.0025); the biaxial strain history, the work at the end of unfolding and at the first break, the number and place of the corner (clip) breaks and the interpretation of them as jaw breaks. If ν̄ is outside the band, the end point and integrand are calibrated once, as K allows, and recorded.

| Quantity | Value | Criterion | Status |
|---|---|---|---|
| force ν_xy at every step | to be filled | > 0 | to be filled |
| overall auxeticity ν̄ (jersey) | to be filled | 0.42 ± 0.15 | to be filled |
| probe size 0.005 against 0.0025 | to be filled | differ by < 0.05 | to be filled |
| axis-lock lag (tension run) | to be filled | < 10 % | to be filled |
| yarn breaks at the corners (clip breaks) | to be filled | reported | to be filled |

### 6.2 Two-phase NPR and overall auxeticity for every pattern

To fill, for every pattern of the setting Ne 10, TPI 10.12, CPI 22, WPI 16 (no new Kaggle run is needed): the Unfolding Test and `two_phase.py --cache <bx run>`.

| Pattern | Unfolding strain x / y | Overall auxeticity ν̄ | Auxetic work share | Prediction compared with Singal (course value, ± 0.15) | Status |
|---|---|---|---|---|---|
| jersey (calibration) | to be filled | to be filled | to be filled | 0.420 (calibration target) | to be filled |
| 1 x 1 rib (24 x 24) | to be filled | to be filled | to be filled | 0.205 | to be filled |
| garter | to be filled | to be filled | to be filled | 0.561 | to be filled |
| seed | to be filled | to be filled | to be filled | 0.435 | to be filled |
| random | to be filled | to be filled | to be filled | none (not validated) | to be filled |
| Anas zigzag, transposed (Anas inputs) | to be filled | to be filled | to be filled | negative expected (−0.20 at 10 %) | to be filled |

The prediction column uses the Singal course values, as recorded in docs/THESIS.md and CLAUDE.md. The biaxial ν̄ has no direction, while Singal's values for garter, rib and seed differ strongly between the course and the wale pull (section 4.1), so the choice of the compared value is open and must be stated with the result.

### 6.3 Geometric values already recorded (not force-based; Unfolding Test only)

These are model results from the Unfolding Test and are not NPRs from forces.

| Relaxed piece | Unfolding strain | ν from the Unfolding Test | Remark |
|---|---|---|---|
| rib 24 x 24 | x 0.825 (11 repeats); y 0.003 | ν_x −0.003; ν_area −0.007 | one-axis fold, so about zero |
| Anas zigzag 24 x 24, transposed | x 2.886; y 0.414; area 3.614 | ν_x −0.143; ν_area −0.065 | curl flagged on both axes |
| jersey 24 x 24 (t-jersey-24-pn) | x 0.055 (below the 0.07 floor); y 0.093 | ν_y −0.59 and ν_area −0.63 reported, but the curl flag is on | the roll along the courses is counted as a wale fold; the force-probe NPR is the arbiter |

[FIGURE 4: biaxial force-probe NPR against work for the cache jersey. FIGURE 5: two-phase curves, one per pattern, with ν̄ marked.]

---

## 7. Limitations

The first four are those the thesis requires to be stated (docs/THESIS.md section 6); the rest are from the project record.

1. **Specimen size and edge curl.** A jersey's edge curl lives at the free edges, so its share of the overall NPR falls as the piece grows, and the textbook value is the large-piece limit. All uniaxial cells are 12 x 12 stitches (one at 24 x 24) against about 31 to 32 in Singal's tests, and the reference jersey is 24 x 24. A 12 x 12 jersey rolls into a tube and cannot be clipped. The Unfolding Test measures per repeat and does not depend on size.
2. **Probe and clip sensitivity.** The probe size (0.005 of the half size), the clip depth (2 pitches) and cover (0.5) are UNSOURCED numerical choices. The sensitivity to probe size (0.0025) and clip depth has not been measured yet. The biaxial test starts from the flat as-knitted state with unrolled edges, because rolled edges tore when clipped; the start state is the model's choice, not a measured one.
3. **Equal force per loop is K's thesis, not a measured result.** The statement that a pattern's loops unfold at the same force per loop as the jersey's, and that all patterns of a setting share a locked phase, is used to build the two-phase curves. The only planned check is one non-jersey biaxial run, which is a demonstration, not a gate.
4. **The overall-auxeticity measure is calibrated once on jersey** (K's exception) and has no published counterpart. Garter, rib and seed are then predictions. The choice of which Singal value (course or wale) is the comparison for a direction-free biaxial ν̄ is open (section 6.2).
5. **Solver stalls.** The 24 x 24 relaxations (jersey, rib, Anas, Anas-input jersey) reached the 6000-round cap with energy changes near the stall tolerance (for the Anas 24, a late rearrangement of 0.0057 in energy was seen between rounds 5230 and 5730, so it is near, not strictly at, the stall rule; flagged). The stall rule, 1e-6 relative per round, is UNSOURCED. The shell guide stopped early in several production relaxations (for example at a fold fraction of 0.20 for the 24 x 24 jersey), so more of the folding was done by the final relaxation than by the guide.
6. **Jaw tears.** At session 7 five of the eleven judged pulls first broke in the jaw zone, and four of the seven -nt rows of section 5.3 are flagged at a jaw. ASTM D5034-21 (secondary summary) discards such breaks; here both the first break and the first in-gauge break are given. The jaw zone of 5 % of the gauge is UNSOURCED. A clean strength number for the jaw-break cells needs grips that do not concentrate load, which was not built. The 12-wide specimens are short for their width, so the clamp constraint reaches the whole gauge, the nu included; Singal's own test shares the jaw-edge concentration. The first-load threshold (1 % of the cap) and the 30 N cap scaling are UNSOURCED.
7. **Knit and purl only.** Tucks, misses and other loop types are outside the thesis and the model. Only single cotton ring-spun yarn is modelled; no plied, blended, elastomeric or textured yarn.
8. **Yarn model.** Hookean axial law with a break at 7 %; no twist torque; no unloading or creep (the status of yarn plasticity is given below); constant Coulomb friction; Peirce's section for stiffness with Neckář's radius for contact; the bending-stiffness count scaling (EI ∝ tex²) is assumed. The breaking strain (7 %) is above Assefa and Govindan's 4 to 4.8 % (16 tex, 500 mm gauge) and above IS 13683's printed maximum of 5.2 %; its effect on every break force was not tested. An axial yield strain of 0.01 (cotton fibre; secondary source) is in the fold default of the code; whether it was active in every production relaxation of this report was not checked for this draft.
9. **Twist direction.** The model cannot show the effect of Z or S twist on curl that Hasani et al. (2014) measured.
10. **Shell guide.** The shell guide uses Niu's values (not fitted to this project's results); for the Liu pattern the second fold family does not form (section 5.4), and Anas had to be re-oriented on K's instruction after the first results. A different guide would give different folded starting states for patterns with diagonal knit/purl boundaries.
11. **No strength benchmark.** Singal's samples were not pulled to break. Force at break compares only in order of magnitude with one published jersey of another yarn; the 12-stitch widths are far below the 50 mm of a strip test.
12. **Single runs.** Every cell is one relaxation and one pull. No repeat or random-start variation is reported for the results of section 5, so no scatter is available.
13. **Benchmark band and tolerances.** The acceptance band of ±0.15 and the area tolerance of ±0.10 are judgements of the project (UNSOURCED).
14. **Compute.** All simulations ran on free batch compute with a 12-hour cap per session, which limited the size of the specimens and left some pulls unbroken (jersey course 24, Liu).

---

## 8. References

Only sources cited above are listed, in the form recorded in SOURCES.md (author surnames; initials to be added). The project's full source list is SOURCES.md.

Alshukur, Macintyre (2020). Bending rigidity of yarns using beam method on a two-support configuration. *Indian Journal of Fibre and Textile Research* 45(1), 40-48.

Anas, Awais et al. (2022). Investigating the thermo-physiological comfort properties of weft-knitted smart structures having a negative Poisson's ratio. *Advances in Materials Science and Engineering* 2022, 1896634. doi:10.1155/2022/1896634.

Assefa, Govindan (2024). Effect of twist factor of yarn on sensorial comfort of single jersey knitted fabrics. *Indian Journal of Fibre and Textile Research* 49, 63-71. doi:10.56042/ijftr.v49i1.9540.

Behera, Sardana, Verma (2001). Studies on polypropylene-cotton spun yarns and their fabrics. *Indian Journal of Fibre and Textile Research* 26(3), 280-286.

Bergou, Wardetzky, Robinson, Audoly, Grinspun (2008). Discrete elastic rods. *ACM Transactions on Graphics* 27(3).

Bitzek, Koskinen, Gaehler, Moseler, Gumbsch (2006). Structural relaxation made simple. *Physical Review Letters* 97, 170201.

Bureau of Indian Standards (2006). IS 13683:2006, Textiles - Ring spun grey cotton yarn, superior type, Table 1.

Chang, Akaho, Sano, Poincloux (2026). Knitting the Ising transition: statistical physics as a tool for stochastic knit design. arXiv:2611.19317.

Cirio, Lopez-Moreno, Otaduy (2015). Efficient simulation of knitted cloth using persistent contacts. *Proc. ACM SIGGRAPH/Eurographics Symposium on Computer Animation (SCA) 2015*. doi:10.1145/2786784.2786801.

Crassous, Poincloux, Steinberger (2024). Metastability of a periodic network of threads: what are the shapes of a knitted fabric? arXiv:2404.07811.

Das, D. Theory of yarn structure. NPTEL, IIT Delhi, lectures 6 to 8 (lecture 7: relations among yarn count, twist and diameter); and Neckar, Das (2018), *Theory of Structure and Mechanics of Yarns* (the book was not obtained; the law is taken from the lecture).

Ding, Sanchez, Bertoldi, Rycroft (2023). Unravelling the mechanics of knitted fabrics through hierarchical geometric representation. arXiv:2307.12360.

El Messiry, Eltahan (2023). Analysis of the transverse compressive behavior of cotton yarns and fabrics. *Journal of Industrial Textiles* 53. doi:10.1177/15280837231176859.

Hasani, Ajeli, Kheirkhah, Pasandidehpour (2014). *Journal of Fashion Technology and Textile Engineering* 2:1 (title not recorded in SOURCES.md).

Hu, Wang, Liu (2011). Development of auxetic fabrics using flat knitting technology. *Textile Research Journal* 81(14), 1493-1502. doi:10.1177/0040517511404594.

ISO 13934-1:2013. Textiles - Tensile properties of fabrics - Part 1: Determination of maximum force and elongation at maximum force using the strip method (preview pages only).

Jovanovic, Penava, Vrljicak (2023). Analysis of elongation until the break of the plain weft-knitted and double-faced fabrics. *Tekstil* 72(2).

Kaldor, James, Marschner (2008). Simulating knitted cloth at the yarn level. *ACM SIGGRAPH 2008*.

Kawasaki, Ono (1968). *Journal of the Textile Machinery Society of Japan* 14, 122 (known from an abstract found by web search only; not in SOURCES.md).

Knittel, Nicholas, Street, Schauer, Dion (2015). Self-folding textiles through manipulation of knit stitch architecture. *Fibers* 3(4), 575-587. doi:10.3390/fib3040575.

Li, Ferguson, Schneider, Langlois, Zorin, Panozzo, Jiang, Kaufman (2020). Incremental potential contact. *ACM Transactions on Graphics* 39(4), 49 (Algorithm 1; full text not obtained).

Liu, Hu, Lam, Liu (2010). Negative Poisson's ratio weft-knitted fabrics. *Textile Research Journal* 80(9), 856-863. doi:10.1177/0040517509349788.

Luan et al. (2023). Efficient Poisson's ratio evaluation of weft-knitted auxetic metamaterials. *Textiles* 3(3), 275-286. doi:10.3390/textiles3030018.

Mahadevan, Read, Zhang, Tallot, Yuen, Bertoldi (2026). Folding-driven auxetic weft knit textiles with integrated capacitive sensing. arXiv:2607.07713.

Nagarajan, Ramachandran (2018). Influence of yarn quality of ring and rotor spinning systems for the development of 100 % bamboo and bamboo/cotton blended denim fabrics. *International Journal of Creative Research Thoughts* (IJCRT), 396-404, Table 6.

Niu, Dion, Kamien (2025). Geometric modeling of knitted fabrics. *Proceedings of the National Academy of Sciences* 122(7), e2416536122.

Niu, Dion, Kamien (2024). You have to grow wefts to fold them. arXiv:2408.08409.

Peirce (1937). Loop and yarn geometry (listed in SOURCES.md as "Peirce 1937/1947"; paywalled, not read; title and pages not recorded in SOURCES.md).

Poincloux, Adda-Bedia, Lechenault (2018). Geometry and elasticity of a knitted fabric. *Physical Review X* 8, 021075.

Reid et al. (2018). Auxetic metamaterials from disordered networks. *Proceedings of the National Academy of Sciences* 115, E1384. arXiv:1805.03708.

Schenk, Guest (2013). Geometry of Miura-folded metamaterials. *Proceedings of the National Academy of Sciences* 110, 3276-3281. doi:10.1073/pnas.1217998110.

Shiryaev, Neusius, Orlik (2018). Extension of one-dimensional models. *Lubricants* 6, 33 (title taken from the file name in the project folder).

Singal et al. (2024). Programming mechanics in knitted materials, stitch by stitch. *Nature Communications* 15, 2622 (arXiv:2302.13467). Supplementary Tables 3, 5, 6 and 12; SI pp. 16 to 19, 36 to 38.

Sitotaw (2017). Tensile properties of single jersey and 1x1 rib knitted fabrics made from 100% cotton and cotton/Lycra yarns. *Journal of Engineering* 2017, 4310782. doi:10.1155/2017/4310782.

Smith, Wootton, Evans (1999). Interpretation of experimental data for Poisson's ratio of highly nonlinear materials. *Experimental Mechanics* 39, 356-362. doi:10.1007/BF02329817.

Spencer, D. J. (2001). *Knitting Technology*, 3rd ed. Woodhead Publishing. Sections 5.10 to 5.12 (p. 43), 5.17 (p. 45), 7.5 (p. 76), pp. 60 to 62, sec. 22.4 to 22.6 (pp. 279 to 282).

Sperl, Narain, Wojtan (2021). Mechanics-aware deformation of yarn pattern geometry. *ACM Transactions on Graphics*.

Sperl, Sanchez-Banderas, Li, Wojtan, Otaduy (2022). Estimation of yarn-level simulation models for production fabrics. *ACM Transactions on Graphics* 41(4), 65.

Tajiri, Murakami, Kobayashi, Tarumi, Sano (2025). Curling morphology of knitted fabrics: structure and mechanics. *Extreme Mechanics Letters* 76, 102300. arXiv:2410.13307.

Teran, Sifakis, Irving, Fedkiw (2005). Robust quasistatic finite elements and flesh simulation. *Proc. ACM SIGGRAPH/Eurographics SCA*, 181-190 (not obtained; cited from the project's source list).

Tiritoglu, Tezel, Kavusturan (2021). Comparison of Poisson's ratio measurement methods: the extensometer and the universal tensile testing devices. *Tekstil ve Konfeksiyon* 31(3), 203-212. doi:10.32710/tekstilvekonfeksiyon.895876.

Tyagi, Bhattacharyya, Bhowmick, Narang (2010). Study of cotton ring- and compact-spun yarn fabrics: Part II. *Indian Journal of Fibre and Textile Research* 35, 128-133.

Ucar (2000). Prediction of curling distance of dry relaxed cotton plain knitted fabrics, Parts 1 and 2. *Journal of the Textile Engineering* 46(4), 109-117 and 118-122.

Uhlemann, Stranghoener, Schmidt (2011). Effects on elastic constants of technical membranes applying the evaluation methods of MSAJ/M-02-1995. *Structural Membranes 2011*.

Uster Technologies. Physical properties of spun yarns. Application Report SE 586, pp. 5, 15, 17.

Ute (2016). A comparative study between the dynamic friction characteristics of compact and siro yarns. *Tekstil ve Konfeksiyon* 26(1), 55-63.

Wadekar, Perumal, Dion, Kontsos, Breen (2020). An optimized yarn-level geometric model for finite element analysis of weft-knitted fabrics. *Computer Aided Geometric Design*.

Xiong et al. (2026). An experiment and simulation study on the tensile behavior of cotton ring-spun yarns. *Materials* 19, 560.

Also cited from project-recorded secondary or abstract-only sources: ASTM D5034-21 (grab test; secondary summary, not in SOURCES.md); J. Natural Fibers (2022), cotton yarn friction, doi:10.1080/15440478.2021.1875349 (abstract only); *Journal of the Textile Institute Transactions* 45(6), 1954, paper 27, doi:10.1080/19447027.1954.10807250 (abstract only).

---

## Drafting notes (remove before submission)

- Figures 1 to 5 are not inserted. Candidate images are in docs/img and the per-run `deliverables` folders under webui/results.
- Section 6 and the strength column for the cells still running (rib 24 course, Anas course, garter 24) are to be filled after judging in session 9.
- Author lists marked "et al." were taken from the project's source list, which does not give the full author list for every entry; fill in the full lists before submission.
- Peirce (1937) and Spencer page numbers are those recorded in SOURCES.md; Peirce is paywalled and was not read by the project.
- "K" appears as the project owner in this draft; replace by the author's name and add the supervisor and institution on the title page.
