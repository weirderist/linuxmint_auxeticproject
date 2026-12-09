# Sources used in the project

Every paper, book, standard, dataset and tool the project has used, with what it was used for and where.
Started 2026-12-08 from the citations in the code, CLAUDE.md, HANDOVER_yarn.md and the sources folder.

**Rule:** add a source here whenever it is first used, or when you find one that is used but missing.
Each entry gives the citation, what it was used for, and where (file or CLAUDE.md task). Mark values read off a graph, values taken from a review of a source, or values extrapolated beyond a source's range.

**Sources folder (PDFs):** `C:\Users\USER\OneDrive\Attachments\Desktop\College stuff\Sources and stuff\Project\Sources\Auxetic Work`.
"[folder]" means the PDF is in that folder; "[claude folder]" means its subfolder `claude`, where Claude saves every PDF it downloads (legal free copies only: arXiv, open access, author pages). Paid and not downloaded (2026-12-08): Munden 1959, Peirce 1937/1947, Kurbak & Ekmen, Eldessouki & Ibrahim 2014, Breen TRJ 1994, ASTM D2256, Nocedal & Wright, Neckář & Das 2018; Kharkova 2011 (free, server timed out: retry); Ozmen 1990 (thesis, not online).

## Knitted fabric geometry and mechanics

| Source | Used for | Where |
|---|---|---|
| Wadekar, Perumal, Dion, Kontsos, Breen (2020), "An Optimized Yarn-Level Geometric Model for Finite Element Analysis of Weft-Knitted Fabrics", *Computer Aided Geometric Design* [folder, full text and abstract] | As-built yarn geometry: 8 unit cells, Catmull-Rom leg and head splines, Table 1 control points, cost function eq. 2-9 with Table 5 weights | `scripts/yarn_model/build_knit.py` and the unit-cell code |
| Breen, House, Wozny (1994), "A particle-based model for simulating the draping behavior of woven cloth", *Textile Res. J.* 64(11) 663-685, cited by Wadekar 2020 (paywalled); the same model in their SIGGRAPH 94 paper "Predicting the drape of woven cloth using interacting particles" [claude folder] (constants chosen for C0 and C1 continuity at θ = π/4) | K_Join parameters (the paper refers to it for rho and tau) | Wadekar unit-cell join code |
| Niu, Dion, Kamien (2025), "Geometric modeling of knitted fabrics", *PNAS* 122(7) e2416536122 [folder] | The thin-shell fabric model (elastic sheet with a flat rest metric); kappa = 1 and h = 0.5 for a 1.4 × 1.2 stitch; the growth method; the jersey curl direction (top and bottom to the face, sides to the back, Fig. 2) | `scripts/shell_model/shell_sim.py`, `SHELL_KAPPA_C` / `SHELL_H_C`, `shell_fold.py`, the curl check of 2026-12-08 |
| Tajiri et al. (2024), "Curling morphology of knitted fabrics: structure and mechanics" [folder] | Curl is simulated with a naturally straight rod, penalty contact, pre-stretch 0.2 and bound-off top/bottom; real yarn plasticity named as a limitation. Stress-free straight yarn (ref-scale 0); boundary loops bound by extra rods, and the finding that the boundary matters for curl; the curl direction | `relax_solver.knit_edges` docstring, `short_fold.py` R6C, CLAUDE.md 2026-12-08 notes |
| Sperl, Narain, Wojtan (2021), "Mechanics-Aware Deformation of Yarn Pattern Geometry", *ACM TOG* (and supplement S2.1) [folder] | Two-phase contact (Sec. 6.3 / 7.3.2, effective radius r_est); periodic tile (Sec. 7.1); directors carried with the surface, J = [F, n] (adapted for kb0 rotation) | `relax_solver.set_outer`, `tile_sim.py`, `relax_job.py`, `shell_fold.py` |
| Sperl, Sanchez-Banderas, Li, Wojtan, Otaduy (2022), "Estimation of Yarn-Level Simulation Models for Production Fabrics", *ACM TOG* 41(4) 65 [folder] | Procedure for fitting the model to fabric data; bending stiffness k_b explored over 1e-3 to 10 × the solid-rod value | `tile_sim.py` docstring, `yarn_defaults.STANDARD['bend_scale']` note |
| Cirio, Lopez-Moreno, Otaduy (2015), "Efficient Simulation of Knitted Cloth Using Persistent Contacts", SCA 2015, doi:10.1145/2786784.2786801 [folder] (the code said 2014; corrected 2026-12-08) | Friction normal force limited by compression; persistent sliding contacts; "the first and last row are stitched in a different way to avoid unraveling" (knitted edges) | `relax_solver` contact and friction, `knit_edges` |
| Spencer, D. J. (2001), *Knitting Technology*, 3rd ed. [folder] | Munden and Knapton k values (sec. 22.5, p. 281: kc 5.0-5.5, kw 3.8-4.2, dry to fully relaxed, plain worsted); TF = sqrt(tex)/l (sec. 22.6, pp. 281-282); the ±10 % loop-spacing tolerance; bind-off, cast-on and selvedge; robbing back (pp. 275, 277) | `shell_tightness.py`, `--spacing-tol`, `knit_edges`, task 44 |
| Munden (1959), plain-knit loop geometry, through Spencer and the ScienceDirect "Loop Geometry" topic page | Loop-length relations; the S = c·w ∝ l² diagnostic (Doyle's relation, reported by the same ScienceDirect page) | Stitch-density check script, TF_rel |
| Kurbak and Ekmen (cited qualitatively) | Face and back curl asymmetry (qualitative only; no closed-form equation was found) | Curl notes in the code |
| Peirce (1937/1947), loop geometry | Yarn radius R and the loop radius R = 4.172 × d (legacy print); tubes drawn at R | `build_knit` / legacy props, viewer |
| Bueno et al., "The Influence of Fibre Morphology on the 3D Loop" [folder] | Checked on 2026-11-21 for TF constants (none found; cites Munden only qualitatively) | `shell_tightness.py` note |
| Amanatides (2022), "Characterizing and predicting the self-folding behaviour of weft-knit fabrics" [folder] | Checked on 2026-11-26: it gives no support for a loop-length direction effect that another AI attributed to it | CLAUDE.md literature review note |
| Basiri (2010) | Attributed by another AI; NOT in the folder, so the claim is marked UNSOURCED | CLAUDE.md |
| Sha et al. (2021); Čiukas's elliptical-head form; Petrulyte and Petrulis (2021). UNVERIFIED: a search on 2026-12-08 found no such Sha 2021 or Petrulyte & Petrulis 2021 paper (possibly invented by an earlier AI); a real free source for the Čiukas form is Mikucioniene, Halavska et al. (2021), *Materials* 14, 3059 | Representative loop shapes for visualisation (needle and sinker heads with a spline pillar) | Legacy visual loop model |
| Cotton Incorporated, TRI (2002), "Knit Fabrics and the Reduction of Torque" (technical bulletin and skewness presentation) [claude folder] | Twist direction and spirality: Z-twist gives right-hand skew | CLAUDE.md task 65 |
| `data/ten_patterns_pure_shell/chapters.docx` (K's project report) | TF definition (sec. 3.1); fold results (qualitative); it has no CPI, WPI, loop length or GSM | `shell_tightness.py`, CLAUDE.md 2026-12-07 |

## Yarn properties

| Source | Used for | Where |
|---|---|---|
| Xiong et al. (2026), "An Experiment and Simulation Study on the Tensile Behavior of ... cotton ring-spun yarns", *Materials* 19, 560 (ASTM D2256 tests) [folder] | Yarn E 500 MPa: from 36.9 tex E 594 MPa on SEM d 0.208 mm (Fig. 8b p. 9, Table 1 p. 4), scaled to Ne 12 (range 500-880 MPa); breaking strain 0.070 read off Fig. 7a (Y4, about ±0.002) and extrapolated to 49.2 tex; fibre 15 µm and E1 1520 MPa (Tables 2 and 3) for the fibre-bundle bending bound of 0.006 × rod | `yarn_defaults.py` (`yarn_E_MPa`, `BREAK_STRAIN`, `bend_scale` note), `webui/main.py` CONFIG |
| Kharkova, Kononova, Krasnikovs, Eiduks, Machanovskis, Dzelzitis (2011), "Elastic properties of cotton fabric based polymer composites", Engineering for Rural Development, Jelgava | Previous default yarn E of 3.7 GPa (replaced on 2026-11-26) | `yarn_defaults.py` `yarn_E_source` history |
| Baser (2021), *Tekstil ve Mühendis* 28(122), "Determination of yarn diameter and relevant applications..." [claude folder], Tables 7 and 9 (pp. 142, 144), citing Ozmen | Cotton yarn compression: free bulky radius about 1.15 R, core at 10 cN 0.72-0.77 R, 0.5-0.6 R at loaded crossings (Table 7 extracted garbled; CHECK) | `yarn_defaults.py`, `--core`, outer contact cap |
| Singal et al. (2023), arXiv:2302.13467, Supp. Table 7 [claude folder] | Two-phase core-to-outer radius ratio 0.54 ± 0.05 fitted to knitted cotton | `yarn_defaults.py` |
| Ding et al. (2023), arXiv:2307.12360 [claude folder] | Bending-to-tensile stiffness ratio 0.0032 for a 16/2 acrylic spun yarn; extra rest-length ratio eta (A.7) | `relax_job --bend-scale` help, `--eta` help |
| Shiryaev, Neusius, Orlik (2018), *Lubricants* 6, 33 [folder, saved as "Vladimir's Extension of One-Dimensional Models"], Eqs. 20-23, p. 8, Eq. 53 | Capstan tension redistribution between neighbouring elements (slip toward the greater force); tied contact nodes | Yarn slip / redistribution code |
| El Messiry & Eltahan (2023), "Analysis of the transverse compressive behavior of cotton yarns and fabrics", *J. Industrial Textiles* 53, doi:10.1177/15280837231176859 (CC BY-NC) [claude folder] | Transverse compression modulus of cotton ring yarns, Table 4 (50 tex: 74-82 N/cm^2) -> soft contact stiffness k_out = Ec/(2 r_out); compressed cross-section keeps its perimeter; carded ring packing 0.42-0.55 | `yarn_defaults.YARN_EC`, `relax_solver.outer_stiffness_modulus`, `shell_fold --outer-k modulus` |
| Xiong et al. (2026) (as above), abstract and pp. 9-10 | Cotton fibre-fibre friction coefficient 0.5 (FE fit to ring-yarn tensile tests, error < 2 %) -> yarn-yarn friction 0.5 (an INFERENCE: fibre-fibre inside a yarn is not yarn-yarn at a loop crossing; candidate measured yarn-yarn source, not yet read: ring-spun cotton 0.36-0.40, J. Natural Fibers, doi:10.1080/15440478.2021.1875349) | `yarn_defaults.STANDARD['mu']` |
| Ding et al. (2023), arXiv:2307.12360, Table 1 and App. B [claude folder] | Measured spun-yarn bending modulus 0.249 MPa vs tensile 79 MPa (0.0032); with the cotton fibre bound 0.006 (a LOWER bound; the default was 0.006 until 2026-12-09 afternoon, now 0.11 from Ucar 2000's measured cotton yarn, see the Ucar row) | `yarn_defaults.STANDARD['bend_scale']` |
| "Relaxation of stress in stretched cellulose fibres", *J. Textile Institute Transactions* 45(6), 1954, paper 27, doi:10.1080/19447027.1954.10807250 (abstract read; authors not seen) | Cotton loses 30-50 % of its stress from 0.1 s to one day, linear in log time -> yarn set about 0.4 for a dry-relaxed fabric | `yarn_defaults.STANDARD['ref_scale']` (after the curl test) |
| Nasir, Dias, Tulos, Musa, Baharudin, Ruznan (2013), "Dimensional stability of cotton/acrylic plain knitted structure produced with flat-bed knitting", *Journal of Academia* (UiTM) 3, 20-33 [claude folder] | Yarn unravelled soon after knitting is straight; after 24 h dry relaxation the knitting crimp is noticeable; after steaming/washing full crimp: the yarn set grows with time and moisture | yarn set (ref_scale), creep |
| Hasani, Ajeli, Kheirkhah, Pasandidehpour (2014), *J. Fashion Technol. Textile Eng.* 2:1, Tables 5-6 [folder] | Measured curl of single jersey: a 10 cm slit curls 1.6-2.0 cm (CD/L 0.16-0.26) -> target for the yarn set | curl tests (docs/REPORT_NOTES.md) |
| Ucar (2000), "Prediction of curling distance of dry relaxed cotton plain knitted fabrics, Part 1: theoretical analysis of moments on the loop" and "Part 2: experimental study and regression analysis", *J. Textile Eng.* 46(4) 109-117 and 118-122 (J-STAGE, free) [claude folder] | Curl directions (top/bottom to the face, sides to the back); curling distance of 12 dry-relaxed cotton jerseys: top/bottom 2.3-5.7 cm (55-114 courses), side 7.2-14.8 cm (93-193 wales), never > 20 cm; one edge's curl prevents the next one's at the corners; gravity (mass of the roll) stops the curl. Part 1 p. 113: MEASURED yarn bending rigidity of 20 Ne (29.5 tex) cotton knitting yarn B = 0.8e-2 gf cm^2 = 7.8e-3 N mm^2 -> bend_scale 0.11 for our 49.2 tex (scaled with the count; default since 2026-12-09, K's decision) (mean of 10, two-support method); cites Postle & Munden 1.2e-2 gf cm^2 for 88.6 tex worsted; loop moments My 0.037-0.04, Mx 0.175-0.19 gf cm | curl targets, docs/REPORT_NOTES.md 6.6 |
| Efrati, Sharon, Kupferman (2009), "Buckling transition and boundary layer in non-Euclidean plates", *Phys. Rev. E* 80, 016602 (arXiv:0902.2841) [claude folder] | Sheets with incompatible natural curvature: near the free edge a boundary layer whose width scales with sqrt(thickness) | edge-roll reasoning, 6.6 |
| Guo, Mehta, Grover, Chen, Lynn, Chen (2013), "Shape selection and multi-stability in helical ribbons", arXiv:1312.3571 [claude folder] | Saddle-curved strips: critical width Wc ~ 2.5 sqrt(H/kappa); narrow strips twist (helix), wide strips roll about ONE axis (bistable when the two curvatures have opposite signs) | 6.6, curl-type reasoning |
| Poincloux, Adda-Bedia, Lechenault (2018), "Geometry and elasticity of a knitted fabric", *Phys. Rev. X* 8, 021075 (arXiv:1801.08355) [claude folder] | Knit mechanics from yarn bending + conservation of total yarn length + fixed topology; the yarn slides from stitch to stitch | yarn length migration, docs/REPORT_NOTES.md 6.7 |
| Poincloux, Adda-Bedia, Lechenault (2018), "Crackling dynamics in the mechanical response of knitted fabrics", *Phys. Rev. Lett.* 121, 058002 (arXiv:1803.00815) [claude folder] | Under load the yarn slides at crossings in friction stick-slip events smaller than a stitch; connectivity locked | friction / migration, 6.7 |
| Behera, Sardana, Verma (2001), *Indian J. Fibre Text. Res.* 26, 280-286, Table 3 | Flexural rigidity of a 21.6 tex 100 % cotton ring yarn (Shirley ring tester): 3.0 (unit garbled in the text extraction: not used) | none |
| ASTM D2256 | The yarn tensile test standard behind the Xiong data | `yarn_defaults` note |
| Neckář's yarn theory, as taught in D. Das, "Theory of Yarn Structure", NPTEL / IIT Delhi, lecture 7 (also lectures 6 and 8 [claude folder]: packing density 0.38 carded to 0.55 combed; Q carded cotton ring 9.61e-8 confirmed; combed / rotor cotton Q not readable; journal table: Neckář & Das 2019, J. Text. Inst., doi:10.1080/00405000.2019.1611524, login only), "Relations among yarn count, twist and diameter" [claude folder] (http://digimat.in/nptel/courses/video/116102051/lec7.pdf); book: Neckář and Das, *Theory of Structure and Mechanics of Yarns* (2018) | Packing density from twist: μ^2.5/(1−(μ/0.8)^3)^3 = Q Z² √T, carded cotton Q = 9.61e-8 m² tex^-½, μ_m = 0.8, cotton density 1520 kg/m³. Compression law p ∝ μ³/(1−(μ/μ_m)^3)^3, used for the soft contact phase. The combed and rotor Q values were garbled in the transcript and are not used | `yarn_defaults.packing_from_twist`, `outer_cap`; `relax_solver.outer_law`; `tests/test_packing.py` (2026-12-08) |
| Tyagi, Bhattacharyya, Bhowmick, Narang (2010), "Study of cotton ring- and compact-spun yarn fabrics: Part II", *Indian J. Fibre Text. Res.* 35, 128-133, Table 1 [claude folder] | Measured diameters of 14.7 tex cotton ring yarn at tex twist factors 33.6-38.4: packing 0.40-0.42, used as a check of Neckář's law (law: 0.465-0.49) | `yarn_defaults` note |
| R. Rao, "Guidelines for selection of yarn, part 2" (slide deck, slideshare; secondary, not read in full) and a knitted-fabric study of 16 tex carded ring-spun cotton at α_e 3.2, 3.6, 4.0, 4.4 (seen in a 2026-12-08 web search; not downloaded) | Knitting yarns sit below the weaving/knitting threshold α_e 3.7 (combed) and 3.9 (carded): basis of the placeholder twist multiplier 3.2 | `yarn_defaults.TWIST_MULT`, `build_knit --diameter neckar` |
| Demir (2023), "Exploring the relationship between yarn type and packing density", *Tekstil ve Mühendis* 30(130), 124-130 [claude folder] | Read on 2026-12-08: measured cotton packing is the lowest of the fibres; no twist relation used | None |
| Moučková, Mertová, Hajská, Vysanská (2018), "Behavior of two and three-fold twisted multifilament yarns", *Vlákna a textil* 25(4) [claude folder] | Packing rises with twist up to a limit (multifilament; context only) | None |

## Numerical methods

| Source | Used for | Where |
|---|---|---|
| Bergou, Wardetzky, Robinson, Audoly, Grinspun (2008), "Discrete Elastic Rods", *ACM TOG* 27(3) [claude folder] | Rod bending and twist energy, discrete curvature binormal | `relax_solver._energy` |
| Grinspun, Hirani, Desbrun, Schröder (2003), "Discrete Shells" [claude folder] | Hinge bending energy of the shell | `shell_sim.py` |
| Grinspun et al. (2006), "Computing discrete shape operators on general meshes" [claude folder] | A curvature estimator that was tried and failed `test_shell_plate.py` (2026-11-26) | `shell_sim.py` note |
| Wang, Jüttler, Zheng, Liu (2008), "Computation of Rotation Minimizing Frames", *ACM TOG* 27(1) [claude folder: the HKU tech-report preprint TR-2007-07] | Double-reflection rotation-minimising frames for the yarn tubes | `build_knit.write_obj` / tube mesh |
| Bitzek, Koskinen, Gähler, Moseler, Gumbsch (2006), *Phys. Rev. Lett.* 97, 170201 (FIRE) [claude folder] | FIRE relaxation solver | `relax_solver` FIRE, `--solver fire` |
| Guénolé et al. (2020), *Comput. Mater. Sci.* 175, 109584 (FIRE 2.0) [claude folder] | FIRE 2.0 corrections | Same |
| Nocedal and Wright (2006), *Numerical Optimization*, 2nd ed., ch. 4 and 10.3, Alg. 4.1 | Newton steps with a Levenberg-Marquardt shift, and the trust update | Shell growth step |
| Meinshausen and Bühlmann (2010), *J. R. Stat. Soc. B* 72(4) 417-473 [claude folder] | Stability selection (pi_thr 0.6-0.9) for the fold-rule regression | Campaign analysis script, `PARAM_SOURCES` |

## Software and data

| Source | Used for |
|---|---|
| TexGen v3.13.1 (Brown, Long, Matveev, Spackman et al., Zenodo, doi:10.5281/zenodo.8221491) | Earlier geometric textile modelling (server copy in `_from_server/home/TexGen`) |
| JAX, NumPy, SciPy (sparse LU, COLAMD, Lanczos) | Solvers |
| three.js 0.160.0 (jsDelivr CDN) | Web viewer |
| FastAPI | Web service |
| Kaggle (GPU batch notebooks) | Long fold and stretch runs |
| `_from_server/home/polymers-14-00451-with-cover.pdf` (*Polymers* 14, 451) | Copied from the old server; no use found in the code. Ask K what it is |

## Downloaded 2026-12-09 17:00, NOT yet read (for the next tasks; see docs/NEXT_INSTANCE_BRIEF.md)

Title page and abstract checked only. All [claude folder], arXiv (free).
- Crassous, Poincloux, Steinberger (2024), "Metastability of a periodic network of threads: what are the shapes of a knitted fabric?", arXiv:2404.07811:
  friction between threads holds a jersey knit in a continuous set of metastable rest shapes (history dependent); discrete elastic rods with dry friction.
  For T1 (what holds the cut edge) and caveat 3 (path dependence).
- Faulconnier, Michel, Adda-Bedia, Crassous, Steinberger (2026), "Laddering of a knitted fabric: a topology-induced failure", arXiv:2604.20580:
  unravelling after a broken thread; friction at the contacts sets its speed. For T1.
- Niu, Dion, Kamien (2024), "You have to grow wefts to fold them", arXiv:2408.08409: geometric model of self-folding; per the search summary it argues
  edge curl is a bulk rather than a boundary stress (CHECK in the text). For T1/T3.
- Dresselhaus, Mahmoudi, Niu, Poincloux, Sanchez, Dimitriyev (2026), "Textiles: from twisted yarn to topology and mechanics", arXiv:2604.09005 (review). Background.
- Mahadevan et al., "Knitting Multistability", arXiv:2410.14810: already in K's folder (not downloaded twice). For T3 (caveat 15).
- Abstract only (no free PDF found): "Bending rigidity of yarns using beam method on a two-support configuration", Indian J. Fibre Text. Res. 45(1)
  40-48 (2020): the two-support beam reads at least 1.6 x KES-FB-2 for yarns, so Ucar's two-support value (bend 0.11) may be high. Caveat 9.

## In the sources folder but not cited in the code yet

These are kept for the report, or as candidates for future checks:
- Glazzard, "Weft-knitted auxetic textile design".
- Inui, "Prediction of Wale Skew of a Plain Knitted Fabric ... Untwisting Torque" (Japanese).
- Liu, "Development of Auxetic Fabrics Using Flat Knitting Technology".
- Liu, "Negative Poisson's Ratio Weft-knitted Fabrics".
- Liu, "Study on the Tensile Behavior of Helical Auxetic Yarns".
- Luan, "Efficient Poisson's Ratio Evaluation of Weft Knitted Auxetic Metamaterials".
- Mahadevan, "Compressible Auxetic Weft Knit Piezo Electric".
- Mahadevan, "Knitting Multistability".
- Mohmmed, "Negative Poisson Ratio of Knitted Fabrics".
- Ravandi, "Bond Based Model".
- Ravandi, "Numerical Simulation of the Weft Knitted Fabric under Load".
- Ravandi, "Uncertainty analysis of mechanical behavior of natural ...".
- Wadekar, "Helicoid Scaffolding".
- Zhao, "Approximating 3D surfaces: waterbomb tessellations".

## Values with no source (for completeness)

These are marked UNSOURCED in the code, and K decides them:
- (was) `--stage-strain-max` 0.01: since 2026-12-09 the default is the breaking strain 0.07 (Xiong 2026); the yield strain 0.01 (cotton elastic limit) rests on a SECONDARY table (Meredith's data via a slide deck).
- The spacing-tolerance stiffness of 10 × EA.
- `STRAIN_STIFF`.
- The knitted-edge selvedge length of π/2 × the distance (a geometric assumption).
- The stability-selection q, top_k and boots.
- The twist multiplier α_e 3.2 when the yarn's TPI is not given (`yarn_defaults.TWIST_MULT`; a placeholder until the Simulate form asks for TPI).
  Candidate primary source, NOT read (the publisher returns 403 to automated fetches, 2026-12-09): "Effect of twist multiplier on single jersey and 1x1 rib knitted fabrics loop length, loop shape and tightness factors", *Adv. Mater. Sci. Eng.* 2016, doi:10.1155/2016/5628387 (open access; 40 Ne carded ring cotton at three twist levels). K: download it in a browser into Auxetic Work\claude if wanted.
- Stiffness of a Neckář build computed on Peirce's radius (`yarn_defaults.section_radius`): the modulus and bend scale were chosen on it (assumption, 2026-12-08).
- The contact flattening assumption: a pressed yarn flattens with its width kept, so μ = μ0 · 2 r_out / d (`relax_solver.outer_law`, 2026-12-08).
- The corotating rest curvature's frame (`relax_solver.corotate_kb0`, 2026-12-09): the principle (rest curvature belongs to the material frame) is Bergou et al.
  2008; the frame used here, the best rotation of the 64 nearest baseline vertices (radius about 1 mm, about one stitch, on the 8 x 8 build), is our numerical choice (64 UNSOURCED).
