# The curl thesis: two phases in one pull

Proposal of K (20 December 2026; revised 21 December). The full first version is kept in `scripts/legacy/md/THESIS_2026-12-20.md`. The same proposal in report form: `docs/WRITEUP.md`, sections 2.5, 3.6 and 5.4.

## 1. The claim
1. **Scope.** Fabrics of knit and purl stitches only; no tuck and no miss stitches.
2. **A purl stitch is a knit stitch seen from the back** (Spencer, *Knitting Technology*, 3rd ed., pp. 43 and 76).
3. **Every loop curls.** In plain jersey all loops curl the same way, and the curl shows as a roll at the free edges. In a pattern of knit and purl stitches the curls alternate, and they show as folds in the whole fabric. The folds are the curl.
4. **A pull has two phases.** First the curl and the folds are removed at low force (*unfolding*). Then the loops are tight and the yarn carries the load (*after unfolding*).
5. **The hypothesis.** While its curl is removed, a fabric can open in both directions. The first phase can therefore be auxetic in every fabric, also in jersey and rib. For jersey the published strips speak against it: they narrow from the start (Singal et al. 2024; Tiritoğlu et al. 2021).

**Dropped on 21 December:** the statement that all patterns of one setting are the same fabric after unfolding. The yarn per loop differs between patterns (5.96 mm in garter to 7.39 mm in seed, `RESULTS_FINAL.md` section 4), and no common second phase was found.

**From curl to a negative ratio.** Opposite curls of knit and purl make folds; the folds must shorten the fabric along the courses and along the wales; a pull along one direction then opens both, and the fabric becomes wider (Liu et al. 2010, p. 862, who also find the effect stronger in the more closely folded fabric). Curl by itself is a shape at rest and not a Poisson's ratio. Jersey curls without folding and is the control.

## 2. The measure
Each phase receives its own Poisson's ratio, weighted by the work done:

ν̄ = (1/W) ∫ ν_t dW, with the momentary ratio ν_t = −dε_T / dε_L and dW = F dL.

- At constant force this is the usual ratio of the end strains.
- The boundary between the phases is the knee of the force-extension curve.
- The pull starts from the relaxed, curled piece, so that the first phase is included.
- The elements of the formula are standard. Their use for the two phases is the proposal of this project; no published source that weights the ratio by work was found.
- In a biaxial test both strains are imposed. The effect must then be read from the forces: one pair of sides is pulled, and the force on the held pair shows whether the fabric narrows (they pull back) or is auxetic (they go slack).

## 3. Comparison with published data
Singal et al. (2024, p. 17) discard the first run and stretch the fabric across the pull before the counted runs. Their values are therefore compared only with values after the curl is removed.

## 4. State of the evidence (24 December 2026: eight finished pulls; garter, seed and rib along the wales with 300 solver rounds)
- **Work-weighted ratio of the first phase: positive in all eight** (0.23 to 0.67; `RESULTS_FINAL.md` section 7). It is positive in the published curves as well (0.21 to 0.60). In this measure the hypothesis is not confirmed for the plain patterns.
- **At small strain the ratio is negative for a part of the first phase** in five of the eight pulls (2 to 18 steps before the knee; section 8); for rib, garter and seed along the courses it is positive throughout. For rib and garter along the wales the published fabric begins negative too. For jersey it is positive from the start in both directions, so there the sign of the model is wrong. For rib and seed along the courses the published fabric begins negative and the model does not.
- **The second phase cannot be used yet.** In six of the eight pulls the value is ill-conditioned. In the other two, jersey and garter along the wales, only one and three points lie in the force range of the paper.
- The zigzag patterns with a published auxetic response (Liu et al. 2010; Anas et al. 2022) have been pulled with the final model since 23 December; none of these pulls shows a clear auxetic result yet (`README.md`, Status).

## 5. Limits
- The curl of jersey lies at the free edges. Its share in the result falls when the piece becomes larger, so the piece size must be stated with every value.
- At very small strain a few edge stitches can decide the sign.
- That curl removal is auxetic in every fabric is a hypothesis of this project and not an established law.
