"""yarn_defaults.py - the ONE set of standard yarn-relaxation settings (2026-11-28, K: "ensure consistency"). Used by relax_job.py (its command-line defaults), the shell-fold path
(shell_derived_target/shell_target.py and shell_fold.py) and the Simulate page (webui/main.py CONFIG). tests/test_yarn_defaults.py checks that they agree.

Why this file exists: on 2026-11-24 the shell-fold path got its own defaults (contact stiffness 40 ABSOLUTE, which is 0.19 EA/R for a Ne 12 mm build, the straight-yarn reference
ref-scale 0, curl 0.5, tension 17 cN, perturbation 0.2) instead of the Simulate page's standard (30 EA/R, knitted-shape reference). MEASURED 2026-11-28 on the flat S000617 build
(24 x 24 stitches, 10 x 300 iterations): with those defaults the yarns passed through each other (closest axes 88 % of 2R), the sheet swelled from 5.6 R to 24 R and the yarn
strain reached 6 %; with this standard: closest axes 100.0 % of 2R, size +-0.1 %, thickness 5.6 -> 5.7 R, largest yarn strain 0.30 % (99 % of segments below 0.22 %).

Every number is a numerical / modelling choice, not a measured property, unless its note says otherwise."""
import math

STANDARD = dict(
    E=None,             # yarn AXIAL modulus, MPa on Peirce's section: SET BELOW from the measured breaking load (axial_modulus(), 1900 MPa at 13.0 cN/tex and 6.25 % since 21 Dec, 1762 at 7 %, 1122.5 before 18 Dec; K 2026-12-11: fold and stretch test use
                        # the same stiffness, 1122 MPa). Was 500 MPa (K's choice 2026-11-26, Xiong et al. 2026 yarns, which break at 3-4 cN/tex: too weak for an Ne 10 knitting yarn)
    mu=0.5,             # S10 21 Dec 20:20 (K: "revert to 0.5 friction"): back to Xiong 2026 fibre-fibre FE fit 0.5 (insensitive 0.4-0.6); 0.2 DESTROYED jersey / rib relaxations (AUDIT A45, unravel 3.56 vs 0.11 loops). 0.2 history below kept.
                        # S9 21 Dec (K: "do the best for friction"): 0.2 = DIRECT cotton ring yarn-on-yarn friction, CORRECTED CITATION: Ute 2016 Table 6 (p. 6; CTT, ASTM D3412, dynamic 100 m/min; pooled Ne 20 / 30 / 40): yarn-to-YARN mu_YY ring 0.1811 (compact-siro 0.1811, siro 0.1822, compact 0.1833); the 0.20-0.22 values in that table are yarn-to-METAL (mu_YM) - GHOST H 21 Dec 16:55 RETRACTION of its own A10 band 0.18-0.22; 0.2 is ~0.02 above it, midpoint.
                        # Was 0.5 (Xiong fibre-fibre fit, not sensitive between 0.4 and 0.6). Caveats: Ute's value is DYNAMIC (static is usually higher: UNSOURCED here); the
                        # vertex-vertex contact at ds = R adds a sliding barrier of 0.2-0.35 x the normal load at mu 0 (AUDIT A12), so the model's EFFECTIVE friction is above 0.2.
                        # GHOST H 21 Dec (AUDIT A10, value NOT changed): held DIRECT cotton ring yarn-on-yarn friction is 0.18-0.22 (Ute 2016 Table 6, CTT, ASTM D3412, dynamic);
                        # Xiong's 0.5 is a fibre-fibre modulus fit in which mu 0.4-0.6 differ by 2-4 % (Fig. 11); the J. Nat. Fibers range below is 0.36-0.40 for RING yarn (0.52 = open-end).
                        # yarn-yarn friction (2026-12-09; was 0.49, no source): Xiong et al. 2026 (Materials 19, 560) fit cotton fibre-fibre friction 0.5 to tensile tests of
                        # cotton ring yarns (FE fit error < 2 %, p. 9-10); yarn-on-yarn contact is fibre surface on fibre surface. Cotton yarns from fabrics: 0.36-0.52 (J. Nat. Fibers 2022, abstract only)
    kc_ratio=30.0,      # contact stiffness as a multiple of EA/R (numerical choice, the Simulate page since 13 Nov 2026). NEVER pass an absolute number: it does not scale with the yarn
    ref_scale=0.4,      # YARN SET (2026-12-09, was 0.95 UNSOURCED): stress-free curvature = ref_scale x knitted loop curvature. Cotton relaxes 30-50 % of its stress between 0.1 s and
                        # one day, linear in log time (J. Text. Inst. 45(6), 1954, paper 27), so a dry-relaxed knit keeps ~0.4 of the loop curvature as set; Nasir et al. 2013: yarn
                        # unravelled soon after knitting is straight, after 24 h dry relaxation visibly crimped, after washing fully. Tests 2026-12-08 (8 x 8 cut jersey, soft contact,
                        # sourced bending/friction, 150 rounds): holds (edges +12 %), side curl to the back, top/bottom flat = Tajiri et al. 2024's side-curl regime for a square piece;
                        # 0 and 0.2 let cut yarn ends spray out; washed fabric -> nearer 1. Earlier sweep for the old 0.95 below.
                        # Sweep 2026-12-04, flat S000617 patch 6 x 6, 10 cN, stopped at 52 outer rounds, energy still falling slowly (not stalled). size x / y, median / max vertex move, max strain:
                        # 1.0 (185 rounds) +0.3/-2.1 %, 0.31/0.56 R, 0.05 %; 0.99 +0.9/-1.4 %, 0.26/0.50 R; 0.97 +1.5/-0.6 %, 0.29/0.59 R; 0.95 +2.0/-0.2 %, 0.35/0.77 R, 0.07 %;
                        # 0.9 +3.6/+0.3 %, 0.56/1.36 R, 0.15 %; 0.8 +7.2/+1.2 %, 1.13/2.72 R, 0.31 %. All: closest axes 1.000 x 2R (segments >= 0.935), thickness 5.5 R.
                        # 0.95 = strongest drive tried that moves no vertex more than 1 R (that criterion is a judgement)
    bend_scale=None,    # SET BELOW = BEND_E_MPA / E (0.0158 at E 1900; 0.0152 at 1973; 0.0170 at 1762; 0.0267 at 1122.5): the bending stiffness EI is UNCHANGED by the 2026-12-11 change of E; the notes below are for the
                        # share at E 500 MPa (0.06 = EI calibrated on fabric bending). Original note: yarn bending stiffness EI as a share of the solid rod on Peirce's radius. 2026-12-10 07:40: 0.11 -> 0.06 (K 05:40: "research and find the best values").
                        # FROZEN at 0.06 (review 2026-12-10): NOT to be changed on curl or edge results; any change needs K's sign-off. Comparison 0.02 / 0.06 / 0.12 run for K.
                        # The share of the rod transfers between yarn counts only under an assumed scaling of yarn EI with tex (no measured exponent for cotton,
                        # docs/research/R4a): EI ~ tex^2 keeps the share fixed; EI ~ tex (free fibres: the sum of fibre rigidities) divides it by the count ratio.
                        # (1) Fabric level, Assefa & Govindan 2024 Sj1 (16 tex cotton jersey, alpha_e 3.2), virtual KES (tile_sim --do kes, mode x = curvature along
                        #     the courses; the tile's mode y is not valid): B = 0.41 x share gf cm^2/cm (linear, 1 %); measured 0.02 / 0.03 (direction labels not stated
                        #     in the paper; both converted with the mode-x factor; graph +-0.005) -> share 0.049-0.073 AT 16 TEX. To 49.2 tex: tex^2 -> 0.05-0.07
                        #     (0.06 ASSUMES this); tex -> /3.08 -> ~0.016-0.024 (~0.02).
                        # (2) Yarn level, Ucar 2000 (29.5 tex, two-support, total incl. friction) is an UPPER BOUND on the elastic value: Alshukur & Macintyre 2020
                        #     (IJFTR 45, p. 45) two-support reads AT LEAST 1.6 x KES -> share <= 0.11 / 1.6 = 0.07 (tex scaling) or <= 0.19 / 1.6 = 0.12 (tex^2).
                        # Both routes agree within each scaling (tex: 0.02 <= 0.07; tex^2: 0.06 <= 0.12). One fabric, an elastic frictionless tile, no prestress.
                        # The frictional part of yarn bending is a separate mechanism (relax_solver bending friction, opt-in, 2026-12-10).
                        # Earlier note on 0.11 (2026-12-09 afternoon, K: switch to 0.11; was 0.006 that morning, 0.02 estimate, 1 = solid rod):
                        # MEASURED for COTTON KNITTING YARN: Ucar 2000 (J. Text. Eng. 46: 109-117, p. 113) B = 0.8e-2 gf cm^2 = 7.8e-3 N mm^2 for 20 Ne (29.5 tex), mean of 10
                        # (two-support method; Postle & Munden 1.2e-2 gf cm^2 for 88.6 tex worsted). Scaled to our 49.2 tex in proportion to the count (fibre number):
                        # 1.31e-2 N mm^2 / 0.1153 (rod: E 500 MPa on Peirce's radius 0.1309 mm) = 0.113 -> 0.11 (tex^2 scaling would give 0.19). With the corotating rest
                        # curvature this rolls cut edges inward from flat with mu 0.5 (docs/REPORT_NOTES.md 6.6). The lower bounds below are kept for the record:
                        # EI = n_f E_f pi r_f^4 / 4. MEASURED for a spun yarn: Ding et al. (arXiv 2307.12360, Table 1 and App. B) bending modulus 0.249 MPa against tensile 79 MPa = 0.0032
                        # (acrylic 16/2, bending test); computed for cotton below = 0.006 (free fibres: a lower bound; Ucar's measured cotton yarn is 11 x that).
                        # Xiong et al. 2026 (Materials 19, 560, Tables 2-3): cotton fibre 15 um, E1 1520 MPa -> Ne 12 (49.2 tex) holds ~186 fibres -> 7.0e-4 N mm^2 = 0.006 x rod (lower bound,
                        # fibres free); a 5-8 GPa fibre modulus (UNSOURCED here) would give ~0.02-0.035 (the 2026-12-08 estimate 0.02 came from this).
                        # 10 x 10 jersey, cut edges, ref-scale 0, 10 cN (scratch/jersey10_*): rod 1.0 unravels (edge loops +79 %); 0.006 / 0.02 / 0.035 hold (+7 / +10..14 / +11 %) and curl the
                        # Niu / Tajiri way, more with EI and with rounds (0.02: top/bottom -0.18 after 40 rounds, -0.46 after 120; slow mode, use --macro and enough rounds)
    curl=0.0,           # stored curl, rad per vertex (off)
    tension_cN=10.0,    # feeder tension, cN (mm builds only; source note in webui/main.py CONFIG)
    perturb=0.02,       # out-of-plane symmetry-breaking amplitude, x R (numerical device)
    outer=200,          # outer rounds at most: the run normally ends earlier by the stall rule below (K 2026-11-28: run until the energy stops falling, not to a fixed count)
    maxiter=300,        # L-BFGS iterations per inner round
    stall_tol=1e-6,     # settled when the relative energy change per outer round stays below this, with no rest-length change and little movement, for stall_rounds rounds. UNSOURCED
    stall_rounds=3,
    stall_move=0.01,    # largest vertex move per outer round allowed for the stall rule, x R. UNSOURCED
)

# Yarn stretch (K 2026-11-28: invisible to the eye). The limit is per run (K 2026-12-04, replaces the fixed 1 %): strain_report compares the largest segment strain with the strain the
# yarn has under its own knitting tension, T / EA (10 cN, EA 26.9 N: 0.37 %).


# Breaking strain, the physical ceiling. Read by Claude from the graph (2026-12-05, about +-0.002): Xiong et al. 2026, Materials 19, 560, Figure 7a, yarn Y4 (cotton ring-spun, 36.9 tex,
# 50 mm gauge, 1 mm/s): peak about 44.5 MPa at strain 0.070, linear up to the peak. Used for Ne 12 (49.2 tex), the nearest tested count: an extrapolation.
# CHECKED 2026-12-11 (value unchanged): Nagarajan & Ramachandran 2018, IJCRT IJPUB1802070, Table 6 p. 400: 100 % cotton carded RING Ne 10 (the Pattern 1 count),
# Uster Tensorapid 4, ASTM D2256, 500 mm gauge: elongation 6.25 %. Kept 0.070: the 50 mm gauge is nearer the mm-long yarn pieces in a fabric (longer gauges break earlier).
# GHOST H 21 Dec (AUDIT A01, value NOT changed - K decides): Y4 is Xiong's MOST twisted yarn (twist angles 13.2 / 21.4 / 28.9 / 42.7 deg, Xiong p. 4),
# the one this file rejects as unrepresentative for strength (below). At the project's alpha_e 3.2 the held sources give ~4-5 %: Xiong Y1 / Y2 4.4 / 4.1 %
# (graph read by the ghost's helper), Assefa 16 tex alpha_e 3.2-4.4: 4.82-3.99 % (50 cm), IS 13683 Table 1 breaking elongation MAXIMUM 5.0-5.2 %; only
# Nagarajan's Ne 10 at TM 4.4 (6.25 %, 500 mm) comes near 7 %. The 50 mm-gauge argument above has no gauge-length source. E = load / (A eps_b) would be
# 2467 MPa at 5 %; the break LOAD is unchanged (linear yarn), the extension at the first break is not.
# S9 21 Dec (K: "for strain drop the tpi and count thing and use the best value"): 6.25 % = Nagarajan & Ramachandran 2018 (IJCRT IJPUB1802070, Table 6 p. 400),
# 100 % cotton CARDED RING Ne 10, ASTM D2256, Uster Tensorapid 4, 500 mm gauge: the ONLY held measurement on the project's own count and yarn class. Its twist
# (TM 4.4) is above the knitting default 3.2; the sources disagree on the effect of twist on elongation: Assefa 2024 (16 tex)
# falls with twist, Uster SE 586 p. 22 rises (S10b 22 Dec: the old wording 'at 3.2 it would be no lower, the conservative end' was not supported). Replaces 7 % (Xiong Y4, the most twisted yarn of another count; AUDIT A01). E = 13.5 cN/tex x tex / (A_Peirce x 0.0625) = 1973 MPa.
BREAK_STRAIN = 0.0625

# Yarn BREAKING LOAD (2026-12-11; K: "make sure you have enough literature to calculate force at break", "if the yarn is at fault fix it"). The model yarn is linear to
# its break, so its tension at break is E x A x BREAK_STRAIN: with E 500 MPa on Peirce's section an Ne 10 yarn broke at 2.3 N (3.8 cN/tex). Measured cotton ring yarn:
#   Nagarajan & Ramachandran 2018, IJCRT IJPUB1802070, Table 6 p. 400: 100 % cotton CARDED RING Ne 10 (twist multiplier 4.4, Uster Tensorapid 4, ASTM D2256, 500 mm):
#     10.90 Rkm (= gf/tex) = 10.69 cN/tex, elongation 6.25 % (Ne 16: 11.42 Rkm, 5.99 %);
#   Assefa & Govindan 2024, IJFTR 49, Table 1 p. 64 (16 tex cotton ring yarn, twist factor 3.2 / 3.6 / 4.0 / 4.4, 50 cm gauge): strength 1.52 / 1.72 / 1.95 / 1.89,
#     elongation 4.82 / 4.56 / 4.27 / 3.99 % -> at the KNITTING twist factor 3.2 the strength is 1.52 / 1.89 = 0.804 of that at 4.4 (elongation x 1.21).
#   -> Ne 10 at twist factor 3.2 (the project's yarn, TWIST_MULT): 10.69 x 0.804 = 8.60 cN/tex = 5.08 N at 59.05 tex (elongation 6.25 x 1.21 = 7.6 %, which
#      brackets BREAK_STRAIN 7 % with Nagarajan's 6.25 %). Xiong et al.'s yarns (the source of E 500 MPa) break at ~50 MPa on their SEM section = 3-4 cN/tex:
#      unusually weak (Y4 is over-twisted, 42.7 deg), so E 500 MPa is right for THEIR yarns, not for an Ne 10 knitting yarn.
# Used by stretch_test (--yarn-tenacity): the axial modulus becomes YARN_TENACITY x tex / (Peirce section x BREAK_STRAIN) (Ne 10: 1123 MPa) and the bending share is
# rescaled so EI is unchanged (EI was calibrated on fabric bending, Assefa 2024 KES). Since 2026-12-11 evening (K: "both should have the same stiffness because both
# are technically the same thing, match it to 1122 MPa") this is also the STANDARD E of every run (fold, page, tile): STANDARD['E'] = axial_modulus(). Checked before the
# change: re-settling the folded strip and an 8 x 8 with E 1122 (same EI) kept 0 of 3718 / 234 crossings lost, points moved median 0.08 / 0.03 R (worklog 20:40).
# ASSUMPTION: the twist-factor ratio of Assefa's 16 tex yarn is carried over to Ne 10. Without it: 10.69 cN/tex -> 6.31 N (E 1396 MPa).
# S6 2026-12-18 (K: "use sourced values. if sourced constant bad, then get better source"): REPLACED by the national standard for this yarn class:
#   IS 13683:2006 (Bureau of Indian Standards, Ring spun grey cotton yarn, superior type), Table 1 p. 2 (PDF p. 7), carded single yarn, count >= 59 tex (<= 10s):
#   yarn tenacity MIN 13.5 cN/tex (CV max 9.0 %, test IS 1670); CSP min 2000. NOT corroborated by (S10b: below its own IS band of 15.0): Behera et al. 2001 (IJFTR 26, Table 2) measured 14.51 cN/tex on
#   21.6 tex cotton ring yarn; Uster SE 586 p. 17: tenacity is nearly independent of count. The old 8.60 (Nagarajan 10.69 x Assefa's 16 tex twist ratio 0.804)
#   was below the standard's MINIMUM for a compliant Ne 10 carded yarn; the twist ratio (another yarn, another count) is dropped. Ne 10: 7.97 N per yarn.
#   ASSUMPTION: the judge's yarn meets the standard at its own twist (a very low knitting twist could be weaker; Uster SE 586 Fig. 18). Runs relaxed before
#   this keep E 1122.5 on resume (relax_job stores E in the checkpoint).
YARN_TENACITY = 13.0          # cN/tex (13.5 = IS 13683, weaving yarn, 18-22 Dec; 8.60 before)
# S10b 22 Dec 2026 (K: "it can be 13 cN/tex"): the standard for KNITTING yarn, IS 834:2006 (ring spun grey cotton yarn for hosiery), Table 1 p. 2, carded single yarn, minimum tenacity
# 13.0 cN/tex at >= 59 tex; twist multiplier <= 4.0 (cl. 4.1.1). Ne 10: 7.68 N per yarn, E 1900 MPa (1973 before), EI unchanged. A pull sets its own E from the strength, so folds made at
# E 1973 stay valid starts (their yarn strain is ~0.01 %).
# WHY NOT IS 13683 (GHOST H 21 Dec, AUDIT A02): IS 13683 SCOPE 1.1 (p. 6 of the PDF) is ring-spun grey cotton yarn "for use in high speed
# autolooms and shuttless looms" = WEAVING yarn; "hosiery" appears only in the marking clause 5.1. Knitting yarn is spun ~20 % below warp twist (Uster
# SE 586 p. 6) and is weaker, so the minimum of a weaving-yarn standard is NOT a conservative strength for a knitting yarn; the two measured ring yarns
# held (Nagarajan Ne 10 10.69 cN/tex; Behera 21.6 tex 14.51 vs its band's 15.0) lie BELOW their bands, so they do not corroborate it.

# BY COUNT (S6 18 Dec, K: "find appropriate strengths for all counts from ne 0.1 to ne 300"): IS 13683:2006 Table 1 (carded single yarn) gives the minimum
# tenacity per count band: (lowest tex of the band, cN/tex). The two end bands are open ("<= 10s", "54s and finer"). The bands are SOURCED only where ring-spun
# cotton is made: Uster SE 586 Fig. 1 p. 5 (100 % cotton ring yarn) spans Ne 5 to 140. Outside that the end band is held (Uster SE 586 p. 17: tenacity hardly depends on
# count) and the value is flagged EXTRAPOLATED: below ~Ne 5 cotton is plied / rotor / rope, not a single ring yarn; above Ne 140 only rare fine combed yarns exist.
IS834_CARDED = ((59.0, 13.0), (36.9, 13.5), (29.5, 14.0), (20.3, 15.0), (15.1, 15.5), (0.0, 16.0))          # S10b 22 Dec: IS 834:2006 Table 1 (IS 13683 before)
SOURCED_NE = (5.0, 140.0)

# BY TWIST (S6 18 Dec, K: "make sure yarn strength is still partially decided by yarn twist multiple"): Assefa & Govindan 2024 (IJFTR 49, Table 1 p. 64) measured
# 16 tex cotton ring yarn strength 1.52 / 1.72 / 1.95 / 1.89 at twist factor (alpha_e = TPI / sqrt(Ne)) 3.2 / 3.6 / 4.0 / 4.4: strength rises with twist to an optimum,
# then falls (Uster SE 586 Fig. 18 p. 14, qualitative: Ne 30 peaks near 1000 turns/m = alpha_e 4.6). The factor is that curve over its value at 3.2.
# Why 3.2 = 1: IS 13683 does not fix the twist (clause 4.1.1: "as agreed") yet its Table 1 minimum binds hosiery yarn too (clause 5.1 marking), and knitting yarns
# are spun at the LOW end of the twist range (3.2 = lowest knitting twist measured by Assefa; Uster SE 586 p. 15: carded knitting yarns up to 3.9). So the
# minimum holds at the lowest knitting twist; more twist (to the optimum) gives more. ASSUMPTION: Assefa's 16 tex ratio holds at every count. Outside
# 3.2-4.4 the end segment is extended (EXTRAPOLATED; floor 0.05 UNSOURCED: an untwisted staple yarn has no strength).
TWIST_STRENGTH = ((3.2, 1.52), (3.6, 1.72), (4.0, 1.95), (4.4, 1.89))

def twist_factor(tm):
    """(strength factor relative to alpha_e 3.2, note) from Assefa & Govindan 2024 Table 1; end segments extended (flagged) outside 3.2-4.4."""
    (a0, s0), (a1, s1) = TWIST_STRENGTH[0], TWIST_STRENGTH[1]; (b0, u0), (b1, u1) = TWIST_STRENGTH[-2], TWIST_STRENGTH[-1]
    if tm < a0: s = s0 + (tm - a0)*(s1 - s0)/(a1 - a0)
    elif tm > b1: s = u1 + (tm - b1)*(u1 - u0)/(b1 - b0)
    else: s = next(p0 + (tm - a)*(p1 - p0)/(b - a) for (a, p0), (b, p1) in zip(TWIST_STRENGTH, TWIST_STRENGTH[1:]) if tm <= b)
    f = max(s/s0, 0.05); out = not (a0 - 0.01 <= tm <= b1 + 0.01)          # ghost 18 Dec: 0.01 tolerance - the default TPI 10.1 is 3.2 x sqrt(10) = 10.119 ROUNDED (alpha_e 3.194), which was flagged EXTRAPOLATED on every default run
    return f, 'twist multiplier %.2f: x %.3f (Assefa & Govindan 2024 Table 1, relative to 3.2%s)' % (tm, f, '; EXTRAPOLATED outside 3.2-4.4' if out else '')

def yarn_tenacity(ne, tpi=None):
    """(tenacity cN/tex, note) for a carded cotton ring single yarn of count Ne and twist tpi (None or 0 = TWIST_MULT): IS 834:2006 Table 1 (hosiery yarn) band minimum
    x the twist factor; note says sourced or EXTRAPOLATED."""
    tex = tex_of(ne); t = next(v for lo, v in IS834_CARDED if tex >= lo)
    ok = SOURCED_NE[0] <= ne <= SOURCED_NE[1]; tm = tpi/math.sqrt(ne) if tpi else TWIST_MULT; f, tn = twist_factor(tm)
    return t*f, ('IS 834:2006 Table 1 (hosiery), carded, Ne %g (%.1f tex): %.1f cN/tex%s; %s -> %.2f cN/tex' % (ne, tex, t, '' if ok else '; EXTRAPOLATED: outside Ne %g-%g where cotton ring yarn is made (Uster SE 586 Fig. 1), end band held' % SOURCED_NE, tn, t*f))

def axial_modulus(tenacity=YARN_TENACITY, break_strain=BREAK_STRAIN, ne=10.0):
    """Yarn axial modulus, MPa on Peirce's section, such that the (linear) yarn breaks at its measured load at BREAK_STRAIN: tenacity x tex / (pi r_P^2 x break strain).
    Independent of the count (Peirce's section is proportional to tex): 1900 MPa for every Ne at 13.0 cN/tex and 6.25 % (1973 at 13.5, 1762 at the old 7 %, 1122.5 at 8.60 cN/tex). ASSUMPTION: a straight load-elongation line to the break (a secant modulus)."""
    tex = tex_of(ne); r = peirce_radius(ne); return tenacity * tex / 100.0 / (math.pi * r * r * break_strain)

# Yarn bending stiffness EI = BEND_E_MPA x pi r_P^4 / 4: the calibrated product E x bend share (500 MPa x 0.06, Assefa 2024 KES; see bend_scale above). Kept when E changed.
BEND_E_MPA = 30.0          # STANDARD['E'] and ['bend_scale'] are set after peirce_radius (below)

# LOOP SHAPE limit: the distance between neighbouring loop centres (along a course and between courses) may differ from the built value by at most this share before a stiff penalty acts.
# From Spencer, Knitting Technology, p. 281: Munden / Knapton constants kc 5.0 -> 5.5 and kw 3.8 -> 4.2 from dry to fully relaxed, i.e. about 10 % in either spacing, loop shape factor 1.3 unchanged.
# Measured on PLAIN WOOL: using it for cotton knit/purl fabric is an assumption.
# 2026-12-10 (K: "our simulation should mimic the real fabric, and shouldn't have characters which are not present in real fabric ... remove [the wall] if
# possible"): DEFAULT OFF. Real yarn has no force that acts on the distance between loop centres; the wall was binding in the wall-on runs (k16 ended at
# exactly 10.0 %), so it decided their loop shape. The Munden band is now a reported COMPARISON (spacing_report), not a force. --spacing-tol 0.10 restores it.
# Resumed runs keep the value they were started with (shell_fold --resume takes omitted options from the run).
LOOP_SPACING_TOL = 0.0
EDGE_SPACING_LIMIT = 0.25    # NOT USED as a failure since 2026-12-11 (K target: unravel length instead); kept for reference. Was: UNSOURCED judgement (2026-12-10, review): limit on the 95th percentile of the spacing change over the EDGE-row/column loop pairs; no source measures how far the edge loops of a cut cotton jersey open. 25 % fails k19's edges (+55 % wale spacing, neighbours along a course) and passes the wall-on runs (<= +21 %)
MUNDEN_SPACING_BAND = 0.10    # dry -> fully relaxed change of course and wale spacing on plain wool (Spencer p. 281, Munden / Knapton): a yardstick to report against
SPACING_STIFF = 10.0          # penalty stiffness beyond the tolerance, x EA (numerical, UNSOURCED)
# Cap on what plastic flow plus creep may ADD to the stress-free state, as axial or surface bending strain. The breaking strain is used: a yarn cannot be permanently set further than it
# can be stretched. For bending this transfer is an assumption.
SET_CAP = BREAK_STRAIN
# Elastic limit of the yarn in TENSION (2026-12-09, K: relax until strain and strength allow; yarn length must migrate): above it the axial strain is set
# permanently and rest length moves from slack to stretched segments along the course (relax_solver.permanent). Cotton fibre recovers 91 % of a 1 % extension
# and 74 % of a 2 % one (secondary table: slideshare deck citing Meredith's classic data; original not read): 1 % taken as the elastic limit. Axial only.
YIELD_STRAIN = 0.01


def run_checks(max_stretch, max_compression, spacing_change, spacing_tol, crossings, converged, spacing_median=None, spacing_edge_p95=None, spacing_wale_median=None, spacing_course_median=None):
    """spacing_wale_median / spacing_course_median: median change of the INTERIOR wale spacing (neighbours along a course) and course spacing (neighbouring
    courses), each against the Munden band (Spencer p. 281 gives the two separately); spacing_median: the older pooled interior median (used only when the two
    are not given); spacing_edge_p95: 95th percentile over the EDGE-row/column pairs: accepted for the callers, NOT a failure since 2026-12-11 (K's target)."""
    """What makes a run unacceptable, as plain sentences (empty list = passed). The 2 percentage points above the spacing tolerance allow for the soft penalty (UNSOURCED)."""
    out = []
    if crossings: out.append('INTERLOOPING CHANGED: yarn passed through yarn %d times' % crossings)
    if max_stretch > BREAK_STRAIN: out.append('stretch %.1f %% is above the breaking strain' % (100 * max_stretch))
    if -max_compression > BREAK_STRAIN: out.append('compression %.1f %% is beyond %.0f %%' % (-100 * max_compression, 100 * BREAK_STRAIN))
    if spacing_tol and spacing_change > spacing_tol + 0.02: out.append('loop spacing changed by %.1f %%, limit %.0f %%' % (100 * spacing_change, 100 * spacing_tol))
    for name, v in (('wale spacing (loops along a course)', spacing_wale_median), ('course spacing (between courses)', spacing_course_median)):
        if v is not None and v > MUNDEN_SPACING_BAND: out.append('median interior %s changed by %.1f %%, beyond the %.0f %% that relaxation changes a real knit (Munden band, Spencer p. 281): the loops are distorted' % (name, 100 * v, 100 * MUNDEN_SPACING_BAND))
    if spacing_wale_median is None and spacing_course_median is None and spacing_median is not None and spacing_median > MUNDEN_SPACING_BAND: out.append('median interior loop spacing changed by %.1f %%, beyond the %.0f %% that relaxation changes a real knit (Munden band, Spencer p. 281): the loops are distorted' % (100 * spacing_median, 100 * MUNDEN_SPACING_BAND))          # review 2026-12-10: a check, not a force (the wall is off)
    # spacing_edge_p95 is REPORTED only (K 2026-12-11, 'do whatever is best' after the question): K's target (task 77) replaced 'edge p95 <= 25 %' with the unravelled side
    # length against one loop length (scripts/tools/measure_unravel.py), so open edge loops no longer fail a run. The value stays in fold_summary / the log.
    if not converged: out.append('the last solve stopped at its step or iteration limit')
    return out


def k_contact(E, R, kc_ratio=STANDARD['kc_ratio'], EA=None):
    """Contact stiffness in the solver's units: kc_ratio x EA / R, with EA = E pi R^2 unless a measured EA is given (the same rule as webui/main.py _sim_cmd)."""
    return kc_ratio * (EA if EA else E * math.pi * R ** 2) / R


def max_strain(yarns):
    """(largest |strain|, largest stretch, largest compression) over all segments: strain = |X[i+1] - X[i]| / l0[i] - 1 (yarns: objects with X (n x 3) and l0 (n-1))."""
    import numpy as np
    hi, lo = 0.0, 0.0
    for y in yarns:
        X = np.asarray(y.X); l0 = np.asarray(y.l0)
        if len(X) < 2 or len(l0) == 0: continue
        n = min(len(X) - 1, len(l0)); e = np.linalg.norm(np.diff(X[:n + 1], axis=0), axis=1) / l0[:n] - 1.0
        hi = max(hi, float(e.max())); lo = min(lo, float(e.min()))
    return max(hi, -lo), hi, lo


def strain_report(yarns, tension_cN, EA, strain_at=None, mm=True):
    """Largest segment strain against the expected strain T / EA (strain_at: relax_state.strain_at for a measured stretch law). ok = the largest does not exceed the expected.
    Tension 0 gives no expected strain (every run would fail), so the STANDARD tension is used for the limit only and the record says so (tension_assumed).
    mm=False (relative-unit build): cN against a dimensionless EA means nothing, so there is no expected strain and ok only says the yarn is below its breaking strain."""
    m, hi, lo = max_strain(yarns); br = dict(breaking=BREAK_STRAIN, over_breaking=bool(hi > BREAK_STRAIN))
    if not mm: return dict(br, max_abs=m, max_stretch=hi, max_compression=lo, expected=None, ratio=None, ok=not br['over_breaking'], tension_cN=None, tension_assumed=False)
    t = tension_cN or STANDARD['tension_cN']; expected = float((strain_at or (lambda x: x))(0.01 * t / EA))
    return dict(br, max_abs=m, max_stretch=hi, max_compression=lo, expected=expected, ratio=m / expected, ok=bool(m <= expected), tension_cN=t, tension_assumed=not tension_cN)

def strain_text(r):
    br = '; %s the breaking strain %.1f%%' % ('ABOVE' if r['over_breaking'] else 'below', 100 * r['breaking'])
    if r['expected'] is None: return 'yarn strain: largest %.3f%% (stretch %+.3f%%, compression %+.3f%%), relative-unit build: no expected strain' % (100 * r['max_abs'], 100 * r['max_stretch'], 100 * r['max_compression']) + br
    return 'yarn strain: largest %.3f%% (stretch %+.3f%%, compression %+.3f%%), expected T/EA %.3f%% (%g cN%s), ratio %.2f -> %s' % (100 * r['max_abs'], 100 * r['max_stretch'], 100 * r['max_compression'],
        100 * r['expected'], r['tension_cN'], ', assumed: no tension given' if r['tension_assumed'] else '', r['ratio'], 'ok' if r['ok'] else 'ABOVE THE EXPECTED STRAIN') + br

# Soft outer contact layer (fibre bulk, Sperl et al. 2022 two-phase contact): its reach is a YARN property, capped here (x R). K 2026-12-07: a loose fabric stays loose;
# the yarn is never inflated to fill space (an auto r_est of 2.5 R on a loose build would have drawn and pushed yarn twice as thick). 1.28 = the auto value of S000617 (run r6c,
# accepted by K 2026-12-06): UNSOURCED as a yarn property. R itself is Peirce's apparent cotton-yarn diameter (build_knit), so tubes are drawn at R.
OUTER_MAX_R = 1.28          # (2026-12-07 literature: free bulky radius of cotton about 1.15 R, range 1.02-1.29 R; see CORE_R)
# Yarn compression (2026-12-07 literature search, values to adopt after the patch test): the stiff core at about 10 cN with light pressure is 0.72-0.77 of Peirce's diameter
# (Ozmen, cited by Baser 2021, Tekstil ve Muhendis 28(122), Table 7, p. 142; cotton 24 and 36 Ne; Table 7 extracted garbled: rows matched by ratio, CHECK against the PDF),
# 0.5-0.6 at loaded crossings (Baser Table 9, p. 144); a two-phase model fitted to knitted cotton gives core/outer 0.54 +- 0.05 (Singal et al. 2023, arXiv:2302.13467, Supp. Table 7).
# Free (bulky) radius 1.02-1.29 R (specific volumes compiled by Baser 2021, Tables 2, 4, 5; Eldessouki & Ibrahim 2014 TRJ, 1.04). No source measures Ne 10-12 directly.
CORE_R = 0.70

# ---- Packing density from twist, and the compression law (K 2026-12-08). Neckar's yarn theory as taught in D. Das, "Theory of Yarn Structure", NPTEL / IIT Delhi, lecture 7
# (relations among count, twist and diameter; Neckar & Das, Theory of Structure and Mechanics of Yarns, 2018):
#   compression of a fibre assembly (2D homogeneous stress in the yarn section): p = kP b mu^3 / (1 - (mu/mu_m)^(2+a))^3, mu_m = 0.8 (practical maximum in yarn), a = 1;
#   equated with the radial pressure of twist, p = C sqrt(mu) alpha^2 / sqrt(tau):  mu^2.5 / (1 - (mu/mu_m)^(2+a))^3 = Q Z^2 sqrt(T)
#   (Z twist per metre, T yarn tex, Q in m^2 tex^-1/2: carded cotton ring yarn 9.61e-8, fitted by Neckar to cross-section measurements; lecture example 29.5 tex, 719.43 /m -> mu 0.46,
#   d = sqrt(4T / (pi mu rho)) = 0.231 mm). Cotton fibre density 1520 kg/m^3 (same lecture). Combed and rotor Q were garbled in the transcript: not used.
# Check against measurement (Tyagi et al. 2010, IJFTR 35, 128, Table 1: 14.7 tex combed cotton ring yarn, tex twist factor 33.6 -> 38.4, optical diameter 0.175 -> 0.172 mm):
#   measured mu 0.40 -> 0.42 (optical diameter includes hairiness), this law 0.465 -> 0.49 with the carded Q; same rise with twist (+5 %).
# Peirce's R (build_knit, d = 1/(28 sqrt Ne) inch) is a packing of tex / (1520 pi R^2) = 0.60 for any count; OUTER_MAX_R 1.28 R is then mu 0.37, which this law gives at
# alpha_e 3.0 (Z 405 /m at Ne 12): a usual knitting twist. With a yarn twist given (TPI), the free radius comes from the law instead of 1.28.
RHO_FIBRE = 1520.0          # kg/m^3, cotton
MU_MAX, NECKAR_A = 0.8, 1.0
NECKAR_Q = 9.61e-8          # m^2 tex^-1/2, carded cotton ring yarn

# Transverse compression modulus of cotton ring yarn (stress / strain at light load), El Messiry & Eltahan 2023, J. Ind. Textiles 53, Table 4: 50 tex warp yarns 81.64 and
# 74.27 N/cm^2 (42.6-83.3 N/cm^2 over their yarns; 156 is a fabric value); mean 0.78 N/mm^2. Used as the soft contact stiffness: k_out h = pressure, h = 2 r_out - d at a light touch -> k_out = E_c / (2 r_out).
YARN_EC = 0.78          # N/mm^2

def tex_of(ne): return 590.5 / ne

def neckar_g(mu):
    """Compression law p / (kP b) of the yarn's fibre assembly at packing density mu (diverges at MU_MAX)."""
    return mu**3 / (1.0 - (mu / MU_MAX)**(2 + NECKAR_A))**3

def packing_from_twist(tex, tpm, Q=NECKAR_Q):
    """Packing density of a twisted yarn: root of mu^2.5 / (1 - (mu/mu_m)^3)^3 = Q Z^2 sqrt(T) (bisection; the left side rises monotonically on (0, mu_m))."""
    rhs = Q * tpm**2 * math.sqrt(tex); lo, hi = 1e-6, MU_MAX * (1 - 1e-12)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid**2.5 / (1.0 - (mid / MU_MAX)**(2 + NECKAR_A))**3 < rhs: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

def twist_from_packing(tex, mu, Q=NECKAR_Q):
    """Inverse: twist per metre that packs the yarn to mu."""
    return math.sqrt(mu**2.5 / (1.0 - (mu / MU_MAX)**(2 + NECKAR_A))**3 / (Q * math.sqrt(tex)))

def packing_at(tex, r_mm, rho=RHO_FIBRE):
    """Packing density of a yarn of this count spread over a circle of radius r (mm): fibre area tex / rho (mm^2, rho in kg/m^3 / 1000) over pi r^2."""
    return tex / rho / (math.pi * r_mm**2)

def radius_at(tex, mu, rho=RHO_FIBRE):
    """Yarn radius (mm) at packing density mu."""
    return math.sqrt(tex / rho / (math.pi * mu))

# ---- Neckar free-diameter build (K 2026-12-08: build the fabric at the yarn's free diameter instead of Peirce's). Wadekar's builder only needs R; here R = radius_at(tex,
# packing_from_twist). The yarn's twist is not known yet (to be asked on the Simulate-by-hand page): TWIST_MULT is the placeholder, TPI = alpha_e sqrt(Ne).
# 3.2: knitting yarns are twisted below weaving yarns; weaving/knitting threshold alpha_e 3.7 combed, 3.9 carded (slide deck "Guidelines for selection of yarn", R. Rao, slideshare,
# secondary); carded ring-spun 16 tex knitted with alpha_e 3.2, 3.6, 4.0, 4.4 (found in the 2026-12-08 search, not read). 3.2 = the low knitting end: a placeholder, not a measurement.
TWIST_MULT = 3.2          # 2026-12-10: no longer only a placeholder: Assefa & Govindan 2024 (IJFTR 49, 63-71, Table 1 p. 64) knitted 100 % cotton single jersey from 16 tex ring yarns of twist factor 3.2 / 3.6 / 4.0 / 4.4 (alpha_e), so 3.2 is the low end of a measured knitting-yarn range (R4b's judgement was 3.5, range 3.2-4.0); K's yarn TPI still decides when given

def peirce_radius(ne): return 25.4 / (28.0 * math.sqrt(ne)) / 2          # d = 1/(28 sqrt Ne) inch (build_knit; UNSOURCED there)

STANDARD['E'] = axial_modulus()          # 1900 MPa at 13.0 cN/tex and 6.25 % (1973 at 13.5 until 22 Dec, 1762 at 7 % until 21 Dec, 1122.5 before 18 Dec; K 2026-12-11: the same stiffness for the fold and the stretch test)
STANDARD['bend_scale'] = BEND_E_MPA / STANDARD['E']          # EI unchanged

def default_tpi(ne): return TWIST_MULT * math.sqrt(ne)

def neckar_radius(ne, tpi):
    """(free yarn radius in mm, packing density) of a cotton yarn of count Ne at this twist (Neckar)."""
    tex = tex_of(ne); mu = packing_from_twist(tex, tpi / 0.0254); return radius_at(tex, mu), mu

def is_neckar(meta): return (meta.get('structure') or {}).get('diameter_model') == 'neckar'

def section_radius(meta):
    """Radius for EA and EI. Neckar builds keep Peirce's radius here: E (axial_modulus) and bend_scale were chosen on it, so the diameter model changes the yarn's size and
    contact only, not its stiffness (assumption, K 2026-12-08)."""
    return (meta.get('structure') or {}).get('R_section') or meta['R']

def core_ratio(meta):
    """Stiff contact core, x R, of a Neckar build: the radius at which the free yarn (packing mu0) would reach the maximum packing MU_MAX if compressed evenly, sqrt(mu0 / MU_MAX).
    None for other builds (they use --core as given)."""
    s = meta.get('structure') or {}
    return math.sqrt(s['packing'] / MU_MAX) if is_neckar(meta) and s.get('packing') else None

def outer_cap(meta, tpi=0.0):
    """(cap on the soft contact radius in mm or build units, source text). Neckar build: R itself (built at the free radius). With the count (meta 'ne') and a twist: the free radius
    at Neckar's packing density; otherwise OUTER_MAX_R x R (UNSOURCED, see above)."""
    R = meta['R']
    if is_neckar(meta): return R, 'Neckar build: free radius R, packing %.3f at %.3g TPI' % (meta['structure']['packing'], meta['structure']['tpi'])
    if tpi and meta.get('ne'):
        tex = tex_of(meta['ne']); mu = packing_from_twist(tex, tpi / 0.0254); return radius_at(tex, mu), 'Neckar packing %.3f at %.3g TPI' % (mu, tpi)
    return OUTER_MAX_R * R, 'OUTER_MAX_R %.2f R' % OUTER_MAX_R

def measured_compression(meta, r_out):
    """Soft contact of a yarn whose compression was MEASURED (build_knit --yarn-compression k,p; S11 23 Dec 2026), else None: (law for relax_solver.outer_law, k_out in N/mm^3).
    Singal et al. 2024, Supp. Eq. 5 (p. 23): pressure = (k l0 / p) [(l0 / l)^p - 1], l = thickness above the incompressible core, l0 its free value. Two crossing yarns at axis distance d:
    l / l0 = (d - 2 rc) / (2 r_out - 2 rc) (Supp. Note 3, p. 25). Core radius rc = the count at packing MU_MAX (core_ratio), not the paper's fitted value."""
    c = (meta.get('structure') or {}).get('compression_measured')
    if not c: return None
    k, p = c; rc = core_ratio(meta)*meta['R']; return ('power', float(p), float(rc)), k          # Supp. Eq. 5 and 6: pressure = (k l0 / p) [(l0 / l)^p - 1], so k is a stiffness per area and length (N/mm^3) and k_out = k; the solver's h already carries l0

def free_packing(meta, r_out):
    """Packing density of the free (uncompressed) yarn when its soft contact radius is r_out: mm builds with a count only, else None (then the contact law stays linear)."""
    return packing_at(tex_of(meta['ne']), r_out) if meta.get('ne') else None
