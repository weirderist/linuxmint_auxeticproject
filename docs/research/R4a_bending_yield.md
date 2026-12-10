# R4a. Bending rigidity (caveat 9), elastic limit (caveat 12), radius and flattening assumptions (caveat 14)

Written 2026-12-09 by a research subagent. No simulation was run, no repository file other than this note was edited.
Units: 1 gf cm^2 = 0.980665 N mm^2; 1 gf mm^2 = 9.80665e-3 N mm^2. Rod reference: EI_rod = 0.1153 N mm^2 (E 500 MPa, R 0.1309 mm), so bend_scale = B / 0.1153 N mm^2.
Marking: [G] = graph reading, [S] = secondary source, [X] = extrapolation by the author of this note, [UNSOURCED].

## 1. Measured bending rigidity of spun yarns

| Source (page) | Yarn | Method | B as printed | B in N mm^2 | bend_scale | Remark |
|---|---|---|---|---|---|---|
| Ucar 2000, J. Text. Eng. 46, p. 113 (in P/claude) | cotton knitting yarn, 20 Ne = 29.5 tex, mean of 10 | two-support beam (one end clamped, other end on polished support, span 10 cm, own weight) | 0.8e-2 gf cm^2 | 7.85e-3 | 0.068 at 29.5 tex (rod EI at 29.5 tex is smaller, see section 3) | The value the project uses. Total bending, incl. frictional part. |
| Ucar 2000, p. 113, quoting Postle & Munden | worsted knitting yarn 88.6 tex | not stated (secondary) | 1.2e-2 gf cm^2 | 1.18e-2 | - | Other fibre; only an order-of-magnitude check. |
| Alshukur & Macintyre 2020, IJFTR 45(1) 40-48, Table 3, p. 47 (PDF now in P/claude) | combed cotton, 3-ply, resultant 126 tex ("R126/3"), 50 mm span, 20 specimens | two-support beam, own weight | 1.579 gf mm^2 (SD 0.774, CV 49 %) | 1.55e-2 | - | Per tex 1.23e-4 N mm^2/tex, against Ucar 2.66e-4 (same configuration, other yarn; plied; CV 49 %). |
| same, Table 3 | lambs wool/cotton 2-ply R120/2 | same | 3.662 gf mm^2 | 3.59e-2 | - | Other rows are wool or blends: not cotton. |
| same, Table 2, p. 46 | Ne 2/2/3 core-spun sewing thread, 5 sheets/subgroups | KES-FB2 pure bending | mean 1.48 gf mm^2 (SD 0.115) | 1.45e-2 | - | |
| same, Table 2 | same thread | two-support frame | mean 5.182 gf mm^2 (CV 36 %) | 5.08e-2 | - | 3.5 x the KES mean. |
| same, Table 2 | same thread | ring loop (weighted ring) | mean 6.965 gf mm^2 | 6.83e-2 | - | 4.7 x the KES mean. |
| Behera, Sardana, Verma 2001, IJFTR 26(3) 280-286, Table 3, p. 283 (PDF now in P/claude) | 100 % cotton ring yarn 21.63 tex (Table 2, p. 282) | Shirley weighted-ring (FR = 98.1 M L^2/Z dyne cm^2, p. 281) | "3.002" with a unit that the OCR renders ")IN.m" | NOT USABLE | - | The unit cannot be read from the text layer, and page images could not be rendered here (no poppler). The reading micro-N m^2 would give 3 N mm^2 (300 x Ucar), which is physically absurd, so the unit is probably mN mm^2 or a misprint. K should look at the printed table before anyone uses it. |
| Ding et al. (arXiv 2307.12360, Table 1 and App. B), already in the project | acrylic 16/2 spun yarn | bending test | bending modulus 0.249 MPa vs tensile 79 MPa | ratio 0.0032 | 0.0032 | Acrylic, plied: not cotton. |
| Project estimate from fibres, yarn_defaults.py | cotton, 186 fibres of 15 um, E_f 1520 MPa (Xiong 2026) | computation n_f E_f pi r_f^4/4 | - | 7.0e-4 | 0.006 | Lower bound for free fibres (no friction, no twist locking). |

Not found: any measured B of single cotton ring yarns across several counts. Carlene 1950, Owen, Gupta, Park & Oh 2006 (Text Res J 76, 478, cited in Alshukur ref 2), Postle & Munden, KES yarn data and Ghane 2008/2009 are paywalled or not open; Ghane's yarns are PET multifilament. See section 6.

## 2. Scaling with count (question b)

- Lower bound, free fibres: the minimum yarn bending rigidity is the sum of the fibre rigidities (Alshukur & Macintyre, p. 40, citing Lawrence 2003 and Goswami et al. 1977; secondary). For the same fibre this is proportional to the number of fibres, hence to tex (exponent 1). Twist, fibre friction and migration raise it above this bound.
- Upper bound, solid rod: EI proportional to d^4, hence tex^2 (exponent 2).
- Data: Ucar 29.5 tex gives 2.66e-4 N mm^2 per tex; Alshukur 126 tex (3-ply) gives 1.23e-4 per tex. Read as one power law this gives an exponent of about 0.5 [X], but the two yarns differ in ply, method details and operator, and the CV of Alshukur's value is 49 %: it shows only that no exponent above 1 is supported. I found NO measured exponent for single cotton yarns.
- Conclusion: use exponent 1 (proportional to tex) as the central choice, exponent 2 as an upper limit. For 49.2 tex: x1.668 (linear) or x2.78 (squared).

## 3. Value for 49.2 tex (question c)

Ucar's configuration (fixed end, simple support, own weight) is the configuration of Alshukur & Macintyre ("two-support configuration"), so the 1.6 factor transfers in kind, not in size:
- Alshukur Eq. 3, p. 45: frame = 0.1588 + 1.605 x KES (R^2 0.67, adjusted 0.62, one sewing thread, p-value 0.007); abstract: "at least 1.6 times". The measured mean ratio on that thread is 3.5 (frame) and 4.7 (ring loop). The authors attribute the gap to the frame measuring total bending (elastic plus coercive/frictional) while KES measures the elastic part (p. 46).
- Our rod is elastic with its own contact friction, so the elastic (pure bending) value is the matching quantity; the frictional couple of the yarn itself is not modelled.

| Case | B at 29.5 tex (gf cm^2) | tex scaling to 49.2 | B(49.2) N mm^2 | bend_scale |
|---|---|---|---|---|
| Ucar as measured, linear | 0.80e-2 | x1.668 | 1.31e-2 | 0.113 (the current 0.11) |
| Ucar as measured, tex^2 | 0.80e-2 | x2.78 | 2.18e-2 | 0.19 |
| Ucar / 1.6 (KES-equivalent, lower bound of the correction), linear | 0.50e-2 | x1.668 | 8.2e-3 | 0.071 |
| Ucar / 3.5 (mean frame/KES ratio of the one thread), linear | 0.23e-2 | x1.668 | 3.7e-3 | 0.032 |
| Fibre lower bound | - | - | 7.0e-4 | 0.006 |

RECOMMENDATION. bend_scale 0.11 is acceptable as the upper-central value (it is the measured total two-support value). The value consistent with an elastic rod is about 0.07 (Ucar / 1.6, linear), with a range 0.03-0.19 (0.03: mean ratio 3.5; 0.19: tex^2 on the uncorrected value). The estimate rests on ONE measurement of one 29.5 tex yarn (Ucar, mean of 10, two-support), one correction factor measured on one core-spun sewing thread (Alshukur), and the linear count scaling (no source for the exponent). Also note that Ucar used his B inside his own curling model, which he compared with experiment (the project's curl check is therefore tied to the two-support value; REPORT_NOTES 6.6). If K keeps curl behaviour as the criterion, keep 0.11; if K wants the elastic value, use 0.07. Either way state the range in the report.

## 4. Elastic limit and set (caveat 12)

Free sources found only a secondary table. The primary sources (Meredith 1945, J. Text. Inst. 36, T107; Susich & Backer 1951; Morton & Hearle, Physical Properties of Textile Fibres, ch. 15 "Elastic recovery", p. 338 in the 2008 table of contents which I could read from the Isfahan course copy, the table itself not in the free part) are NOT freely available. What I could cite:

| Source | Statement | Status |
|---|---|---|
| Slideshare deck "physical properties of fiber" (de.slideshare.net/lilybhagat3), a student compilation | cotton elastic recovery 91 % at 1 %, 74 % at 2 %, 66 % at 3 %, 45 % at 5 % extension (flax 90/70/60) | [S], no citation on the slide; the mapping of the four numbers to 1, 2, 3, 5 % follows the slide layout |
| Haile et al. 2024, IJFTR 49(4) 426-433, p. 430 (PDF now in P/claude) | "Cotton has no yield point... recovery gradually approaches 0.3... Even minor strains cause significant residual deformation"; ring yarns recover more than rotor yarns; more twist, poorer recovery | [S] (cites a textbook, ref. 15); no cotton-only yarn recovery curve |
| Xiong et al. 2026, Materials 19, 560, p. 8 | cotton yarn "exhibits a linear elastic behaviour" in a monotonic low-speed pull | no recovery test, so no set information |
| Ding et al. 2023 (SI) | yarn-in-fabric tests were limited to 15 N "to prevent plastic deformation"; no strain given | no number |
| Poincloux 2018 (PRX), Geometry and Elasticity of a Knitted Fabric, p. ~3 | checked that the NYLON monofilament thread does not deform irreversibly | not cotton |

Consequences [X]:
- Recovery below 100 % already at 1 % extension means that the fibre has no sharp yield point. The permanent set implied by the table is set = (1 - recovery) x strain: 0.09 % at 1 %, 0.52 % at 2 %, 1.0 % at 3 %, 2.75 % at 5 %.
- A perfectly plastic law with yield strain eps_y gives set = strain - eps_y. Matching the table: eps_y = 0.91 % (from 1 %), 1.5 % (2 %), 2.0 % (3 %), 2.25 % (5 %). So the current YIELD_STRAIN 0.01 overstates the set above 2 % by a factor of about 2 (1 % at 2 %, 2 % at 3 %, 4 % at 5 %).
- Yarn against fibre: no free data found. Twist adds elastic geometric recovery (helix) but also lets fibres slip; Haile says recovery falls with twist. Treat the fibre table as the best available proxy, uncertainty large.
- Hardening / cyclic data for cotton yarn: none found in free sources.
- SET_CAP = 7 % (breaking strain) is not a physical estimate. By the table the largest permanent set at 5 % extension is about 2.75 %; extrapolated to 7 % (recovery roughly 35 % [X]) it is about 4.5 %. The cap is therefore never the binding limit in practice (the yield law sets it); it is generous, not wrong. A cap of 3 % would match the 5 % row of the table.

RECOMMENDATION. YIELD_STRAIN: central 0.015, range 0.01-0.02 (it reproduces the 2 % row exactly, is within 0.5 % of the table up to 5 %, and the simulated strains are mostly below 2 %). Keep 0.01 only if K prefers the conservative reading (1 % = recovery drops under 91 %). Better, if K allows a code change later: a smooth set law set(eps) = (1 - r(eps)) eps with the four points above. SET_CAP: 0.03 for axial set with the table as source; keep 0.07 for the bending use with the existing "assumption" comment. Both rest on one secondary table.

## 5. Caveat 14 findings

(a) EA and EI on Peirce's radius while the yarn is built at Neckar's free radius: JUSTIFIED in principle, with one check.
- Axial and bending stiffness of a spun yarn are carried by its fibres, so they scale with the fibre content (tex), not with the apparent diameter (Alshukur p. 40: minimum B = sum of fibre B; the same holds for EA at zero twist).
- What E means: Xiong et al. 2026, p. 7: the effective stress is "the tensile load divided by the cross-sectional area of the yarn", i.e. E is an APPARENT-AREA modulus, and Table 1 (p. 4) gives the measured average yarn diameter: Y4 36.9 tex 0.208 mm, Y3 28.1 tex 0.169 mm, Y2 18.5 tex 0.146 mm, Y1 14.8 tex 0.112 mm. The pair (E, A) must therefore be taken with the same area basis. Scaling Xiong's Y4 diameter to 49.2 tex by sqrt(tex) gives 0.240 mm; Peirce's 2R is 0.2618 mm (area 1.19 x larger), Neckar's free diameter 0.328 mm (area 1.87 x larger) [X]. Using E 500 MPa with Peirce's area is thus within about 20 % of Xiong's own basis, whereas using it with Neckar's free area would overstate EA by about 1.9 x. This supports yarn_defaults.section_radius (Peirce for EA/EI). Caveat: the E value of Y4 itself I did not read from Figure 8; the project cites 480-880 MPa.
- Bending: bend_scale is defined against the rod EI on the same R, and was calibrated to an ABSOLUTE B (Ucar), so only the product matters. Do not change R_section without rescaling bend_scale (the existing comment at yarn_defaults line ~184 already says this).
- Check not done: strain from curvature (surface strain = kappa x radius) in the strain report and in the bending yield: which radius is used (R or R_free)? If R_free, the surface strain is overstated by 1.25 x relative to the stiffness basis. Review in code.

(b) Flattening at crossings: the assumption "width kept, mu = mu0 x 2 r_out / d" (relax_solver.outer_law, lines 203-206) is the LEAST widening of the three common hypotheses, and the sources point to constant perimeter:
- El Messiry & Eltahan 2023 (in P/claude), p. 8: cross-section is an ellipse 2a x 2b, area pi a b, perimeter pi (a+b); "compression stress will deform the yarn cross-section, so its perimeter increases while the area is kept almost constant". But p. 12: "each variety of yarn was found to have a constant value for the peripheral of the yarn cross-section when subjected to a range of compression stress levels (Figure 7)", and p. 14: the shape goes from ellipse to racetrack at higher pressure. The two statements disagree; the measured one (p. 12, Fig. 7) is the perimeter. So the paper does say perimeter is kept (answer to the question), with a contradiction on p. 8.
- Baser (Tekstil ve Muhendis, in P/claude), p. 7: his own measurements on worsted, woollen, COTTON, acetate and viscose yarns were analysed against ellipse and racetrack (Kemp) sections "with constant perimeter instead of constant area"; p. 11: "a constant perimeter deformation ... is more realistic than constant area deformation especially in cotton yarns which are more compressible" (his ref. 7); p. 13: racetrack and constant perimeter "may be realistic approaches"; p. 13: compression ratios of 0.5 to 0.4 occur in jamming. On knitted loops (p. 15): Kurbak (2009) reports that yarn diameter in knits flattens, sometimes increases, depending on processing. Table 7 (garbled text) shows mechanical diameter falling to about 70 % under 50 g tension.
- Consequence [X, geometry only]: halving the thickness (t = 0.5) of a circular yarn gives width x1.5 for a constant-perimeter ellipse (a + b constant), x2 for constant area, x1.0 for "width kept". Area ratio t(2-t) for the ellipse of constant perimeter, so the packing density at thickness ratio t is mu0 / (t (2 - t)) against the project's mu0 / t. Example t = 0.7: 1.10 x mu0 (perimeter) against 1.43 x mu0 (width kept). The project's rule therefore makes pressed yarn too dense and too stiff in compression and too narrow sideways. I found no source that measures flattening INSIDE a knitted loop crossing (Kemp, Hearle, Choi & Lo are not open).

## 6. Recommended code changes (do not apply without K)

1. scripts/yarn_model/yarn_defaults.py, bend_scale: value 0.11 stays (K's choice, measured total two-support). Add to the comment: "Range 0.03-0.19: 0.07 = Ucar / 1.6 (Alshukur and Macintyre 2020, IJFTR 45, p. 40/45: two-support frame reads at least 1.6 x KES pure bending; mean ratio on their one thread 3.5, giving 0.03); 0.19 = tex^2 scaling. Count exponent 1 is an ASSUMPTION (free fibres: sum of fibre rigidities, Alshukur p. 40); no measured exponent for cotton yarn found."
2. YIELD_STRAIN: 0.01 -> 0.015 (range 0.01-0.02). Comment: "Perfectly plastic eps_y that reproduces the secondary recovery table (cotton 91/74/66/45 % at 1/2/3/5 %, slideshare compilation; Meredith 1945 and Morton & Hearle ch. 15 not read): set = (1 - recovery) x strain = 0.09/0.52/1.0/2.75 %; eps_y fits 0.9/1.5/2.0/2.25 %. No sharp yield exists. Fibre data used for the yarn (UNSOURCED for yarn)."
3. SET_CAP: keep as is, or 0.03 for the axial set (secondary table at 5 % extension); comment that 7 % is the breaking strain and the table-implied set at 5 % is 2.75 %.
4. relax_solver.outer_law comment (lines 203-206): replace "(width kept, ASSUMPTION)" by "width kept: the least widening assumption; El Messiry and Eltahan 2023 (p. 12, Fig. 7) and Baser (p. 7, 11) find a constant perimeter, which gives mu = mu0 / (t (2 - t)), t = d / (2 r_out); the effect is mu x1.10 instead of x1.43 at t = 0.7". Optional code change after a test by K.
5. Check the radius used for the surface strain (bending yield and strain report): it should be R_section (Peirce), the same as EA and EI.

## 7. Could not get

- Meredith 1945 (J. Text. Inst. 36, T107), Susich & Backer 1951, Morton & Hearle ch. 15 elastic recovery table: paywalled; only the table of contents of the 2008 book (Isfahan course copy, front matter) was open. The recovery numbers are secondary (slideshare).
- Behera, Sardana, Verma 2001: the PDF was downloaded, but the unit of the flexural rigidity (3.002 for 100 % cotton, 21.63 tex) could not be read from the OCR text layer; K should read it from the printed page (the file is saved in P/claude).
- Carlene 1950, Owen, Gupta, Park & Oh 2006 (Text Res J 76, 478), Postle & Munden, Ghane et al. 2008/2009 (Fibres Text East Eur 16, 30; 17, 51), Cornelissen & Akkerman 2009 (ICCM-17), Abbott 1983 (J. Text. Inst. 74, 281): not retrieved. Ghane 2008/2009 are open access in "Fibres & Textiles in Eastern Europe" and may be fetched by K, but they test PET multifilament, not cotton.
- Kemp's racetrack paper, Hearle/Grosberg/Backer "Structural mechanics of fibers, yarns and fabrics", Choi & Lo: not open.
- Any measured bending rigidity vs count series for cotton ring yarn, any cyclic tests of cotton yarn.

Downloaded into P/claude this session (to be listed in SOURCES.md by the main instance): "Alshukur's Bending rigidity of yarns using beam method on a two-support configuration.pdf", "Behera's Studies on polypropylene-cotton spun yarns and their fabrics.pdf", "Haile's Elastic recovery of elastomeric-polyester-based staple yarns and filaments.pdf".
