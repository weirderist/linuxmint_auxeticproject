# The real test: a fabric with known settings

**Aim (K, 24 December 2026):** published fabrics cannot be reproduced exactly, because their papers do not give all settings. The program must predict a fabric correctly **when all its settings are known**.
A match or miss with Singal, Liu or Anas is therefore a hint and not the verdict.

**For now (K, same day):** no new fabric can be knitted. Until then the program is compared with the published fabrics as an approximation, first of all with Singal et al. (2024), who measured the most settings of their yarn. Values near theirs are the goal, not equal values. The agreement must come from sourced physics: no input is adjusted to come closer.

## What must be known, and whether the program takes it

| Setting | How to get it | Input today |
|---|---|---|
| Stitch chart | machine file | yes |
| Yarn count | weigh a known length | yes |
| Number of ends | note it at the feeder | **no**: several parallel ends are treated as one round yarn of the same mass |
| Twist (TPI) | twist tester or yarn label | yes; sets strength, axial stiffness, diameter and packing (below) |
| Breaking load and extension of this yarn | single-yarn test, 500 mm (ASTM D2256) | yes, replaces the twist rule |
| Yarn diameter, compression | microscope; press between plates | yes (command line only) |
| Bending stiffness of the yarn | hanging loop or cantilever | yes; else a default that is right within a factor of about 2 |
| Friction of this yarn on itself, slow | capstan test (ASTM D3412, lowest speed) | yes, but the friction law gives way at about 70 % of the value: open point |
| Courses and wales per inch as knitted | count on the machine | yes |
| Yarn length per stitch | unravel one course over a counted number of wales | yes (command line only) |
| Handling before the test: rest, washing, stretching | note it | **no**: only dry rest without handling |
| Specimen size, clamps, free length, preload, first or repeated pull | note it | in part: pieces up to about 24 x 24 stitches, first pull only |

Courses and wales per inch AFTER relaxation, the size, the ratio and the forces are answers. They are never typed in.

## The twist rules in use

For Ne 10. A measured strength or breaking strain replaces them.

| Twist multiplier (TPI) | Strength | Axial stiffness | Free diameter |
|---|---|---|---|
| 3.2 (10.1) | 13.0 cN/tex = 7.7 N | 1900 MPa | 0.364 mm |
| 3.6 (11.4) | 14.7 = 8.7 N | 2150 | 0.352 |
| 4.0 (12.6) | 16.7 = 9.9 N | 2438 | 0.343 |
| 4.4 (13.9) | 16.2 = 9.6 N | 2363 | 0.335 |

Strength: IS 834 by count, times the twist factor of Assefa and Govindan (2024), highest near 4.0. Diameter: Neckar's law. **Not dependent on twist:** the breaking strain (6.25 %, K's decision of 21 December), the bending stiffness (depends on the count only) and the friction. No source was found that is good enough for a rule for the last two.

## How the test should run

1. Knit jersey, 1 x 1 rib and Pattern 1 from ONE single yarn (one end, not parallel ends). Fill in the table.
2. Simulate first. Write the prediction down with its error range and commit it.
3. Then measure: relaxed courses and wales per inch, width against length in both directions, force up to the first yarn break. At least three specimens each.
4. Compare without changing any input. The allowed difference is fixed in step 2.

## What stands in the way today, in this order

1. Friction and the relaxed state: friction holds slack patterns (seed) too close to the shape as knitted.
2. Forces along the wales have not settled.
3. Parallel ends, washing and handling are not modelled.
4. Specimens are small, so edges and clamps count too much.
