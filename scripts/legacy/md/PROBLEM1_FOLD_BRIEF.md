# Problem 1: the fold shape of zigzag knit/purl fabrics (standalone brief)

Written 14 Dec 2026 for an independent solver with no access to this repository or its history. Everything needed is in this file; the
section numbers "6.xx" refer to the project's internal research log (docs/REPORT_NOTES.md) only for traceability.

## 1. The project in one paragraph

A final-year textile-technology project builds an open-source, yarn-level simulation of weft-knitted fabric, with no commercial solvers.
A fabric knitted from a pattern of knit and purl stitches (a "stitch matrix") folds by itself after knitting, and some patterns fold into a
zigzag (Miura-ori-like) sheet that is AUXETIC: it gets WIDER when pulled, i.e. a negative Poisson's ratio (NPR). The headline target is that
the model reproduces the measured NPR of a published auxetic knit (sign and trend, from zero force to the first yarn break), in the direction
it was measured. All the machinery for the pull test exists; the blocker is the folded shape.

## 2. How the model works (where the fold comes from)

1. **Stitch matrix to yarn geometry.** Each stitch is knit (front loop) or purl (back loop). The yarn centre lines are built flat; the yarn is a
   discrete elastic rod: stretching, bending, twist, contact (hard core plus a soft compressible layer from Neckar's packing law) and Coulomb
   friction at crossings. Cotton ring-spun, Ne 10, E = 1122.5 MPa, bending share 0.0267, friction mu = 0.5. Energy minimised (JAX; L-BFGS or FIRE).
2. **Fold guide (the part that fails).** The yarn model does not fold reliably from flat on its own (the fold is a slow, soft mode), so a
   continuum thin SHELL is folded first and the yarn mesh is pulled along it in stages. The shell follows Niu, Dion & Kamien (2024-2025,
   knit-purl plate model): each stitch cell has a natural curvature that is an AXIS-ALIGNED SADDLE, kx = -k, ky = +k for a knit stitch and the
   opposite sign for purl, in a plate with bending stiffness and thickness h (Niu's tuning range). The sheet minimises bending plus membrane energy.
3. **Pull test.** The folded yarn fabric is clamped (rigid bars on the end rows, as Liu 2010 Fig. 5 T-bar clamps) and pulled in steps to the
   first yarn break; strains from central tape marks; nu = -eps_trans / eps_long.

## 3. The exact problem

The two published auxetic zigzag fabrics fold in reality into a Miura-like sheet with TWO crossing fold families. Our shell guide folds them
into a ONE-WAY ACCORDION (one family of straight pleats). An accordion pulled across its pleats only unfolds; it does not widen. The Miura's two
families are what couple the two directions and give the NPR.

Fold ratio = folded plan length / flat length, per direction (1 = flat):

| fabric | real | our shell guide (courses / wales) | our yarn fold |
|---|---|---|---|
| Liu 2010 C12-W12 (wool), full | two-way; Liu eq. 3 relaxed geometry ~0.41 / 0.62 | 0.44 / 1.01 | - |
| Liu pattern at half scale (24 x 24 stitches) | two-way expected | 0.27-0.44 / ~1.00 | 0.145 / 0.986 |
| Anas 2022 cotton zigzag (24 x 24) | two-way; NPR to ~40 % strain | 0.98 / 0.76 | 0.97 / 0.71 |
| Pattern 1, rectangular knit/purl blocks (control) | two-way (Hu 2011 family) | 0.61 / 0.27 | 0.33 / 0.59 |

Consequence: the rigid-Miura Poisson's ratio our Liu-half fold allows is about -0.03 (Liu measured about -1.96 at small strain, -0.5 at 33 %),
and Anas's model fold would open fully at only 2.9 % strain (Anas measured NPR up to ~40 %, -0.20 at 10 %). With these folds no clamping or
measurement can reproduce the papers. Rectangular-block patterns fold two ways correctly: the failure is specific to DIAGONAL (zigzag)
knit/purl boundaries (bands shifted one wale per course).

## 4. What has been tried, and why each failed (all inside the shell guide)

| attempt | reason / source | result |
|---|---|---|
| finer shell mesh, more pattern repeats | rule out resolution / size | MORE one-way (finer mesh 0.20 / 1.01) |
| membrane-locking check | measure in-plane strain | sheet nearly isometric (strain p95 ~2 %): the accordion is a pure bending mode |
| curvature concentrated at knit/purl boundaries ("hinges"; 20 % inside blocks) | Miura needs flat facets + sharp hinges | shallower, still one-way |
| saddle ROTATED to the local boundary normal | creases should lie along diagonal boundaries | switches the fold family instead of adding one; DESTROYS Pattern 1's two-way fold; not supported by Niu's own data (their knit/purl Miura folds along axis lines) |
| transition rule (Sun, Pepper & Breen) | course vs wale transitions bend opposite ways | same form as Niu's saddle jump across a boundary (2k abs(cos 2a)): same 45-degree blind spot |
| unequal knit curls ky/abs(kx) = 1.12 and 1.51 (Amanatides 2022, wool unrolling forces), 1.87 (Ucar 2000, cotton loop moments) | measured anisotropy | deepens each pattern's EXISTING family only |
| compliant (softer) boundaries x0.3, x0.1 (Singal et al. arXiv:2302.13467: boundary yarn segments rotate into the plane) | creases localise at boundaries | localises the SAME family; the only two-way state is an unstable saddle |
| thick sheet, h = Niu's upper value | thin sheets penalise Gaussian curvature | Liu still one-way; Anas two-way only as an unstable saddle |
| 5 random seeds; 2000 -> 5000 iterations; FIRE + Newton | stuck or unsettled? | identical fold for all seeds; settling deepens the existing family, never creates the second |
| rigid Miura guide from Liu's measured geometry | bypass the shell | NOT built: as knit, Liu's facet angle is ~36 deg (relaxed ~70 deg); a rigid Miura can shorten the courses only to cos 36 deg = 0.81, but the real fabric reaches 0.41, so the real fold is NOT rigid-facet folding (facets bend, loops contract; Liu p. 862) |

Working explanation (not proven): a per-cell saddle cannot be met by an isometric sheet (zero Gaussian curvature), so the sheet satisfies the
curvature along straight pleats and drops the other component. A pleat ridge that ZIGZAGS with the diagonal band boundaries needs Gaussian
curvature at its kinks, which a thin sheet penalises. The real fabric's second fold family forms at the band turns (Liu Fig. 3), where loops
bend and contract; nothing in the per-stitch-curvature shell represents that.

## 5. Constraints a solution must respect

- **Physics, not tuning.** No parameter may be tuned to make nu negative. Every new term or constant needs a published source (any field:
  textiles, origami mechanics, thin sheets, rods); a value without one is labelled UNSOURCED and justified.
- **Inputs:** cotton ring-spun yarn (Ne 10) for the model; Liu's fabric is wool, so wool data is acceptable for the Liu benchmark only.
- **No hand-placed result:** a seeded start (e.g. a Miura-shaped initial state) is acceptable only if relaxation under the unchanged physics
  KEEPS it. An energy comparison between candidate states (accordion vs two-family) under the same model is the cleanest test.
- **Compute:** CPU only (5 cloud CPU slots, 11.5 h per job); a 12 x 12-stitch piece at fine yarn resolution takes hours per fold.

## 6. Pass criteria (fixed in advance)

1. Liu's and Anas's zigzags fold TWO ways, stably (not a saddle): fold ratios below ~0.8 in both directions, Liu near 0.41 / 0.62.
2. Pattern 1 (rectangular blocks) still folds two ways as now.
3. Niu-Dion-Kamien's own knit/purl patterns still fold along axis lines as in their paper.
4. The result holds at two yarn resolutions (segment length 0.5 R and 0.25 R; R = yarn radius).
Only then is the NPR compared with Liu 2010 Fig. 6 and Anas 2022 Fig. 14, each read with that paper's own measurement method.

## 7. Directions not yet tried

- Let the YARN model fold without the shell (the stitch-level physics may produce the second family that the continuum misses), seeded only
  by a small generic perturbation; or compare the energies of an accordion state and a two-family state relaxed under the same yarn model.
- A loop-level effect at DIAGONAL boundaries (a 1-wale-per-course shift): boundary loops shared between knit and purl, their twist and
  contraction; a sourced boundary term ADDED to (not replacing) the per-stitch saddle, without the 45-degree blind spot.
- Relaxation history: Liu's samples were relaxed before testing; a yarn set (stress relaxation) may matter.
- Thin-sheet work on zigzag / herringbone folds from prescribed metric or curvature: Dudte et al. 2016 (programming curvature with origami);
  Wei, Guo, Dudte, Liang & Mahadevan 2013 (PRL 110, 215501); Schenk & Guest 2013 (PNAS 110, 3276).

## 8. Key sources

- Liu, Hu, Lam, Liu (2010), Textile Research Journal 80(9) 856-863: Miura zigzag knit C12-W12, eqs. 1-8; Fig. 3 (folds), Fig. 5 (T-bar
  clamps), Fig. 6 (nu vs strain; auxetic along the courses only).
- Anas et al. (2022): cotton zigzag knit, Fig. 14 (course nu: -0.20 at 10 %, 0 at ~40 %; whole width at mid-gauge against grip strain).
- Hu, Wang, Liu (2011): rectangular knit/purl blocks, NPR along the courses (min -0.13 at ~120 %).
- Niu, Dion, Kamien (2024-2025): knit-purl plate model, per-stitch saddle curvature, thickness range.
- Amanatides et al. (2022): wool knit/purl unrolling forces. Ucar (2000): cotton loop curl moments. Singal et al. (arXiv:2302.13467): boundary
  yarn segments. Sun, Pepper, Breen: transition rule. Poincloux, Adda-Bedia, Lechenault (2018), PRX 8, 021075: plain knits conserve area
  (geometric nu ~0.46), so an auxetic knit must open its folds faster than its loop network contracts. Jeong et al. (2025): a clean knitted
  Miura needed rigid panels.

## 9. What would be most useful back

A mechanism with a source that gives a stable two-family fold for diagonal knit/purl boundaries while leaving rectangular blocks unchanged:
stated as an energy term (or a change to the shell's curvature law) with its parameters and their sources, plus a minimal test (a small zigzag
patch and a small block patch) showing both behaviours.
