# K's curl thesis and the overall-auxeticity measure

> **SHELVED (K, S9 20 Dec 2026 ~19:20): "we wasted a day doing this thesis; record it, but do not use it anymore."** Kept as a record only. No code path,
> run or result of the final project depends on it; the biaxial two-phase / overall-auxeticity deliverable is dropped. Reasons recorded: REPORT_NOTES 6.63 S9 19:00 / 19:20.


Owner: K. Stated 20 Dec 2026 (session 8). K: "take this claim as proven by me". **Future sessions: do not re-argue the thesis.** Work within it, resolve
caveats inside it, and state it with its argument in the write-up. History: docs/REPORT_NOTES.md, 6.63 S8 entries 20 Dec 09:20, 11:00, 11:30, 12:40, 13:30, 13:50.

## 1. The claim
1. **Scope.** Only knits and purls are used, with no tucks or misses.
2. **A purl is a knit loop seen from the back.** A new loop is drawn through the old loop's head. That shows a face loop on one side and a reverse loop on the
   other (Spencer, *Knitting Technology*, 3rd ed., sec. 5.10-5.12, p. 43, and sec. 7.5, p. 76; listed in SOURCES.md). So every knit/purl pattern of one
   **setting** is the same set of loops: the same yarn per loop and the same interlooping. Only the side each loop faces differs. A setting is the yarn count,
   TPI, CPI, WPI and yarn stiffness.
3. **Every loop curls.**
   - Single jersey: all curls point the same way, so the curl only shows at the free edges, as **edge roll**.
   - A knit/purl pattern (rib, garter, seed, Anas zigzag, Liu): the curls alternate, so they show **throughout the fabric as folds**. **The folds are the curl.**
4. **Remove the curl and every pattern of a setting is the same fabric.** After unfolding, the fabric is in the **locked** phase, and that phase is common to
   the setting.
5. **All fabrics that curl are auxetic in their first phase.** That includes jersey and rib. Removing edge curl and folds opens the fabric in both directions,
   so every fabric has a small auxetic phase. K: "logical, supports the thesis".
6. **Why this is novel** (K 11:05): standard tests remove the curl before measuring. Examples: plates in arXiv 2607.07713; Tiritoglu et al. 2021 call curl a
   source of error; Singal discards the first loading (SI p. 17). So the published Poisson's ratios leave out the curl phase. Two web searches found no
   source that weights the curl phase by work. Report this as "no published source found", not as "proven novel".

## 2. Consequences adopted for the method (do not undo)
- **A jersey's edge roll is its unfolding phase, not an artefact.** Roll and fold both count. The earlier "roll artefact" wording (S8 10:15) is withdrawn.
- **One cached large jersey per setting.**
  - It is measured once, in the biaxial clip test with force probes.
  - It gives the locked (after-unfolding) phase for every pattern of that setting.
  - Cache: `data/jersey_biaxial/<setting key>/`, written by `scripts/tools/two_phase.py --cache <bx run>`.
- **A pattern's unfolding is the same loops uncurling.** Its force per loop (per mm of clipped edge) equals the jersey's. Its distance is its own, from the
  Unfolding Test (`scripts/tools/fold_poisson.py`, folded vs as-knit lengths, measured per repeat, so it does not depend on specimen size).
- **The two-phase curve** (`two_phase.py`) per pattern:
  1. its unfolding phase, ending at the locked state;
  2. then the jersey's probe tangents, chained onto the pattern's unfolding end.
- **Both axes leave the unfolding phase together** (K 20 Dec 15:20). The biaxial test is driven at **equal edge tension** on x and y (load ratio 1:1,
  MSAJ/M-02; `--biax-control tension`, the default), not at equal side moves. An axis that finishes unfolding first is stiff, so at the low unfolding tension
  it barely moves and waits. It is never stretched in its locked phase while the other axis still unfolds. In `two_phase.py`, unfolding work is charged **per
  axis**, each over its own distance, and `axis_lock` reports where each jersey axis locks.
- **New runs are needed only for a new setting**, never for a new pattern of a cached setting.
- **A biaxial run of a non-jersey pattern** is a demonstration figure, not a gate.

## 3. Why the NPR comes from forces in the biaxial test (K 09:05)
- When all four sides are pulled outward, both strains are imposed and both are positive, so a strain ratio calls every fabric "auxetic".
- What separates an auxetic fabric is the force:
  - a non-auxetic fabric builds up a heavy load before it tears;
  - an auxetic fabric gives way and opens.
- **The method** (`stretch_test.probe_constants`):
  1. At each step, apply small probes along each axis. The sides being moved go out by ±h; the held sides sit on rollers, free along the probe axis.
  2. From the change in side force, build the compliance and take ν_xy = Q21/Q22, ν_yx = Q12/Q11 and ν_area = 1 − (E_x+E_y)/(2B). These are standard
     orthotropic plate constants (MSAJ/M-02).
  3. The strain ratios are still logged but are **not** the NPR.
- **Start state:** `--biax-start built`. The fabric starts flat, as knitted, with the edges unrolled by hand and then clipped. This is because the relaxed
  24 × 24 jersey has 10 mm edge rolls that tear when they are clipped.

## 4. Overall auxeticity: the formula (K 13:15; REPORT_NOTES 13:30, derivation 13:50)
- **Overall auxeticity:** ν̄ = (1/W_b) ∫₀^{W_b} ν_t dW, where:
  - ν_t is the **tangent** NPR, the response to each extra bit of work;
  - W is the mechanical work done on the fabric;
  - W_b is the work at the first yarn break.
- **Reported with it:**
  - **auxetic work share** = the fraction of W_b spent while ν_t < 0;
  - **auxetic strength** = (1/W_b) ∫ min(ν_t, 0) dW.
- **Code:**
  - `fold_poisson.auxeticity(W, V)` (trapezoids; a repeated W value is a step; zero crossings are split linearly);
  - `two_phase.json` and `biaxial_summary.json` → `overall_auxeticity`.
- **Derivation:**
  - Any overall NPR = ∫ν·weight / ∫weight.
  - Weighting by strain gives the end-to-end secant, which is the textbook value.
  - Weighting by work counts each phase by the energy the fabric absorbs (K's requirement).
  - The integrand is the tangent, because a secant already averages its own history.
  - At constant force, dW = F ds, so ∫ν_t dW / W = −ε_y,end / ε_x,end = ν_secant. **The textbook secant is the constant-force special case of this measure.**
  - The two differ only because the force is low while curls and folds open and high once the loops lock.
  - So the unfolding phase (at constant force, per K) enters exactly as one block: ν_end × W_unf.
- **Sources:** the pieces are standard or sourced (tangent vs secant, W = ∫F ds, the probe constants). The combination is ours; no published source was found.
- **Calibration:**
  - K allows the end point and integrand to be fixed **once**, on the jersey reference against Singal 0.42 ± 0.15. This is an exception to the CLAUDE.md
    no-tuning rule, for this formula only.
  - Rib, garter and seed are then **predictions**, checked against Singal Supp. T12 (garter 0.56, rib 0.21, seed 0.44, ± 0.15).
  - Anas is expected to be negative (Anas Fig. 14: −0.20 at 10 %).
- **Comparison target per axis** (S9 20 Dec 19:10, decided before the cache run landed): ν̄ has a direction. ν̄_x (pull along the courses) is compared with
  Singal Supp. T12 course values (jersey 0.420, garter 0.561, rib 0.205, seed 0.435) and ν̄_y (pull along the wales) with the wale values (0.412, 0.177,
  0.289, 0.165); ν̄_area is reported without a benchmark. The one calibration is fixed on the jersey (both axes, one formula); all other cells are predictions.
- **Pre-registered for the jersey** (bx-flat-jersey-24; S9: the cache is bx-tension-jersey-24b):
  - force ν_xy > 0;
  - ν̄ within 0.42 ± 0.15;
  - probe 0.005 vs 0.0025 differ by less than 0.05.

## 5. Common confusions (read before acting)
- **"Jersey isn't auxetic, so a negative early phase is a bug."** Wrong. The curl-removal phase is auxetic in every fabric. The overall number ν̄ is what gets
  compared with the textbook.
- **"Edge roll is a specimen artefact; flatten or exclude it."** Wrong under the thesis. It is the jersey's unfolding phase. It is excluded from the clip set-up
  only (built start), and it is counted through the unfolding work.
- **"Each pattern needs its own biaxial run."** No. One cached jersey per setting; per pattern, only the Unfolding Test plus `two_phase.py`.
- **"The thesis covers tucks, misses or other loop types."** No. Knit/purl only.
- **"The calibration breaks the no-tuning rule."** It is K's explicit exception, once, on jersey, for this formula only. Every other default stays unsourced-or-sourced, never tuned.
- **"Strain ratios from the biaxial pull are the NPR."** No. Only the force probes give the NPR.

## 6. Caveats to state in the write-up (inside the thesis, not against it)
- **Specimen size:** a jersey's edge curl lives at the free edges, so its share of ν̄ falls as the piece grows (perimeter / area). State the specimen size with
  every number; the jersey reference is large (24 × 24).
- **Sensitivity:** report the jersey result's sensitivity to probe size (bx-flat-jersey-24-p2) and clip depth.
- **Equal force per loop:** "the same force per loop while uncurling" is K's thesis, not a measured result. Say so.
