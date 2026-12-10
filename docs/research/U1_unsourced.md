# U1: inventory and sourcing of UNSOURCED constants (partial, 2026-12-09)

Status: PARTIAL. 137 grep hits of "UNSOURCED" in scripts/ and webui/*.py (legacy and frozen campaign copies skipped) were read; the constants below are grouped. Classes: P physical, N numerical device, M modelling choice. Page numbers refer to the PDFs in the sources folder (P/claude or P). Nothing was run; no repository file other than this note was edited.

## A. Items where a source CHANGES or QUALIFIES our value

1. FIRE parameters (relax_solver.py FIRE block, shell_sim.make_fire). Ours: N_min 5, f_inc 1.1, f_dec 0.5, alpha_start 0.1, f_alpha 0.99, half step back on uphill. Bitzek 2006 PRL 97 170201, p. 2 (propagation rules F1-F5 and the sentence "Nmin = 5, finc = 1.1, fdec = 0.5, alpha_start = 0.1, f_alpha = 0.99", with footnote 20 giving the qualitative requirements). These are SOURCED and match. Guenole 2020 (Comput. Mater. Sci. 175, 109584), Table 1 (p. 7) recommends other defaults for FIRE 2.0: delaystep (N_delay) 20, alpha0 0.25, tmax 10 x dt (range 2-12), alpha0 range 0.10-0.25 (p. 7-8), initial delay and half-step-back ON, Euler-implicit integrator. So ours is Bitzek-2006 (N_min 5, alpha 0.1), inside Guenole's alpha range but with N_delay 5 instead of 20, and no initial delay. Comment text: "FIRE: Bitzek et al. 2006 p. 2 defaults; Guenole et al. 2020 Table 1 recommends N_delay 20, alpha0 0.25 (0.10-0.25 allowed)".
2. dt_max = 1.5/sqrt(lambda_max) (relax_solver.fire_min; shell_sim): our rule, labelled UNSOURCED 1.5. Bitzek p. 2: dt_max is the only adjustable parameter, rough guess about 10 x the MD step. Guenole p. 7-8: tmax x dt, tmax 2-12, "reduce tmax to improve stability". The stability limit dt < 2/sqrt(lambda_max) for explicit integration is standard (not read in the PDFs here); 1.5 is a safety factor below 2. Status: PRECEDENT only for the form; keep the factor labelled as ours.
3. STRAIN_STIFF = 100 x EA beyond the limit (relax_solver.py:80). Sperl, Sanchez-Banderas, Li, Wojtan, Otaduy 2022 (ACM TOG 41(4) 65), Sec. 7.3.2 (p. 10): high-stretch stiffness k_s2 is the stiffest yarn stretch stiffness and the low-stretch k_s1 is fitted in [1e-3 k_s2, k_s2], i.e. a ratio up to 1000; onset strain fitted in [0, 0.15]. So a stiffening ratio of 100 is inside the published fitted range: PRECEDENT. Our onset (breaking strain 0.07) is also inside 0 to 0.15.
4. Core radius. CORE_R 0.70 R (yarn_defaults) versus Sperl 2022 p. 10: inner contact radius R2 = 25 % of R_est (the geometric minimum radius at which all segments touch), inner stiffness fixed at 1e3 because the response is "barely sensitive" to it. Our core (0.54-0.77 R, from Baser/Ozmen/Singal) is a different, measured quantity and stays; Sperl's statement supports "inner penalty stiffness is not critical" (item N1).
5. Outer radius percentile (outer-pct 90, relax_solver.py:235). Sperl 2022 p. 10 defines R_est as the minimum radius such that ALL segments are in contact (100th percentile) and fits R1 in [0.5, 1.5] R_est. Our 90th percentile is an UNSOURCED deviation (reason: free edges never touch); keep the label.
6. Bend scale range check. Sperl 2022 p. 10: k_b explored over [1e-3, 10] x the solid-rod value; our 0.11 (Ucar 2000) is inside. No change.
7. Corotation frame (relax_solver.corotate_kb0, 64 neighbours). PRECEDENT for the principle: Bergou et al. 2008 (Discrete Elastic Rods), Sec. 4.1.1, p. 3: the rest curvature is stored in material-frame coordinates and the energy uses (omega - omega_bar), so a rigid turn costs nothing. The best-rotation (Kabsch/polar) fit over a neighbourhood is the shape-matching construction of Mueller, Heidelberger, Teschner, Gross 2005 (SIGGRAPH/ACM TOG 24(3) 471-478); PDF at cg.informatik.uni-freiburg.de/publications/2005_SIGGRAPH_deformationShapeMatching.pdf. NOT yet read: whether it gives a cluster size (it uses clusters of overlapping regions with a user-set extent). The number 64 stays UNSOURCED (M). Download of that PDF and of the IPC paper was started (curl, background) and NOT verified; the files are not yet confirmed in P/claude.

## B. Inventory (grouped; file:line from the 2026-12-09 grep)

| location | constant | value | class | proposed source | status | recommended comment |
|---|---|---|---|---|---|---|
| relax_solver.py:58 | TORSION_SCALE (GJ = G pi R^4/2, G = E/3) | 1.0 | P | isotropic solid G = E/(2(1+nu)) = E/3 for nu = 0.5; torsional rigidity of spun cotton yarn not looked up | NO SOURCE FOUND (not searched) | "G = E/3 assumes an incompressible isotropic solid; a measured yarn torsion rigidity (Hearle/Grosberg/Backer; Postle) would replace it" |
| relax_solver.py:59 | TOR_EPS | 0.02 rad | N | none (gate against undefined binormal) | NO SOURCE FOUND; convergence argument needed | keep UNSOURCED, numerical gate |
| relax_solver.py:80 | STRAIN_STIFF | 100 x EA | N | Sperl 2022 p. 10 (see A3) | PRECEDENT only | "stiffening ratio 100 lies within Sperl 2022's fitted k_s1/k_s2 range 1e-3..1" |
| relax_solver.py:83 | BEND_STIFF | 100 x EI | N | same logic as STRAIN_STIFF | PRECEDENT (by analogy) | same |
| yarn_defaults.py:59 | SPACING_STIFF | 10 x EA | N | none | NO SOURCE FOUND | penalty; sensitivity test needed |
| yarn_defaults.py:42,44 | stall_tol 1e-6, stall_move 0.01 R | | N | none | NO SOURCE FOUND; FIRE's own gradient rule is sourced differently | convergence argument |
| relax_solver.py:465-468 | FIRE_CHUNK 200, FIRE_MAXIT 20000, FIRE_REBUILD 1000, FIRE_GTOL_REL 1e-6 | | N | Guenole 2020 gives no values for these; Bitzek p. 2 convergence tolerance is system-specific | NO SOURCE FOUND | numerical; document sensitivity |
| relax_solver.py:321 | friction smoothing eps 0.01 R | | N | Li et al. 2020 (IPC) uses a smoothed static-friction mollifier with a velocity threshold eps_v (ours is a displacement threshold); value not read | PRECEDENT for the form | "smoothed Coulomb as in IPC (Li et al. 2020); eps value ours" |
| relax_solver.py:~321 | lagged friction, normal force kc x overlap | | M | Cirio et al. 2015 (friction normal force limited by compression); Li 2020 lagging | SOURCED (form) | |
| relax_solver.py (outer) | outer-law flattening mu = mu0 2 r_out/d; stiffness rule | | M/P | El Messiry 2023 modulus already used (sourced); flattening is an assumption | already in SOURCES.md | |
| relax_state.py:11 | wrap-angle window 3, contact reach 1.15 x 2R, 4-vertex cell, slip cap 20 % per pass | | M/N | Verlet-list skin is standard in MD (not looked up); capstan limit Shiryaev 2018 | partly PRECEDENT | |
| relax_solver.py:522 | CONTACT_STEP 0.5/sqrt(3) R | | N | geometry of the 1.5 skin (derived) | DERIVED, not unsourced | |
| yarn_defaults.py:17 | ref_scale 0.4 (yarn set) | | P | J. Text. Inst. 45(6) 1954 stress relaxation 30-50 %; Nasir 2013 | SOURCED (indirect) | |
| yarn_defaults.py | YIELD_STRAIN 0.01 | | P | secondary table (Meredith via slide deck); original not read | SECONDARY only | primary: Meredith 1945 J. Text. Inst. (paywalled) |
| yarn_defaults.py | BREAK_STRAIN 0.070 | | P | Xiong 2026 Fig. 7a (read off graph, 36.9 tex, extrapolated) | SOURCED, extrapolated | |
| yarn_defaults.py | OUTER_MAX_R 1.28 R | | P | free bulky radius 1.02-1.29 R (Baser 2021), Neckar law; 1.28 = r6c auto value | SOURCED within range | |
| yarn_defaults.py | LOOP_SPACING_TOL 0.10 | | P | Spencer p. 281 (plain wool) | SOURCED, wool | |
| yarn_defaults.py | TWIST_MULT 3.2 | | P | alpha_e range for knitting yarns (secondary deck) | placeholder | |
| yarn_defaults.py | SET_CAP = BREAK_STRAIN | | M | assumption | NO SOURCE | |
| relax_job.py:205, relax_state.py:48 | twist_live | 0..1 | P | fitted fold property; Cotton Inc TRI 2002, Inui (folder) not read for magnitude | NO SOURCE FOUND | |
| slip_ext.py, relax_job.py:235-237 | mu_n, drive e, decay N | | P/M | none | NO SOURCE FOUND | |
| loop_grade.py:16-29 | a, min strength 0.2, weights 1, mapping s = 2(f-0.5) | | M | none (direction not supported by literature, CLAUDE.md) | NO SOURCE FOUND | |
| round_diag.py:31 | REGION_OUTER 0.75, REGION_INNER 0.25 | | M | display | | |
| shell_fold.py:61-69 | EPS 1e-3, stages 10, stage hold 0.005, stage 30x3 iterations, STAGE_MOVE 1 R, blocked_frac 0.8, PRECLEAR 20 / 0.99, rules weight 0.5, creep tau, fire-stage-steps 1000 | | M/N | none | NO SOURCE FOUND (convergence study needed for stages and iterations) | |
| shell_target.py:25,45 | gain 1, sign, factor floor 0.2 | | M/N | none | | |
| shell_sim.py:198,271,275 | Newton start lam, factors 10, warmup 200, FIRE dt 1.5 | | N | Nocedal and Wright Alg. 4.1 (LM shift) for form; values ours | PRECEDENT (form) | |
| yarn solver L-BFGS-B (relax_solver.py:533,552; tile_sim.py:124) | maxcor 30, ftol 1e-13, gtol 1e-9 | | N | Nocedal and Wright 2006 (limited memory typically m 3-20, from memory, not verified); Byrd, Lu, Nocedal, Zhu 1995 | NOT CHECKED | |
| stretch_test.py:71 | tear-frac 0.05 | | M | none | | |
| stats: shell_rules_sr.py, shell_rules.py, shell_proposer*.py, shell_features.py | MAJORITY 0.75, MIN_SUPPORT 20, MAX_FDR 0.25, q, top_k, boots, complexity weights, GP length scale 1.4, MAX_BUDGET 300, PROPOSER_MAX_TOTAL 100, NEAR_PCT 95, EDGE 2, SHIFTS 50 | | N/M | Meinshausen and Buehlmann 2010 (pi_thr 0.6-0.9, in folder; the 100 boots) | pi_thr SOURCED; rest NO SOURCE FOUND | |
| campaign/ops: shell_campaign.py:25,215,513; kaggle_controller.py; worker_kernel.py:29; yarn_kaggle.py:28; ws_agent.py:16; campaign_api.py:342 | time limits, TTLs, margins 1.3, 8 h budget | | M | Kaggle docs (session limits) not verified | NO SOURCE (operational) | |
| display: shell_score.py TOL 0.25, shell_strain.py colours, runview.py CLIP 98 / LOOP_HALF_MIN 0.01, shell_tightness.py scale constants, webui/main.py fold_to 0.5 | | | M | display choices | | |
| build_knit.py:392, yarn_defaults.py:173 | Peirce d = 1/(28 sqrt Ne) inch | | P | Peirce 1937 / Spencer (grep not done) | NOT CHECKED | |

Counts (rows, grouped, approximate): P 12, N 11, M 12 groups. SOURCED or PRECEDENT after this pass: FIRE parameters, dt_max form, STRAIN_STIFF/BEND_STIFF ratio, rest curvature in material frame, friction form, meinshausen pi_thr. NO SOURCE FOUND or not searched: the remainder.

## C. New references found

- Mueller, Heidelberger, Teschner, Gross (2005), "Meshless deformations based on shape matching", ACM TOG 24(3) 471-478. URL above. Download started, not confirmed.
- Li, Ferguson, Schneider, Langlois, Zorin, Panozzo, Jiang, Kaufman (2020), "Incremental Potential Contact", ACM TOG 39(4) 49; copy at par.nsf.gov/servlets/purl/10190974. Download started, not confirmed; not yet read for eps_v.
- Guenole 2020, Bitzek 2006, Bergou 2008, Sperl 2022: already in the folder and read at the pages cited above (SOURCES.md already lists them; the FIRE entry could add the Table 1 defaults).

## D. NOT DONE (to resume later)

1. Confirm the two downloads; save as "Mueller's Meshless Deformations Based on Shape Matching.pdf" and "Li's Incremental Potential Contact.pdf" in P/claude; read the cluster size (Mueller) and the friction mollifier and eps_v rule (Li), and the penalty/barrier stiffness advice.
2. Torsion modulus of spun cotton yarn (TORSION_SCALE, G = E/3): search yarn torsional rigidity (Hearle, Grosberg, Backer; Postle; Ucar; Inui in folder).
3. Primary source for the elastic limit 1 % of cotton (Meredith 1945 and Morton and Hearle table).
4. Nocedal and Wright L-BFGS memory and SciPy L-BFGS-B defaults; Byrd et al. 1995; Kaldor 2008 and Cirio 2014 contact-stiffness advice; Verlet skin (Allen and Tildesley).
5. Peirce d = 1/(28 sqrt Ne) check in Spencer (spencer.txt in scratch txt folder).
6. Sensitivity (convergence) arguments for the N items: stall rule, FIRE_REBUILD, stage count, PRECLEAR, SPACING_STIFF, TOR_EPS, perturbation 0.02 R (symmetry breaking; imperfection practice in buckling literature not searched).
7. Statistical choices (MIN_SUPPORT, FDR 0.25, boots) and the Meinshausen text pages.
8. Creep tau and twist_live magnitudes (P): literature on yarn residual torque (Cotton Inc TRI 2002 in folder: read for magnitudes).
9. Exact file:line for every grep hit beyond those listed (the full grep output is reproducible with the command in the task).

## Continuation 2026-12-09 night (stopped early: usage cap; nothing read yet)

Done:
- Mueller 2005 PDF (8 pages, opens, text extracted) saved as "Mueller's Meshless Deformations Based on Shape Matching.pdf" in P/claude (file name carries the umlaut: "Müller's ..."). NOT yet read for cluster size.
- Li 2020 IPC: the earlier download (scratchpad dl/ipc.pdf, 343 KB) does NOT open ("Invalid object in /Pages"); not deleted. arXiv 1907.10676 is a different paper (wrong ID). Original IPC is not on arXiv; Codimensional IPC (Li 2021, arXiv 2012.04457, covers friction and rods) is free. A fetch of par.nsf.gov/servlets/purl/10190974 was started in the background (scratchpad dl5/ipc_nsf.pdf) and NOT verified. No IPC copy is in P/claude.

NOT DONE: tasks 1 (read Mueller text for cluster size; ARAP Sorkine-Alexa one-ring), 2 (IPC eps_v and barrier stiffness; get a valid PDF), 3 (yarn torsional rigidity vs G = E/3), 4 (L-BFGS-B m, tolerances; Byrd 1995, Zhu 1997, SciPy docs, Nocedal-Wright p. 177), 5 (Peirce 1/(28 sqrt Ne): grep spencer.txt in scratchpad txt/). Items 4 and 5 of B remain NOT CHECKED; no recommended comment texts written.
