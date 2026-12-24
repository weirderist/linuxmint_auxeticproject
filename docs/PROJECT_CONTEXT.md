# Project context: what is true now

**Read this first, in every session.** It holds the current truth and names what has been replaced. History: `docs/REPORT_NOTES.md`. Numbers: `docs/RESULTS_FINAL.md` (generated; it wins over this file). What is running: the STATE table in `CLAUDE.md`.

State: 24 December 2026, 22:00 IST (commit c761d38). All times are IST.

**Labels.** [K] = K decided or said it. [REAL] = measured on a fabric of this project. [PAPER] = published. [SIM] = result of a simulation. [CALC] = calculated from saved data. [INFER] = conclusion of a Claude session, not proven. RN = `docs/REPORT_NOTES.md`, by date and time.

**Rules for every session**
1. Before telling K that an idea is wrong, look it up here and in RN. General knowledge does not overrule a decision or a result listed here. Section 11 shows how often K's objection was the right one.
2. A [K] line changes only when K says so. An [INFER] line may be corrected with evidence.
3. If two records disagree, the later one counts if it clearly replaces the earlier. Otherwise add it to section 12 and ask K once, together with other questions.
4. Say "the model does not show it" when the model does not show it. That is not the same as "it is disproved".

---

## 1. The project in five lines
- Final-year project, textile technology, PSG Polytechnic: "Design and Development of Three-Dimensional Auxetic Knitted Fabrics". Owner: K.
- Phase 1 (finished): cotton fabrics of knit and purl stitches were really knitted. Two were filmed while pulled, and **both became wider**. [REAL]
- Phase 2 (finishing now): an open simulator that builds every yarn, lets the fabric relax and pulls it until the first yarn breaks.
- Software only since 3 Dec; no fabric can be knitted now. [K 3 Dec, 24 Dec 08:31]
- Code lock 30 Dec 18:00 (set by Claude), work stops 31 Dec 18:00, final day 1 Jan 2027. [K 23 Dec 06:30]

## 2. What K wants
- **Goal** [K 16 Dec]: for any stitch matrix, yarn count, twist, courses and wales per inch, give (1) the relaxed yarn mesh, (2) yarn-length-change colours, (3) strain colours, (4) strain and Poisson's ratio graphs from zero force to the first yarn break, (5) the force at break. Biaxial results as well. [K 20 Dec, 23 Dec]
- **The thesis of section 3 is vital to the report.** [K 24 Dec 21:37]
- **Main aim** [K 24 Dec 08:28]: predict a fabric correctly when ALL its settings are known. Papers do not give all settings, so they are hints. Coming near Singal is enough, and only through sourced physics (`docs/KNOWN_FABRIC.md`).
- **The sign is the test** [K 23 Dec 20:08]: plain jersey must read positive (PPR), a real auxetic fabric negative (NPR). Section 3.6 shows how this fits the thesis.
- **No tuning** to hit a benchmark. The twist rules (strength, stiffness, diameter, packing) stay in every run. [K 24 Dec 08:28]
- "Unseeded" = no data of one specific fabric taken from a paper. The shell guide IS part of the method. [K 16 Dec]
- **Failures** [K 24 Dec 17:58]: do not lie, do not stop because something failed, try the next step. State limits briefly.
- **Work style** [K]: solo, autonomous, few questions, short plain answers, mesh pictures from six angles, results before solver speed, md files only (K writes the final document).

## 3. K's thesis

### 3.1 In K's words
> "every weft knitted fabric made of knits and purls are auxetic, and the extent of auxeticity depends on how long the auxetic phase is. this is a very important idea, that is vital to the project report. curling, creep and loop length migrations are driven by each other and also are the three properties which govern folding and npr. so even edge curling - is considered a form of folding and thus is npr. meaning every real life result which removes this initial edge curl from readings, because it doesnt know how to measure it, is slightly wrong, and our simulation is the perfect way to measure it all." [K 24 Dec 21:37]

**The mechanism** [K 24 Dec 21:40], in K's order: (1) easy unfolding, little work; (2) the loops slide back and lock; (3) hard to pull, the curve steepens, positive ratio. K adds: "so even rib, has a slight initial npr phase" [21:40]. Numbers in 3.5. K agreed the same evening that the ratio turns positive before the lock.

It is a proposal of this project, not an established law. It continues K's decisions of 19 to 21 December (3.7).

### 3.2 Words used
| Word | Meaning here |
|---|---|
| **Auxetic phase** | from the resting, curled piece up to the strain at which it is no longer wider than at rest |
| **Length of the phase** | that strain. K's measure of "how auxetic" |
| **Depth** | how much wider the piece gets, or how negative the ratio is. Give it beside the length: Pattern 1 widens more strongly than the Miura-ori, but the Miura-ori does it for longer |
| **Unfolding / after unfolding** | the two phases of a pull: curl and folds open at low force, then the yarn carries the load |
| **Lock** | the knee of the force curve: the loops are drawn tight and the force starts to rise steeply |
| **Work done** | force times distance, the area under the force curve. Work *per distance* is the force itself, so "the work gets steep" and "the force gets steep" are the same point. Recorded by K on 19 Dec 21:18 and 21 Dec 06:52, built in on 21 Dec (RN 08:30) |
| **Creep (K)** | the slow settling of loops and fibres after knitting and under a steady load; it lets a fold set |
| "Friction creep", "energy creeps" (notes) | a fault of the solver's contact law, and slow convergence. **Not K's creep** |
| **Loop-length migration** | yarn sliding from one loop into the next |

### 3.3 Each part and its evidence
| Part of the thesis | For | Against, or open |
|---|---|---|
| **a. Edge curl is a form of folding** | A purl is a knit stitch seen from the back (Spencer, pp. 43, 76). Every loop curls; equal curls roll the edge, opposite curls fold the interior (Niu et al. 2025, pp. 1 to 3). Knitted NPR comes from the curling of face and back stitches (Luan et al. 2023, p. 275). | A roll sits at the free edge, so its share shrinks in a larger piece; a fold runs through the whole cloth. Always state the piece size. |
| **b. Curl and folds cause the widening** | [SIM] One endless stitch without edges, folds or friction narrows from the first step in jersey, garter, rib and seed. So the loops alone never widen; what widens is curl and folds (deep check P5). | The same result says that the loop network itself is not auxetic. |
| **c. Every fabric of knit and purl is auxetic** | [PAPER] Three of Singal's four plain cotton fabrics (rib, garter, seed) widen at first in at least one direction. [SIM] Jersey, garter, rib and a random fabric do too. [REAL] Pattern 1 and Miura-ori do. | [PAPER] Singal's jersey does not widen in any recorded run. Tiritoğlu et al. 2021: jersey +0.51, positive from 1 to 20 %. [SIM] Garter, rib and seed never widen along the courses, seed along the wales by 0.2 % only. **"Every fabric, in every direction" is not shown.** |
| **d. The length of the phase is the measure** | It sorts the real fabrics sensibly: zigzags and blocks long, plain fabrics short, jersey zero (3.4). It needs no force and no weighting. | It moves with the way the width is read, so name the measure. |
| **e. Curling, creep and migration drive each other and govern folding** | [REAL] Yarn seemed to move to the fold lines; one metre of Pattern 1 wound under tension lost its folds for good, so setting matters. [SIM] Yarn does slide between loops. | Curling is well supported. The coupling is **not shown**: inner loops change by only 0.2 to 3 % in the model; tested against stretch and folds on 24 Dec, yarn does not go from stretched to compressed areas there (see below); and K's creep is not in the model at all (no time, option off). |
| **f. Tests that remove the first curl are slightly wrong** | Singal runs each sample once and discards it, then stretches it across between runs (Supp. p. 17). Mahadevan et al. 2026 hold the fabric between plates (p. 5). Tiritoğlu et al. say curling disturbs the test (p. 205). **[CALC] His raw data support K: see 3.4.** [SIM] Taking the curl out of our jersey changed its curve so much that the error against Singal fell from 0.451 to 0.050 (rule written before the run, RN 20 Dec 23:05). | They answer another question: the fabric after it has been worked. Better wording: "they leave out the first phase". |
| **g. The simulation is the way to measure it** | It starts from the curled piece and records width, force and work at every step. No test in our sources does this. | It is not "perfect" yet: a 12-stitch jersey rolls up completely, real rib widens more than the model rib, and no pulled fold has passed the sign rule so far (section 6). |

**Test of the yarn flow** [CALC 24 Dec 21:50; rule written before looking]. Question: does yarn go from stretched to compressed areas of the fabric? K's flow needs a correlation of −0.30 or lower in both fabrics.

| Relaxed model fold, inner loops | Change per loop (median) | Correlation with stretch, sheet model | ... with stretch, yarn mesh | ... with bending |
|---|---|---|---|---|
| Pattern 1 | 0.8 % | +0.15 | +0.17 | −0.31 |
| Miura-ori | 1.7 % | **+0.54** | **+0.62** | −0.18 |
| jersey / rib, for comparison | 2.7 / 0.3 % | no real strain in the sheet | +0.60 / +0.35 | −0.48 / +0.13 |

- **By the rule: not shown.** The Miura-ori shows the opposite clearly: stretched areas hold more yarn (+2.4 %), compressed ones less (−1.1 %). Pattern 1 shows no clear link.
- The yarn-mesh column leans against K by itself, because a loop with more yarn takes more room. The sheet column has no such bias.
- Link to folding: not shown either. In Pattern 1 the bent loops hold slightly *less* yarn; in the Miura-ori the link is weak.
- The measuring error is small (0.1 %). But rib, garter and seed folded twice, with a repaired guide, gave different maps (correlation −0.03 to 0.24), so single loops should not be read. The two repeats inside Pattern 1 agree better (0.58).
- This speaks about the model at an assumed density and without creep. It says nothing final about real cloth, where no loop length was ever measured.

### 3.4 Length of the auxetic phase
**Real fabrics**

| Fabric, direction | Wider or negative until strain | Ratio |
|---|---|---|
| Miura-ori, courses [REAL] | 2.97, end of the test | −0.08 to −0.13 |
| Liu's zigzag, wool, courses [PAPER] | 2.67, end of the test | −0.50 to −0.25 |
| Hu's blocks, wool, courses [PAPER] | about 2.2 | −0.13 at most |
| Pattern 1, wales [REAL] | 1.29, end of the test | −0.33 to −0.23 |
| Anas's zigzag, cotton, courses [PAPER] | 0.3 to 0.4 | −0.20 at 0.1 |

**Singal's plain cotton fabrics, from his raw files** [CALC 24 Dec, new]

| Direction | First recorded run | Mean of the later runs |
|---|---|---|
| rib, wales | 0.32 (+3.7 %) | 0.20 |
| rib, courses | 0.30 (+1.1 %) | 0.38 |
| garter, wales | 0.26 (+1.7 %) | 0.07 |
| seed, courses | 0.15 (+1.8 %) | 0.08 |
| garter, courses | 0.08 (+1.0 %) | 0.01 |
| seed, wales; jersey, both | 0 | 0 to 0.01 |

- In four of the five cells that widen, the phase is **longer in the first run** and shrinks when the fabric is pulled again. This is the best real evidence for part f. Rib along the courses goes the other way.
- Limits: found after the fact, one sample per cell. The cause can be curl, other folds or friction history; the data cannot separate them.
- The first recorded run is probably his first *counted* run, because his printed ratios fit better with it included (7 of 8 cells). The truly first pull was never published. Our `singal_benchmarks.py` leaves this run out as "discarded"; that is an assumption.

**Model, 12 x 12 stitches, first pull from the curled piece** [CALC]

| Pull | Until strain (waist / outline / inner marks) | Largest widening at the waist |
|---|---|---|
| jersey, courses, ends held flat | 1.12 / 0.87 / 0.87 | +35 % |
| garter, wales, ends held flat | 0.79 / 0.92 / 0.26 | +7 % |
| jersey, wales, free ends | 0.25 / 0.25 / 0.46 | +5 % |
| random, wales, ends held flat | 0.25 / 0.46 / 0.09 | +4 % |
| rib, wales | 0.22 / 0.17 / 0.32 | +1.5 % |
| seed, wales | 0 / 0.31 / 0.08 | +0.2 % |
| jersey, wales, ends held flat | 0 / 0 / 0.09 | 0 |
| garter, rib, seed, random, courses | 0 | 0 |

- "Wider" = more than 0.2 % above the width at rest. Many steps along the wales had not settled.
- The phase uses little work: 12 % of the work to the break in jersey courses, under 5 % elsewhere. That is why the **work-weighted ratio of the first phase is positive in all eight pulls** (0.23 to 0.67). Weighting by force hides exactly the part the thesis is about, so report the length beside it.
- **Rib, checked for K:** along the wales it widens in the model, from the fully relaxed piece, all early steps settled (+1.5 % at the waist, up to +2.5 % at the inner marks; with flat ends +6.5 %). Along the courses the model rib narrows from the first step (−0.3 %, −0.5 %, −0.6 %, all settled). Real rib widens **both** ways (+1.1 to +2.3 % along the courses, against 0.5 % noise or less in his jersey), so K is right about real rib and the model misses its courses.
- Nothing is cut off here: these values count from the relaxed piece, not from 1 % of the force limit. But the first step along the courses is already 6 to 7 % long, so a shorter widening could be missed.
- A free 12-stitch jersey is one roll with no flat middle. Real cotton jersey rolls in 7 to 15 cm from a cut side (Ucar 2000), so a real piece this small would do the same.

### 3.5 Unfolding, lock and change of sign
| Fabric, direction | Starts to narrow at strain | Lock at strain | Work done before the lock |
|---|---|---|---|
| [SIM] jersey, courses, flat ends | 0.69 | 1.31 | 19 % |
| [SIM] jersey, wales | 0.10 | 0.76 | 21 % |
| [SIM] garter, courses / wales | 0 / 0.49 | 1.57 / 1.28 | 24 % / 21 % |
| [SIM] rib, courses / wales | 0 / 0.07 | 3.78 / 1.02 | 54 % / 15 % |
| [SIM] seed, courses / wales | 0 / 0.03 | 1.59 / 0.82 | 36 % / 23 % |
| [PAPER, CALC] rib, courses / wales | 0.19 / 0.11 | 1.55 / 0.38 | 33 % / 24 % |
| [PAPER, CALC] garter, courses / wales | 0.03 / 0.14 | 0.46 / 0.58 | 32 % / 31 % |
| [PAPER, CALC] seed, courses / wales | 0.07 / 0 | 0.47 / 0.43 | 31 % / 28 % |
| [PAPER, CALC] jersey, courses / wales | 0 / 0 | 0.48 / 0.14 | 48 % / 35 % |

- Model: share of the work to the first yarn break (rib along the courses broke at a low force, hence 54 %). Singal: first recorded run, share of the work to 30 N, so the two columns cannot be compared.
- **Easy, then lock, then hard: confirmed.** In the model 75 to 93 % of the stretch comes before the lock, for 14 to 54 % of the work.
- **The sign does not change at the lock but well before it**, in every pull, real and simulated. The piece widens, then narrows while the pull is still easy, then locks. At the lock the model piece is already 16 to 76 % narrower than at rest, Singal's 1 to 28 %.
- So the supported order has four steps: **widening (auxetic) → easy narrowing → lock → stiff.** Write "before the lock", not "immediately at the lock".
- For Pattern 1 and the Miura-ori no force was recorded, so their lock is unknown.
- Not tested: that the loops slide *back* to their length before relaxation. An earlier remark of K on a "very slight widening which we disregard" was not found in the saved messages.

### 3.6 How to report it
- For every fabric and direction: "wider than at rest up to strain X, by Y %, using Z % of the work", with piece size and width measure. Jersey is included.
- Thesis and sign test fit together: the thesis is about the **first phase**; the sign test reads at strains 0.5 and 1.0 (1.5 and 2.0 along the courses) and asks whether a fabric stays wider than a jersey control. K, 19 Dec 20:30: jersey is positive overall "but fluctuates between positive and negative".
- Supported wording: "Curl and folds open before the yarn is loaded, and while they open a knitted piece can become wider. The length of this phase differs between fabrics, and usual test procedures shorten it or leave it out." **Not supported yet:** "all knitted fabrics are auxetic".
- Biaxial pulls start from the flat piece, because clips tore the rolled one. They contain no curl phase and say nothing about the thesis.

### 3.7 How the thesis came about
| When | What |
|---|---|
| 21 Jul to 23 Aug | K links curl to auxetic structure (21 Jul), gives a mechanism (30 Jul: curl acts in two directions, four-sided blocks let both work), and names "curling conflict" as the cause of folding (23 Aug). No test that isolates curl was found |
| 10 Sep | K calls "proven": the **TM axis**, and that coarser yarn returns better after stretching. Not curl |
| 20 Nov | K: loop size, creep and structure change each other in "a constantly chained changing thing". Closest to today's thesis. Other orders of cause and effect (Aug, 19 and 24 Nov) are replaced |
| 9 Dec, 13 Dec | K: curl belongs to the edges; auxetic "where the TM axis is present" |
| 19 Dec 21:18 | K: two phases, unfolding and after; "this is why even single jerseys have a initial npr" |
| 20 Dec 09:05 | K: in a biaxial test, read NPR from the forces, not the strains. Adopted |
| 20 Dec 11:06, 11:55 | K: all curling fabrics are NPR while they curl; "take this claim as proven by me" |
| 20 Dec 19:18 | shelved, because patterns use up to about 46 % more yarn per stitch |
| 20 Dec 21:20 | K: the late narrowing of our jersey is edge curl. Tested and **supported** |
| **21 Dec 06:40** | restored: "only the all fabrics are equal breaking phase is removed". **Dropped for good: all patterns are the same fabric after the lock** |
| 21 Dec 06:49 | K: "curl isn't just edge curl ... so even rib curls". Fits: laying rib and seed flat made their curves worse |
| 24 Dec evening | Claude told K that jersey's curl is not NPR because Singal's jersey narrows. **That argument was wrong**: his counted runs come after a reset |
| **24 Dec 21:37, 21:40** | K states the thesis and the mechanism of 3.1. This is the version that counts |

## 4. K's other idea: TM axes
- **TM axis** (Transfer Medium axis) = a wale or course dominated by one stitch type. K found them on the real samples: folds run along them. The limit of 75 % is a choice of the project.
- K's picture [K 16 Dec]: control, not contrast. Bands of two or more equal lines dominate and draw yarn from their surroundings, like a government that takes taxes. In jersey every line has power, so it rolls; in 1 x 1 rib the powers balance.
- [REAL] Batch B: wale axes fold sharpest, course axes bluntly, diagonal axes weakest. The report itself says that TM axes are a classification and not proven to cause auxeticity.
- [SIM, shells] The direction with the purer lines shrinks (right for 87 % of unseen shells, guessing 72 %). Knit wales are crests, purl wales troughs; **for courses it is reversed**.
- [SIM, yarn] Predictions written beforehand held for the place of the folds in the random pattern and in Liu's zigzag. Anas's zigzag folds without any TM line, so the rule misses diagonal bands.
- K's first wording [6, 7 Aug]: yarn length moves along each course to the same wale, which becomes the highest or lowest line. Best real support: Batch B Sample 5, without the paired axes, folded only mildly (by eye).
- **Second route** [K 7 Aug]: without TM axes "there is only shrinkage and no lift", and a fabric can still be auxetic. So folding upwards is not the only route in K's theory. Nothing in the project has tested it.
- **Which way yarn moves.** K [23 Nov]: from stretched areas *of the fabric* to compressed ones. Program: the optional slip rule moves yarn towards the stretch *of yarn* with the higher tension. These are two different tensions, so this is not yet a contradiction. K's own rule is also in the program: the guide can shorten loops where the sheet is stretched and lengthen them where it is compressed (`shell_fold --gain`, sign −1, strength UNSOURCED). Both rules are **off** in the final folds; there, yarn slides wherever the forces take it. The comparison is in 3.3: K's direction does not appear in the model.
- **Not shown:** that yarn moves into the axes. Never use TM axes as an input; only observe them. Status: open, not failed. [K 16 Dec 11:25]

## 5. The real fabrics [REAL]
| Fabric | Repeat | Pulled along | Ratio (marks inside the fabric) | Ratio (outline) |
|---|---|---|---|---|
| **Pattern 1** | 12 courses x 20 wales: blocks of 6 x 10, shifted by 2 wales | wales | −0.33 / −0.31 / −0.28 / −0.23 at strain 0.25 / 0.5 / 1.0 / 1.29 | −0.28 / −0.24 / −0.23 up to 1.0 |
| **Miura-ori** | 20 x 20: bands 10 wales wide, 1 wale per course, turning every 10 courses | courses | −0.08 / −0.13 / −0.13 / −0.10 at 0.5 / 1.0 / 2.0 / 2.97 | −0.06 / −0.06 / −0.10 up to 2.0 |

- One pull each, by hand, no force measured. Use the sign and the length of the phase, not the size of the ratio.
- Yarn: three parallel ends of 30s cotton, together about Ne 10, not twisted together. [K 24 Dec 08:11] The model uses one single Ne 10 yarn, up to three times stiffer in bending.
- Machine: Longxing LXU 093, 14 gauge. The fabric was held by hand; the take-down roller destroys the folds.
- The clamped ends were pressed but still folded: 1.3 to 1.4 times as wide as the middle in the first frame.
- **Never measured: courses and wales per inch, loop length, weight, thickness.** 22 x 16 per inch and Ne 12 are settings K chose on 20 Nov; the loop length of 3.2 mm was withdrawn by K on 26 Aug.
- The direction of both pulls is settled from the videos (table above), although K's memory differs. Pattern 1 was never pulled along the courses; Hu et al. 2011 found their version of it auxetic only that way.
- Batch B: eleven more samples, judged by eye only. Count changed weight and recovery, not fold height; the size of the repeat sets the height. Sample 9 lost its folds.
- **Withdrawn:** Pattern 1 at −0.4 to −0.7 and −0.44 (a width point lay on the table). The matrix `campaigns/pattern1_matrix.txt` (20 x 16) was never knitted.

## 6. Simulation results [SIM]
**Works**
- Jersey, garter, rib, seed, a random pattern and the zigzags come to rest with their loops intact. All five outputs exist.
- **Pattern 1 folds like the real fabric with nothing fitted:** 0.36 x 0.54 of jersey's stitch size, real 0.31 x 0.54 (±15 %). The best single result. The real size comes from the 6-inch clamps in the video, not from a stitch count; the model size rests on the *chosen* 22 x 16. Say "at an assumed density". The Miura-ori fits in height (0.68 to 0.72, real 0.69).
- Seven of eight unseen random fabrics pass all five rules. This shows complete answers, not correct numbers.
- A second, separately written program confirms energy and forces. The strength of the curl is right within a factor of two (Amanatides et al. 2022).

**Moderate or weak**
- Poisson's ratio against Singal: 5 of 8 within ±0.15, error (RMS) 0.18. One constant number does as well (5 of 8, 0.14). The score moves with the point where strain starts to count. The jersey match along the wales is a coincidence. His yarn is 6.7 times as heavy as ours.
- Stitch area over jersey: rib right (0.52, his 0.55); garter (0.80, 0.55) and seed (1.03, 0.79) too large.
- Force at break: the strength test fixed beforehand is not passed. Most breaks lie at or near a clamp; forces along the wales still fall when the solver runs longer.

**Auxetic sign by the written rule: no simulated fabric so far**
- Endless repeats: jersey and two narrow zigzags right, no auxetic knit right (RN 24 Dec 19:50).
- Miura-ori from flat ends: ratio 0.00, no sign.
- Liu's zigzag: +0.04, but with 6 x 6 panels. Liu measured −0.50 on 12 x 12, −0.20 on 12 x 6, −0.02 on 6 x 12, and never 6 x 6. **Not a failed copy of his −0.50.**
- Anas's zigzag: no fair test; our fabric has one seventh of the real weight.
- **Pattern 1: no result yet.** Earlier pulls were refused because our clamp step pushed the ends together.

**Biaxial** (one pair of sides pulled, the other held; force on the held sides over force on the pulled sides)
- jersey 0.39, rib 0.25, garter 0.23, seed 0.19, random 0.15: all positive. Its core is K's idea of 20 Dec 09:05.
- Differs from K's order of 20 Dec 19:28 (NPR x, y and area): area needs the two pulls to add up, and they do not (RN 23 Dec 08:20).
- The flat start takes the folds out, so this test cannot show NPR of a folding fabric.

## 7. Why the folds do not widen the model yet
| Reason | Evidence | Certainty |
|---|---|---|
| Loops narrow while folds open. A fabric widens only if its folds open **faster** | zigzag pull: folds +15 %, loops −17 %, width −4 % | measured in the model |
| The pull opens one set of folds; in real auxetic knits both open together | split of the endless pulls, RN 24 Dec 19:50 | measured in the model |
| Diagonal borders between knit and purl hardly drive a fold | drive 0.3 for zigzags, 0.91 for Pattern 1; Knittel et al. 2015 measured the same weakness | well supported |
| Folds open at almost no force, so small errors decide the sign | toe of all curves | measured |
| Small pieces: one repeat, half panels, edges everywhere | K 24 Dec: larger Miura folds. Full panels are running | being tested |

**Tried and rejected; do not repeat:** oriented or unequal curvature, soft borders, thicker sheet, more shell iterations, seeded Miura starts (stable, but higher in energy than the pleats, with and without friction), GPU solver for the last stage, a learned surrogate, force probes for the biaxial test, clips on a rolled piece, Colab.

## 8. The model as frozen
Pipeline: stitch matrix → yarn mesh (unit cells of Wadekar et al. 2020) → thin shell (Niu et al. 2025) shows the fold → yarn follows, then relaxes freely → pull to the first yarn break. Default: one ring-spun cotton yarn, Ne 10, 10.1 turns per inch, 22 courses and 16 wales per inch. All values and sources: `docs/PARAMETER_TABLE.md`.

| Choice | Now | Was, and why it changed |
|---|---|---|
| Friction | 0.5 nominal, about 0.35 acts | 0.49, then 0.2 on 21 Dec; that run lost its loops, but it also had open edges [K back to 0.5] |
| Yarn strength | 13.0 cN/tex [K 22 Dec] | 13.5; now the minimum of IS 834 |
| Breaking strain | 6.25 % [K 21 Dec] | 7 % |
| Bending stiffness | 0.0100 N mm², about 1.6 % of a solid rod | solid rod: loops opened at the edges |
| Fabric edges | first and last course closed by real yarn; sides cut | open ends came undone; side turns broke first |
| Rest shape of the yarn | straight | a remembered loop shape stopped the curl |
| Start of a pull | curled piece [K 21 Dec] | flat start for a few hours on 21 Dec |
| Pieces | cut pieces only [K 10 Dec] | endless repeats allowed for the sign test alone [K 24 Dec 05:43] |
| Where it runs | Kaggle only, never the laptop [K 14 Dec] | home server, retired in December |

- Physics is frozen. The last physics run is "pack 22" (pieces worked as in a laboratory); it adds a column and changes no default.
- Not in the model: unloading, creep, yarn torque, weight, more than one yarn end.

## 9. Still coming
| Result | Time limit |
|---|---|
| Singal's own four fabrics with his yarn, then his pulls | folds 24 Dec 22:17 |
| Last physics run, test pulls | 25 Dec 06:50 |
| Pattern 1 twice as wide; Miura-ori with free ends | 25 Dec 07:34 |
| Pattern 1 and jersey with ends locked flat; jersey for the force at break | 25 Dec about 09:15 |
| **Pattern 1 and jersey with free, folded ends (main test of the sign)** | 25 Dec 09:26 |
| Liu's zigzag with full 12 x 12 panels: fold, then one pull | about 26 Dec |

- Cut-off runs are continued. The judging rules were written before the runs and stay as they are.
- Written before the result: only about 3 mm lie free between the clamps in the main test, so a value near zero says little about the real fabric.
- **If nothing widens:** the real fabrics carry the auxetic claim, and the simulation carries the folding and the first phase. The report says that the model did not reproduce the lasting widening.

## 10. Withdrawn; do not quote
| Result | Why |
|---|---|
| −0.48 (14 Dec) and other early zigzag values | coarse yarn, wrong wales per inch |
| Every Anas comparison before 19 Dec | pattern turned by 90 degrees (found by K); later ones: one seventh of the real weight |
| "shell1" campaign | faulty bending term. "shell2" (1,309 shells) is valid, but no sheet fully settled |
| Runs with friction 0.2; course pulls before 22 Dec | loops lost; ends came undone |
| First break of 3.8 N in jersey | broke in a side turn, not in the fabric |
| Garter along the wales 0.335 | free length measured wrongly; now 0.271 |
| Biaxial ratios from strains or probes | both strains are imposed; probes failed their check |
| Yarn-movement map before 11 Dec; "yarn migrates inside the fabric" | crossings matched wrongly; most movement is at the edges |

## 11. When K's objection was right
| K said | Outcome |
|---|---|
| 28 Nov: the folds of shell1 look wrong | faulty bending term |
| 18 Dec: 20 N at break is far too low | force per cm of width and peak force added |
| 18 Dec: the selvedges look wrong and hold the fabric | removed; first break 3.8 → 79.8 N |
| 19 Dec: Anas is turned by 90 degrees | true |
| 20 Dec: read biaxial NPR from the forces | adopted |
| 20 Dec: edge curl causes the late narrowing | supported by a test |
| 21 Dec: back to friction 0.5 | loops held again |
| 24 Dec: use larger Miura folds | our Liu piece had half the panels |

## 12. Open points
**Nothing here blocks the work.**

**Settled by using the later record**
| Older statement | Current truth |
|---|---|
| Curl of jersey is "no Poisson's ratio" (`THESIS.md` 1, `WRITEUP.md` 2.3, 24 Dec 18:10) | K's thesis: edge curl counts as folding and as NPR |
| Final biaxial = NPR x, y and area by force probes (`CLAUDE.md`, goal) | side ratios from strip pulls since 23 Dec |
| Liu: +0.04 against −0.50 (`CLAUDE.md`, STATE) | not comparable, different panel size |
| Deadlines 23, 25 and 27 Dec | 31 Dec, final day 1 Jan |
| 22 x 16 per inch and Ne 12 are "K's own measurement" (notes of November, `shell_policy.json`, study volumes) | chosen settings, never measured |
| Knit is green (K's report draft) | knit is **red**, purl is green, in the program and all new pictures |

**To correct by the main session**
- `README.md`, `WRITEUP.md` 5.2 and `JUDGE_QUESTIONS.md`: beside the fold of Pattern 1, say that the density of the model is assumed. No place there calls 22 x 16 measured.
- One sentence in the report on yarn migration between loops: the HoD asked for it (10 Aug), and only the model has numbers.
- `THESIS.md` 1 and 4, `WRITEUP.md` 2.3, 2.5, 3.6 and 5.4, `JUDGE_QUESTIONS.md` 2: bring in the thesis of 3.1 and the table of 3.4; drop Singal's jersey as an argument against the curl phase.
- K's report draft, 11.4 ("not confirmed") and 13.6 ("given up"): only the idea of equal fabrics was given up.
- `singal_benchmarks.py`: say that leaving out the first recorded run is an assumption.
- Liu's sentence on folds opening in both directions is on p. 861, not 862.

**Only K can do**
- Back up `D:\auxetic_project\webui\results`. The run files are not in GitHub, and no other copy is on record.
- Courses and wales per inch of the two samples, if the fabrics are at hand.
- Choose a licence; add names and supervisor.
- Correct the Word report from the two "Draft check 2026-12-24" files; copy the final tables once, on 31 Dec.
- Tell the guide that the Pattern 1 values of the mini project report are too large.
- Check that the old Telegram bot token was revoked; only its removal from `.env` is on record.

## 13. Where things are
| What | Where |
|---|---|
| Rules, running jobs, commands | `CLAUDE.md`; day plan `docs/PLAN_7DAY.md` |
| Every finding, dated | `docs/REPORT_NOTES.md` (very long: search it) |
| Final numbers | `docs/RESULTS_FINAL.md` |
| Every run and its verdict | `docs/run_verdicts.csv` (the last matching row counts), `docs/RUN_INVENTORY.md` |
| Text for the report | `docs/WRITEUP.md`, `docs/JUDGE_QUESTIONS.md`, `docs/THESIS.md` |
| Check of physics, code and sources, 23 to 24 Dec | `deep_check/SUMMARY.md` |
| Digest of the claude.ai chats, June to December, with report rules of the HoD and invented claims to avoid | project library: `knowledge/claude/older_chats_context.md` |
| Suggestions of the independent model ("ghost") | `D:\suggestions` |
| Sources | `SOURCES.md`; PDFs in `...\Project\Sources\Auxetic Work` |
| K's report draft, video tracking, notes from chats | `...\College stuff\Sources and stuff\Project\claude`; read, never edit the Word file |
| First full version of the thesis | `scripts/legacy/md/THESIS_2026-12-20.md` (its "SHELVED" header is outdated) |

## 14. How the project got here
| Period | Main steps |
|---|---|
| to October 2026 | Batch A and B knitted, TM axes found; first loop drawings and solvers |
| November | shell model gives the first real folds (13 Nov); 1,309 shells on Kaggle by early December |
| 3 to 15 Dec | software only; yarn physics sourced; curl and edges fixed; pull test built; early NPR results withdrawn |
| 16 to 18 Dec | goal fixed; new solver brings pieces to rest |
| 19 to 21 Dec | biaxial test; curl thesis made, shelved, restored |
| 22 to 23 Dec | closed edges, strength 13.0, all final pulls repeated; biaxial strip pulls; unseen fabrics |
| 24 Dec | closing phase; real charts of Pattern 1 and Miura-ori simulated; sign tests; K states the thesis |

## 15. How this file was made
- Read in full: `REPORT_NOTES.md`, K's messages of 25 Nov to 24 Dec, the mini project report. Read in large part: the main report draft, `WRITEUP.md`, old handovers and work logs, the deep check, the ghost's suggestions, `docs/research`. Long lines were cut in many of these. Only searched or sampled: `SOURCES.md`, the study books, the run files, the code.
- New calculations of 24 Dec: the tables marked [CALC] in 3.4 and the table of 3.5 (knee = `two_phase.knee`, `two_phase_uniaxial.csv`). Singal: public raw files in `deep_check/papers/downloads/singal_raw`, width between his two side pins, strain between the clamps. Model: `nu_protocols.csv` of each run, up to the first yarn break.
- The older claude.ai chats were read by another thread; this file uses its digest, not the chats. Never seen: K's four pages of handwritten theory notes of 6 August.
- **Upkeep:** each session updates the changed lines at its end (replace, do not append), sets the date at the top and keeps the file under 370 lines.
