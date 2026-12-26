# The curl thesis: every knit and purl fabric has an auxetic phase

Proposal of K (20 December 2026; restored on 21 December; stated in its present form on 24 December). The full first version is kept in `scripts/legacy/md/THESIS_2026-12-20.md`. The same proposal in report form: `docs/WRITEUP.md`, sections 2.3, 2.5, 3.6 and 5.4.

## 1. The claim
**Every weft-knitted fabric of knit and purl stitches is auxetic while it unfolds, and the length of this phase says how auxetic it is.**

1. **Scope.** Fabrics of knit and purl stitches only; no tuck and no miss stitches.
2. **A purl stitch is a knit stitch seen from the back** (Spencer, *Knitting Technology*, 3rd ed., pp. 43 and 76).
3. **Every loop curls, and edge curl is a form of folding.** In plain jersey all loops curl the same way, and the curl shows as a roll at the free edges. In a pattern of knit and purl stitches the curls alternate, and they show as folds in the whole fabric.
4. **A pull has four steps.** The curl and the folds open at low force and the piece can become wider (the *auxetic phase*); it becomes narrower while the pull is still easy; the loops lock; then the yarn carries the load and the fabric is stiff. The first two steps together are the phase of *unfolding*, the last is the phase *after unfolding*.
5. **The length of the auxetic phase** is the strain up to which the piece is wider than at rest. It is long in folded patterns and short in plain ones. The largest widening is given beside it.
6. **Tests that remove the curl first leave this phase out.** The simulation starts from the curled piece and records width, force and work at every step, so it can show it.

**How folds make a fabric wider.** Opposite curls of knit and purl make folds; the folds must shorten the fabric along the courses and along the wales; a pull along one direction then opens both (Liu et al. 2010, p. 861; the effect is stronger in the more closely folded fabric, p. 862). A curl at rest has no Poisson's ratio, because a ratio needs a pull; the opening of the curl is the first auxetic phase.

**Dropped on 21 December:** the statement that all patterns of one setting are the same fabric after unfolding. The yarn per loop differs between patterns (5.96 mm in garter to 7.39 mm in seed, `RESULTS_FINAL.md` section 4), and no common second phase was found.

## 2. The measure
Each phase receives its own Poisson's ratio, weighted by the work done:

ν̄ = (1/W) ∫ ν_t dW, with the momentary ratio ν_t = −dε_T / dε_L and dW = F dL.

- At constant force this is the usual ratio of the end strains.
- The boundary between the phases is the knee of the force-extension curve.
- The pull starts from the relaxed, curled piece, so that the first phase is included.
- The elements of the formula are standard. Their use for the two phases is the proposal of this project; no published source that weights the ratio by work was found.
- In a biaxial test both strains are imposed. The effect must then be read from the forces: one pair of sides is pulled, and the force on the held pair shows whether the fabric narrows (they pull back) or is auxetic (they go slack).

## 3. Comparison with published data
Singal et al. (2024, p. 17) leave out a first full run and stretch the fabric across the pull between the runs. Their printed values are therefore compared only with values after the curl is removed. Their raw files hold five runs for each cotton sample (one has six), while the figures show four; so the first run in the files is the one that was left out, and it can be read.

## 4. State of the evidence (25 December 2026; numbers: `WRITEUP.md` 2.5 and 5.4, `REPORT_NOTES.md` 25 December 00:55)
**For the thesis**
- **Real folded fabrics** stay wider than at rest up to the end of their tests: Pattern 1 to a strain of 1.29, the Miura-ori to 2.97 (one pull each, by hand).
- **Real plain fabrics:** rib, garter and seed widen first in at least one direction. In four of the five cells that widen, the phase is longer in the run that was left out than in the later ones (garter along the wales 0.26 against 0.07). Pulling a fabric repeatedly shortens its auxetic phase in most cases.
- **Model:** by a criterion fixed in advance (mean width of the whole piece at least 1 % above rest; `WRITEUP.md` 5.4), **7 of 13 small fabrics widen first in at least one direction: all four plain ones (jersey, rib, garter, seed), a random fabric (+11.8 %) and two of the eight unseen fabrics (up to +12.7 %).**
- **The order of the steps** is the same in every finished pull of the plain patterns that widens: wider, narrower at low force, lock, stiff.

**Not shown**
- **"Every fabric".** Six of the eight unseen fabrics and the four folded ones do not pass the criterion in either direction, so 7 of 17 fabrics pass. The model jersey widens along the courses in both sizes (+6.1 % in 12 x 12, +6.0 % in 24 x 20 stitches), but along the wales only in the small piece. Real jersey does not widen, not even in the run that was left out; Tiritoğlu et al. (2021) measured +0.51. In the model garter, rib, seed and the random fabric narrow from the first step along the courses.
- **A negative ratio weighted by work.** The auxetic phase takes at most 7 % of the work to the first break, so the work-weighted ratio of the whole unfolding phase is positive in all eight pulls (0.23 to 0.67; `RESULTS_FINAL.md` section 7). The length shows the phase, this measure hides it.
- **That curl, creep and yarn moving between loops drive each other.** Creep is not in the model. Yarn does slide between loops, but not from stretched to compressed areas. Put in as a rule at three strengths, most of this shift slides back during the relaxation, the fold does not change in step with it, and neither Pattern 1 nor the Miura-ori widens by the rule (`WRITEUP.md` 5.2 and 5.3).
- **The second phase** cannot be used yet: in six of the eight pulls its value is ill-conditioned, in the other two it rests on one and three points in the force range of the paper.
- **The model shows the long phase of a folded fabric only weakly.** Liu's zigzag with full panels is wider than at rest from a strain of 0.7 to 5.2, every step settled, but by 4.6 % at most; its ratio is about one twentieth of the measured one and not larger than the scatter between runs. Jersey of 24 x 20 stitches, pulled in the same way, widens more (+16.2 % at 1.5), but only up to 2.4, so this pull shows no effect of the folds beyond the longer phase (`WRITEUP.md` 5.3).

**The size test (K, 26 December).** K proposed to compare the flat fabric, as it was built, with the relaxed yarn mesh: what is missing in length is stored in folds and curl and can be pulled out again. Measured for every saved piece (`docs/SIZE_TEST.csv`, `scripts/tools/size_test.py`); share of the flat size, courses x wales:

| Fabric | Total | of this, loops | of this, folds and curl |
|---|---|---|---|
| jersey 12 x 12 | 0.33 x 0.83 | 0.92 x 0.91 | 0.35 x 0.92 |
| garter | 0.93 x 0.56 | 1.12 x 0.63 | 0.83 x 0.89 |
| 1 x 1 rib | 0.62 x 0.99 | 0.67 x 1.05 | 0.92 x 0.94 |
| seed | 1.23 x 1.12 | 1.25 x 1.14 | 0.99 x 0.99 |
| random pattern | 0.62 x 0.72 | 0.98 x 0.79 | 0.63 x 0.90 |
| Pattern 1, 24 x 20 | 0.37 x 0.46 | 1.00 x 0.91 | 0.37 x 0.50 |
| Miura-ori, free ends | 0.23 x 0.79 | 1.01 x 0.93 | 0.23 x 0.86 |

- **Shown:** curl and folds store length in every one of these fabrics except seed, where it is only 1 %. In Pattern 1 almost all of the shrinking is folding, in both directions, so it has the most to give back both ways. In rib and garter most of the shrinking is a change of the loops.
- **More folding, more widening?** Rule fixed before looking: 32 pulls with free ends, one for each fabric and direction. The rank correlation between the width hidden in folds and the largest widening is +0.40 (p = 0.01), with the length of the auxetic phase +0.40 (p = 0.01). The rule asked for 0.5, so the link is **a weak trend and not shown**. It holds along the courses (+0.60, p = 0.01, 14 pulls) and not along the wales (-0.02, 18 pulls).
- **What the size test cannot do alone.** It shows that length is stored, not that a pull in one direction opens the folds in the other. The jersey pieces of 24 and 48 courses hide 71 to 72 % of their width in curl and still narrow from the first step along the wales. A stored width is needed for this kind of auxetic effect, but it is not enough.

**Wording that the evidence supports:** "Every curling or folding knit stores length in its curl and folds. While this length is pulled out, the fabric can become wider, and folded patterns that store length in both directions have the most to give." Not supported: "this proves that every fabric is auxetic".

## 5. Limits
- The curl of jersey lies at the free edges. Its share in the result falls when the piece becomes larger, so the piece size must be stated with every value.
- At very small strain a few edge stitches can decide the sign.
- The comparison of first and later runs was calculated after the thesis had been stated, with one sample for each cell; it cannot separate curl, other folds and friction.
- That every fabric has an auxetic phase is a proposal of this project and not an established law.
