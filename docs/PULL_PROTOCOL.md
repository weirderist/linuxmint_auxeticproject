# How a fabric is pulled and measured (protocol of 26 December 2026)

One protocol for every fabric and both directions. It was written before the runs that use it (`REPORT_NOTES.md`, 26 December, S15). Method: K; program: `scripts/yarn_model/stretch_test.py`, `scripts/tools/npr.py`.

1. **Start.** The relaxed piece with its curl and folds, as it lies. It is not flattened, not levelled and not stretched beforehand. Its width and length *before* the clamps are the reference for everything.
2. **Clamps.** One row of stitches at each end is held as it lies. It keeps its height and its place along the pull, and its stitches can slide freely sideways, so that the ends can open too (`--roller --level-stages 0 --grip 1`). The same clamps for every fabric.
3. **What clamping does.** The piece settles between the clamps before it is pulled. The change of width and length in this step is reported on its own.
4. **Pull.** Steps of 0.02 up to a strain of 0.1, then 0.05; along the wales to 1.0, along the courses to 2.0, or to the first yarn break. Each step runs until it is at rest, at most 1200 solver rounds.
5. **Width.** Row by row the distance between the outermost stitches, seen from above. Two values: the middle half of the free rows (away from the clamps) and the whole free piece (with the curl near the ends).
6. **First phase.** The change of width is reported from the first step on, with the strain up to which the piece is wider than at rest and the largest widening. No strain is left out.
7. **Ratio.** Minus the change of width caused by the pull, over the strain; both relative to the relaxed piece. It is given from a strain of 0.2 on, because below that a width error of 0.2 % already changes it by more than 0.01. Below 0.2 the change of width itself is the result.
8. **At rest or not.** Every value says whether its step came to rest. Values that did not are shown and marked and do not decide.
9. **Decision.** *Auxetic phase:* the whole free piece is at least 1 % wider in an unbroken run of three or more steps that begins at a strain of 0.12 or less, half of them at rest (criterion of 25 December). *Auxetic as a whole:* ratio below −0.03 at both reading strains (wales 0.5 and 1.0, courses 1.5 and 2.0), half of the steps at rest, and jersey of the same size above +0.03 in the same pull. The long Pattern 1 keeps its own rule (read at 0.25 and 0.5, with an unpulled copy).

**Known limits.** A real clamp has friction; these do not. The held row keeps its wavy shape along the pull. If the two held ends already overlap along the pull, the piece cannot be clamped as it lies; this is reported, and a piece relaxed with flat ends is no replacement under this protocol. The proof of the measurement on sheets with a known ratio: `tests/test_npr_known.py`.
