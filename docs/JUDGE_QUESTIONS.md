# Twelve likely judge questions, with short honest answers

State of the evidence: 23 December 2026; answer 2: 24 December. Numbers marked (*) must be updated when the running pulls land.

1. **What does your program do that other programs do not?**
   The user types a stitch pattern, the yarn count, the twist and the two densities. The program builds every yarn, lets the fabric relax, pulls it until a yarn breaks, and reports the Poisson's ratio and the breaking force. Published yarn-level models relax and stretch knits (Kaldor 2008; Ding 2024; Singal 2024). We know of none that is open, starts from only these inputs and continues to the first yarn break. This is the result of our own search and not a proof.
   Evidence: WRITEUP 1.2, 2.4.

2. **Did you obtain an auxetic fabric?**
   Not yet with a result that we would defend. Some pulls become wider at small strain. For the 1 x 1 rib along the wales the published fabric does the same: -0.40 at a strain of 0.03, model -0.09. For plain jersey the model widens and the real fabric does not, so that sign is wrong. That is why we use a rule with a control: a knit counts as auxetic only if it is wider at every reading strain and a jersey piece of the same size, yarn and start is not. The rule calls none of 43 pulls of ordinary knits auxetic. The deciding test is running (*): two cotton fabrics that we knitted ourselves and that do become wider when pulled (measured ratio -0.23 to -0.33 along the wales, -0.06 to -0.13 along the courses). The zigzag of Anas (2022), pulled as in the paper, gives +0.02 at 10 % strain instead of -0.20; our piece has only one seventh of the weight of the real fabric, because several yarns were knitted together there, so this is not a fair test. The zigzag of Liu (2010) is still running (*).
   Evidence: WRITEUP 3.6 and 4.2; REPORT_NOTES 03:45 to 03:51 (24 December); scripts/tools/sign_rule.py; data/benchmarks/own2026_*.csv.

3. **How do you know that the simulation is right?**
   We compare with cotton fabrics measured by Singal et al. (2024). The fitted Poisson's ratio lies within 0.15 of the measurement in 4 of the 8 cells (both jersey pulls, garter along the courses, rib along the wales). It is too high for rib along the courses (0.47 against 0.21), garter along the wales (0.34 against 0.18) and seed (0.76 against 0.44 along the courses, 0.40 against 0.17 along the wales). Over the 8 cells the model is worse than one constant value for every fabric: its root-mean-square difference is 0.19, that of the constant 0.14. The complete curves differ by 0.17 (rib) to 1.00 (jersey) (*). Eight cells are too few for a statistical statement. Two reservations: the agreement of jersey along the wales is a coincidence, because our small piece starts the pull rolled into a tube and his does not; and his yarn is 6.7 times as heavy as ours and thicker for its loops, so the comparison is between two different fabrics (`docs/REPORT_NOTES.md`, 23 December, 07:15). His own fabric is being rebuilt from his measured yarn data (*).
   Evidence: RESULTS_FINAL sections 5 and 6.

4. **Did you adjust the model until it agreed?**
   No default value was changed to improve a comparison with a fabric test. One yarn property, the bending stiffness, was fitted once, to the bending of a different cotton jersey (Assefa and Govindan 2024). Results outside the band are reported as outside: garter and seed area, jersey curve, rib to jersey strength.
   Evidence: WRITEUP 1.3, Table 1; docs/REPORT_NOTES.md records every change.

5. **Cotton yarn on cotton yarn has a friction coefficient of about 0.2. Why do you use 0.5?**
   This is a weak point. 0.18 was measured on moving yarn (Bedez Ute 2016). 0.5 is the value that gives a finite-element model of cotton yarn its measured stiffness; it describes friction between fibres (Xiong 2026). With 0.2 the simulated jersey and rib lost their loops during relaxation. We have no measurement of slow sliding between two yarns in a fabric.
   Evidence: WRITEUP 3.1; RESULTS_FINAL section 3.

6. **How accurate is the breaking force?**
   It depends directly on the assumed yarn strength, 13.0 cN/tex, which is the minimum of IS 834 and not a measured value. When the yarn breaks at a clamp the force is only a lower limit. The model does not pass the test that we fixed in advance (Sitotaw and Adamu 2017; peak forces, limit 30 %). The real rib is 3.2 times as strong along the wales as along the courses; the model gives 1.56 for equal widths of relaxed fabric. Along the courses the real rib has 0.64 of the strength of jersey; the model gives 0.88. For jersey, wales over courses, the real ratio is 1.39 and the model gives 1.17, which is inside the limit; for rib over jersey along the wales it is 1.47 against 1.01, just outside. The forces of garter, seed and rib along the wales are also not settled numerically: more solver rounds lower them. These three pulls are being repeated (*).
   Evidence: RESULTS_FINAL section 9; REPORT_NOTES 09:27 (22 December, the rule) and 23:55 (22 December, the result); 02:53 and 02:57 (23 December, the unsettled forces and the last two ratios).

7. **Your sample has 12 x 12 stitches. Is this enough?**
   For balanced patterns it is comparable with published simulations (13 x 12, Ding 2024). For plain jersey it is not enough to compare the width with a real test: both sides roll by about 590 degrees in total, which uses all 12 wales, so there is no flat middle. The reference fabric had 31 wales.
   Evidence: axis files of pb-jersey-12-wale-m4; WRITEUP 8, item 1.

8. **Can I type any pattern and any numbers?**
   Any pattern of knit and purl stitches; not tuck or miss stitches. The page repeats a small pattern to at least 12 x 12 stitches. Very dense settings are refused by the geometry: at Ne 10 a mixed knit and purl pattern can have up to about 18 wales per inch, plain jersey about 21, both with up to about 25 courses per inch. The page says when a setting was not tested. Eight random fabrics were fixed in advance as a test of this. Seven have passed all five rules and one has failed (too dense for its yarn). No measurement of these fabrics exists, so the test shows a complete and labelled answer, not a correct number.
   Evidence: "How far to trust this result" on the page; data/surprise_inputs.json.

9. **The sheet model leads the yarn to a folded shape. Does it decide the answer?**
   Partly. The guide is removed and the yarn relaxes freely, but friction keeps some memory of the path. When a fault in the first guide stage was repaired, the area of the fabrics changed by 0 % (seed), +5 % (rib) and -7 % (garter). For zigzag patterns we do not know the size of the effect.
   Evidence: t-seed-12-m5, t-rib-12-m5, t-garter-12-m5 against m4.

10. **If you run it again, do you obtain the same number?**
    The program contains no random step that changes between runs of one input. The starting loops are fitted numerically and are not identical on every computer: for seed the loops built on the laptop and on Kaggle differ by up to 0.29 mm and 1.2 % in yarn length. No cell has been repeated to measure the scatter.
    Evidence: REPORT_NOTES 16:40 (22 December).

11. **What are your two phases, and is this accepted science?**
    First the curl and the folds open at low force; then the loops are tight and the yarn carries the load. The two stages of the force curve are known (Ding 2024). Giving each stage its own Poisson's ratio weighted by work is our proposal. In our small samples the second value is not reliable in any finished pull, and we do not use it.
    Evidence: WRITEUP 2.5, 3.6; RESULTS_FINAL section 7.

12. **How long does one fabric take, and why no laboratory test?**
    About 5 to 60 minutes for the relaxation of 144 stitches and 2 to 3 hours for each pull; 576 stitches need 7 to 13 hours for the relaxation alone. It runs on a free computing service. The project was limited to software. The first useful laboratory test would be a strip of the reference jersey and rib, Ne 10, 22 courses and 16 wales per inch, pulled in both directions, with the yarn strength measured on the same yarn.
    Evidence: kaggle.json of the runs named above.
