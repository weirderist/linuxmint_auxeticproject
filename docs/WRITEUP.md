# Design and Development of Three-Dimensional Auxetic Knitted Fabrics: an open-source yarn-level simulation of weft-knitted cotton

Final-year project in textile technology, PSG Polytechnic.

[TO WRITE before submission: full names of the author and the supervisor, department and date.]

## Abstract

A fabric with a negative Poisson's ratio, called auxetic, becomes wider when it is pulled. Weft-knitted fabrics made only of knit and purl stitches can show this effect, because the two stitches curl in opposite directions and fold the fabric. No open tool that predicts the effect from the cotton yarn, the density and the stitch pattern alone was found in the searches made for this project. This project proposes one. The user enters a stitch matrix, the yarn count, the twist, and the numbers of courses and wales per inch. The program builds every yarn of a small fabric piece in three dimensions, lets it relax, and pulls it until the first yarn breaks. It reports the relaxed yarn mesh, the change of yarn length in every loop, the strain of the fabric and of the yarn, the Poisson's ratio from zero force to the first yarn break, and the force at that break. A second test clips all four sides, pulls one pair of them and reads from the force on the held pair whether the fabric is auxetic under biaxial load. The project also proposes to read each pull in two phases, unfolding and after unfolding, with one work-weighted Poisson's ratio for each. The results are compared with published measurements on cotton knits that were not used to build the model. All results are computed. No laboratory test was made; two fabrics that were knitted earlier in the project and pulled by hand serve only as a check of the sign.

For the four plain cotton patterns, five of the eight uniaxial Poisson's ratios lie within ±0.15 of the published values (root-mean-square difference 0.18), but one constant value for all patterns does as well. The force at the first yarn break is given for every completed pull; the strength test fixed beforehand was not passed, and most of these forces are lower bounds because the yarn broke at or near a clamp. The main limitation is the small size of the pieces, 12 x 12 stitches for the plain patterns, in which edge curl and clamps affect a large part of the fabric.

[TO WRITE after the long and large folded pieces: one sentence on whether a folded fabric widens in the model.]

## 1. Introduction and aim

### 1.1 Problem

A weft-knitted fabric consists of loops of yarn drawn through earlier loops. One row of loops is a **course**; one column of loops is a **wale**. When the fabric is pulled along one direction, its strain along the pull is ε_L and its strain across the pull is ε_T. The **Poisson's ratio** is ν = −ε_T / ε_L. Most materials become narrower when pulled, so ν is positive. If the fabric becomes wider, ν is negative and the fabric is **auxetic**.

Auxetic weft knits have been made from knit and purl stitches in folded patterns (Liu et al. 2010; Hu et al. 2011; Anas et al. 2022). Their behaviour was measured on finished fabrics of wool, cotton and synthetic yarns. For another yarn, density or pattern the designer must knit and test again.

### 1.2 Aim and scope

The aim is an open-source program that needs only five inputs:

1. the **stitch matrix**, a grid in which 1 is a knit stitch and 2 a purl stitch, with one row for each course;
2. the **yarn count** in the English cotton system, Ne (590.5 / Ne gives the count in tex, the mass in grams of 1000 m of yarn);
3. the twist in turns per inch, **TPI**;
4. the courses per inch, **CPI**;
5. the wales per inch, **WPI**.

For these inputs it must give, as accurately as possible:

1. the relaxed three-dimensional yarn mesh;
2. a colouring of the mesh by the change of yarn length in every loop;
3. a colouring of the mesh by strain, of the fabric and of the yarn;
4. graphs of strain and Poisson's ratio from zero force to the first yarn break, for a pull along one direction and for a pull on all four sides;
5. the force at the first yarn break.

Only knit and purl stitches in a single cotton ring-spun yarn are covered. Tuck and miss stitches, unloading, fatigue and permanent deformation of the fabric are outside the scope.

### 1.3 Two rules used throughout

First, no measured result of a particular fabric is used to build or to start the simulation of that fabric. Published fabric tests are used only for comparison, and no default value is changed to improve a comparison. One yarn property, the bending stiffness, was fitted once to the bending test of another cotton jersey (Table 1). Secondly, every physical value has a source. A value for which no source was found is marked **UNSOURCED**.

## 2. Background

### 2.1 Loops and patterns

A new loop can only be drawn through the head of an old loop so that a face loop appears on one side of the fabric and a reverse loop on the other (Spencer 2001, sec. 5.10, p. 43). A purl stitch is therefore a knit stitch seen from the back. The patterns in this report are:

- **jersey** (also called plain or stockinette): all stitches are knit;
- **1 x 1 rib**: knit and purl alternate from wale to wale;
- **garter**: knit and purl alternate from course to course;
- **seed** (also called moss): knit and purl alternate in both directions;
- **zigzag** patterns: broad bands of knit and purl that follow a zigzag line (Liu et al. 2010; Anas et al. 2022);
- a **random** arrangement of knit and purl.

### 2.2 Curl, folds and open edges

Cut jersey does not lie flat. It curls towards the face at the top and bottom and towards the back at the sides (Spencer 2001, p. 63). Whether one or both curls appear depends on the ratio of wales to courses: machine-knitted cotton jersey with fewer than about two wales for each course curled only at the sides (Tajiri et al. 2025, p. 2). In a pattern with knit and purl stitches the curvature changes sign with the stitch, so the fabric folds in its interior (Niu et al. 2025, pp. 1 to 3). A 1 x 1 rib is balanced and lies flat when cut, and it normally relaxes by about 30 % of its knitting width (Spencer 2001, p. 68). Relaxed garter fabric contracts along the wales until the face courses cover the reverse courses (Spencer 2001, p. 78).

After knitting, a fabric changes its dimensions mainly by a change of loop shape and not of loop length. Friction can stop this change before the state of lowest energy is reached (Spencer 2001, pp. 279 to 280). Crassous et al. (2024, p. 1) show for a nylon jersey that friction allows a continuous range of rest shapes. A relaxed shape, in reality and in a simulation, therefore depends on its history.

A weft knit unroves from the course knitted last unless that course is secured, for example by binding-off (Spencer 2001, sec. 3.3.1, p. 17). Jersey and garter also unrove from the course knitted first (Spencer 2001, pp. 61 and 78). This matters for a tensile test and is treated in section 3.3.

### 2.3 Poisson's ratio of knitted fabrics

For jersey, conservation of the yarn length gives a geometric Poisson's ratio of 0.46 (Poincloux et al. 2018, p. 5, nylon thread). Singal et al. (2024) measured 0.42 along the courses and 0.41 along the wales on cotton jersey (Supp. Table 12, p. 43).

Folded knit and purl patterns can be auxetic. For a wool zigzag fabric pulled along the courses, Liu et al. (2010, Fig. 6, p. 862) report −0.50 at a strain of 0.33, and −0.25 at a strain of 2.67. Hu et al. (2011, Fig. 2d, p. 3) report a lowest value of about −0.13 near 120 % strain for rectangular blocks of face and reverse loops in wool. For a cotton zigzag fabric, Anas et al. (2022, Fig. 14) report −0.20 at 10 % extension, zero at 40 % and +0.19 at 100 %. Mahadevan et al. (2026, p. 7) calculated lowest values between about −0.2 and −0.7 for checkerboards of rib and garter in an elastic yarn, with a spring model checked on knitted samples, provided that the rib stripes are at least four stitches wide. A zigzag need not be auxetic: in one test of seven fabrics in a cotton and acrylic yarn, pulled along the wales, Tiritoğlu et al. (2021, Table 5, p. 211) measured +0.51 for plain jersey, +0.37 and +0.30 for two zigzags and −0.20 for a foldable pattern. In the auxetic fabrics the pull opens folds. The auxetic effect weakens as the folds open, and in several of them it ends.

The steps from curl to a negative ratio are therefore these. (1) Knit and purl stitches curl in opposite directions (Niu et al. 2025). (2) Where both occur in one fabric, the opposite curls fold it. (3) The folds must shorten the fabric in both directions: Liu et al. (2010, p. 861) explain the effect by the opening of folds along the courses and along the wales together, and find it stronger in the fabric that is more closely folded (p. 862). (4) A pull along one direction then opens the folds in the other direction too, and the fabric becomes wider. 

An edge roll and a fold have the same cause, the curl of the loops, and this project counts the roll as a form of folding. A curl at rest has no Poisson's ratio yet, because a ratio needs a pull. When the pull opens the curl, however, the piece can become wider; section 2.5 builds on this. The two differ in their place: a roll sits at the free edge, so its share falls as the piece grows, while a fold runs through the whole fabric. Plain jersey has only the roll and serves as the control for the folded patterns. A fabric folded into straight pleats along one direction only also lacks step 3.

### 2.4 Models of knitted fabrics

Kaldor et al. (2008) simulated complete knitted cloth at the level of the yarn. Ding et al. (2024) relaxed and pulled jersey, garter, rib and seed samples of 13 x 12 stitches and compared them with machine-knitted samples of 41 x 40 stitches (p. 13 of the preprint). Singal et al. (2024) simulated one repeating stitch cell without friction (p. 35 of the preprint). Niu et al. (2025) described the folding of knit and purl patterns with a thin elastic sheet that has a natural curvature at every stitch. The present project combines a sheet model of this kind with a yarn model of a finite piece, and it continues the pull to the first yarn break.

### 2.5 The proposal of two phases

The force-extension curve of a knit is J-shaped. In the first stage loops and folds change their geometry at low force; in the second stage the yarn itself is stretched and the force rises steeply (Ding et al. 2024, pp. 14 and 16 of the preprint). The work is distributed very unequally. In a rib-type cotton fabric pulled along the courses, the first 200 % of a breaking extension of 370 % took only 5 % of the work (Jovanović et al. 2023, Table 3, p. 11).

Common test procedures remove or avoid the curl. Singal et al. (2024, p. 17) discard the first run and stretch the fabric across the pull between runs. Mahadevan et al. (2026, p. 5) hold the fabric between two acrylic plates. Tiritoğlu et al. (2021, p. 205) state that curling in a vertical tester disturbs the measurement.

This project proposes to keep the curl in the test and to divide each pull into two phases:

1. **Unfolding**: edge curl and folds are removed. The force is low.
2. **After unfolding**: the loops are drawn tight and the yarn carries the load. The force rises steeply.

Each phase receives its own Poisson's ratio, weighted by the work done (section 3.6).

**Thesis of this project.** Every weft-knitted fabric of knit and purl stitches has a first phase in which it can become wider when it is pulled, because its curl and its folds open before the yarn is loaded. Edge curl belongs to this phase. The **length of the auxetic phase**, that is the strain up to which the piece is wider than at rest, says how auxetic a fabric is: long in folded patterns, short in plain ones. A pull then has four steps: the piece widens while it unfolds, it narrows while the pull is still easy, the loops lock, and the fabric becomes stiff. A test that removes the curl before the measurement leaves out the first step. This is a proposal of the project and not an established law. No claim is made that different patterns behave alike after unfolding. No published source that weights the Poisson's ratio by work was found in the searches made for this project.

**What published data say.** The counted runs of Singal et al. (2024) cannot show the opening of the curl, because a full first run is left out before them. The raw files of the paper hold five runs for each cotton sample (six for one), while its figures show four; the first run in the files is therefore taken as the one that was left out. It widens first in five of the eight cells, and in four of these five the phase lasts longer in the first run than on average in the later ones: garter along the wales up to a strain of 0.26 against 0.07, rib along the wales 0.32 against 0.19, seed along the courses 0.15 against 0.08 and garter along the courses 0.08 against 0.01. Rib along the courses is the exception (0.29 against 0.38). Pulling a fabric repeatedly thus shortens its auxetic phase in most cases. This supports the thesis, with three limits: it was calculated after the thesis had been stated, there is one sample for each cell, and the data cannot tell whether curl, other folds or friction is the cause.

Plain jersey is the open case. It does not widen in any of these runs, not even in the first, and Tiritoğlu et al. (2021) measured +0.51. In a strip of 31 stitches only the edges curl, so the part of the roll is small. That *every* knitted fabric has an auxetic phase in *every* direction is therefore not shown.

## 3. Method

### 3.1 Inputs and default values

Table 1 lists the values that control the results. If the user gives no twist, the lowest usual twist for knitting yarn is taken. The reference setting of this report is Ne 10, CPI 22 and WPI 16; it is an input chosen by the project and not the record of a real fabric.

**Table 1. Default values, sources and limits**

| Quantity | Value | Source | Limit of the source |
|---|---|---|---|
| Twist multiplier, TPI / √Ne | 3.2 (TPI 10.1 at Ne 10) | Assefa and Govindan (2024), Table 1, p. 64: lowest of four knitting yarns | highest value for carded knitting yarn: 3.9 (Uster Technologies 2009, p. 15) or 4.0 (BIS 2006b, cl. 4.1.1, p. 1) |
| Fibre density | 1520 kg/m³ | Das, lecture 7, p. 10 | |
| Free yarn radius R | 0.182 mm at Ne 10 (packing density 0.373) | Neckář's relation between count, twist and packing density with the constant for carded cotton ring yarn, as taught by Das, lecture 7, pp. 9 to 15 | known through the lecture only |
| Contact between yarns | pressure follows Neckář's compression law, with a limiting packing density of 0.8, until the stiff core is reached at a packing density of about 0.55; soft-layer stiffness 0.78 N/mm² | law: Das, lecture 7, p. 7; stiffness: El Messiry and Eltahan (2023), Table 4, p. 18, mean of two 50 tex warp yarns | the stiffness of other yarns in the same table is 0.43 to 0.83 N/mm² |
| Radius for the stiffness of the yarn | 0.143 mm at Ne 10, diameter = 1 / (28 √Ne) inch | Peirce (1937), quoted by Başer (2021), p. 135 | original not read |
| Tenacity (breaking load / count) | 13.0 cN/tex, that is 7.68 N at Ne 10 | BIS (2006b), IS 834, Table 1, p. 2: minimum for carded single hosiery yarn of 59 tex or coarser | a minimum, not a measured mean; the standard for weaving yarn asks for 13.5 cN/tex (BIS 2006a, IS 13683, Table 1, p. 2); the one measured Ne 10 yarn has 10.7 cN/tex (Nagarajan and Ramachandran 2018, p. 400) |
| Effect of twist on tenacity | factor 1 / 1.13 / 1.28 / 1.24 at multipliers 3.2 / 3.6 / 4.0 / 4.4 | Assefa and Govindan (2024), Table 1, p. 64 (16 tex) | only the ratios are used; the printed strengths, 1.5 to 2.0 cN/tex, are far too low for cotton yarn |
| Breaking strain of the yarn | 6.25 % | Nagarajan and Ramachandran (2018), Table 6, p. 400: carded ring yarn, Ne 10, gauge length 500 mm | that yarn has a twist multiplier of 4.4 (p. 397), above the hosiery limit; see the text below |
| Axial modulus of the yarn | 1900 MPa | derived: the yarn is linear and breaks at its breaking load and breaking strain | a straight line replaces the real curve |
| Bending stiffness of the yarn | 0.0100 N mm² at Ne 10 (0.016 of a solid rod) | fitted once to the bending of a 16 tex cotton jersey measured by Assefa and Govindan (2024), Fig. 3, p. 68 | the program used for this fit had a fault that was repaired later, so the fit is weak; other tests of cotton yarn agree within a factor of about two (`docs/REPORT_NOTES.md`, 24 December); the change with the square of the count is UNSOURCED |
| Friction coefficient between yarns | 0.5 | Xiong et al. (2026), pp. 9 to 10: the value for which a finite-element model of cotton ring yarn has the measured tensile modulus | it is friction between fibres, not between yarns; see the text below |
| Stress-free shape of the yarn | straight | as assumed by Tajiri et al. (2025), p. 5 | a stored yarn or a washed fabric keeps some loop shape |
| Yarn length in a closed edge | one loop length for each stitch | UNSOURCED | section 3.3 |

Two values need a comment.

*Breaking strain.* Published values for cotton ring yarn differ widely: 4.0 to 4.8 % for 16 tex (Assefa and Govindan 2024, p. 64), 6.2 % for 21.6 tex (Behera et al. 2001, p. 282), and 7.5 % and 9.0 % for 42 and 45 tex yarns, whose twist multipliers are 2.7 and 3.5 when computed from the printed twist (El Messiry and Eltahan 2023, Table 1, p. 6). The standards for weaving and hosiery yarn print 5.2 % and 5.6 % as upper limits (BIS 2006a and 2006b, Table 1, p. 2). The sources also disagree on the effect of twist: the elongation falls with twist in the tests of Assefa and Govindan and rises with twist according to Uster Technologies (2009, p. 22). The value of 6.25 % lies inside this range but is not established for a knitting yarn of low twist. In a linear yarn it does not change the load at which a yarn breaks. It changes the stiffness of the yarn and the extension of the fabric at the break.

*Friction.* Direct measurement of cotton ring yarn sliding on itself gave 0.18 (Bedez Ute 2016, Table 6, p. 60; yarn in motion). For cotton strings 1 mm thick a value of 0.35 is reported (Seguin and Crassous 2021); the paper does not describe the measurement in detail. The value of 0.5 is a nominal value. The smoothed friction law of the program gives way at about 70 % of its limit, and in the finished simulations the ratio of friction to contact force is about 0.35 (`docs/REPORT_NOTES.md`, 23 December, 21:20). The effective friction is therefore close to the value for strings and below the nominal value. Because of the smoothing, loops under load also creep slightly from one solver round to the next. With a nominal value of 0.2 the simulated jersey and rib lost their loop structure during relaxation (section 5.2). Those pieces had open edges, so this result does not exclude a lower friction.

### 3.2 Yarn model

Each yarn is a chain of short straight segments. Its energy has four parts:

1. **stretching**, proportional to the square of the axial strain;
2. **bending**, computed from the angle between neighbouring segments (Bergou et al. 2008, sec. 4);
3. **contact** between yarns, soft at first touch and stiff when the fibres are packed;
4. **friction**, which resists sliding at every contact. The nominal limit is 0.5 times the contact force; because of the smoothing about 0.35 acts (section 3.1).

The relaxed fabric is a state in which the forces on every point are in balance. Twist is not included, so the model cannot show the torque of a single yarn. In fabrics of a cotton and polyester yarn, Z-twist gave more curl than S-twist (Hasani et al. 2014, p. 1).

### 3.3 From the inputs to the relaxed yarn mesh

1. **Flat starting mesh.** The centre line of every loop is built from the eight unit cells of Wadekar et al. (2020), which cover all neighbourhoods of knit and purl stitches. The spacing follows from CPI and WPI, and the thickness is the free yarn radius. Each course is one yarn. The fit of the unit cells does not see the distance between a stitch and its knit or purl neighbour. If two yarns would start closer than their stiff core, a stored loop shape is stretched to the setting instead. A setting that is too dense for the yarn is refused.
2. **Closed first and last courses.** A cut knit would unrove during the pull. A separate yarn of the same kind is therefore wound as a spiral through every loop of the first and of the last course. It has the same stiffness, contact, friction and strength as the fabric yarn, and its ends are tied to the course. The shape follows Ding et al. (2024, eq. 22, p. 11 of the preprint), who use such spirals in place of casting-on and binding-off. Tajiri et al. (2025, pp. 2 and 5) secured their cotton samples with helically interlaced yarns and modelled them in the same way. They also report that the stiffness of this edge changes the curl. A real bind-off is a chain of loops, so the spiral is a simplification, and its yarn length is UNSOURCED.
3. **Free sides.** The two sides are cut edges without any holding yarn, as in a specimen cut from a wider fabric.
4. **Guide from a sheet model.** The same stitch matrix is computed as a thin elastic sheet in which every knit or purl stitch has a natural curvature of opposite sign (Niu et al. 2025). The sheet thickness (0.5) and the sheet Poisson's ratio (0.4) are those of the paper (p. 3). Its authors chose the thickness by comparison with their own knitted samples. The sheet gives a sequence of shapes from flat to folded. The yarn mesh is led weakly along this sequence in up to ten stages (UNSOURCED). A stage that would strain any yarn beyond its breaking strain is undone, and the guiding stops there. The guide is computed from the same inputs and contains no measurement of the fabric.
5. **Free relaxation.** The guide is removed and the yarn mesh relaxes under its own forces. The final relaxation uses a projected Newton method (Li et al. 2020, Algorithm 1). The guided stages use a quasi-Newton method or the same Newton method; the energy is the same in both. The relaxation ends when, for three rounds in a row, the relative change of energy stays below 10⁻⁶ and no point moves by more than 0.01 of the yarn radius (UNSOURCED numerical limits). A very slow creep of the friction contacts can go on below these limits.

A relaxed mesh is accepted only if no yarn has passed through another, all loops are still interlooped, and the cut sides have unravelled by less than one loop on average (UNSOURCED). The change of the course and wale spacing is also reported against a band of 10 %. This band is the difference between dry-relaxed and fully relaxed plain wool fabric (constants on p. 281 of Spencer 2001). It is a yardstick for jersey only and no reason to reject a rib, garter or seed mesh.

The relaxed size is given as **A/L²**, the fabric area of one stitch divided by the square of the yarn length in one loop. This number has no unit, so fabrics from different yarns can be compared. The area is measured along the fabric surface and is not reduced by curl.

### 3.4 Fields shown on the mesh

**Change of yarn length.** During relaxation yarn can slide from one loop into the next. The borders of each loop are located in the starting mesh and again in the relaxed mesh from the shape of the loops. The change of the yarn length between them is the colour of the loop.

**Strain.** Two strains are shown: the change of the fabric area at each stitch against the starting mesh, and the axial strain of every yarn segment.

### 3.5 Uniaxial pull to the first yarn break

The pull starts from the relaxed, curled piece. Two rigid grips hold the two outer courses (for a pull along the wales) or the two outer wales (for a pull along the courses). If the curled ends would overlap inside the grips, the piece is relaxed once more with these ends held flat, as an operator lays the end of a specimen flat in the clamp. Before the pull the gripped stitches are brought towards one common height in small stages. This stops before a yarn is strained to half its breaking strain. In rolled jersey the yarn in the grips keeps a strain of 2.0 to 2.5 % from this step, which may favour a break near a grip. One grip then moves away in small steps. After each step the piece is solved again until both grips carry nearly the same force.

A yarn breaks where a segment reaches the breaking strain. In each yarn only the most strained segment is cut, and the piece is then solved again. The **force at the first yarn break** is interpolated to the moment at which the first segment reaches the breaking strain. The pull continues until the fabric tears, and the highest force is the **peak force**. Forces are also given for each centimetre of the width as knitted.

Two rules decide what a break force means. If fewer than 95 % of the stitches are still looped at the first break, the force is not a fabric strength (UNSOURCED limit, fixed before the pulls with closed edges). If a yarn breaks at a grip or within 5 % of the free length from it (UNSOURCED), the force is reported as a **lower bound**, because the grip concentrates the load. This holds only if the pull has settled: where more solver rounds still lower the force, as in garter, seed and rib along the wales, the value is a bound in neither direction.

### 3.6 Poisson's ratio from the uniaxial pull

**Comparison with the reference test.** Singal et al. (2024, pp. 17, 19 and 38) measured the strain along the pull between marks on the clamps and the strain across it between two pins near the narrowest waist. They pulled to 30 N and fitted a straight line. The model uses the same clamp strain, but it takes the narrowest width again at every step, while the pins of the paper stay on two fixed stitches. The force limit is reduced in proportion to the number of stitches across the width (UNSOURCED scaling). The authors count from the rest length at zero force. In the model both strains are set to zero at the first loaded step instead, because the small curled piece first unrolls. This is an approximation: the model does not unload, so it cannot repeat a run.

**Two phases.** The boundary between the phases is the knee of the force-extension curve, found by the best fit of two connected straight lines. The published curves are divided in the same way at their own knee.

**Work-weighted Poisson's ratio.** With the force F and the strains ε_L and ε_T, the ratio of a phase is

ν_W = − ∫ F dε_T / ∫ F dε_L.

This is the mean of the momentary ratio −dε_T / dε_L, in which every part of the pull counts in proportion to the work done in it. At constant force it equals the usual ratio of the end strains. The elements of the formula are standard; their use for the two phases is the proposal of this project. A second value is computed without the outermost stitch line on each side, because these stitches can flare out. A value for the second phase is marked as not reliable if the strain in that phase is below 0.02 or if the ratio exceeds 1 in size (UNSOURCED limits).

**When a fabric is called auxetic.** A relaxed piece is rolled at its edges or folded, and a roll that opens makes the piece wider as well. A free jersey piece of 12 x 12 stitches therefore has a negative ratio up to a strain of about 0.27 along the wales. This first phase is reported for every fabric by its length (section 5.4). To call a fabric auxetic as a whole is a different statement: it must stay wider beyond the strain at which a piece of plain jersey no longer does. For this a rule with a control was fixed before the first pull of the two fabrics that were knitted for this project (section 4.2). Strain and width are measured as defined below. Along the wales the ratio is read at strains of 0.5 and 1.0, and also at 0.25 if the ends were relaxed flat; along the courses it is read at 1.5 and 2.0. A fabric is called auxetic only if

1. the ratio is below −0.03 at every reading strain that the pull reaches, and it reaches at least two;
2. at least half of the steps up to there have settled;
3. a jersey piece of the same size, yarn and start has a ratio above +0.03 at the same strains.

The limits are UNSOURCED. The rule was applied to 43 earlier pulls of jersey, rib, garter, seed and nine random patterns. It calls none of them auxetic: 22 have a positive ratio, 8 have no clear sign and 13 are not decided (`docs/REPORT_NOTES.md`, 24 December, 03:51 and free length; `scripts/tools/sign_rule.py`). This shows that the rule gives no false alarm. It does not show that the model can recognise an auxetic fabric. These counts were made with the earlier width measure; with the present one no pull of an ordinary knit is called auxetic either.

**How the ratio is measured, and the test of the measurement.** Since 26 December one definition is used for the sign (`scripts/tools/npr.py`). The *width* is the distance between the outermost stitch centres of a row, seen from above, averaged over the middle half of the free rows. The *length* is the free length between the clamps. Both are compared with the relaxed piece before it is clamped. What the clamps alone change is reported on its own, and the ratio is minus the change of width caused by the pull over the extension. The whole procedure is one page: `docs/PULL_PROTOCOL.md`. The videos were measured in the same way: distance between the clamps, width at mid-length. The change of width is given from the first step on, also for the whole free piece; the ratio is given from a strain of 0.2, because below that a small error of the width gives a large error of the ratio. A step that did not come to rest is marked and does not decide.

The definition was tested on sheets whose ratio is known exactly, with limits fixed beforehand (`docs/REPORT_NOTES.md`, 26 December; `tests/test_npr_known.py`): an ideal Miura-ori sheet (geometry: Schenk and Guest 2013) pulled in both directions, a pleated sheet that narrows, one that keeps its width, and one whose rows only slip sideways. In a first run 7 of 22 readings missed the limit of 0.01, because the test sheet also stretched inside the clamps; after this error of the test was corrected, all 22 lie within 0.002. The earlier measure, the outline over the middle half of the piece, gave the right sign but too small a value: −0.27 instead of −0.53 for the Miura-ori pulled along its long side, +0.35 instead of +0.40 for the narrowing sheet. The test proves the measurement. It does not prove the clamps or the yarn model.

All 181 saved pulls were read again (`docs/NPR_OLD_NEW.csv`). **No fabric becomes auxetic by the rule through the new definition.** The comparison with Singal et al. (2024) is not affected, because it uses the definition of that paper.

| Pull | Strain | Earlier ratio | Present ratio | Verdict |
|---|---|---|---|---|
| Pattern 1, 24 x 20, wales | 0.5 / 1.0 | −0.04 / −0.01 | −0.09 / −0.03 | not decided |
| Pattern 1, 48 x 20, wales | 0.5 | −0.06 | −0.18 | not decided, no step at rest |
| jersey, 24 x 20 / 48 x 20, wales | 0.5 | +0.42 / +0.58 | +0.43 / +0.63 | positive |
| Miura-ori, flat ends, courses | 1.5 / 2.0 | 0.00 / 0.00 | 0.00 / 0.00 | no sign |
| Miura-ori, 20 x 40, courses | 1.5 / 2.0 | +0.02 / +0.01 | +0.04 / +0.04 | now positive (before: no sign) |
| zigzag of Liu et al., full panels, courses | 1.5 / 2.0 | −0.01 / −0.01 | −0.01 / −0.01 | no sign |
| zigzag of Liu et al., half panels, courses | 1.5 / 2.0 | +0.03 / +0.02 | +0.03 / +0.03 | now positive (before: no sign) |
| jersey, 24 x 20, flat ends, courses | 1.5 / 2.0 | −0.11 / −0.06 | −0.26 / −0.17 | negative: the control itself widens, because its roll opens between the flat ends |

The ratios of folded fabrics in section 5.3 and the lengths of the phase in section 5.4 are given with the earlier measure, unless stated otherwise.

### 3.7 Biaxial test with strip pulls

In the biaxial test clips hold all four sides of the piece. The piece starts flat, as knitted, because clipping a rolled edge tore yarns in trial simulations. One pair of sides is moved outwards up to the first yarn break. The other pair keeps its distance, and its clips may slide along the direction of the pull. The test is made once along the courses and once along the wales. The result of each pull is the **side ratio**

R = σ_held / σ_pulled,

where σ is the change of the force on a side since the start, for each unit of width. If the held sides pull back, R is positive. If they go slack, R is negative and the fabric is auxetic under biaxial load. R_x belongs to the pull along the courses and R_y to the pull along the wales. For an elastic sheet the product of the two side ratios equals the product of the two Poisson's ratios. The value R_mean, the square root of the product with the sign of the ratios, is therefore given for the fabric as a whole and can be set beside the same mean of two uniaxial Poisson's ratios.

Every pull is made with two step sizes. The error of R is the larger of two numbers: the difference between the step sizes, and half the difference between the two held sides divided by the pulled force. An extension is used if the solver came to rest in all four pulls and the error is at most 0.15; a fabric is reported if at least half of the extensions from 0.02 to the first break can be used (both limits UNSOURCED).

This is the third version of the test (`docs/REPORT_NOTES.md`, 23 December, 03:53, 06:40, 08:20 and 11:03). The first version moved the sides by a very small distance and failed its own check, because the change of force was too small. The second version already used strip pulls but demanded equal forces on the two held sides, and garter, jersey and rib failed it. That demand was wrong, because the clips of the pulled sides can carry the difference. The third version was fixed before seed was run, and seed passed it; the random fabric, run later, also passed. For the other three patterns it is a way of reading the runs and not a test.

### 3.8 Computing and reproducibility

The program uses only free software (Python with NumPy, SciPy and JAX, and a web page for the inputs and the three-dimensional view). The simulations ran on the free computing service Kaggle with a limit of 12 hours for each job. The main files are `scripts/shell_derived_target/shell_fold.py` (guide and relaxation), `scripts/yarn_model/stretch_test.py` (pulls and probes) and `scripts/yarn_model/stretch_report.py` (evaluation). All result tables are generated from the run folders by `scripts/tools/final_tables.py`; because of their size the run folders are not part of the repository. All default values are listed in `docs/PARAMETER_TABLE.md`, and all runs, including failed and withdrawn ones, in `docs/REPORT_NOTES.md`.

## 4. Validation data

### 4.1 Size and Poisson's ratio of plain cotton patterns

Singal et al. (2024) machine-knitted jersey, garter, 1 x 1 rib and seed from the same cotton yarn, with 31 courses and 31 wales. They pulled each fabric to 30 N in both directions, four counted runs after one discarded run (pp. 16 to 17). Table 2 gives the values used here. Page numbers refer to the preprint arXiv:2302.13467v2, which includes the supplement.

**Table 2. Reference values for cotton (Singal et al. 2024, Supp. Tables 3, 5 and 12, pp. 25, 26 and 43)**

| Pattern | Yarn length per loop L, mm | Area per stitch A, mm² | A/L² | A/L² over jersey, cotton | Same ratio, all eight yarns of the paper | ν, pull along the courses | ν, pull along the wales |
|---|---|---|---|---|---|---|---|
| jersey | 12.28 | 7.49 | 0.0497 | 1.00 | 1.00 | 0.420 ± 0.003 | 0.412 ± 0.020 |
| garter | 16.05 | 7.00 | 0.0272 | 0.55 | 0.55 to 1.18 | 0.561 ± 0.006 | 0.177 ± 0.002 |
| 1 x 1 rib | 17.94 | 8.81 | 0.0274 | 0.55 | 0.53 to 0.79 | 0.205 ± 0.003 | 0.289 ± 0.006 |
| seed | 17.32 | 11.81 | 0.0394 | 0.79 | 0.72 to 1.06 | 0.435 ± 0.006 | 0.165 ± 0.008 |

A/L² and the ratios are computed here from the printed values. The range over all yarns (Supp. Tables 2, 3, 5 and 6, pp. 25 to 27) was added after the first model results were known. It is shown as context and is not a criterion.

The comparison has limits. The reference yarn is much thicker. The paper gives no count; the yarn is sold as 3/2 cotton, that is about 394 tex, 6.7 times the count of the model yarn. The reference jersey has a yarn length in each loop of 9.4 yarn diameters, the model jersey about 17, so the model fabric is looser. The paper does not say how the first and last courses were finished.

### 4.2 Auxetic patterns

Anas et al. (2022) knitted a zigzag pattern from 16 tex cotton with 18 turns per inch and measured 34 courses and 19 wales per inch on the finished fabric (Tables 5 and 6). They pulled an area of 100 x 100 mm along the courses. The stitch matrix was read from their Fig. 1b; the repeat of the band is an assumption. The zigzag of Liu et al. (2010) is wool, and its density is not given. It is simulated with the cotton yarn of this project and, in the tables of section 5 ("Liu zigzag"), at half the panel size, 6 x 6 instead of 12 x 12 stitches, so it is not the fabric of the paper.

The data of Anas et al. do not describe the yarn completely. 646 stitches per square inch, 3.8 mm of yarn in each stitch and a single yarn of 16 tex give 61 g/m²; their Table 6 reports 410 g/m². All twelve samples are six to ten times heavier than a single yarn allows, also those of nylon, which do not fold. Several yarns must therefore have been knitted together, but their number is not given. The simulated piece contains one seventh of the yarn of the real fabric, and its pulls are no test against the published curve.

**Two fabrics of this project.** Pattern 1 consists of blocks of 6 courses and 10 wales of knit or purl stitches; each row of blocks is shifted by 2 wales. The Miura-ori pattern consists of bands of 10 wales that move by one wale in each course and turn after 10 courses. Both were knitted from three ends of cotton yarn Ne 30 that were fed together as parallel ends, without being twisted into a folded yarn. Their total count is Ne 10. The simulation uses one single yarn of Ne 10: it has the same mass, but it is round and thicker, and its bending stiffness is up to three times higher. For this reason, and because the machine settings are not known, the size of the ratio cannot be reproduced. Each was pulled once by hand and filmed. The strains were read from the video in two ways: from marks inside the fabric, and from the outline at mid-length and the distance between the clamps. Both fabrics become wider in both readings:

| Fabric, direction of the pull | Strain | ν from marks | ν from the outline |
|---|---|---|---|
| Pattern 1, along the wales | 0.25 / 0.5 / 1.0 | −0.33 / −0.31 / −0.28 | −0.28 / −0.24 / −0.23 |
| Miura-ori, along the courses | 0.5 / 1.0 / 2.0 | −0.08 / −0.13 / −0.13 | −0.06 / −0.06 / −0.10 |

No force was measured, and the densities were not recorded. The two fabrics are therefore used only for the sign of the ratio (`data/benchmarks/own2026_pattern1_wale.csv`, `own2026_miura_course.csv`).

### 4.3 Strength

Two papers report the breaking force of cotton knits in both directions (Table 3). Both use finer yarn than the reference setting of this report. Sitotaw and Adamu (2017) do not state the width of their strips. Only ratios between fabrics are therefore compared.

**Table 3. Published maximum force and elongation at break of cotton knits**

| Source | Yarn | Fabric | Along the courses: force, N; elongation, % | Along the wales: force, N; elongation, % |
|---|---|---|---|---|
| Sitotaw and Adamu (2017), Tables 5 and 6, p. 3 | Ne 28 | jersey | 159.0; 135 | 220.8; 119 |
| | | 1 x 1 rib | 101.4; 297 | 325.0; 52 |
| Jovanović et al. (2023), pp. 8 and 9 | 20 tex, strip 50 mm wide | jersey | 137; 155 | 190; 82 |
| | | double-faced (rib type) | 95; 370 | 444; 50 |

| Ratio of the maximum forces | Sitotaw and Adamu (2017) | Jovanović et al. (2023) |
|---|---|---|
| jersey, wales over courses | 1.39 | 1.39 |
| rib, wales over courses | 3.2 | 4.7 |
| rib over jersey, along the courses | 0.64 | 0.69 |
| rib over jersey, along the wales | 1.47 | 2.34 |

The values of Sitotaw and Adamu serve as a **blind test**: they were found and the criteria were fixed before any pull with closed edges had been made. Pulls of an earlier model with open edges already existed, so the test is blind only for the final model. The test is passed if the model gives the same order of the four forces, the same order of the four elongations, and each force ratio within 30 % (UNSOURCED). The comparison with the rib-type fabric of Jovanović et al. was added after the first results and is context only. The two papers agree on three points: the order of the elongations, the ratio of the two directions in jersey, and a rib that is clearly stronger than jersey along the wales.

### 4.4 Acceptance bands

A Poisson's ratio is counted as inside if it differs from the reference value by at most 0.15, and a relaxed area ratio if it differs by at most 0.10. Both bands are the project's own choice (UNSOURCED). They are much wider than the standard deviations in Table 2. They also cover the inaccuracy of the reference tests themselves. From the raw files of Singal et al. (2024), twice the uncertainty of a measured Poisson's ratio (spread between the counted runs, and difference between their table and their raw data) is 0.030 to 0.149, depending on the fabric (`docs/REPORT_NOTES.md`, 23 December, 10:20). Only one piece was tested for each fabric and direction, so the difference between pieces is not known. As a scale, the simulation published in the reference paper itself differs from its own experiment by up to 0.15 (rib along the wales, 0.439 against 0.289, Supp. Table 12).

A qualitative check exists for random patterns: square designs with random knit and purl stitches became wider than high, whatever the degree of randomness (Chang et al. 2026, p. 11). Those fabrics were wetted and dried under light tension.

## 5. Uniaxial results

Every value in the following tables is a result of the model unless the column names a paper. The tables are generated from the simulation runs. Each cell is one relaxation and one pull of one piece; there are no repeats. The short names in the column "Run" are the names of the result folders.

### 5.1 Coverage

<!-- BEGIN table coverage (generated) -->
| Pattern | Relaxed mesh | Course pull | Wale pull | Biaxial |
| --- | --- | --- | --- | --- |
| jersey | done | done | done | done |
| garter | done | done | done | done |
| 1 x 1 rib | done | done | done | done |
| seed | done | done | done | done |
| random | done | done | done | done |
| Liu zigzag | done | done | judged, not usable yet | not run |
| Anas zigzag, original | done | done | judged, not usable yet | not run |
| Anas zigzag, transposed | done | done | judged, not usable yet | not run |
<!-- END table coverage -->

The four plain patterns and the random pattern are complete: relaxed mesh, both pulls and the biaxial test. The three published zigzags have a relaxed mesh and a pull along the courses. Their pulls along the wales were made, but too few of their steps came to rest, so they are not in the tables (`docs/REPORT_NOTES.md`, 24 December). They were also not tested biaxially, because that test starts from the flat piece and therefore cannot show the effect of folds (section 6). In the pull of the transposed zigzag of Anas et al. no yarn broke. The two fabrics knitted in this project, Pattern 1 and the Miura-ori, and the zigzag of Liu et al. with panels of full size are reported separately in sections 5.2 and 5.3.

[TO WRITE after the runs: the long and the large pieces of Pattern 1 and the Miura-ori.]

### 5.2 Relaxed state

The table shows whether each mesh reached balance, which checks it failed, and how its size compares with the cotton fabrics of section 4.1. Rows marked "bar ends" are pieces whose gripped ends were held flat for the following pull.

<!-- BEGIN table relaxation (generated) -->
| Pattern | Run | Converged | Rounds | Largest move in the last round, x R | Checks failed | Unravelled at the cut sides, loops (mean / max) | Guide fraction reached | Relaxed CPI / WPI | A/L² | A/L² over jersey | Singal et al., cotton | Singal et al., all yarns | Verdict against cotton (±0.10) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jersey | `t-jersey-12-m4` | yes | 1716 | 0.0218 | none | 0.12 / 1.73 | 0.4 | 22.1 / 16.5 | 0.0479 | 1.00 | 1.00 | n/a | reference |
| jersey, bar ends | `t-jersey-12-bc-m5` | yes | 627 | 0.00241 | none | 0.00 / 0.03 | 0.3 | 23.0 / 15.0 | 0.0506 | 1.06 | 1.00 | n/a | n/a |
| garter | `t-garter-12-m5` | yes | 2166 | 0.00682 | median interior wale spacing (loops along a course) changed by 10.8 %, beyond the 10 %; median interior course spacing (between courses) changed by 33.3 %, beyond the 10 % | 0.15 / 1.10 | 1.0 | 31.0 / 15.3 | 0.0383 | 0.80 | 0.55 | 0.55 to 1.18 | OUT |
| garter, bar ends | `t-garter-12-bw-m4` | yes | 221 | 0.00193 | median interior course spacing (between courses) changed by 18.7 %, beyond the 10 % | 0.03 / 0.09 | 1.0 | 27.4 / 15.6 | 0.0427 | 0.89 | 0.55 | 0.55 to 1.18 | n/a |
| 1 x 1 rib | `t-rib-12-m5` | yes | 2277 | 0.00183 | median interior wale spacing (loops along a course) changed by 11.9 %, beyond the 10 %; median interior course spacing (between courses) changed by 11.4 %, beyond the 10 % | 0.14 / 1.68 | 1.0 | 19.8 / 27.9 | 0.0249 | 0.52 | 0.55 | 0.53 to 0.79 | IN |
| seed | `t-seed-12-m5` | yes | 686 | 0.00865 | median interior wale spacing (loops along a course) changed by 23.1 %, beyond the 10 %; median interior course spacing (between courses) changed by 21.0 %, beyond the 10 % | 0.03 / 0.22 | 1.0 | 17.9 / 13.4 | 0.0492 | 1.03 | 0.79 | 0.72 to 1.06 | OUT |
| random | `t-random-12-m4` | yes | 1511 | 0.00121 | median interior wale spacing (loops along a course) changed by 10.8 %, beyond the 10 %; median interior course spacing (between courses) changed by 17.8 %, beyond the 10 % | 0.10 / 0.88 | 1.0 | 26.0 / 18.5 | 0.0349 | 0.73 | n/a | n/a | n/a |
| random, bar ends | `t-random-12-bw-m4` | yes | 595 | 0.00126 | none | 0.01 / 0.20 | 0.9 | 23.5 / 15.9 | 0.0452 | 0.94 | n/a | n/a | n/a |
| Liu zigzag | `t-liu-24-m4` | yes | 921 | 0.00494 | none | 0.11 / 2.35 | 0.8 | 22.1 / 15.2 | 0.0502 | 1.05 | n/a | n/a | n/a |
| Liu zigzag, bar ends | `t-liu-24-bc-m4` | yes | 708 | 0.00281 | none | -0.00 / -0.00 | 0.8 | 22.0 / 15.3 | 0.0499 | 1.04 | n/a | n/a | n/a |
| Anas zigzag, original | `t-anas-24-o-m4` | yes | 1719 | 0.00614 | median interior wale spacing (loops along a course) changed by 14.7 %, beyond the 10 % | 0.13 / 0.97 | 1.0 | 38.7 / 24.3 | 0.0457 | 0.95 | n/a | n/a | n/a |
| Anas zigzag, original, bar ends | `t-anas-24-o-bw-m4` | yes | 625 | 0.0077 | none | 0.03 / 0.70 | 0.4 | 35.1 / 20.1 | 0.0607 | 1.27 | n/a | n/a | n/a |
| Anas zigzag, transposed | `t-anas-24-w-m4` | yes | 1068 | 0.00482 | median interior wale spacing (loops along a course) changed by 13.8 %, beyond the 10 % | 0.18 / 1.90 | 1.0 | 37.7 / 25.0 | 0.0455 | 0.95 | n/a | n/a | n/a |
<!-- END table relaxation -->

The four plain patterns were relaxed with a yarn modulus of 1973 MPa (13.5 cN/tex), the other pieces and all pulls with 1900 MPa. At rest the yarn is strained by less than 0.02 %, and the bending stiffness is the same in both, so the difference should not matter; this was not tested.

The relaxed area of rib lies inside the band (0.52 against 0.55). Garter (0.80 against 0.55) and seed (1.03 against 0.79) lie outside: both are larger than the cotton fabrics. The model rib narrows by 43 % (from the 16 wales per inch of the input, `docs/PARAMETER_TABLE.md`, to 27.9), more than the 30 % of Spencer (2001, p. 68), and the model garter shortens by 29 % along the wales (from 22 to 31.0 courses per inch), the direction he describes (p. 78).

The curl was measured as the angle through which the fabric surface turns from one edge to the other (median over the courses or over the wales; `docs/REPORT_NOTES.md`, 22 December, 22:55). Jersey turns by 493° from side to side, towards the back, and by 101° from bottom to top, towards the face. These are the directions given by Spencer (2001, p. 63); the size of the angles was not compared with a measurement. Seed (5° and 8°) and rib (22° and 12°) lie nearly flat. Garter remains domed, with 39° from side to side and 52° from bottom to top.

**Fold of a knitted fabric.** Pattern 1 (section 4.2) was relaxed as a piece of 20 wales and 24 courses, that is one repeat wide, with the default yarn and density (`docs/REPORT_NOTES.md`, 24 December, folds of the two own fabrics). It folds in both directions. Seen from above, one stitch has 0.36 of the width and 0.54 of the height of a stitch in relaxed plain jersey. A piece twice as wide (two repeats, 24 x 40 stitches) gives 0.33 and 0.53. In the knitted fabric the video gives 0.31 and 0.54, with an uncertainty of about 15 %. No value was fitted, but the density of the knitted fabric was not measured, so the 22 courses and 16 wales per inch of the model are an assumption. Four runs of the one-repeat piece that differ only slightly in their yarn lengths (section 5.2, yarn rule) come to rest at nearly the same energy with widths of 0.25 to 0.36 and heights of 0.48 to 0.54 (`docs/REPORT_NOTES.md`, 25 December, 16:26). The folded width is therefore known only to about ±0.06. A larger piece (36 x 40 stitches), whose fold was guided by the faster solver on graphics cards, came to rest at 0.37 and 0.44 (`docs/REPORT_NOTES.md`, 26 December, 17:32). By the rule fixed beforehand it is not used further, because its height differs from the wide piece by more than 0.05. A free piece twice as long (48 courses) also bends as a whole and measures 0.23 and 0.33, which is therefore not the depth of the folds alone. The agreement concerns the size only: the small free piece folds into one irregular bundle, whereas the fabric, about seven repeats wide, shows regular ridges. The Miura-ori piece of 20 wales and 20 courses also folds by itself, into a deep zigzag. Its stitch has 0.68 to 0.72 of the height; the width is 0.11 of plain jersey between the first and the last stitch and 0.31 by the outline, because a piece of one repeat ends in half a fold. The fabric (0.24 and 0.69) lies inside this range. With its ends held flat the same piece folds less (0.37 and 0.77).

![Pattern 1 as knitted, simulated at rest, six views](img/own_pattern1_views.png)

![Miura-ori as knitted, simulated at rest with free ends, six views](img/own_miura_views.png)

Figure 1 shows each relaxed mesh from six sides (red knit, green purl, grey edge yarn), Figure 2 the change of yarn length in each loop, and Figure 3 the strain of the fabric and of the yarn.

| | Figure 1: relaxed yarn mesh | Figure 2: change of yarn length | Figure 3: fabric strain and yarn strain |
|---|---|---|---|
| jersey | ![mesh, jersey](img/final_mesh_jersey.png) | ![yarn length, jersey](img/final_yarn_length_change_jersey.png) | ![strain, jersey](img/final_strain_jersey.png) |
| garter | ![mesh, garter](img/final_mesh_garter.png) | ![yarn length, garter](img/final_yarn_length_change_garter.png) | ![strain, garter](img/final_strain_garter.png) |
| 1 x 1 rib | ![mesh, rib](img/final_mesh_rib.png) | ![yarn length, rib](img/final_yarn_length_change_rib.png) | ![strain, rib](img/final_strain_rib.png) |
| seed | ![mesh, seed](img/final_mesh_seed.png) | ![yarn length, seed](img/final_yarn_length_change_seed.png) | ![strain, seed](img/final_strain_seed.png) |

<!-- BEGIN table fields (generated) -->
| Pattern | Yarn per loop, mm | Loops matched | Yarn-length change per loop, median size | 90th percentile of the size | Largest loss | Largest gain | Largest yarn axial strain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| jersey | 6.07 | 138 | 3.4 % | 8.7 % | -17.2 % (course 11, wale 9) | +68.7 % (course 11, wale 4) | 0.014 % |
| garter | 5.96 | 138 | 1.8 % | 11.0 % | -28.4 % (course 0, wale 6) | +32.0 % (course 11, wale 2) | 0.018 % |
| 1 x 1 rib | 6.86 | 144 | 0.8 % | 5.2 % | -22.4 % (course 11, wale 2) | +45.8 % (course 11, wale 1) | 0.011 % |
| seed | 7.39 | 144 | 0.3 % | 2.1 % | -11.3 % (course 11, wale 0) | +13.8 % (course 0, wale 6) | 0.013 % |
| random | 6.19 | 142 | 2.3 % | 7.2 % | -17.0 % (course 11, wale 3) | +13.5 % (course 1, wale 10) | 0.019 % |
| Liu zigzag | 6.19 | 572 | 3.6 % | 8.0 % | -22.0 % (course 22, wale 0) | +51.9 % (course 23, wale 11) | 0.022 % |
| Anas zigzag, original | 3.88 | 568 | 2.4 % | 6.5 % | -30.1 % (course 22, wale 0) | +33.2 % (course 23, wale 4) | 0.017 % |
| Anas zigzag, transposed | 3.88 | 564 | 3.0 % | 8.7 % | -27.8 % (course 23, wale 8) | +53.1 % (course 23, wale 17) | 0.016 % |
<!-- END table fields -->

Most of the yarn moves near the edges (values by position: `docs/REPORT_NOTES.md`, 22 December, 22:55). In the first and last course the median change is 14.5 % (jersey), 11.0 % (garter), 5.4 % (rib) and 2.7 % (seed). In the 100 inner stitches it is 3.1 %, 1.4 %, 0.5 % and 0.2 %, and the largest inner changes are 14.5 %, 15.9 %, 6.0 % and 1.9 %. The largest change of all, +68.7 %, belongs to a stitch in the last course of jersey. The yarn itself is hardly stretched: its largest axial strain is 0.018 %, against a breaking strain of 6.25 %. The loops therefore change their length because yarn slides from one loop to the next, not because it stretches. The project also expected that yarn moves from stretched to compressed areas of the fabric and so helps to fold it. This is not shown: in the relaxed Pattern 1 there is no clear link, and in the Miura-ori the stretched areas hold more yarn and not less (`docs/REPORT_NOTES.md`, 25 December, 00:55). The idea was also put into the model as a rule: before the free relaxation, stretched areas give yarn and compressed areas of the same course collect it, at one, three and six times the stretch of the sheet model (the strength is an assumption, UNSOURCED). In Pattern 1 this moved 0.2, 0.6 and 1.2 % of the yarn of a stitch (median). During the relaxation most of it slid back: the correlation between the yarn given and the yarn held at rest is 0.13, 0.17 and 0.24, below the limit of 0.30 fixed in advance. The fold did not change in step with the strength; at the largest one it was the same as without the rule (`docs/REPORT_NOTES.md`, 25 December, 13:42 and 16:26). In the Miura-ori the rule could hardly act, and its pulls along the courses stay without a sign at all three strengths (+0.010, −0.009 and +0.001 at a strain of 2.0; 26 December, 01:25). The pulls of Pattern 1 are not decided at any strength (section 5.3).

The next table shows how the relaxed state depends on friction. These runs were made with an earlier form of the edges, in which the yarn turns at the sides. Both friction coefficients were computed with the same edges, so within a pattern only the friction differs.

<!-- BEGIN table friction (generated) -->
| Pattern | Run | Friction coefficient | Checks failed | Unravelled at the cut sides, loops (mean / max) |
| --- | --- | --- | --- | --- |
| jersey | `t-jersey-12-m2` | 0.2 | median interior wale spacing (loops along a course) changed by 225.2 %, beyond the 10 %; median interior course spacing (between courses) changed by 186.6 %, beyond the 10 % | 3.56 / 11.74 |
| jersey | `t-jersey-12-m3` | 0.5 | none | 0.16 / 1.73 |
| garter | `t-garter-12-m2` | 0.2 | median interior wale spacing (loops along a course) changed by 18.2 %, beyond the 10 %; median interior course spacing (between courses) changed by 42.8 %, beyond the 10 % | 0.50 / 4.41 |
| garter | `t-garter-12-m3` | 0.5 | median interior course spacing (between courses) changed by 23.0 %, beyond the 10 % | 0.03 / 0.06 |
| 1 x 1 rib | `t-rib-12-m2` | 0.2 | median interior wale spacing (loops along a course) changed by 42.5 %, beyond the 10 %; median interior course spacing (between courses) changed by 40.3 %, beyond the 10 % | 2.47 / 11.79 |
| 1 x 1 rib | `t-rib-12-m3` | 0.5 | median interior course spacing (between courses) changed by 12.0 %, beyond the 10 % | 0.07 / 1.37 |
| seed | `t-seed-12-m2` | 0.2 | median interior wale spacing (loops along a course) changed by 39.7 %, beyond the 10 % | 0.20 / 2.05 |
| seed | `t-seed-12-m3-c` | 0.5 | median interior wale spacing (loops along a course) changed by 26.8 %, beyond the 10 %; median interior course spacing (between courses) changed by 14.9 %, beyond the 10 % | 0.06 / 0.92 |
| random | `t-random-12-m2` | 0.2 | median interior wale spacing (loops along a course) changed by 19.3 %, beyond the 10 %; median interior course spacing (between courses) changed by 36.7 %, beyond the 10 % | 0.39 / 2.03 |
| Liu zigzag | `t-liu-24-m3` | 0.5 | none | 0.08 / 1.33 |
| Anas zigzag, transposed | `t-anas-24-w-m3-c` | 0.5 | median interior wale spacing (loops along a course) changed by 14.6 %, beyond the 10 % | 0.18 / 1.88 |
<!-- END table friction -->

With a coefficient of 0.2 jersey and rib lost their loop structure: at the cut sides the yarn had left its original loops over a length of 3.56 and 2.47 loops on average, and of almost 12 loops, a full course, at the worst place. Garter crumpled and lost up to 4.41 loops. Seed and random lost at most 2.05 loops. With a coefficient of 0.5 the mean loss is below 0.2 loops in every pattern of the table.

### 5.3 Poisson's ratio against the reference test

The model value is the slope of the fitted line under the conditions of section 3.6. The columns headed "Curve" compare the whole curve and not only its slope. A slope can agree by chance when the curve does not, so both must be read together.

<!-- BEGIN table uniaxial (generated) -->
| Pattern | Pull | ν model (preconditioned) | ν Singal et al. | Verdict (±0.15) | Curve RMS | Curve mean, model − paper | Points | Strain range | Strain at the force cap, model / paper | Free length at step 0, mm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jersey | course | 0.535 | 0.420 | IN | 1.001 | -0.962 | 28 | 0.05 to 0.59 | 1.00 / 0.59 | 12.53 |
| jersey | wale | 0.407 | 0.412 | IN | 0.862 | -0.817 | 10 | 0.03 to 0.21 | 0.72 / 0.21 | 7.71 |
| garter | course | 0.513 | 0.561 | IN | 0.415 | -0.407 | 28 | 0.07 to 0.61 | 1.15 / 0.61 | 11.96 |
| garter | wale | 0.271 | 0.177 | IN | 0.143 | 0.102 | 40 | 0.03 to 0.81 | 0.91 / 0.81 | 6.49 |
| 1 x 1 rib | course | 0.484 | 0.205 | OUT | 0.195 | 0.178 | 69 | 0.05 to 1.41 | 1.35 / 1.91 | 7.51 |
| 1 x 1 rib | wale | 0.353 | 0.289 | IN | 0.171 | 0.116 | 26 | 0.03 to 0.53 | 0.97 / 0.53 | 9.51 |
| seed | course | 0.765 | 0.435 | OUT | 0.179 | 0.148 | 29 | 0.05 to 0.61 | 1.10 / 0.61 | 16.54 |
| seed | wale | 0.378 | 0.165 | OUT | 0.288 | 0.215 | 30 | 0.03 to 0.61 | 0.73 / 0.61 | 10.58 |
| random | course | 0.419 | n/a | not validated | n/a | n/a | n/a | n/a | 1.39 / n/a | 6.84 |
| random | wale | 0.409 | n/a | not validated | n/a | n/a | n/a | n/a | 0.84 / n/a | 7.75 |
| Liu zigzag | course | 0.638 | n/a | not validated | n/a | n/a | n/a | n/a | 1.12 / n/a | 8.17 |
| Anas zigzag, original | course | 1.185 | n/a | not validated | n/a | n/a | n/a | n/a | 0.57 / n/a | 14.10 |
| Anas zigzag, transposed | course | n/a | n/a | not validated | n/a | n/a | n/a | n/a | n/a / n/a | 3.71 |
<!-- END table uniaxial -->

<!-- BEGIN table score (generated) -->
Score over the 8 cells that have a published value: 5 inside the band; RMS difference 0.181; mean difference (model minus paper) +0.130; correlation coefficient 0.59. For comparison, one constant equal to the mean of the published values (0.333), which uses no model at all, scores 5 inside the band and an RMS difference of 0.136.
<!-- END table score -->

Five of the eight cells lie inside the band. One constant value for all fabrics also reaches five and has a smaller RMS difference. Slope and curve disagree in both jersey pulls and in garter along the courses: the slopes are inside the band, but the curves lie far below the published ones (mean differences −0.962, −0.817 and −0.407), because the small curled piece first becomes wider.

**The score depends on where the strain starts to count.** Here it starts at the first step above 1 % of the force limit, so that the uncurling of the piece is left out; this limit is UNSOURCED. Singal et al. count from the rest length at zero force (paper p. 17). Counted from the start of the pull, 5 of 8 cells lie inside the band with an RMS difference of 0.127; counted from 5 % of the limit, 1 of 8 with 0.633 (`docs/REPORT_NOTES.md`, 24 December, free length). This was found after the results. The score above is therefore not changed, but it is not robust.

**The reference fabric itself.** The comparison above sets our yarn against another one. The fabric of Singal et al. (2024) was therefore also built from the yarn data that they measured (diameter, bending stiffness, compression and yarn length for each stitch), 24 x 24 stitches, and pulled to their force for each stitch. Their stitch sizes and ratios were not used, and the rule was fixed before the pulls (`docs/REPORT_NOTES.md`, 24 December, 12:36, and 25 December, 00:12 and 07:00). Strains are counted from rest, as in the paper.

| Pattern, pull (`docs/REPORT_NOTES.md`, 25 December, 07:00) | Area of a stitch, model against paper | ν model | ν Singal et al. | Settled steps | Strain at the force limit, model / paper |
|---|---|---|---|---|---|
| jersey, courses | −12 % | not possible, the rolled ends overlap | 0.420 | - | - |
| jersey, wales | −12 % | 0.167 | 0.412 | 100 % | 0.24 / 0.22 |
| seed, courses | −3 % | 0.443 | 0.435 | 100 % | 1.17 / 0.61 |
| seed, wales | −3 % | 0.203 | 0.165 | 72 % | 0.85 / 0.63 |
| garter, courses * | +30 % | 0.474 | 0.561 | 100 % | 1.03 / 0.61 |
| garter, wales * | +30 % | 0.270 | 0.177 | 43 % | 0.89 / 0.84 |
| 1 x 1 rib, courses * | −5 % | 0.184 | 0.205 | 100 % | 3.15 / 1.92 |
| 1 x 1 rib, wales * | −5 % | 0.383 | 0.289 | 72 % | 0.80 / 0.54 |

\* The relaxed piece stopped at the tolerance of the solver and not by the stall rule; by the rule these cells are readings and not part of the score.

By the rule only jersey and seed count: two of three values lie within 0.15, with a root-mean-square difference of 0.143; one constant reaches two of three and 0.122. Over all six pulls in which at least half of the steps settled, five are inside and the difference is 0.114, while one constant reaches four and 0.138. The model is thus closer than a constant only in the wider count, and six values are too few for a statistical statement. The gain against our own yarn is clear for seed, which is the worst pattern of the main table and is right here in both directions (`docs/REPORT_NOTES.md`, 25 December, 07:00). Two faults remain: jersey along the wales is far too low, and along the courses the model stretches 64 to 90 % further than the fabric at the same force (`docs/REPORT_NOTES.md`, 25 December, 07:00).

**Influence of the history and of the friction law.** A laboratory works a sample before the test (section 2.5). In a last series, planned with a fixed rule, six pieces were therefore stretched across the later pull to 0.3, let go and relaxed, with a friction coefficient of 0.36 and a friction law that does not creep (`docs/REPORT_NOTES.md`, 24 December, 08:43, and 25 December, 01:35). Working brings the shape of the stitches nearer to the real fabrics: the width of a seed stitch over its height becomes 1.61 (before 1.33, cotton fabric 1.9), and the width of a rib stitch 0.151 of its yarn length (0.131, fabric 0.157). The series does not replace the results above, because only the two rib pieces could be pulled: in the others the cut sides unravel when the piece is let go, and the loose ends overlap between the clamps, or the piece did not come to rest. With two further pulls of pieces that were not worked, four values exist: rib 0.272 along the wales and 0.354 along the courses, jersey along the courses 0.558, garter along the wales 0.058. All four are within 0.15 of Singal et al. (2024), but so is one constant. The more useful result concerns the solver: with this friction law 88 % of the steps of garter and 91 % of rib along the wales come to rest, instead of 56 % and 76 %. The forces that do not settle in the main series are therefore largely an effect of its friction law, which gives way slowly.

**Zigzag of Liu et al. (2010).** The zigzag was relaxed in the default cotton yarn at half the panel size of the paper (panels of 6 courses and 6 wales instead of 12 and 12; 24 x 24 stitches, 2 x 2 repeats, side ends held flat) and pulled along the courses to the first yarn break. All 157 steps came to rest, and the first yarn broke at 65.9 N. The model fabric is not auxetic: the ratio from the outline at half length is +0.04 at a strain of 0.33 and +0.03 at 1.0. This is not a test against the strongest fabric of Liu et al. (Fig. 6, p. 862), which has the full panels and reaches −0.50 at 0.33. The panel size matters much: with half the wales the paper gives −0.20, with half the courses −0.02. Panels halved in both directions were not measured. At the full panel size (one repeat, 24 x 24 stitches) the model folds deeper when the ends are held flat: 0.28 of the flat size along the courses and 0.82 along the wales, against 0.35 and 0.93 with half the panels (`docs/REPORT_NOTES.md`, 25 December, 09:10). The fold along the wales is still too weak. Pulled along the courses, this piece keeps its width up to a strain of 0.7 and is then wider than at rest up to a strain of 5.2; the largest widening is 4.6 % at 3.6. All 200 steps before the first yarn break came to rest. The ratio is −0.009 at a strain of 1.5 and −0.012 at 2.0. This is not below the limit of −0.03, so the piece is not called auxetic. The paper measured −0.36 and −0.30 at these strains. The larger panels thus move the result in the direction of the paper, and the fabric stays wider over the whole range of strain that the paper tested, but the size of the effect is about one twentieth of the measured one (`docs/REPORT_NOTES.md`, 25 December, 20:50). Four pulls of the Miura-ori piece with slightly different starts differ by about ±0.01 in this ratio (`docs/REPORT_NOTES.md`, 26 December, 01:25). A ratio of −0.01 from one run can therefore not be told from zero; the step from the half to the full panels (from +0.026 to −0.012 at 2.0) is larger than this scatter. The widening is also no proof of an effect of the folds: plain jersey of 24 x 20 stitches, pulled in the same way, widens more. It is 16.2 % wider than at rest at a strain of 1.5 and 12.0 % at 2.0 (ratio −0.11 and −0.06, all steps settled), and narrower only from 2.4 on. By the question fixed before this run, the pull cannot tell the folded zigzag from jersey; the zigzag only stays wider for longer (`docs/REPORT_NOTES.md`, 26 December, 08:46). The reason for the positive ratio of the smaller panels can be seen on the mesh. The relaxed piece with half the panels has 0.40 of its built length along the courses, but all of its built length along the wales. It closes into straight pleats, which open like an accordion without a change of width. The fold angles of the real fabric (their Table 1 and eq. 3, pp. 858 and 859) give 0.41 along the courses and about 0.6 along the wales. The model therefore finds the first of the two folds in the right size and misses the second. Only the two together can widen the fabric when it is pulled. The yarn, the density and the size of the piece differ from the paper, so it is not known how much of the difference comes from the model itself (`docs/REPORT_NOTES.md`, 24 December, pb-liu-24-course-bc-m4).

**Endless repeats.** A cut piece is small and has edges. The sign was therefore also tested on one repeat that is continued without end in both directions, without edges, clamps or rolls, by a rule fixed before the runs (`docs/REPORT_NOTES.md`, 24 December, 05:54 and 19:50). Each repeat was folded without friction, as a fabric that has been worked until it rests, and then pulled to a strain of 0.20 with a friction coefficient of 0.36. The fabrics that are not auxetic come out right: along the wales the model gives +0.53 for plain jersey and +0.17 and +0.20 for the two narrow zigzags of Tiritoğlu et al. (2021), who measured +0.51, +0.37 and +0.30. **None of the auxetic knits comes out auxetic.** The foldable knit of the same paper gives +0.16 instead of −0.20, and a deep zigzag of Gonçalves et al. (2018) about zero (+0.01 and +0.06) instead of −0.15 along the wales and −0.60 along the courses. The Miura-ori of this project folds without friction to 0.28 x 0.32 of plain jersey, much deeper along the wales than the fabric (0.24 x 0.69), and so fails the test before the pull. Pattern 1 folds so deeply that one repeat reaches over the next but one, where the method is no longer reliable; it was not read. The mesh shows what is missing: when the foldable knit is pulled along the wales, the folds along the pull open by 14 %, but those across it do not open (−1 %). In the model the two folds open one after the other and not together (step 4 of section 2.3).

**Miura-ori of this project.** The cut piece (20 x 20 stitches, one repeat, side ends held flat) was pulled along the courses to a strain of 6.9; 234 of 238 steps came to rest, and the first yarn broke at 13.2 N. The width at mid-length does not change: the ratio is +0.001 at a strain of 1.5 and +0.002 at 2.0, where the video of the fabric gives −0.06 to −0.13. By the rule of section 3.6 this is no sign. As in the zigzag of Liu et al., the folds along the pull open like an accordion (`docs/REPORT_NOTES.md`, 24 December, 21:20). A piece twice as long (20 x 40 stitches, two repeats, free folded ends) gives the same answer: +0.017 at 1.5 and +0.013 at 2.0, all steps up to there at rest. It becomes 2.7 % narrower and never wider (`docs/REPORT_NOTES.md`, 26 December, 10:05).

**Pattern 1 of this project.** The piece that folds like the knitted fabric (24 x 20 stitches, free ends, section 5.2) was pulled along the wales between clamps that hold it as it lies, beside a jersey piece of the same size, yarn and start (`docs/REPORT_NOTES.md`, 24 December, 21:30, and 25 December, 09:10). By the rule of section 3.6 the result is not decided, because only 31 % of the steps up to a strain of 1.0 came to rest. The two pieces nevertheless behave very differently. The ratio of jersey is +0.42 at a strain of 0.5; it has lost 10 % of its width at 0.29 and 25 % at 0.59. The folded Pattern 1 gives −0.04 at 0.5 and −0.01 at 1.0. Three more pieces that differ only slightly in their yarn lengths (yarn rule, section 5.2) give +0.26, +0.11 and +0.12 at 0.5, so a single value of this fabric is known only to about ±0.15 (`docs/REPORT_NOTES.md`, 26 December, 04:05). All four pieces share one result: at a strain of 0.5 their mean width lies between −5.6 and +14.9 % of the width at rest, while jersey has lost 15.7 %. In the model, folding thus reduces the narrowing of a normal knit or removes it, but no piece widens by the rule, whereas the knitted fabric does (−0.24 and −0.23). Only 3 mm of the piece lie free between the clamps, so the width is held back. A piece twice as long (48 courses, 10 mm free) was therefore pulled in the same way (`docs/REPORT_NOTES.md`, 26 December, 10:05). It is wider than at rest from a strain of 0.1 to the end of the computed pull at 1.0: by 2.8 % at 0.5 and at most by 6.6 % at mid-length. The ratio at 0.5 is −0.06, the first value of this fabric below the limit of −0.03. But none of its steps came to rest, so by the rule this piece is not decided either, and its widening must not be used as a result. Plain jersey of the same size, pulled in the same way, is 29 % narrower at a strain of 0.5 (ratio +0.58) and narrows from the first step, with every step up to the first yarn break at rest (`docs/REPORT_NOTES.md`, 26 December, 12:52). The same piece with its ends relaxed flat is hardly folded; it is not decided either and reads positive.

![Zigzag of Liu et al. pulled along the courses to a strain of 1.0, six views](img/final_liu_pull.png)

**Figure 4. Poisson's ratio against the grip force, model and Singal et al. (2024).** The strains are zero at the first loaded step.

![jersey](img/final_nu_force_jersey.png)
![garter](img/final_nu_force_garter.png)
![1 x 1 rib](img/final_nu_force_rib.png)
![seed](img/final_nu_force_seed.png)

The next table looks at the beginning of each pull, where the folds and the curl are opened.

<!-- BEGIN table start (generated) -->
| Pattern | Pull | ν Singal et al., first point (at strain) | Sign of the published curve | ν model, first loaded step (at strain) | ν model from step 0 up to the knee, range | Steps before the knee with ν < 0 |
| --- | --- | --- | --- | --- | --- | --- |
| jersey | course | 0.11 at 0.03 | positive from the start | -0.79 at 0.05 | -0.73 to 0.10 | 18 of 20 |
| jersey | wale | 0.67 at 0.03 | positive from the start | -0.64 at 0.02 | -0.69 to 0.28 | 10 of 29 |
| garter | course | 0.14 at 0.03 | positive from the start | -0.07 at 0.05 | 0.03 to 0.30 | 0 of 24 |
| garter | wale | -0.02 at 0.03 | positive from strain 0.07 | -0.02 at 0.03 | -1.90 to 0.22 | 17 of 38 |
| 1 x 1 rib | course | -0.09 at 0.03 | positive from strain 0.41 | 0.03 at 0.03 | 0.03 to 0.16 | 0 of 55 |
| 1 x 1 rib | wale | -0.40 at 0.03 | positive from strain 0.21 | -0.07 at 0.02 | -0.27 to 0.28 | 9 of 40 |
| seed | course | -0.34 at 0.03 | positive from strain 0.09 | 0.29 at 0.05 | 0.11 to 0.49 | 0 of 26 |
| seed | wale | 0.06 at 0.03 | positive from the start | 0.99 at 0.02 | -0.07 to 0.58 | 2 of 31 |
| random | course | n/a | n/a | -0.07 at 0.04 | -0.00 to 0.14 | 2 of 46 |
| random | wale | n/a | n/a | -1.35 at 0.03 | -0.33 to 0.57 | 6 of 31 |
| Liu zigzag | course | n/a | n/a | 0.06 at 0.02 | 0.01 to 0.07 | 0 of 116 |
| Anas zigzag, original | course | n/a | n/a | 1.07 at 0.02 | -0.11 to 0.22 | 25 of 43 |
| Anas zigzag, transposed | course | n/a | n/a | no loaded step before the break | 0.01 to 0.03 | 0 of 47 |
<!-- END table start -->

At the first loaded step the sign agrees with the published curve in three of the eight pulls: garter along the wales (both close to zero), rib along the wales (both negative) and seed along the wales (both positive). It is opposite in both jersey pulls and in garter, rib and seed along the courses.

### 5.4 The two phases

Each pull is divided at the knee of its force-extension curve. The status in brackets states whether a value of the second phase may be used. The last column shows how much curl or folding is left in the middle of the piece.

<!-- BEGIN table phases (generated) -->
| Pattern | Pull | Knee, grip strain | Knee, N | Phase 1 ν, model | Phase 1 ν, Singal et al. | Phase 2 ν (status) | Phase 1 / 2 ν without the edge stitches | Overall ν from step 0 | Height over the flat build, step 0 / last step before the break |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jersey | course | 1.05 | 2.9 | 0.673 | 0.430 | 3.19 (ill-conditioned: not a result) | 0.75 / 3.53 | 1.05 | 9.0 / 2.8 |
| jersey | wale | 0.60 | 6.8 | 0.402 | 0.485 | 0.38 (not comparable with Singal: 1 point(s) in the force window) | 0.01 / 0.09 | 0.22 | 7.6 / 4.0 |
| garter | course | 1.25 | 4.4 | 0.454 | 0.595 | 1.68 (ill-conditioned: not a result) | 0.46 / 1.78 | 0.36 | 5.1 / 1.2 |
| garter | wale | 0.78 | 6.5 | 0.230 | 0.215 | -0.58 (in Singal's force range in part: 3 points; value integrated to the break) | 0.17 / -0.07 | -0.12 | 4.8 / 4.8 |
| 1 x 1 rib | course | 2.76 | 3.0 | 0.290 | 0.217 | 2.36 (ill-conditioned: not a result) | 0.28 / 2.39 | 0.25 | 3.9 / 1.8 |
| 1 x 1 rib | wale | 0.82 | 5.6 | 0.421 | 0.286 | -0.45 (ill-conditioned: not a result) | 0.57 / 2.68 | -0.07 | 3.1 / 6.4 |
| seed | course | 1.35 | 6.3 | 0.513 | 0.489 | 3.04 (ill-conditioned: not a result) | 0.51 / 2.49 | 0.37 | 3.2 / 0.8 |
| seed | wale | 0.64 | 7.3 | 0.453 | 0.210 | 1.14 (ill-conditioned: not a result) | 0.57 / 0.52 | 0.45 | 1.8 / 5.2 |
| random | course | 2.35 | 3.6 | 0.266 | n/a | 2.24 (ill-conditioned: not a result) | 0.25 / 1.78 | 0.26 | 7.6 / 1.9 |
| random | wale | 0.64 | 6.9 | 0.411 | n/a | 0.29 (in Singal's force range in part: 2 points; value integrated to the break) | 0.54 / 0.76 | 0.16 | 4.2 / 5.5 |
| Liu zigzag | course | 5.85 | 10.0 | 0.143 | n/a | 3.35 (ill-conditioned: not a result) | 0.14 / 3.24 | 0.15 | 10.3 / 2.9 |
| Anas zigzag, original | course | 2.20 | 2.0 | 0.419 | n/a | 1.90 (ill-conditioned: not a result) | 0.46 / 1.91 | 0.27 | 12.5 / 2.6 |
| Anas zigzag, transposed | course | 2.40 | 0.0 | 0.021 | n/a | 0.07 (in Singal's force range in part: 3 points; value integrated to the break) | 0.02 / 0.03 | 0.02 | 15.6 / 10.4 |
<!-- END table phases -->

The work-weighted ratio of the first phase is positive in all eight pulls, from 0.230 to 0.673. Weighted by work, the thesis of section 2.5 is therefore not visible. The reason lies in the measure: the curl opens at almost no force. Single steps are negative: before the knee the ratio counted from the curled piece is below zero in 18 of 20 steps of jersey along the courses, 10 of 29 of jersey along the wales, 17 of 38 of garter along the wales, 9 of 40 of rib along the wales and 2 of 31 of seed along the wales. Very little work is done in these steps, so they hardly count in the weighted value. No value of the second phase is reliable enough to be used.

**Length of the auxetic phase.** The next table counts from the resting, curled piece and gives the strain up to which it stays wider than at rest by more than 0.2 % (UNSOURCED), without a gap from the start (`scripts/tools/auxetic_phase.py`; strain = extension over the distance between the inner edges of the clamps). The last two columns give the first and the later runs of Singal et al. (2024), from their raw files (strain between the clamp marks, narrowest width between two pins).

| Pattern, pull (`docs/REPORT_NOTES.md`, 25 December, 00:55) | Model, outline at mid-length: wider until (largest widening) | Model, narrowest width | Work used until then, share of the work to the first break | Settled steps | Singal, first run | Singal, mean of the later runs |
|---|---|---|---|---|---|---|
| jersey, courses | 0.87 (+10.6 %) | 1.12 (+35.3 %) | 6.6 % | 18 of 18 | 0 | 0.01 |
| jersey, wales | 0.25 (+4.2 %) | 0.25 (+5.0 %) | 1.7 % | 10 of 10 | 0 | 0 |
| garter, courses | 0 | 0 | - | - | 0.08 | 0.01 |
| garter, wales | 0.72 (+19.0 %) | 0.39 (+6.9 %) | 3.6 % | 13 of 22 | 0.26 | 0.07 |
| 1 x 1 rib, courses | 0 | 0 | - | - | 0.29 | 0.38 |
| 1 x 1 rib, wales | 0.17 (+0.7 %) | 0.22 (+1.5 %) | 0.5 % | 9 of 9 | 0.32 | 0.19 |
| seed, courses | 0 | 0 | - | - | 0.15 | 0.08 |
| seed, wales | 0.31 (+10.3 %) | 0 | 2.4 % | 7 of 12 | 0 | 0 |
| random, courses | 0 | 0 | - | - | n/a | n/a |
| random, wales | 0.46 (+11.3 %) | 0 | 2.0 % | 0 of 15 | n/a | n/a |

In the model jersey, garter and rib widen first along the wales by both measures, and jersey along the courses; this takes at most 7 % of the work. Seed and the random fabric widen by one measure only. Garter, rib, seed and the random fabric narrow from the first step along the courses, where the real garter, rib and seed widen a little. The first step of these pulls is 0.05 to 0.07 long, so a shorter phase would be missed. The long phase of the model jersey is an effect of its size: a free piece of 12 stitches is one roll, while in the reference strip only the edges curl. The two fabrics knitted for this project stay wider than at rest up to the end of their tests, at strains of 1.29 (Pattern 1, along the wales) and 2.97 (Miura-ori, along the courses; `docs/REPORT_NOTES.md`, 25 December, 00:55).

**Does every fabric widen first?** To test the thesis as a whole, a criterion was fixed before the measure was calculated for any pull (`docs/REPORT_NOTES.md`, 25 December, 10:18). The width is now the mean width of the whole free piece, not of one place. A pull passes if this width rises by at least 1.0 % above rest, in an unbroken run of three or more steps that begins at a strain of 0.12 or less, with at least half of these steps settled, before the first yarn breaks (limits UNSOURCED). A fabric passes if it does so along the courses or along the wales. Missing directions were computed for this test from the relaxed, curled piece.

| Fabric, 12 x 12 stitches (`docs/REPORT_NOTES.md`, 25 December, 10:20 and 14:15) | Widens first in at least one direction | Largest widening, until strain | Settled steps |
|---|---|---|---|
| jersey | yes, courses (flat ends) and wales | +6.1 %, 0.65 and +4.1 %, 0.26 | 100 % |
| 1 x 1 rib | yes, wales | +1.1 %, 0.20 | 100 % |
| garter | yes, wales (flat ends) | +1.7 %, 0.20 | 89 % |
| seed | yes, wales | +5.0 %, 0.14 | 71 % |
| random | yes, wales | +11.8 %, 0.50 (end of this pull) | 80 % |
| unseen 2 | yes, wales (flat ends) | +2.7 %, 0.22 | 64 % |
| unseen 7 | yes, wales | +12.7 %, 0.50 (end of this pull) | 80 % |
| unseen 1, 3, 4, 5, 6, 8 | no | below 1 %, too short or not settled | - |

Seven of the 13 small fabrics pass, among them all four plain ones. The statement is therefore shown in the simulation for these seven and not for every knit and purl fabric. Two limits apply. All passes but one are along the wales; along the courses only jersey widens. For jersey the size of the piece matters in one direction. Along the courses a piece of 24 x 20 stitches widens by 6.0 % up to the end of its pull at 0.50, all steps settled, as much as the 12 x 12 piece (both from flat ends; `docs/REPORT_NOTES.md`, 25 December, 18:49). Pulled on to the first yarn break, its mean width stays above that at rest up to a strain of 2.1, by 17.5 % at most, all steps settled (26 December, 08:46). Along the wales the larger piece narrows from the first step. The real strip of Singal et al. (2024) does not widen. The folded fabrics were tested in larger pieces, and none of the four passes. Pattern 1, two repeats wide, keeps its width along the courses (at most +0.4 %, all steps settled). The Miura-ori narrows along the wales. The zigzag of Liu et al. widens by 5.9 % along the wales, but none of these steps settled; along the courses it widens only later, from a strain of 0.7 on (section 5.3). The zigzag of Anas et al. (2022) widens by up to 2.0 % along the wales, also without a settled step (`docs/REPORT_NOTES.md`, 25 December, 10:20 and 22:01). In all, 7 of 17 fabrics pass.

### 5.5 Force at the first yarn break

The status column states whether the force is a fabric strength or a lower bound. The force in N/cm refers to the width as knitted.

<!-- BEGIN table strength (generated) -->
| Pattern | Pull | First yarn break, N | ± half the grip difference, N | N/cm | Grip strain | Peak, N | Peak, N/cm | Status of the first break | Steps at the round cap before the break | Step 0 settled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jersey | course | 23.3 | 1.6 | 16.8 | 1.36 | 46.4 | 33.5 | valid | 0/35 | yes |
| jersey | wale | 54.3 | 0.0 | 28.5 | 0.75 | n/a | n/a | lower bound: the yarn was cut inside the gauge, but 1 of the 19 yarn segments above the breaking strain just before lie at the jaw; the most strained segment before the cut was at gauge 0.054 (inside the gauge) | 0/41 | yes |
| garter | course | 26.7 | 0.2 | 19.3 | 1.55 | 44.1 | 31.8 | valid | 0/42 | yes |
| garter | wale | 44.8 | 0.0 | 23.5 | 0.94 | n/a | n/a | mixed: 1 of 5 first cuts at the jaw: the force is a lower bound of the fabric strength, not a valid gauge break; the most strained segment before the cut was at gauge 0.737 (inside the gauge) | 22/50 | NO |
| 1 x 1 rib | course | 20.9 | 0.0 | 15.1 | 3.00 | 40.8 | 29.5 | lower bound: the yarn was cut inside the gauge, but 1 of the 4 yarn segments above the breaking strain just before lie at the jaw; the most strained segment before the cut was at gauge 0.884 (inside the gauge) | 0/60 | yes |
| 1 x 1 rib | wale | 45.0 | 0.0 | 23.6 | 1.00 | 45.0 | 23.6 | lower bound: the yarn was cut inside the gauge, but 4 of the 6 yarn segments above the breaking strain just before lie at the jaw; the most strained segment before the cut was at gauge 0.066 (inside the gauge) | 13/54 | yes |
| seed | course | 32.1 | 0.4 | 23.1 | 1.49 | 51.6 | 37.2 | mixed: 1 of 2 first cuts at the jaw: the force is a lower bound of the fabric strength, not a valid gauge break; the most strained segment before the cut was at gauge 0.029 (jaw) | 0/33 | yes |
| seed | wale | 53.5 | 0.0 | 28.1 | 0.80 | 53.5 | 28.1 | lower bound: the yarn was cut inside the gauge, but 4 of the 5 yarn segments above the breaking strain just before lie at the jaw; the most strained segment before the cut was at gauge 0.948 (inside the gauge) | 12/42 | yes |
| random | course | 23.9 | 0.0 | 17.3 | 2.76 | 39.3 | 28.4 | valid | 0/67 | yes |
| random | wale | 60.3 | 0.0 | 31.7 | 0.80 | n/a | n/a | valid | 35/44 | yes |
| Liu zigzag | course | 65.9 | 0.0 | 23.8 | 6.58 | 65.9 | 23.8 | break site uncertain: one course was cut 2 times in the first break step (cut rule weakest; the force is valid, the site is not); the most strained segment before the cut was at gauge 0.632 (inside the gauge) | 1/157 | yes |
| Anas zigzag, original | course | 15.0 | 0.1 | 8.4 | 2.44 | 15.6 | 8.7 | jaw break: not a fabric strength (a strip test discards it); the most strained segment before the cut was at gauge 0.984 (jaw) | 1/55 | yes |
| Anas zigzag, transposed | course | 0.8 | 0.0 | 0.4 | 2.51 | 0.8 | 0.4 | no break | 0/50 | yes |
<!-- END table strength -->

**Blind test.** The rule compares the maximum forces and did not say how to treat pulls of different width. A tester cuts strips of one width from the relaxed fabric, whereas the model pieces have 12 stitches across the pull. Both forms are given (`docs/REPORT_NOTES.md`, 23 December, 07:39).

| Ratio of the maximum forces (`docs/REPORT_NOTES.md`, 23 December, 07:39) | Sitotaw and Adamu (2017) | Model, N (as first evaluated) | Model, N per cm of relaxed width |
|---|---|---|---|
| jersey, wales over courses | 1.39 | 1.17 | 0.87 |
| rib, wales over courses | 3.2 | 1.10 | 1.56 |
| rib over jersey, along the courses | 0.64 | 0.88 | 0.79 |
| rib over jersey, along the wales | 1.47 | 0.83 | 1.40 |

The test is not passed in either form (`docs/REPORT_NOTES.md`, 23 December, 07:39). In N only the first ratio is within 30 %. For equal widths the two ratios of rib to jersey are within 30 %, but both ratios of wales to courses are too low by 37 % and 51 %. The order of the four forces and the last pair in the order of the elongations also differ from the reference.

**Where the difference arises.** At the first yarn break, per cm of relaxed width, the same four ratios are 1.74, 3.04, 0.80 and 1.40, all within 30 % of the reference (`docs/REPORT_NOTES.md`, 23 December, "Search for the cause"). After the first break the force doubles along the courses, but ends along the wales. This comparison was made after the results were known. The test therefore remains not passed.

**Jersey along the wales from flat ends.** The curled ends of the jersey piece are caught unevenly by the clamps. The pull was therefore repeated from a piece whose ends were relaxed flat, with three times as many solver rounds and a rule fixed before the run (`docs/REPORT_NOTES.md`, 24 December, 18:03, and 25 December, 08:50). The first yarn breaks at 76.0 N, inside the piece, and 26 of 29 steps had come to rest. This is 0.41 of the strength of the yarns that carry the load, against 0.29 from the curled piece (54.3 N) and 0.42 to 0.63 in two cotton jerseys (calculated from the strip forces of Jovanović et al. 2023 and Sitotaw and Adamu 2017 with an assumed yarn strength of 13 to 17 cN/tex, which neither paper gives; accurate to about 20 %). By the rule 76.0 N is the strength of the model jersey along the wales; the table above keeps the value of the curled piece.

## 6. Biaxial results

The table gives the side ratios up to the first yarn break. The forces of this test are forces on the clips and not a fabric strength.

<!-- BEGIN table biaxial (generated) -->
| Pattern | Status | Usable extensions | From / to extension | R_x | R_y | R_mean | Error of R, median | Singal et al., same mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jersey | done | 47 of 50 | 0.02 to 0.48 | 0.58 (0.49 to 0.67) | 0.26 (0.10 to 0.40) | 0.39 (0.26 to 0.46) | 0.04 | 0.42 |
| garter | done | 31 of 32 | 0.03 to 0.33 | 0.19 (0.06 to 0.27) | 0.27 (0.14 to 0.31) | 0.23 (0.13 to 0.28) | 0.03 | 0.32 |
| 1 x 1 rib | done | 44 of 70 | 0.11 to 0.66 | 0.31 (0.23 to 0.33) | 0.21 (0.16 to 0.27) | 0.25 (0.20 to 0.30) | 0.05 | 0.24 |
| seed | done | 64 of 79 | 0.14 to 0.80 | 0.25 (0.15 to 0.33) | 0.16 (0.09 to 0.20) | 0.19 (0.15 to 0.22) | 0.05 | 0.27 |
| random | done | 22 of 39 | 0.04 to 0.33 | 0.13 (0.02 to 0.22) | 0.20 (0.11 to 0.27) | 0.15 (0.07 to 0.21) | 0.05 | n/a |
| Liu zigzag | not run |  |  |  |  |  |  |  |
| Anas zigzag, original | not run |  |  |  |  |  |  |  |
| Anas zigzag, transposed | not run |  |  |  |  |  |  |  |

R_mean against the uniaxial values over 4 patterns: RMS difference 0.060, mean difference -0.047. One constant equal to the mean of the published values (0.311), which uses no model, has an RMS difference of 0.066.
<!-- END table biaxial -->

All usable side ratios of the four plain patterns and of the random fabric are positive. None of the five is auxetic under biaxial load. The random fabric passes the rule narrowly (22 of 39 extensions); beyond an extension of 0.23 the two step sizes disagree along the courses.

For seed a value of 0.268 ± 0.10 was predicted from the uniaxial values of Singal et al. (2024) before its run (`docs/REPORT_NOTES.md`, 23 December, 11:03 and 12:33). The result, 0.191, lies inside this range. This is weak evidence: the range is wide, all four patterns lie close together, and one constant value for all patterns is almost as good as the model. The reference values come from uniaxial tests; no published biaxial test of these patterns with a Poisson's ratio was found.

The biaxial test starts from the flat piece. Its ratios therefore describe the loop network and the folds that form under load, but not the removal of the curl of the relaxed piece. They must not be compared directly with the first phase of section 5.4. The two pulls must not be added either: when garter was pulled equally on all sides, the forces were up to 1.5 times the sum of the two strip pulls (`docs/REPORT_NOTES.md`, 23 December, 08:20).

## 7. Discussion

**Agreement with the reference fabrics.** In none of the five cells inside the band do slope, curve and solver all agree. The slopes of both jersey pulls and of garter along the courses are inside while their curves are not. Garter and rib along the wales are closest to the published curves (root-mean-square difference 0.143 and 0.171), but 22 of 50 and 13 of 54 of their steps stopped at the limit of the solver. The largest deviation is seed along the courses, 0.765 against 0.435. The model fabric is not the reference fabric (section 8, item 11). A verdict inside the band is weak evidence, because the band is wide, each cell is a single run, and the reference yarn and loop size differ from the model.

**Relaxed size.** The area of garter and seed in the model depends on friction and on the path of the relaxation. It also varies strongly between real yarns: in the paper of Singal et al. (2024) the area ratio of garter to jersey ranges from 0.55 to 1.18, and cotton is at the lowest end. A deviation from the cotton value is therefore a deviation from one yarn. It is reported as outside the band, and nothing was changed to remove it.

**Start of the pull.** The reference fabrics had already been pulled once and stretched across the pull before the counted runs (Singal et al. 2024), which removes at least part of the curl; the remaining curl is not described. The model jersey is rolled when the pull begins, and it stays rolled. In the wale pull of run `pb-jersey-12-wale-m4` the middle courses turn through about 590° from side to side at rest (these four courses alone, counted differently from section 5.2) and about 530° at the last step before the break. The two rolls use all 12 wales, so the piece has no flat middle. Neighbouring wales move closer together from the start of the pull, but the rolls open slightly, and the width seen from above first increases. The reference jersey becomes narrower from the start. The comparison also depends on the point at which the strain is set to zero: for this pull the root-mean-square difference of the curves lies between 0.10 and 0.78 when the zero is set at 1 to 40 % of the force limit. The loops of the model are also slacker, and it reaches the force limit at a strain of 0.72 instead of 0.21. Neither the slope nor the curve of jersey along the wales is therefore strong evidence for or against the model (all values: `docs/REPORT_NOTES.md`, entry of the evening of 22 December). The proposal of section 2.5 treats this stage as a property of the fabric and not as an error of the test. For the comparison with published values, however, it is a real difference in the starting state.

**Is the unfolding phase auxetic?** In part. In the model jersey, garter and rib become wider along the wales before they become narrower, and in the raw data of Singal et al. (2024) rib, garter and seed do so in at least one direction, longer in the first run than in most later ones (sections 2.5 and 5.4). By the criterion of section 5.4 seven of 13 small model fabrics widen first in at least one direction, among them all four plain ones. The phase is real, but it takes so little work that a ratio weighted by work hides it; its length is the better measure. It is not shown for every fabric and every direction: the real jersey does not widen, and four of the model fabrics narrow from the first step along the courses. A value at very small strain also needs care, because a few stitches at the edge can decide the sign.

**Strength.** The force at the first yarn break depends directly on the assumed tenacity. The value used is the minimum of the standard for carded hosiery yarn (section 3.1). A real yarn can be stronger or weaker, and the forces scale with its tenacity. Breaks at or near the grips give lower bounds if the pull has settled. In both published data sets the rib is stronger than the jersey along the wales. For equal widths of relaxed fabric the model shows this too (section 5.5), because the relaxed rib is narrow and carries more wales in each centimetre. What the model does not show is the high strength along the wales compared with the courses. The cause is not known. A likely part of it is that the wale pulls break at or near the grips, where the curled ends of the piece are caught unevenly.

**Use of the program.** The results are good enough to see how a pattern relaxes, where the loops gain or lose yarn, and which loops carry the load in a pull. They also show whether a fabric narrows or widens, if the control of section 3.6 is passed. They are not good enough to choose a fabric by a small difference in Poisson's ratio, since one constant value is as good as the model for the four plain patterns. The break forces must not be used for a specification: the blind test was not passed, not even in the order of the forces.

## 8. Limitations

1. **Specimen size.** The plain patterns are computed with 12 x 12 stitches, the reference tests used 31 x 31 (Singal et al. 2024). Edge curl and grips therefore affect a larger part of the piece. In the literature a similar size of 13 x 12 stitches was used to simulate larger samples (Ding et al. 2024), but this does not prove that it is sufficient here. For jersey it is not sufficient. The raw files of the reference show that its jersey starts the pull along the wales with a waist of 0.91 of the clamped width, whereas the model piece starts at 0.52, rolled into a tube (`docs/REPORT_NOTES.md`, 23 December, 07:15). The agreement of the two slopes in that cell is therefore a coincidence and no evidence for the model.
2. **Single runs.** Every cell is one run, although friction makes the relaxed shape depend on its history. One comparison exists: garter was pulled along the courses from two relaxations, with yarn strengths of 13.5 and 13.0 cN/tex (`docs/REPORT_NOTES.md`, 22 December, 23:55). The Poisson's ratio was 0.56 and 0.51, the force at the first break 24.4 and 26.7 N, and the peak 36.3 and 44.1 N. Garter was also pulled twice along the wales from one and the same relaxation, with the same two yarn strengths (`docs/REPORT_NOTES.md`, 23 December, 02:57). The Poisson's ratio was 0.23 and 0.33, so a difference of about 0.10 in this cell can come from the run alone.
3. **Breaks at the grips.** A force from a break at or near a grip is a lower bound of the fabric strength. The same holds when the yarn is cut inside the gauge but the overstretched piece of yarn reaches into the grip. Of the eight pulls only jersey and garter along the courses broke clear of the grips; the other six are lower bounds or grip breaks, and those of garter, seed and rib along the wales have in addition not settled.
4. **Closed edges.** The yarn that closes the first and last courses is a simplification of a real bind-off. Its length is UNSOURCED. No run with a shorter edge yarn was made, so the influence of this length is not known.
5. **Yarn data.** The tenacity is the minimum of a standard for hosiery yarn and not a measured mean, the breaking strain from a yarn with more twist than a knitting yarn, and the friction coefficient from contact between fibres (section 3.1). No single yarn was measured for all three.
6. **Missing physics.** The model has no unloading, no permanent deformation of the fabric during the pull, and no torque from the yarn twist. It cannot repeat the discarded first run of the reference test. During relaxation the yarn may yield above an axial strain that is known only from a secondary source on cotton fibre. This limit, 1 %, was reached in one relaxation of section 5.2, the jersey with flat ends (`t-jersey-12-bc-m5`): 23 of its 5688 yarn segments were permanently stretched or shortened, by at most 5.1 %, while the total yarn length of every course stayed the same.
7. **Second phase.** In small pieces pulled along the wales the second phase contains few steps and little strain, and stitches at the cut sides can flare out. Its Poisson's ratio is not reliable.
8. **Biaxial ratios.** The rule for a usable value was changed twice after runs had failed it (section 3.7); only seed and the random fabric are tests of the final rule. The forces of the flat piece at small extensions are so small that extensions below about 0.1 are often not usable.
9. **Steps that stopped at the limit of the solver.** A step of a pull ends when the yarn is at rest or after 100 solver rounds. In the four pulls along the courses and in jersey along the wales every step before the break came to rest. Along the wales 43 of 48 steps of garter, 40 of 42 of seed and 14 of 50 of rib ended at the limit (`docs/REPORT_NOTES.md`, 23 December, 02:53). The garter pull was repeated from the same start with a limit of 40 rounds (`docs/REPORT_NOTES.md`, 23 December, 02:53). The Poisson's ratio was almost the same (0.329 against 0.334), but the force at the first break was 86.2 N instead of 63.2 N: at a given strain the force falls when the limit is raised. All three pulls were therefore repeated with a limit of 300 rounds, and those values are used in this report, as fixed before the runs. They miss the limits for a settled result (`docs/REPORT_NOTES.md`, 23 December, 07:39). The first break fell from 63.2 to 44.8 N (garter), from 57.2 to 53.5 N (seed) and from 52.1 to 45.0 N (rib). The Poisson's ratio fell from 0.334 to 0.271, from 0.528 to 0.378 and from 0.362 to 0.353 (all read with the free length as corrected on 24 December). With 300 rounds 22 of 50, 12 of 42 and 13 of 54 steps still end at the limit, so the true values are probably lower still. A large part of this comes from the friction law of the main series (section 5.3, influence of the history and of the friction law).
10. **Acceptance bands.** The bands for the Poisson's ratio, the area and the strength ratios are the project's own (UNSOURCED).
11. **Reference yarn.** Only the cotton yarn of the reference paper is compared. The range over all its yarns was added after the model results had been seen. The model fabric is also not the reference fabric. The reference yarn is about 6.7 times as heavy (394 against 59 tex) and thicker for its loops: the measured diameter is 0.077 to 0.107 of the yarn per stitch, in the model 0.049 to 0.061 (`docs/REPORT_NOTES.md`, 23 December, 07:15). At the same force per stitch the reference pieces reach only 55 to 80 % of the length that the model pieces reach for the same yarn length. The comparison with the reference fabric itself is in section 5.3; there the ratios of seed agree, that of jersey along the wales does not, and jersey along the courses could not be pulled.
12. **Blind strength test.** The test of section 4.3 is not passed (section 5.5; `docs/REPORT_NOTES.md`, 23 December, 07:39). For equal widths of relaxed fabric the rib is 1.56 times as strong along the wales as along the courses, against 3.2 in the reference, and jersey 0.87 times, against 1.39. The model does not reproduce the higher strength along the wales.
13. **Sheet guide.** The guide leads the yarn towards one folded shape. If the guide stops early or finds another shape, the relaxed fabric can differ, above all for zigzag patterns. Of the two folds of the zigzag of Liu et al. the model finds only the one along the courses (at half the panel size) (section 5.3).
14. **No laboratory test.** Two fabrics were knitted and pulled by hand (section 4.2), without a measured force or density. No yarn and no fabric was tested on a machine.

## 9. References

Page numbers in the text are the printed page numbers. For preprints they are the pages of the preprint. All sources were consulted in full text unless a note says otherwise.

Anas, M. S., Awais, H., Ali Hamdani, S. T., Shaker, K., Azam, Z. and Nawab, Y. (2022). Investigating the thermo-physiological comfort properties of weft-knitted smart structures having a negative Poisson's ratio. *Advances in Materials Science and Engineering* 2022, 1896634. doi:10.1155/2022/1896634. (Web edition read; no page numbers.)

Assefa, A. and Govindan, N. (2024). Effect of twist factor of yarn on sensorial comfort of single jersey knitted fabrics. *Indian Journal of Fibre and Textile Research* 49(1), 63-71. doi:10.56042/ijftr.v49i1.9540.

Başer, G. (2021). Determination of yarn diameter and relevant applications in various theoretical and practical problems. *Tekstil ve Mühendis* 28(122), 134-148. doi:10.7216/1300759920212812207.

Bedez Ute, T. (2016). A comparative study between the dynamic friction characteristics of compact and siro yarns. *Tekstil ve Konfeksiyon* 26(1), 55-63.

Behera, B. K., Sardana, A. and Verma, B. C. (2001). Studies on polypropylene-cotton spun yarns and their fabrics. *Indian Journal of Fibre and Textile Research* 26(3), 280-286. (Initials of the third author are uncertain in the scanned copy.)

Bergou, M., Wardetzky, M., Robinson, S., Audoly, B. and Grinspun, E. (2008). Discrete elastic rods. *ACM Transactions on Graphics* 27(3), 1-12. doi:10.1145/1360612.1360662.

BIS (2006a). IS 13683:2006, Textiles - Ring spun grey cotton yarn - Specification (first revision). Bureau of Indian Standards, New Delhi.

BIS (2006b). IS 834:2006, Textiles - Ring spun grey cotton yarn for hosiery - Specification (fifth revision). Bureau of Indian Standards, New Delhi.

Chang, G., Akaho, K., Sano, T. G. and Poincloux, S. (2026). Knitting the Ising transition: statistical physics as a tool for stochastic knit design. Preprint, arXiv:2611.19317.

Crassous, J., Poincloux, S. and Steinberger, A. (2024). Metastability of a periodic network of threads: shapes of a knitted fabric. *Physical Review Letters* 133(24), 248201. doi:10.1103/PhysRevLett.133.248201. (Preprint arXiv:2404.07811 read.)

Das, D. (no year). Theory of yarn structure, lecture 7: relations among yarn count, twist and diameter (continued). Transcript, NPTEL, Department of Textile Technology, Indian Institute of Technology Delhi.

Ding, X., Sanchez, V., Bertoldi, K. and Rycroft, C. H. (2024). Unravelling the mechanics of knitted fabrics through hierarchical geometric representation. *Proceedings of the Royal Society A* 480(2295), 20230753. doi:10.1098/rspa.2023.0753. (Preprint arXiv:2307.12360v3 read.)

El Messiry, M. and Eltahan, E. (2023). Analysis of the transverse compressive behavior of cotton yarns and fabrics. *Journal of Industrial Textiles* 53, 1-29. doi:10.1177/15280837231176859.

Hasani, H., Ajeli, S., Kheirkhah, P. and Pasandidehpour, A. (2014). An investigation into the effect of fabric structure and yarn twist direction on the curling behavior of single jersey weft knitted fabrics. *Journal of Fashion Technology and Textile Engineering* 2(1). doi:10.4172/2329-9568.1000107.

Gonçalves, C., Magalhães, R., Rana, S., Fangueiro, R., Nunes, J. and Dias, G. (2018). Novel high performance auxetic fibrous structures for composite reinforcement. *IOP Conference Series: Materials Science and Engineering* 406, 012046. doi:10.1088/1757-899X/406/1/012046.

Hu, H., Wang, Z. and Liu, S. (2011). Development of auxetic fabrics using flat knitting technology. *Textile Research Journal* 81(14), 1493-1502. doi:10.1177/0040517511404594. (Advance online copy read; its pages are numbered from 1.)

Jovanović, T., Penava, Ž. and Vrljičak, Z. (2023). Analysis of elongation until the break of the plain weft-knitted and double-faced fabrics. *Tekstil* 72(2), online first. (Final page numbers not verified; the pages of the online copy are cited.)

Kaldor, J. M., James, D. L. and Marschner, S. (2008). Simulating knitted cloth at the yarn level. *ACM Transactions on Graphics* 27(3), 1-9. doi:10.1145/1360612.1360664.

Li, M., Ferguson, Z., Schneider, T., Langlois, T., Zorin, D., Panozzo, D., Jiang, C. and Kaufman, D. M. (2020). Incremental potential contact: intersection- and inversion-free, large-deformation dynamics. *ACM Transactions on Graphics* 39(4), 49. doi:10.1145/3386569.3392425.

Liu, Y., Hu, H., Lam, J. K. C. and Liu, S. (2010). Negative Poisson's ratio weft-knitted fabrics. *Textile Research Journal* 80(9), 856-863. doi:10.1177/0040517509349788.

Mahadevan, K., Read, H. E., Zhang, A. X., Tallot, L.-J., Yuen, M. C. and Bertoldi, K. (2026). Folding-driven auxetic weft knit textiles with integrated capacitive sensing. Preprint, arXiv:2607.07713.

Nagarajan, G. and Ramachandran, T. (2018). Influence of yarn quality of ring and rotor spinning systems for the development of 100 % bamboo and bamboo/cotton blended denim fabrics. *International Journal of Creative Research Thoughts*, paper IJPUB1802070, 396-404. (Volume number not verified.)

Niu, L., Dion, G. and Kamien, R. D. (2025). Geometric modeling of knitted fabrics. *Proceedings of the National Academy of Sciences* 122(7), e2416536122. doi:10.1073/pnas.2416536122.

Peirce, F. T. (1937). The geometry of cloth structure. *Journal of the Textile Institute Transactions* 28(3), T45-T96. doi:10.1080/19447023708658809. (Not read; quoted from Başer 2021.)

Poincloux, S., Adda-Bedia, M. and Lechenault, F. (2018). Geometry and elasticity of a knitted fabric. *Physical Review X* 8(2), 021075. doi:10.1103/PhysRevX.8.021075. (Preprint arXiv:1801.08355v2 read.)

Seguin, A. and Crassous, J. (2021). Twist-controlled force amplification and spinning tension transition in yarn. Preprint arXiv:2110.04206v2.

Schenk, M. and Guest, S. D. (2013). Geometry of Miura-folded metamaterials. *Proceedings of the National Academy of Sciences* 110(9), 3276-3281. doi:10.1073/pnas.1217998110.

Singal, K., Dimitriyev, M. S., Gonzalez, S. E., Cachine, A. P., Quinn, S. and Matsumoto, E. A. (2024). Programming mechanics in knitted materials, stitch by stitch. *Nature Communications* 15, 2622. doi:10.1038/s41467-024-46498-z. (Preprint arXiv:2302.13467v2 with supplement read; raw data from the authors' public repository.)

Sitotaw, D. B. and Adamu, B. F. (2017). Tensile properties of single jersey and 1x1 rib knitted fabrics made from 100 % cotton and cotton/Lycra yarns. *Journal of Engineering* 2017, 4310782, 1-7. doi:10.1155/2017/4310782.

Spencer, D. J. (2001). *Knitting Technology: a comprehensive handbook and practical guide*, 3rd edition. Woodhead Publishing, Cambridge. ISBN 1 85573 333 1.

Tajiri, K., Murakami, R., Kobayashi, S., Tarumi, R. and Sano, T. G. (2025). Curling morphology of knitted fabrics: structure and mechanics. *Extreme Mechanics Letters* 76, 102300. doi:10.1016/j.eml.2025.102300. (Preprint arXiv:2410.13307v1 read.)

Tiritoğlu, M., Tezel, S. and Kavuşturan, Y. (2021). Comparison of Poisson's ratio measurement methods: the extensometer and the universal tensile testing devices. *Tekstil ve Konfeksiyon* 31(3), 203-213. doi:10.32710/tekstilvekonfeksiyon.895876.

Uhlemann, J., Stranghöner, N., Schmidt, H. and Saxe, K. (2011). Effects on elastic constants of technical membranes applying the evaluation methods of MSAJ/M-02-1995. In *Structural Membranes 2011, V International Conference on Textile Composites and Inflatable Structures*, Barcelona. CIMNE. (Abstract only.)

Uster Technologies (2009). Physical properties of spun yarns. Application report SE 586, edition 3. Uster Technologies AG.

Wadekar, P., Perumal, V., Dion, G., Kontsos, A. and Breen, D. (2020). An optimized yarn-level geometric model for finite element analysis of weft-knitted fabrics. *Computer Aided Geometric Design* 80, 101883. doi:10.1016/j.cagd.2020.101883.

Xiong, X., Wu, S., Zeng, L., Zhou, J., Hou, Z., Li, X., Chen, M., Shen, C. and Fan, F. (2026). An experiment and simulation study on the tensile behavior of cotton ring-spun yarn with twisted staple fibers. *Materials* 19(3), 560. doi:10.3390/ma19030560.
