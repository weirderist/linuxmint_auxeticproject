# S1: seven sources in the folder not yet cited by the project (read 2026-12-09)

All seven were read in full (text extraction) and the figures that carry numbers were looked at where they are raster images. Page numbers are PDF page numbers unless "journal p." is written. Numbers read off a graph are marked **(graph, estimate)**. Nothing here was run.

Project facts used for the comparison: our stretch test (scripts/yarn_model/stretch_test.py) uses engineering strain, nu = -eps_trans/eps_long, markers at 1/4 and 3/4 of the gauge, width at mid-gauge, steps 5 % (1 % near break). Measured Pattern 1 data (data/pattern1_npr): cotton Ne 10, wale direction, hand stretch, 60 fps video, rows below 0.2 strain flagged as pixel noise.

Filename warnings: the file "Liu's Development of Auxetic Fabrics Using Flat Knitting Technology.pdf" is by Hu, Wang and Liu (first author Hu). The file "Liu's Study on the Tensile Behavior of Helical Auxetic Yarns" is by Sai Liu and Du (2023). SOURCES.md rows below use the true authors.

---------------------------------------------------------------------

## 1. Glazzard and Breedon, weft-knitted auxetic textile design

**Citation (from the PDF, p. 1).** Glazzard, M.; Breedon, P. "Weft-knitted auxetic textile design", *Phys. Status Solidi B* (2013), pp. 1-6 (online first, 2 Sep 2013), DOI 10.1002/pssb.201384240. (Mohmmed 2025 cites it as pss(b) 2014; volume/pages are not printed on the PDF: CHECK before citing in the report.)

**What it does.** A design-led study of one relief + transfer-stitch fabric ("TP4": face/reverse stitch blocks, blocks transferred one needle left/right to make a chevron, inspired by the "double arrowhead" geometry), knitted on a 14-gauge Stoll CMS machine (gauges 10 and 14 used overall, p. 2) with covered elastomeric yarn (Zimmermann Ultralastic 3772X-0010, Lycra with one polyamide covering, several ends; p. 3).

**Quantitative results.**
- Test (p. 4): sample marked with a 100 x 100 mm template, points every 10 mm; clamps moved in 10 mm steps up to 100 mm extension or strong resistance; photograph per step; Cell^B image analysis; repeated turned 90 degrees. Average of 10 identical tests (Figs 7, 8, p. 4). It does not compute a Poisson's ratio: it reports transverse width curves and percentages of the rest width.
- Table 1 (p. 5): largest transverse width as percent of rest width, centre lines 5-7: 107.1 / 108.6 / 108.7 % for extension along X (courses); 109.6 / 109.6 / 109.5 % for extension along Y (wales). Edge lines (1, 11) 100.4-104.5 %, smaller because clamps constrain them.
- Expansion peaks at about 40-50 mm extension (p. 5), then the width falls again; the fabric never narrows below its rest width within 100 mm.
- Yarn choice changed the auxetic behaviour strongly (p. 3).

**Use for the project.**
- (a) Validation data: NO (no nu, elastic covered yarn, not cotton). Qualitative shape only: nu is negative first and returns toward positive once the structure has unfolded, the same behaviour as our measured Pattern 1 curve (-0.69 at 0.21 to about -0.41).
- (a) Protocol: supports the marker-grid / mid-gauge width idea and the remark that clamps suppress edge lateral change (p. 5). Edge transverse lines 1 and 11 behave least.
- (c) Design rules: purl-rib style relief blocks + transferred stitches give expansion in both axes; supports that the fold (relief) is the mechanism. Weak.
- Mostly background.

**Draft SOURCES.md row.**
| Glazzard, Breedon (2013), "Weft-knitted auxetic textile design", *Phys. Status Solidi B*, DOI 10.1002/pssb.201384240 (volume/pages CHECK) [folder] | Background and protocol precedent for a marker-grid width measurement on knit/purl relief fabrics (width peaks at 107-110 % of rest, p. 5); not a nu data source | docs/REPORT_NOTES.md section 4 (proposed) |

---------------------------------------------------------------------

## 2. Hu, Wang and Liu, auxetic fabrics by flat knitting

**Citation.** Hu, H.; Wang, Z.; Liu, S. "Development of auxetic fabrics using flat knitting technology", *Textile Research Journal* 81(14), 1493-1502 (2011), DOI 10.1177/0040517511404594 (volume/pages from Glazzard ref [10] and Luan ref 9; the PDF shows the online-first pagination 1-10).

**What it does.** Three families of weft-knitted auxetic fabrics on Stoll CMS822 E7.2 and CMS530 E3.5.2 flat machines: foldable (face/reverse loops), rotating rectangles, re-entrant hexagon; compares measured nu(strain) with rigid-geometry formulas (Eqs 2-5).

**Quantitative results.**
- Method (PDF p. 3): KES tensile tester with microscope; axial strain from the tester, transverse strain from the distance between two marked points; nu = -eps_t/eps_a (Eq. 1).
- Fig. 2 (PDF p. 4): face/reverse loops in rectangular blocks, 15/1 Nm lambs wool, folded fabric, loaded along the courses. nu is not monotonic: **(graph, estimate)** about 0 at 0 % strain, minimum about -0.13 at about 120 % strain, back to about +0.04 at about 260 %. Auxetic up to 240 % strain (p. 5). This is the "Liu et al. Fig 2.4.2.1" curve K's report used (course direction, minimum about -0.13 at 120 %): that curve belongs to THIS paper, so cite Hu et al. 2011.
- Fig. 3 (PDF p. 5): horizontal and vertical stripes of face/reverse loops, 30/2 Nm mercerised wool, auxetic in both directions, effect decreasing with strain **(graph, estimate)**: course direction about -0.41 at about 3 %, -0.30 at 25 %, -0.1 at 55 %, 0 at about 65 %, +0.06 at about 82 %; wale direction (faint curve) about -0.18 at 0 %, 0 at about 45 %. The text (p. 6) says auxetic range 45 % (course) and 62 % (wale) and that the course effect is larger; the graph reading puts the zero crossing of the course curve later than the wale one: text and graph disagree, so do not quote the ranges.
- Rotating rectangles (Fig. 5, PDF p. 7), 15/2 Nm wool, interlock, a = 20 mm, b = 17 mm, theta0 = 0; re-entrant (Fig. 7, p. 9) 24/2 Nm acrylic, a = 30, b = 25 mm, theta0 = 55 degrees; pseudo re-entrant (Fig. 8, p. 10) a = 8, b = 5 mm, theta0 = 60 degrees. In all three the measured auxetic effect DEcreases with strain while the rigid-unit model predicts it INcreasing, and the model is much more negative (pp. 7-10). Reasons given: units change shape, yarn slippage, limited rotation at loop connections.
- Conclusion (p. 10-11): rigid geometric models are not suitable; models must include loop deformation and yarn slippage.

**Use for the project.**
- (a) Validation: yes, as qualitative/graph-level reference only. Fig. 3d course curve (stripe pattern, wool 30/2 Nm, graph-read -0.41 at about 3 %) is the same magnitude as our Pattern 1 end value (-0.41) but a different pattern, yarn and direction. Fig. 2d (blocks, face/reverse rectangle) is the nearest to a knit/purl block pattern: shape "min -0.13 at 120 %, then positive". Add as `provenance: literature`, `role: reference`, with graph-read points only, never as calibration. Strain definition = engineering strain, same as ours.
- (a) Protocol precedent for markers at mid-sample; no speed, no gauge length stated in the PDF.
- (b) No constants for our code.
- (c) Design rule: fold in a block (rectangular) arrangement gives the long, parabolic auxetic range because the fold needs high strain to open (p. 5): supports our fold-first view; the number of courses vs wales per unit cell matters (p. 5).
- Strong support for the statement "rigid-geometry (Miura-type) predictions are wrong in trend; yarn slip/loop deformation matter": that is exactly why the project simulates the yarn.

**Draft SOURCES.md row.**
| Hu, Wang, Liu (2011), "Development of auxetic fabrics using flat knitting technology", *Text. Res. J.* 81(14), 1493-1502, DOI 10.1177/0040517511404594 [folder; file named "Liu's Development..."] | Literature nu(strain) curves for folded knit/purl block and stripe fabrics (Fig. 2d: min about -0.13 at about 120 %, graph-read; Fig. 3d: -0.41 to +0.06, graph-read); evidence that rigid-unit models get the trend wrong | docs/REPORT_NOTES.md section 3/4 (proposed); data/ literature reference dataset (proposed) |

---------------------------------------------------------------------

## 3. Liu, Hu, Lam and Liu, NPR weft-knitted fabrics (Miura-ori-type)

**Citation.** Liu, Y.; Hu, H.; Lam, J. K. C.; Liu, S. "Negative Poisson's Ratio Weft-knitted Fabrics", *Textile Research Journal* 80(9), 856-863 (2010), DOI 10.1177/0040517509349788.

**What it does.** A 3D zigzag structure of equal parallelogram planes (the Miura-ori-type geometry) gives a closed-form nu depending only on theta (Eq. 5); three knit/purl patterns (C12-W12, C12-W6, C6-W12) are knitted on a Stoll CMS 822 E7.2 (stated "gauge 14", NP 12.5), 100 % wool 2/28 Nm yarn (p. 5), and nu is measured when stretching along the courses.

**Quantitative results.**
- Geometry (p. 3-4): BE = 2a sin(theta), AF = 2b cos(gamma)/cos(theta); nu_BE = -(cos(theta0)/cos(theta) - 1)/(sin(theta)/sin(theta0) - 1) and nu_AF the reciprocal-form counterpart (Eq. 5). Independent of a, b, gamma.
- Table 1 (p. 5), relaxed fabrics (3 days after removal): C12-W12 a 1.6 cm, b 1.8 cm, gamma 1.23 rad, theta0 0.62 rad; C12-W6 0.8, 1.6, 1.07, 0.95; C6-W12 1.4, 0.9, 1.29, 1.18.
- Derived by Claude from Eq. 5 (not printed in the paper): the theory value at the relaxed state is -cot^2(theta0) for nu_AF: -1.96 (C12-W12), -0.51 (C12-W6), -0.17 (C6-W12). This matches the paper's statement that smaller theta0 gives larger NPR (p. 7).
- Test (p. 6): specimens cut about 170 x 150 mm, relaxed 3 more days, gauge length 150 mm, stretched along courses, five marker pairs in each direction near the centre to reduce clamp effect, digital camera per deformation step, strains from marker distances averaged over the five pairs (Eqs 6-8), nu_yx = -eps_x/eps_y. NPR only along the course direction.
- Fig. 6 (p. 8): measured nu vs course strain for the three fabrics, all negative, decreasing in magnitude with strain, always less negative than theory; the gap grows as theta decreases. Fig. 6 is a vector graphic that could not be rendered here: numbers NOT read.
- Reasons for theory-experiment gap (pp. 7-8): a, b, gamma not constant (loop deformation), folded fabric opens with difficulty at the start, thickness ignored.

**Use for the project.**
- (a) Validation: this is the Batch A "Miura-ori" source in K's report (nu -0.04 to -0.15). Direct comparison needs a Miura-ori matrix run in our yarn model; the paper gives theta0 and a, b, gamma per pattern, so our relaxed fabric's opening angle theta0 could be measured and compared with Table 1 (relaxed values after 3 + 3 days).
- (a) Protocol is the closest to ours: markers in the centre, five pairs averaged, engineering strain, gauge length 150 mm, relax before test. Adopt "relax the specimen before the test" as the justification for our settle step. No test speed given.
- (c) Strong design rule: initial fold angle theta0 controls NPR (smaller = larger NPR); more closed zigzag in the wale direction gives more wale expansion (p. 7). Supports "fold direction and depth set NPR".
- (b) Nothing for constants.
- To do (needs the graph): read Fig. 6 points from the PDF with a viewer (vector page 8).

**Draft SOURCES.md row.**
| Liu, Hu, Lam, Liu (2010), "Negative Poisson's ratio weft-knitted fabrics", *Text. Res. J.* 80(9), 856-863, DOI 10.1177/0040517509349788 [folder] | Source of the Miura-ori-type geometry and Eq. 5; test protocol (centre markers, 5 pairs, 150 mm gauge, 3-day relaxation); theta0 table for validating fold depth; NPR falls with strain and theory is more negative than experiment | docs/REPORT_NOTES.md section 3 (proposed); stretch_test.py protocol comment (proposed) |

---------------------------------------------------------------------

## 4. Liu and Du, helical auxetic yarns by finite elements

**Citation.** Liu, S.; Du, Z. "Study on the Tensile Behavior of Helical Auxetic Yarns with Finite Element Method", *Materials* 16(1), 122 (2023), 11 pp., DOI 10.3390/ma16010122.

**What it does.** ABAQUS model of a helical auxetic yarn (stiff nylon filament 16.7 tex wrapped on polyurethane core 277.5 tex; SI/mm units; C3D8H core mesh 0.1 mm^2, C3D8 wrap mesh 0.3 mm^2; pp. 2-3). This is a filament/yarn-level model, not a fabric.

**Quantitative results.**
- Initial helix angle 14.5 degrees: nu_min = -2.5 at 5.0 % strain; 29.5 degrees: -0.1 at 26.9 %; above 30 degrees almost no auxetic effect (pp. 3-5).
- Contact: friction coefficient 0 gives no auxetic effect (positive nu); coefficients 0.01 to 1 give almost the same curves (p. 6, Fig. 7). Core Poisson's ratio 0 gives more negative nu (Table 1, p. 6: -1.0 at 9.9 % strain; both zero: -1.2 at 16.5 %). A pair of yarns reaches about -3 at 10 % (p. 6).
- Helical wavelength lambda0 = 2 pi (R0 + d0/2)/tan(theta0) (Eq. 1, p. 3).

**Use for the project.**
- (a) Validation: no (yarn, not fabric; synthetic filaments).
- (b) Constants: none for cotton. It gives one supporting fact: auxetic response is insensitive to the exact friction value above about 0.01 but disappears at mu = 0 in a contact-driven yarn mechanism. This is a weak, different-system analogy for our mu 0.5; do not cite it as the source of mu.
- (d) Background only. Optional report remark: the same "yarn and contact is needed to get NPR" statement.

**Draft SOURCES.md row.**
| Liu, Du (2023), "Study on the tensile behavior of helical auxetic yarns with finite element method", *Materials* 16(1), 122, DOI 10.3390/ma16010122 [folder] | Background on yarn-level finite-element modelling of auxetic yarns; contact friction needed for the effect but its value barely matters (Fig. 7, p. 6); not used for constants | docs/REPORT_NOTES.md section 6 (proposed; background only) |

---------------------------------------------------------------------

## 5. Luan, Newman, West, Lee and Rokkam, efficient Poisson's ratio evaluation

**Citation.** Luan, K.; Newman, Z.; West, A.; Lee, K.-L.; Rokkam, S. "Efficient Poisson's Ratio Evaluation of Weft-Knitted Auxetic Metamaterials", *Textiles* 3(3), 275-286 (2023), DOI 10.3390/textiles3030018.

**What it does.** Knits four auxetic chevron/triangular patterns and a single jersey in one blanket (same stitch density), 14-gauge Shima Seiki N.SVR 123SP, yarns 26/1 Ne Nomex and 30/1 Ne modacrylic/lyocell/Twaron blend (p. 8; not cotton). Proposes a no-tensile-test nu from the dimensions of the off-machine fabric relative to the single jersey and three coefficients K1-K3.

**Quantitative results.**
- Eq. 4 (p. 7): nu = -L0 (W1 - W0) / (W0 (L1 - L0)) with 0 = single jersey, 1 = auxetic. This is a shrinkage ratio between two relaxed states, NOT a nu measured by stretching; the paper says it is close to the upper limit of NPR (p. 12).
- Table A1 (p. 13), mm: single jersey L0 25, W0 21.33, T0 0.88; small chevron L1 16.4, W1 11, T1 3.52; medium 16.93, 8.03, 4.21; large 15.27, 7.4, 4.07; triangular 17.27, 8.43, 4.82.
- Table A2 (p. 13): proposed nu: -1.5, -1.81, -1.68, -1.28 (small, medium, large, triangular); unit strain method nu': -1.12 +- 0.35, -1.06 +- 0.21, -1.22 +- 0.19, -0.92 +- 0.11. K2 1.28 / 1.55 / 1.43 / 1.67.
- Check by Claude: Eq. 4 with Table 1 inputs gives -1.50, -1.81, -1.68 and **-1.96 for the triangular pattern, not the printed -1.28**; K2 for triangular (1.67) does agree with Table 1. So the printed -1.28 is inconsistent with the paper's own formula; use only with that caveat.
- Auxetic thickness is 4-5.5 x the single jersey thickness (3.5-4.8 mm vs 0.88 mm); the fabrics are about 40 % shorter and 40-65 % narrower than the single jersey (p. 10).
- Unit strain method (p. 9): Nikon stereo microscope, 2x; MTS Q-Test, top clamp speed **5 mm/min (quasi-static)**, stretched until flat; distances OA, OB, O'A', O'B' on a chevron unit cell, each measured three times. Reason given why this method underestimates NPR: stored elastic energy is partly consumed in fibre/yarn deformation and slippage, and load does not propagate evenly (p. 12).
- Intro (p. 4): lateral strain is largest at the mid-line of the sample, clamps limit both ends; out-of-plane deformation of the specimen can cause underestimation.

**Use for the project.**
- (a) Validation: partly. The ONLY dataset in this set with a thickness number for relaxed knit/purl-type chevron fabrics: relaxed-state thickness is 4-5.5 x single jersey, shrinkage 35-65 %. Our shell/yarn fold gives size change (x -67 % in r3) and thickness (8.4 mm); these can be compared qualitatively (relaxed contraction and thickening of a folded fabric). Yarn is aramid/modacrylic, so do not use magnitudes quantitatively.
- (a) Their unit-strain nu' (-0.9 to -1.2, secant from relaxed to flat) is NOT comparable with our tangent/secant curve at 0.2-1.4 strain; if used, compute our secant from relaxed to flat the same way.
- (b) Test speed 5 mm/min as a source for "quasi-static" in the stretch_test protocol (now UNSOURCED); no constants for E, mu or contact.
- (c) Design rule (p. 5, p. 12): alternating face/back loops balances the loop's curling forces and gives structural shrinkage; supports the idea that the fold comes from unbalanced face/back loop forces (our curl physics). Pattern size effect: width change linear in pattern size, length change not (p. 10).

**Draft SOURCES.md row.**
| Luan, Newman, West, Lee, Rokkam (2023), "Efficient Poisson's ratio evaluation of weft-knitted auxetic metamaterials", *Textiles* 3(3), 275-286, DOI 10.3390/textiles3030018 [folder] | Relaxed-state contraction and thickness of chevron/triangular face-back fabrics vs single jersey (Table A1); 5 mm/min quasi-static test speed; unit-strain nu' -0.92 to -1.22 (aramid/modacrylic yarns); caveat: printed nu of the triangular pattern disagrees with its own Eq. 4 | docs/REPORT_NOTES.md section 3 (proposed); stretch_test.py protocol comment (proposed) |

---------------------------------------------------------------------

## 6. Mohmmed, Ahmed, Duru, Navidfar and Trabzon, review of NPR knitted fabrics

**Citation.** Mohmmed, R.; Ahmed, H. A. M.; Duru, S. C.; Navidfar, A.; Trabzon, L. "Negative Poisson ratio based on textiles knitting fabric manufacturing process and mechanical properties: A review", *Journal of Industrial Textiles* 55, 1-31 (2025), DOI 10.1177/15280837251319522.

**What it does.** Review of warp, weft and 3D knitted auxetic structures. Secondary source: it repeats results of the papers above (it reproduces Hu 2011 Figs 2 and 15, Liu 2010 Fig 14).

**Quantitative content.** Definition of nu and range -1 to 0.5 (p. 4); measurement by marks plus video, largest lateral change at mid-sample because of clamps (pp. 5-6, 13); a quoted "auxetic fabric BS" of nu -2.6 in the course direction (p. 7, secondary, from its ref 31 on warp-knitted spacer fabric, not a weft knit); statement that nu improves strongly with loop length (p. 17, ref 89, no numbers); Blaga et al. studied the effect of loop density/length and repeat size on folding of links-links (knit/purl) structures (p. 14, ref 82, no numbers).

**Use for the project.**
- Background only. Do not take numbers from it: they are secondhand.
- Useful as a pointer: ref 82 (Blaga et al., foldable weft-knitted links-links structures, effect of loop length/density and repeat size on the fold) and ref 89 (Osman and Mohamed, loop length vs NPR) bear on our loop-length / fold questions and are worth sourcing (see docs/PAPERS_TO_SOURCE.md): add them there.

**Draft SOURCES.md row.**
| Mohmmed, Ahmed, Duru, Navidfar, Trabzon (2025), "Negative Poisson ratio based on textiles knitting fabric manufacturing process and mechanical properties: a review", *J. Ind. Text.* 55, 1-31, DOI 10.1177/15280837251319522 [folder] | Review/background; source of pointers to Blaga et al. (fold vs loop length/repeat) and Osman and Mohamed (loop length vs NPR); no numbers taken | docs/PAPERS_TO_SOURCE.md (proposed) |

---------------------------------------------------------------------

## 7. Zhao, Endo, Kanamori and Mitani, generalized waterbomb tessellations

**Citation.** Zhao, Y.; Endo, Y.; Kanamori, Y.; Mitani, J. "Approximating 3D surfaces using generalized waterbomb tessellations", *Journal of Computational Design and Engineering* 5(4), 442-448 (2018), DOI 10.1016/j.jcde.2018.01.002.

**What it does.** Tiles a parametric target surface with waterbomb bases, then makes the mesh developable (flattens to a plane without stretching) with a Levenberg-Marquardt solve of the angle constraint: the sector angles around each interior vertex sum to 360 degrees (Eq. 2, p. 3); interior vertices free, boundary fixed; stop when max |360 - sum| < 1e-5 (p. 4); converged in 198 iterations on the example (p. 4).

**Quantitative results.** Table 1 (p. 4): 48 / 70 / 117 / 280 bases take 0.31 / 0.85 / 9.35 / 158.6 min with mean distance to target 3.3e-2 / 2.95e-2 / 2.4e-2 / 1.6e-2 (normalised). Table 3: a 550-base torus took 853 min. It is origami geometry, not knitting; no fabric data.

**Use for the project.**
- Background only for NPR. One possible concrete use: the angle-sum condition is a cheap independent test that a shell sheet is developable (isometric) in the sense of "no stretching": our notes say the shell path sheets were checked as isometric by another method (CLAUDE.md, 2026-12-08); Eq. 2 can serve as a second check of the sheet at each fold fraction. Proposed only.
- It also shows why Miura-ori / waterbomb crease patterns are rigid-foldable, supporting the report remark that origami-like geometry gives NPR only for rigid units (contrast Hu 2011: knit loops are not rigid).

**Draft SOURCES.md row.**
| Zhao, Endo, Kanamori, Mitani (2018), "Approximating 3D surfaces using generalized waterbomb tessellations", *J. Comput. Des. Eng.* 5(4), 442-448, DOI 10.1016/j.jcde.2018.01.002 [folder] | Background (origami developability: angle-sum 360 degrees at interior vertices, Eq. 2); optional second isometry check for shell fold sheets | scripts/shell_derived_target/shell_fold.py (proposed) |

---------------------------------------------------------------------

## Summary of what to adopt

1. Fig. 2d of Hu et al. 2011 (not "Liu et al.") is the course-direction curve in K's report: cite it correctly.
2. Add literature reference datasets (graph-read points only, `role: reference`) from Hu 2011 Figs 2d, 3d; Liu 2010 Fig 6 still has to be read.
3. Test protocol sources: Liu 2010 (centre markers, 5 pairs, 150 mm gauge, relax before test), Luan 2023 (5 mm/min quasi-static).
4. No source for E, mu, contact stiffness, Peirce diameter, creep or strain limits was found in these seven papers.
5. Luan 2023 Table A2 triangular nu (-1.28) conflicts with its own Eq. 4 (-1.96).

## NOT DONE (to resume later)

- Liu 2010 Fig. 6 (PDF p. 8, vector graphic): measured nu points not read (no PDF renderer in this environment).
- Mohmmed refs 82 and 89 (Blaga et al.; Osman and Mohamed) not sourced; add to docs/PAPERS_TO_SOURCE.md (not edited here by rule).
- Glazzard volume/pages not on the PDF.
