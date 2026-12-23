# Predictions, written 23 Dec 2026 about 17:00, BEFORE any of these runs
Base: pulls pb-*-12-*-sf (13:54). Length per stitch at the force limit L_lock (clamp to clamp), nu by the Singal protocol.
Theory: at the lock  L - l_x = c x d_eff.  Ours garter 16.05-8.99 = 7.06 mm at d_eff ~0.8 mm.
K1 x-why-garter-course-mu0 (friction 0): if friction causes the late lock, clamp strain drops from 1.10 toward 0.61. If not: unchanged or LARGER (friction can only resist). Expect: 1.05 to 1.25.
K2 x-why-garter-course-core42 (his FITTED core 0.42 mm, DIAGNOSTIC ONLY): core is the cause -> strain <= 0.75. Theory (L-l_x scales with d_eff, 0.80 -> 0.97 mm): 7.06 -> ~8.5 mm, L_lock 9.0 -> ~7.5 mm, strain ~0.75-0.85: only part.
K3 x-why-seed-course-core43 (his fitted core 0.43 mm, DIAGNOSTIC ONLY): same, 1.23 -> ~0.85-0.95 by theory; <= 0.7 if core is the whole cause.
K4 x-why-seed-wale-mu0 (friction 0): seed wale nu 0.356 (paper 0.165). Friction is the cause if nu < 0.25; not if within 0.06 of 0.356.
Unit cell (infinite fabric, no friction, no clamps, no curl; same energy): if it locks at the same l_x as our pulls with core 0.321, then clamps, friction, piece size, curl are ruled out for the course strain.

# Added 17:06, after cell results of garter (0.321) and jersey (0.321), before all others
Known now: jersey cell (all measured inputs) 3.33 x 2.11 mm, lock 5.58 mm (paper 3.37 x 2.23, 5.34). Garter cell 16.05 mm: 4.45 x 1.88, lock 9.62 = middle of our 12 x 12 pull (9.63).
H-L (the tested pieces hold less yarn per stitch than Supp. Table 3 says): ONE length per pattern must bring four measured lengths together (relaxed x, relaxed y, lock x, lock y) at the unchanged core 0.321.
   Garter: 12.3 mm (equal to jersey, as in all 6 other yarns of the paper) -> lock x about 5.9 (6.01), area about 7 (7.00).
H-T (thickness): one core per pattern does the same at the table length. Garter 0.42 -> area 6.96 (known); lock x must come down to ~6.0; I expect only ~8.7.

# Added 17:14, before the friction cell (fric.py: quasi-static Coulomb friction, no re-anchoring inside a load step)
Known: frictionless L - l_x at 0.968 N per row = 6.4 to 6.7 mm in ALL four patterns; paper 6.94 jersey, 10.04 garter, 9.69 seed, 9.70 rib.
H-F (real friction holds the yarn back, our solver lets it creep): with mu 0.5 seed and garter must lock near 7.6 and 6.0 mm while jersey stays near 5.3 to 5.6. If mu 0.5 changes lock x by less than 10 %, friction is ruled out and our solver's friction is not at fault.

# Added 17:27, before acrylic, Ne 10 and high-friction cells
Acrylic (his second yarn, own measured B, k, p, r; core from the maker's count 502 tex at packing 0.8 = 0.411 mm): relaxed and locked sizes of his acrylic garter, rib and seed samples equal the cotton ones within 3 %, yet the listed L differ (garter 10.55 / 16.05).
 If listed L is at fault for garter: acrylic garter cell at 10.55 mm locks far too EARLY (about 3.5 to 4 mm against 6.5), cotton far too LATE. A thickness fault would push both the same way.
 Acrylic jersey, rib, seed: if the method is right and L right, lock x within 10 % of 4.9 / 7.5 / 7.5 mm.
Ne 10 cells (no clamp, no curl): if they give about the pulls' ratios (rib course 0.47, seed course 0.76, seed wale 0.40, garter wale 0.335), the standard-yarn misses come from the different fabric and load; if they come back near the paper, from piece size and curl.
Seed with mu 1.5: if lock x stays above 8.5 mm, no friction coefficient can explain seed.

# Added 17:33: garter with friction 0.5 at L = 13.7 mm (one length estimated from his locks and area, DIAGNOSTIC). Must give together: lock x 6.0-6.5, lock y 3.45, relaxed area (frictionless cell) about 5.9-6.2, strains 0.61 / 0.84. If any of the four is off by more than 15 %, a single wrong length does not explain garter.

# Added 17:35: second Kaggle session, --friction-law ipc (exists already; no creep below mu N; same mu 0.5, same inputs), 12 x 12 pulls of his fabric
If the creep of the sqrt law matters: seed wale lock shorter than now (middle 5.06 -> about 4.1 to 4.5 mm at 0.9 N per row), garter wale 4.43 -> about 4.0, seed course 11.5 -> about 10.1, garter course 9.63 -> about 9.2 (from the friction cells). If all four stay within 3 % of the present pulls, the creep is harmless in practice.
It cannot bring garter course (paper 6.0-6.5) or seed course (7.6) into agreement.

# Added 17:43, K's hypothesis (exact test: sample size, clamps, protocol), second session changed to: garter course ipc, seed wale ipc, garter course FLAT start, seed wale FLAT start (--uni-start built, old friction law)
His run 1 against runs 2..n (16 tests): strain at 30 N 2 % RMS, nu 0.088 RMS. So a flat, worked start should change: garter course strain at the limit by less than 10 % (1.10 -> 1.0 to 1.2), not to 0.61; seed wale nu possibly a lot, because the present value holds a buckle of the curled 12-stitch piece: expect 0.10 to 0.25.
If garter course falls below 0.75 with the flat start, K's hypothesis is right for the course strain and I am wrong.
RESULT already in: garter 13.7 mm with friction (rule of 17:33): lock x 6.76 (6.0-6.5), lock y 2.83 (3.46, -18 %), area 6.02 (7.00, -14 %), strains 0.73 / 0.83 (0.61 / 0.84): lock y misses the 15 % limit, so one length does NOT fully explain garter; it removes most of the strain error.
