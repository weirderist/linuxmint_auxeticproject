# R1. What holds the loops at a cut edge of a cotton single-jersey piece, and what our model lacks

Research note for task T1 (caveat 1), 2026-12-09. Read-only study: no simulation was run, no repository file other than this note was changed.
Measurements below were made with the existing review tools (and one 20-line read-only script, shown in 3.2) on existing folders `scratch/k19_b011sp0_run` (spacing wall OFF, bend 0.11)
and `scratch/k16_b011_8x8_run` (wall ON). Values read off a graph, from a secondary source or extrapolated are marked **[graph]**, **[secondary]**, **[extrap]**.

## 0. Answer in five lines

1. The best-evidenced holding mechanism is NOT friction but the **natural (set) curvature of the yarn**: Faulconnier et al. 2026 measure and simulate that the force that pins a free loop is
   `f_thr = B kappa_bar^2` (kappa_bar = natural curvature), it is zero in their simulation when kappa_bar = 0, and "is not due to fibre-fibre friction" (arXiv 2604.20580, pp. 3 and 5, App. D pp. 9-10).
2. Our `ref_scale` 0.4 applies the set to all curvature components alike. Our own flat-patch sweep (yarn_defaults.py, comment of `ref_scale`) shows the interior drift is almost linear in `(1 - ref)`
   (x +2.0 / +3.6 / +7.2 % at ref 0.95 / 0.9 / 0.8, about 36 % per unit of `1 - ref`); at 0.4 the wall-off 8 x 8 drifts +14..16 % in the course direction (my measurement, 3.2), as that line predicts (+21 % [extrap]).
3. Curl needs elastic stress; Ucar 2000 Part 1 and Spencer say that stress is **out-of-plane** bending of the loop (head and feet held down by neighbours, side limbs bent up). The set that holds the loop
   is made when the loop is formed round the needle, which is **in-plane** curvature (inference, flagged as such). So one `ref_scale` for both is a modelling shortcut that forces the trade-off
   "holds edges OR curls" seen in REPORT_NOTES 2.1 / 6.6. **Proposal (section 5): split the rest curvature into an in-plane part (set, near 1, calibrated against the measured stitch density) and an out-of-plane part (0.4 as now).**
4. Friction (capstan, wedge contact) is a real second mechanism (Crassous 2024: `tan(theta) <= mu |cos phi|`; Michel 2026: effective in-plane mu = sqrt(2) mu), but our vertex-pair Coulomb model should reproduce it
   in principle; I found no evidence that it is the missing piece, and our mu 0 vs 0.5 runs change the edge growth only from +30 % to +12 % (REPORT_NOTES 6.6). Verify, do not change.
5. Real cut edges are not unconditionally stable: Spencer p. 61-62 says cut edges of plain fabric tend to unrove and fray unless secured; every yarn-level simulator in our reading list (Kaldor, Cirio, Ding, Tajiri)
   binds or glues its edges. Real cut pieces (Ucar 2000, Mahadevan 2026, Niu 2025) do hold at rest, but **no measurement of edge-loop growth of a cut cotton jersey exists in the sources**, so "+12 %" and "+77 %" have no experimental target. Say so in the report.

## 1. Sources read (page cites; PDF page of our copy unless stated)

| Source | What it gives for this question |
|---|---|
| Crassous, Poincloux, Steinberger, arXiv 2404.07811 (P/claude) | Jersey of nylon thread (d 0.155 mm, E 1.05 GPa, mu 0.5, l = 9.7 mm, l/d = 62.5), DER + dry contact, p. 1. Rest states at zero external stress form a continuum bounded by a terminal point set by friction, pp. 2-3. Braid contact: two contact points, normals at about +-3 pi/4 to the plane, `tan(theta) = mu cos(psi) cos(phi) + mu sin(phi) sin(psi)` (Eq. 6), bound `tan(theta_M) = mu |cos(phi)|` (Eq. 7), p. 4. Friction is what holds a non-minimal shape: with mu -> 0 the multitude of rest states disappears, p. 3 (Fig. 3). Their DER uses spring-dashpot normal contact + Coulomb tangential (Faulconnier, p. 2, same model). |
| Faulconnier, Michel, Adda-Bedia, Crassous, Steinberger, arXiv 2604.20580 (P/claude) | Laddering of a pre-stressed nylon knit. Threshold force `f_thr = B kappa_bar^2`, "not due to fibre-fibre friction but ... the natural curvature of the thread, induced by the knitting process", p. 5 and p. 3; zero in simulation with kappa_bar = 0, p. 3. App. D p. 9-10: thread pulled out of the sample keeps the loop memory; mean `(kappa_bar/kappa_0)^2 ~ 1` (kappa_0 = 2 pi / l_0), maximum about 3.5 **[graph]**. Natural curvature is "further modified and reinforced by physico-chemical blocking process" (finishing). Friction sets the velocity law (linear in tension, p. 5), not the threshold. Nylon monofilament, l/d = 70. |
| Michel, Faulconnier, Steinberger, Poincloux, Crassous, arXiv 2610.07372 (downloaded today into P/claude; text read pp. 2, 4, 12) | The 2D elastica model of a stitch with friction. Braid contact: two contact points a distance about `sqrt(l d)` apart merge into one effective contact with **mu_2D = sqrt(2) mu**, p. 4 (derivation of the factor). Intro p. 2: in the strong biaxial regime "friction simply scales the force response, considering an Euler capstan contribution at the entanglements"; in low-stress regimes friction gives hysteresis and degenerate rest states; "the role of friction ... remains an open question". Limits p. 12: tight fabrics of plastic monofilament are plastically deformed by knitting; multifilament thread has cross-section compressibility and "breaks the standard relations between bending, stretching and twisting moduli". |
| Poincloux, Adda-Bedia, Lechenault, PRX 8, 021075 (2018) (P/claude) | Free edges of a knit depart from the plane by winding: "signature of in-built prestresses" (p. 3-4, reading of Fig. 1 text). Friction is stick-slip, hysteresis from self-friction (p. 2, p. 8). Where contacts are not established everywhere stitches slide with very low stiffness (p. 4). Nylon, edges held by bars. |
| Poincloux, Adda-Bedia, Lechenault, PRL 121, 058002 (2018), Crackling Dynamics | Stick-slip events at crossings give the intermittent force signal, p. 2 (Fig. 1b). Nylon monofilament. |
| Cirio, Lopez-Moreno, Otaduy, "Efficient simulation of knitted cloth using persistent contacts" | Topology is preserved **by construction**: each stitch is a persistent contact with sliding coordinates and a length constraint (Sec. 3.2, 4.3 pp. 3-5). Friction limit uses the normal force from bending and a stitch-wrapping energy `V = 1/2 k_w L (psi - psi_0)^2`, psi_0 = pi/2, k_w "empirically set", Sec. 4.2 p. 4, Sec. 4.3 p. 5 (mu 0.3, Table 1). First and last row "are stitched in a different way to avoid unraveling", p. 3. Plastic deformation appears only when over-stretched, Fig. 7 p. 5. |
| Kaldor, James, Marschner, "Simulating knitted cloth at the yarn level" (SIGGRAPH 2008; downloaded today into P/claude) | Bind-on/bind-off rows "keep the knit from unraveling", p. 3; yarn ends are knotted or glued to other yarn by a constraint `C_glue`, Sec. 4.4 p. 5. Friction is only approximated by contact damping; for short-fibre yarns "the direct contact between yarns combines with the mass of intertwined stray fibres, 'fuzz', that resists relative motion between nearby yarns ... beyond the scope", Sec. 4.3 p. 4 (qualitative, no number). They note the lack of a friction model as the reason some final states are wrong (Sec. 7, p. 7). Edge curl of stockinette is predicted from the yarn model (Sec. 6, p. 6). |
| Ding, Sanchez, Bertoldi, Rycroft, arXiv 2307.12360 (P/claude) | Cast-on and bind-off spiral yarns "to prevent fabric from unravelling upon free boundary conditions", Sec. on assembly, p. 11 (Fig. 2C, Eq. 22). |
| Tajiri et al. 2024/25 (Extreme Mech. Lett. 76, 102300) (P) | Cotton yarn, machine knitted; "the beginning and ending stitches are anchored with helically interlaced yarns (bind-off)", p. 2; model binds top and bottom loops by helically bent rods with self-contact neglected, p. 5; "the stiffness of the bind-off affects the curling morphology, meaning that the boundary condition of the knit is crucial", p. 5-6; residual stress of the yarn as one mechanism, p. 2; yarn plastic set and hysteresis are named as the missing physics, p. 5. |
| Dresselhaus, Sanchez, Poincloux, Bertoldi et al. (Annu. Rev.) (P/claude) | Dry friction holds tangential force below a threshold and "can statically trap tension within the yarn", p. 7. Spun yarn flattens at contacts to an elliptical or stadium section; "little progress has been made in physical modelling", p. 7. Ladder propagation travels much farther along the wale than along the course "due to the relative amount of friction required to be overcome in each mode", and conserves topology, p. 17. Without external forces knits have a bulk curl tendency, double curvature near free edges only, p. 18. Casting off is the knot that prevents unravelling, p. 11. |
| Spencer, Knitting Technology (3rd ed.) (P) | "All weft knitted fabric is liable to unrove (unravel), or ladder, from the course knitted last, unless special locking courses are knitted or it is specially seamed or finished" (PDF p. 87, book p. 60, opening of Ch. 7; page number inferred from the text-extraction page markers); "The tendency of the cut edges of plain fabric to unrove and fray when not in tubular or flat selvedged form can be overcome by securing them during seaming" (p. 61-62, Sec. 7.2); cut-edge fabric is made by slitting a tube (Sec. 5.18, p. 45). 3-D structure: the needle loop is held down at head (H) and feet (F) by loops of the same wale, its side limbs curve up; "when the fabric is cut, the loops are no longer held in this configuration so that the fabric curls toward the face at top and bottom and toward the back at the sides" (p. 62). |
| Ucar 2000 Part 1 (P/claude) | Loop head and legs are bent out of the fabric plane by the neighbours; this bending stores energy, "when the fabric is cut, curling at the edges begins with the discharging of this energy" (Sec. 3, PDF p. 6). Cut fabric is the sample (Part 2, Fig. 1, corners cut at about 45 degrees). |
| Mahadevan et al., "Knitting multistability" (P) | Jersey **cut** into 5 cm x 20 cm samples curl along all four edges into a saddle; "the fact that the edges curl when cut demonstrates internal stresses", Sec. Results, p. 2. Yarn: elastomeric nylon-spandex core-spun yarn, stretched 105 % on the machine and does not return (so large set), not cotton. |
| Niu, Dion, Kamien, PNAS 2025 (P/claude) | A small rectangular piece cut from a larger swatch continues to curl at all free boundaries; the curl is a bulk, not a boundary, effect (Fig. 2 caption, p. 3). |

Web (search snippets or abstract pages only, not read in full): patents describe that a cut weft-knit edge "curls, ladders and frays" because nothing holds the wales (several US/GB patents on edge-fixing,
for example GB2214939B) [secondary, no data]; a J. Natural Fibers paper (doi:10.1080/15440478.2021.1875349) gives cotton yarn-on-yarn mu 0.36-0.40 (abstract only, not verified).

## 2. Ranked mechanisms

Magnitude column = size of the holding force relative to the force that opens the loop. Our yarn (R_section 0.131 mm, E 500 MPa, bend_scale 0.11, loop yarn length about 5.8 mm in the 8 x 8):
B = 0.11 x E pi R^4/4 = 1.27e-8 N m^2; kappa_0 = 2 pi / 5.8 mm = 1.08 /mm; force scale `f_0 = B kappa_0^2` = **15 mN** (computed; Faulconnier's nylon f_0 = 14.8 mN, same order by coincidence).

| Rank | Mechanism | Evidence | Magnitude | In our model? |
|---|---|---|---|---|
| 1 | **Set (natural) curvature of the yarn**: pinning force `B kappa_bar^2` | Faulconnier pp. 3, 5, 9-10 (measured, nylon); Tajiri p. 5-6; Nasir 2013 / J. Text. Inst. 1954 for cotton (qualitative / stress relaxation, already cited in yarn_defaults) | nylon: `f_thr = (kappa_bar/kappa_0)^2 f_0 = 2 +- 0.8` f_0 (30 mN) [measured]. Ours with kappa_bar = 0.4 kappa_loop: (0.4 x kappa_loop/kappa_0)^2 f_0; with kappa_loop/kappa_0 of 1.5 [extrap, loop heads are tighter than the circle] 0.36 f_0 = 5 mN. Cotton set is unmeasured. | Yes, but one scalar for all components: `relax_solver.baseline_curvature` (l. 353-358) `kb0 = ref_scale * kb`; `yarn_defaults.STANDARD ref_scale = 0.4`. Pinning is therefore 6x weaker than the nylon measurement implies; ref 0.95 gives 0.9 of full set and edges +3 % (REPORT_NOTES 2.1) but kills curl. |
| 2 | **Dimension lock by friction on the measured rest state** (Crassous continuum of metastable states) | Crassous p. 2-4; Michel p. 4; Dresselhaus p. 17 (friction traps internal stress) | Friction bound `tan(theta) <= mu_2D` with mu_2D = sqrt(2) mu = 0.71 for mu 0.5 (Michel) or `mu |cos phi|` = 0.35 (Crassous Eq. 7, 3-D). Both papers are for l/d 62-70 (loose); ours has l/d about 17.7 (5.8 mm / 0.33 mm): a denser regime where Michel p. 12 says the model reaches its limits. | Yes, emergent: `friction_args` (l. 319-351) lagged Coulomb, persistent anchors, normal force `kc (2 CORE R - d)` + soft layer, applied on vertex pairs from `near_pairs` (l. 428, spacing about 1 R, so the two contact points about sqrt(l d) = 8 R apart are resolved). Sensitivity measured: mu 0 vs 0.5 edges +30 % vs +12 % (REPORT_NOTES 6.6). |
| 3 | **Capstan amplification** over the wrap of a crossing, `exp(mu theta)` (theta about pi/2..pi gives 2.2..4.8 for mu 0.5) | Michel p. 2 (named as the contribution in the strong-tension regime); a knitting-machine patent snippet [secondary] | Only acts where yarn is under tension; our relaxed yarn strain is 0.06 % against 0.37 % expected for 10 cN (k19 relax.log): the tension that would drive capstan is **not stored**. | Emergent from Coulomb on the discrete arc (no explicit term), but the lagged friction with a smoothing length 0.01 R is a quasi-static approximation. Weak where tension is absent: link to caveat 15 (locked-in tension). |
| 4 | **Free-end / edge boundary**: tails held by fibre cohesion, hairiness ("fuzz"), entanglement; real cut edges still fray when pulled | Kaldor p. 4 (qualitative); Spencer p. 61-62; patents [secondary] | Unquantified. Cotton yarn-yarn mu 0.36-0.40 (abstract only) is not higher than our 0.5, so hairiness is not an obvious extra friction. | No (bare cut ends). `knit_edges` (l. 164) ties exist (cast-on, bind-off, selvedge), tension only; REPORT_NOTES 2.1: "+82 %, no help" (but that test was at ref 0, which is the cause there). Should be retested at the new ref split. |
| 5 | **Persistent topology** (Cirio) | Cirio pp. 3-5 | Absolute: no pass-through possible. | No; our contact is a penalty plus the swept crossing counter (0 pass-throughs in all runs). Not the cause: loops open, they do not unlink. |
| 6 | **Yarn flattening / contact length** at crossings (spun yarn is compressible) | Dresselhaus p. 7; El Messiry 2023 (already used for the soft layer) | Adds contact area, not a new force. | Partly (soft layer, `outer_law`, l. 201); flattening shape assumed (documented). |
| 7 | **Twist-bend coupling / torsion** | Tajiri p. 2 (residual bending AND twisting stress) | Unknown; our twist drive is off by default (task 65: no skew). | No. |

## 3. What our runs say (re-measured today)

### 3.1 Tools as asked
`measure_edges.py scratch/k19_b011sp0_run scratch/k16_b011_8x8_run`:

| run | edge columns loop-size ratio (L, R) | interior | course-gap spacing max |
|---|---|---|---|
| k19, wall OFF | 1.77, 1.77 | 1.22 | 1.76 (one gap) |
| k16, wall ON | 1.21, 1.33 | 1.12 | 1.21 |

`measure_curvature.py`: k19 kx +0.291 /mm, ky -0.124 /mm (saddle; edge stitches kx +0.267, edge columns ky +0.033); k16 kx +0.008, ky -0.219 (one direction only; edge columns ky -0.201).
`measure_migration.py` k19: yarn slid through a crossing median 0.314 mm (95th 0.82, max 1.14; R = 0.164 mm); course length -0.36 %; 4 of 14 course-neighbour pairs matched, 10 with a changed crossing count (counting caveat of the tool).
relax.log k19: 150 settle rounds, E 1.5104 flat to 1e-5 per round, largest yarn strain 0.064 % (expected T/EA 0.371 %), ends "failed" only for the last-solve limit, 0 pass-throughs.

### 3.2 A cleaner edge measure (my read-only script, not saved in the repo)
`measure_edges` takes the 3-D bounding-box diagonal of the vertices assigned to each loop. That includes (a) the free yarn tails of the end columns (they splay), and (b) the z extent of a rolled edge. So "+77 %" mixes real opening
with tail swing and curl. Using `fabric_strain.loop_centres` (centre of each loop's vertices) and the centre-to-centre distance between neighbours, relaxed / built:

| run | course-neighbour spacing per column pair | wale-neighbour spacing per column | arc length per loop |
|---|---|---|---|
| k19 wall OFF | 1.56 1.16 1.14 1.16 1.14 1.16 1.55 | 1.12 1.01 0.95 0.97 0.97 0.95 1.01 1.12 | 1.00 .. 0.99 (no net yarn migration between loops) |
| k16 wall ON | 1.09 1.10 1.10 1.10 1.10 1.10 1.09 | 1.01 0.97 0.97 0.96 0.97 0.97 0.96 1.07 | same |

Reading: without the wall the **whole piece widens by 14-16 % in the course direction** (interior pairs), and the two outermost pairs by 55 % (partly the tail swing of the end loops, caveat above). The wall simply clips this to its 10 %.
Loop yarn length is unchanged, so the loops open by straightening (set curvature too small), not by sliding.
The interior drift matches the ref-scale sweep (yarn_defaults.py, comment on ref_scale: x +2.0 % at 0.95, +3.6 % at 0.9, +7.2 % at 0.8 => about 0.36 per unit of 1 - ref; at ref 0.4 that is +21 % [extrap], measured 14-16 %).
**Conclusion of 3.2:** at ref 0.4 the measured-dimension build (CPI 22 / WPI 16 is a relaxed fabric, i.e. a rest state of the real yarn) is NOT a rest state of our model; the 60 % elastic loop curvature pushes it open, the wall prevents it, and
the edge loops (no neighbours to push back) go furthest. That is the missing physics in plainer words: our yarn does not keep the loop shape it has in the real relaxed fabric.

## 4. Hypotheses (a)-(d) of the brief

**(a) friction too weak (wrapped contact, capstan).** Not supported as the main cause. Capstan and the two-point braid are what Coulomb on a resolved contact gives (Crassous Eq. 6-7; Michel p. 4 derives mu_2D = sqrt(2) mu from exactly that geometry), and our pair spacing (1 R) resolves it. Two real reservations: (i) the normal force of the *soft* layer
is small by construction (`k_out = Ec/(2 r_out)`, `outer_stiffness_modulus`, l. 190-ish) so contacts only pressed into the soft layer give small friction limits; (ii) the tension that makes capstan large (10 cN knitting tension, about 6x the loop force scale f_0) has drained to 0.17 of its value in the run (strain 0.064 % vs 0.371 %). A mu scan (0.36, 0.5, 0.71) is cheap and is in the test plan. Friction also does not explain a *threshold*: Faulconnier shows the loop-pinning threshold exists only with set curvature.
**(b) set too weak, or held by friction (Crassous).** Supported as the primary cause (rank 1 and 2). Crassous' friction holds metastable states of a *pre-stress-free* nylon network (kappa_bar = 0 in their DER), which is possible only because the sample is loose (l/d 62); in our dense (l/d 18) cotton fabric the contact forces from loop bending are too small to hold what the elastic stress opens (interior drift 14-16 % although mu 0.5). Real thread keeps the loop shape as plastic set (Faulconnier App. D; blocking/finishing "reinforces" it). Raising set to 0.95 holds the edges (+3 %) but removes curl in our model, which is why the split of section 5 is needed.
**(c) topology and edges in the reference samples.** Ucar 2000: cut (1 m x 1 m, corners cut at 45 deg); Mahadevan 2026: cut 5 x 20 cm (core-spun nylon-spandex, not cotton); Niu 2025: a small piece cut from a swatch (Fig. 2, p. 3); Tajiri 2024: cotton, bind-off at top and bottom (cut sides are not described in the text read); Poincloux: bars. So three of four curl references are cut pieces: cut edges do hold at rest. But Spencer (p. 61-62) and the patents say a cut plain edge ladders and frays when worked or pulled, and all yarn-level codes (Kaldor, Cirio, Ding, Tajiri) bind edges. So a stable bare cut edge is plausible for a *relaxed, low-tension* piece (no driving force on the free ends), not a robust property. No source gives a measured edge-loop growth, hence no quantitative target.
**(d) anything else.** (i) Stored tension: real fabric keeps knitting tension locked by friction (Mahadevan, Crassous "static trapped tension", Dresselhaus p. 7); ours drains to 0.17 (caveat 15, being handled separately). (ii) The set is almost surely anisotropic (section 5). (iii) Spun-yarn bending/twisting moduli are not the rod relations (Michel p. 12) - we already scale EI by 0.11. (iv) Hairiness: only qualitative (Kaldor p. 4).

## 5. Proposal: split the yarn set into an in-plane and an out-of-plane part

**Physical statement.** During loop formation the yarn is bent round the needle hook and the sinker, i.e. in the plane of the loop, well past its elastic limit (Faulconnier App. D, Tajiri p. 2 and 6). After relaxation the loop keeps most of that curvature as natural curvature. The out-of-plane curvature of the Omega loop (head and feet held down, side limbs lifted, Spencer p. 62) is produced by the interlooping constraint, is small, and stays elastic; it is the stored energy that is released as curl when the piece is cut (Ucar 2000 Part 1, Sec. 3; Spencer p. 62; Dresselhaus p. 18). The in-plane / out-of-plane assignment of plastic versus elastic is an **inference from these statements**, not a measured fact.

**Formula.** In the flat baseline frame, with `ez` the fabric normal and `kb_i` the curvature binormal vector at interior vertex i (a planar curve in the fabric plane has `kb` along ez):
```
kb_in  = (kb . ez) ez            # turning in the fabric plane (loop plane)
kb_out = kb - kb_in              # turning out of the fabric plane
kb0    = ref_in * kb_in + ref_out * kb_out
```
Today: `kb0 = ref_scale * kb` (`relax_solver.baseline_curvature`, l. 357). `corotate_kb0` (l. 381) already rotates the whole vector with the fabric, so the split done once in the flat baseline is carried through rolls unchanged.

**Constants.**
- `ref_out = 0.4`: unchanged (cotton stress relaxation 30-50 %, J. Text. Inst. 1954; Nasir 2013; already sourced in yarn_defaults).
- `ref_in`: **not a free constant**. The build is the measured relaxed stitch density (CPI/WPI, a rest state of the real fabric), so choose `ref_in` as the smallest value for which the flat 8 x 8 / 10 x 10 piece with the wall OFF keeps its course spacing within +-3 % (the model must hold a measured rest state). From the sweep above (x +2.0 % at 0.95, +3.6 % at 0.9) that is about 0.9-0.95 **[extrap]**; Faulconnier's nylon gives `(kappa_bar/kappa_0)^2 ~ 1` (mean, App. D) [graph], i.e. also close to full set. Declare the final number as a *calibration to the measured stitch density* (source: the CPI/WPI input; Heap et al. 1983 / Munden 1959 for the relaxed state), not as a measured cotton set.
- Strain cap: the existing `permanent(cap=)` logic (`set_cap` 7 %) is untouched.

**Files / functions.** `yarn_defaults.STANDARD` (new `ref_in`, keep `ref_scale` as `ref_out` for compatibility); `relax_state.Params` (l. 43, new field); `relax_solver.baseline_curvature` (the three lines above); `relax_job` / `shell_fold` argument `--ref-inplane`; resume check of `ref_in` next to `bend_scale`. `plastic()`/`permanent()` act on `kb - kb0` and need no change.

**What stays a numerical device (declare as such).** The loop-spacing wall (set_spacing, 10 x EA, +-10 %) once the split is in: keep it only if the test plan below still needs it, and then as a device with its unsourced stiffness. The friction smoothing length 0.01 R. The in-plane / out-of-plane decomposition by the global `ez` (approximate for the steep loop legs: a leg rising in z has its in-plane turning partly assigned to "out"; a better definition uses the local frame of each vertex relative to the baseline loop plane, to be done only if the simple version is promising).
Do **not** invent: a separate stiffness for "edge loops", extra pinning springs at the edge, or a larger mu to hold the edges. None has a source.

## 6. Test plan (Kaggle CPU only, one change per run; no simulation was run for this note)

Common: 8 x 8 `scratch/s4` build and tall 8 x 16 `scratch/a_tall_s4`, corotate ON, bend 0.11, mu 0.5, 150 settle rounds, same flat start as k16/k19, wall OFF. Measure with `measure_edges.py`, `measure_curvature.py`, `measure_migration.py` and the centre-spacing script of 3.2 (should be promoted into `scripts/tools/`).

| Run | Change | Expected if the proposal is right | Falsified if |
|---|---|---|---|
| T1a | `ref_out` 0.4, `ref_in` 0.95, wall OFF | course spacing (interior) within +-3 %, edge pairs <= +10 %, 0 pass-throughs; curl kx/ky still saddle-like with |kx|, |ky| at least 50 % of k19 (+0.29 / -0.12 /mm) | curl collapses to < 0.05 /mm: then the curl stress is in-plane and the split is wrong |
| T1b | `ref_in` 0.9 / 0.8 | interior drift about +4 % / +7 % (the sweep); edge pairs follow | drift is not monotone in `ref_in` |
| T1c | `ref_in` 0.4, `ref_out` 0.95 (reverse split) | edges open as in k19 (+14-16 % interior), curl weak or absent | edges hold: then set matters regardless of component, split is not the point |
| T1d | T1a + `--edges knitted` | little change (edges already hold); confirms ties are unnecessary | edges still open: look at tails and free-end mechanisms (rank 4) |
| T1e | T1a with mu 0.36 / 0.71 | modest changes of edge spacing and roll extent (mu 0 vs 0.5 earlier changed edges +30 -> +12 %) | big change: friction is more important than assumed |
| T1f | T1a with the wall ON | no regression of "holds"; check that curl is no longer one-directional (k16: ky only) | still one-directional: wall is not the only blocker |
| T1g (tall) | T1a on 8 x 16 | edge roll runs further than k16_b011_tall because the wall is off; bottom edge roll beyond 2 courses (earlier it stopped after about two courses, REPORT_NOTES 6.6) | same stop after two courses |

Additional logging for T1a (cheap, no new physics): at the end of the last round, the share of contact pairs at the Coulomb limit (sliding) and the sum of `mu Fn` over pairs per loop, to see whether friction is saturated at edge loops.

## 7. Could not get / not done

- Crassous, "Discrete-element-method model for frictional fibers", Phys. Rev. E 107, 025003 (2023): the DER + contact model their papers rely on (normal/tangential contact details). Not fetched (time); cited only through Faulconnier p. 2.
- Shimamoto et al., "Topological defect propagation to classify knitted fabrics", arXiv 2506.22369 (2025): cited by Faulconnier for laddering topology; not read.
- J. Natural Fibers 2021, doi:10.1080/15440478.2021.1875349 (cotton yarn-yarn mu 0.36-0.40): paywalled/refused, abstract snippet only.
- Munden 1959 and Heap et al. 1983 (relaxed stitch-density references): not in the folder (Crassous cites them as refs 16 and 18); used only as named in Crassous p. 1.
- Any measurement of cut-edge loop growth or run force of cotton jersey: searched (Kaldor, patents, textile journals), none found. The only quantitative "run" data are Faulconnier's nylon thresholds.
- Hairiness effect on yarn-yarn friction in a knit: only the qualitative Kaldor remark; Renner and Bueno (Beltwide Cotton Conferences, snippet only) not obtained.
- Cirio 2015's contact friction was read for the model description; its edge treatment is stated only as a sentence on p. 3.

## 8. Open questions for K

1. Is the in-plane / out-of-plane split of the set acceptable as a **model assumption** (flagged as inference), to be calibrated by the stitch density? If a measurement of the curvature of a yarn pulled out of a cotton jersey existed (Faulconnier App. D did it for nylon), it would settle `ref_in` and `ref_out` directly; K cannot measure (software-only), so the published curve for cotton would be needed (none found yet).
2. The wall: once T1a holds without it, remove it, or keep as a declared device (my recommendation: remove the default, keep the option).
3. Edge target: there is no measured cut-edge growth. Accept "loops stay interlocked (0 pass-throughs), course spacing within the relaxed-fabric tolerance of +-10 % of CPI/WPI (Spencer)" as the criterion?
