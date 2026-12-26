# Marks in the results section of the web page

The page shows values only. This file says what each mark beside a value means, and holds the limits that the page listed under "How far to trust this" until 26 December 2026. The marks are set by `renderResults` in `webui/index.html` from the checks of `_trust` in `webui/main.py`. Sections refer to `docs/WRITEUP.md`.

## Marks

| Mark | Meaning | More |
|---|---|---|
| not settled | More than half of the steps before the break stopped at the limit of the solver before the yarn came to rest. The force may be too high, and the pull does not decide whether the fabric is auxetic. | 8, item 9 |
| partly settled | Some steps, at most half, stopped in this way. The force may be too high. | 8, item 9 |
| start not settled | The fabric had not come to rest in the clamps before the pull began. | 8, item 9 |
| lower bound | The yarn broke at or beside a clamp, or the overstretched piece of yarn reached into it. The fabric is at least this strong. | 8, item 3 |
| clamp break | The yarn broke in the clamp. A strip test discards such a result; it is not a fabric strength. | 8, item 3 |
| edge yarn | The yarn that closes the edge of the piece broke before any loop of the fabric. The fabric itself holds more. | 8, item 4 |
| clamps uneven | The two clamps pulled with unequal force in some steps. The value after ± is half their difference at the last step before the break. | |
| unravelled | At the first break fewer than 95 % of the stitches were still looped, or loops ran at the cut sides. | |
| ends held flat | The fabric curls so much that the clamps would overlap. It was relaxed again with its ends held flat, and that piece was pulled. | 3.5 |
| chance match | Jersey along the wales: the small piece starts the pull rolled up, the measured one lay nearly flat. The agreement is no evidence for the model. | 8, item 1 |
| few points | Fewer than two steps of the phase after unfolding lie in the force range of the reference test. The value is not comparable with it. | 8, item 7 |
| not reliable | The phase after unfolding is too short to give a ratio, or it was read along the wales, where these small pieces have few steps and little strain in it. In the Biaxial Test: fewer than half of the extensions can be used. | 8, items 7 and 8 |
| clamps overlap | The pull was not possible on the curled piece. | |
| not usable | The pull was computed, but judged not usable (`docs/run_verdicts.csv`). | |
| not validated | No published cotton measurement of this pattern is held. The Poisson's ratio and the force are predictions. | |
| untested setting | Yarn count, CPI or WPI differ by more than 10 % (UNSOURCED limit) from the settings of the checked runs: Ne 10, 22 CPI, 16 WPI and Ne 36.91, 34 CPI, 19 WPI. | |
| twist outside tested range | The effect of twist on yarn strength was measured from twist multiplier 3.2 to 4.4 only. The force at break is extrapolated. | 3.1 |
| too dense for this yarn | At this CPI and WPI the loops start closer together than the yarn can be pressed. | |

## Values

- **Poisson's ratio**: below 0 the fabric gets wider when it is pulled (auxetic), above 0 it gets narrower. It is read as by Singal et al. (2024), from the first loaded step. The two phases are weighted by the work done and start from the curled fabric at rest (3.6).
- **Measured**: Singal et al. (2024), cotton, a different fabric with a yarn about 6.7 times as heavy at Ne 10. The project's own acceptance bands are ± 0.15 for the Poisson's ratio and ± 0.1 for the area (UNSOURCED; 4.4). The page shows both values and does not say whether they agree.
- **Stitch area**: relaxed area of a stitch for the same yarn length, divided by that of plain jersey.
- **Force, held / pulled sides**: per width. Below 0 the held sides go slack (auxetic). The value after ± is the median error (3.7).

## Limits that hold for every result

1. In plain jersey, garter, rib and seed stitch the Poisson's ratio agrees with the measurements in 5 of 8 pulls. The mean of the measured values, used for every pull, would also agree in 5 (`docs/RESULTS_FINAL.md`).
2. Each result is one run of a small piece, 144 stitches for the plain patterns. A second wale pull of garter gave a ratio that differed by about 0.10 (section 8, item 2; the page said 0.13). Small differences between fabrics mean little.
3. The force at break follows from the yarn strength put in: 13.0 cN/tex at Ne 10, the minimum of a standard and not a measured yarn (section 8, item 5).
4. The strength test fixed in advance was not passed: the strength along the wales, compared with the courses, is too low against Sitotaw and Adamu (2017) (section 8, item 12).
5. No published biaxial test of these patterns is held. The values of the Biaxial Test are not validated. It starts from the flat fabric, not from the folded one.
