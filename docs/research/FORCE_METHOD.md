# FORCE_METHOD: how to load the folded fabric from zero force to the first yarn break and measure eps_long, eps_trans and nu

Design document, session 2/3, 2026-12-14. Task (K): "devise a method to induce force to the fabric to measure strain and npr. find the most possible
to code way". No code was changed and nothing was run on a solver for this document; the one measurement in it (section 0.3) is a read-only analysis of
two existing fold results. Every claim is marked with where it was checked. "VERIFIED" = read by Claude in a primary page or abstract on
2026-12-14; "SECONDARY" = only a summary, listing or citing work was read; "UNSOURCED" = a numerical choice or an estimate of Claude's.

---

## 0. Summary

**Recommendation.** Keep **displacement control** as the way force is applied to the fabric. This is the "constant rate of extension" (CRE) principle of
ISO 13934-1 and of every benchmark the project compares with. The rigid bars move, and the force is read as the bars' reaction, which stretch_test
already does. The one new piece of code to add is a **linear-response (tangent) probe**, Method C below. At any equilibrium it computes the
incremental Poisson's ratio, the incremental stiffness dF/du and the lowest stiffness mode. It does this from one linear solve with Hessian-vector
products of the existing JAX energy, with no extra pull steps. It is built as a `--probe` option of stretch_test (the same pattern as `--hold`), so every
setup line of the pull (yarn, contact law, corotation, friction frame, bars) is reused unchanged.

**Why not a dead load (force control) as the main driver.** It is codeable (Method A), but it is the wrong driver for this measurement. The folded
fabric has a toe region, where the folds open at nearly zero force (Liu half course pull: force ~0 up to 48 % strain, REPORT_NOTES 6.13 / task 77). In
that region a force step gives an uncontrolled jump in strain. As a result, the small-strain range, where the headline NPR lives, collapses into one or
two load steps. Force control also cannot pass a force maximum. And on an elastic sheet it triggers a symmetry-breaking instability that displacement
control suppresses (Wang, Jin & Fu 2021, below). None of the benchmarks (Liu, Anas, Hu) loaded by dead weight.

### 0.1 What already exists (read in the code, 2026-12-14)
- `stretch_test.py`: the jaws are `grip_sets` (end rows in the material, i.e. built, coordinates), held by the coordinate mask `fixed` in
  `relax_solver.relax`, which both solvers use. The far jaw moves rigidly by `d x gauge` per step: 5 %, then 1 % once a yarn passes half its breaking
  strain. Each step is relaxed, then re-solved until the two jaw reactions balance (6.25). The force is the reaction along the pull, from a central
  difference of the total energy (friction included) for a rigid shift of each jaw (`force()`). The strains come from the tape rectangle
  (`stretch_report.tape_sets / tape_measure / tape_strains`), with nu = -eps_trans / eps_long as a **secant** value (strain measured from step 0). The
  pull stops at the first break with `--stop-at-break`.
- `shell_fold --bar-ends --bar-rows`: during the fold, `relax_solver.BAR_FIXED` holds the bar rows' across-coordinate and height at their flat as-knit
  values. Along the pull the rows stay free. The pull then grips the same rows.
- The energy `_energy` is a pure JAX function of the positions. `_vg = jit(value_and_grad(_energy))`, and `relax_solver._fire_fns()['hvp']` already
  forms a Hessian-vector product by `jax.jvp` of the gradient. So the tangent of the energy is available today at the cost of about 2 gradients per
  product.
- Friction is a lagged, smoothed Coulomb term: `mu Fn (sqrt(|u_t|^2 + eps^2) - eps)` about a stick anchor, with eps = 0.01 R (UNSOURCED, in the code).
  For a move smaller than eps at a contact it acts as a tangential spring of stiffness ~ mu Fn / eps (stick). This matters for Method C (section 2.3).

### 0.2 The problems this design has to address (from REPORT_NOTES 6.24-6.47)
1. **Small-strain NPR is resolution-sensitive.** At 1.0 R the Anas centre nu is -0.05 at 10 %; at 0.5 R it is +0.003 (6.44). The headline is a
   small-strain sign, and each pull to establish it costs 2.5-5 h of Kaggle CPU.
2. **Forcing a folded end flat stalls.** The jaw press and the plates both stall at 22-23 % (6.38, 6.41, geometric). The bars avoid the problem
   (6.43). Any new method must keep the bars.
3. **Jaw imbalance.** A slow coherent interior mode makes the two jaw reactions differ (6.12, 6.18, 6.25), which costs up to 10 extra solves per step.
4. **Knit networks conserve area** (Poincloux 2018, 6.46). The model's network contraction is physical, so a method must not hide it.

### 0.3 New measurement made for this document: how far from rigid the bars are along the pull
`shell_fold --bar-ends` leaves every bar point free along the pull, so a bar is not one rigid body. I measured each bar point's shift along the pull
between the flat build and the relaxed fold. Script: scratchpad `barspread.py`, using `stretch_report.material_coords` on `relaxed_axis.csv` vs
`fab_axis.csv`; it reads files only.

| fold | bar | points | mean shift (mm) | std (mm) | min / max (mm) |
|---|---|---|---|---|---|
| fold-bar-anas12-c (1.0 R) | near | 987 | -0.090 | 0.042 | -0.171 / +0.011 |
| fold-bar-anas12-c (1.0 R) | far | 991 | +0.068 | 0.030 | -0.024 / +0.198 |
| fold-bar-anas12-d05 (0.5 R) | near | 1970 | +0.035 | 0.038 | -0.060 / +0.118 |
| fold-bar-anas12-d05 (0.5 R) | far | 1976 | -0.058 | 0.027 | -0.120 / +0.052 |

The stitch pitch along the pull is 1.0 mm. The bar rows therefore end the fold within about +-0.1-0.2 mm (std 0.03-0.04 mm, i.e. 3-4 % of a stitch) of
a straight line. Making the bar rigid along the pull during the fold (Method B, item B2) would change the end shape by at most this amount. It is low
priority. (The piece's length along the pull changed only 12.00 -> 12.26 / 12.04 mm in these folds. This is the shell's one-way fold, 6.29.)

---

## 1. Survey: how force is applied and how strain and nu are measured

### 1.1 Textile testing standards and the benchmarks' own tests
| source | how the force is applied | strain / nu measured | status |
|---|---|---|---|
| **ISO 13934-1:2013**, strip method, maximum force and elongation at maximum force | **CRE machine only** (constant rate of extension): one clamp moves at a set speed, the force is read by the load cell. Confirmed 2024; DIN EN ISO 13934-1 current. | elongation from the clamp travel / gauge | VERIFIED (ISO and ANSI listings). Rates, specimen size and pre-tension values are behind the paywall, not read. |
| **ASTM D76/D76M-21**, tensile testing machines for textiles | Defines three machine types: **CRE**, **CRT** (constant rate of traverse) and **CRL** (constant rate of loading = force control, "the force rises at a uniform rate", specimen elongates freely). | - | VERIFIED (ASTM store listing; definitions from the D76-99 text as quoted in search results, SECONDARY for the wording) |
| ASTM D5035, strip test | CRE (as ISO 13934-1) | clamp travel | NOT re-checked in this session (project notes 6.24 cite it with ISO 13934-1) |
| **KES-FB1** (Kawabata) | constant extension rate 0.05-0.5 mm/s (KES-FB1-A listing); specimen 20 x 20 cm. The cycle is commonly run to a force limit (500 gf/cm is quoted in KES literature, e.g. Sasai & Kawabata 1985, biaxial) | chuck travel | Rate range and specimen: VERIFIED (CIRCOT listing). The 500 gf/cm limit for FB1 uniaxial: SECONDARY. Chuck gap: UNSOURCED (as 6.26). |
| Liu et al. 2010 (TRJ 80(9) 856) | clamps at the two course ends, gauge 150 mm, rigid T-bars (Fig. 4-5) | central 5 x 5 marker grid, eq. 6-8, engineering secant | VERIFIED in session 2 (6.43, from the rendered PDF) |
| Anas et al. 2022 (AMSE 1896634) | jaws moved in **10 mm steps** to 100 mm (displacement steps) | jaw extension / 100 mm; width against a scale | VERIFIED in session 2 (6.25, 6.30); equations not read |
| Hu et al. 2011 | KES tensile tester (CRE) | KES axial strain + two central marks under a microscope | VERIFIED in session 2 (6.26) |
| Singal et al. 2024, Nat. Commun. 15, 2622 (experiments) | a clamp moved by a threaded rod, "incrementally moved by turning the threaded rod" until 30 N; slow, 1-3 min per test; Instron at 0.5 mm/s for some samples; 3-D printed toothed clamps on guide rails | video tracking of pins and clamps (length and waist) | VERIFIED (PMC full text, read 2026-12-14) |
| Ding, Sanchez, Bertoldi & Rycroft (arXiv:2307.12360) experiments | universal testing machine, 10 / 20 / 5 mm/min | force from the machine | VERIFIED (arXiv HTML, App. B.6) |
| Luan et al. 2023 (Textiles 3(3)) | clamps on two edges, 5 mm/min (quasi-static) | waist at mid-line | VERIFIED in session 2 (6.27) |

**Implication for the model.** Every test the model is compared with is displacement driven: CRE, or jaw steps. The force is an *output* (a reaction),
never an input. The CRL (force-controlled) machine exists (ASTM D76), but no benchmark used it. So "inducing a force" in the model, done faithfully, means
moving the bar and reading its reaction, which is what stretch_test does.

### 1.2 Yarn-level knit and cloth simulation
| source | how the load is applied | relevance here | status |
|---|---|---|---|
| Kaldor, James & Marschner 2008, "Simulating knitted cloth at the yarn level" (SIGGRAPH) | dynamic, implicit-explicit integrator, inextensible B-spline yarns with constraint projection | dynamics, not quasi-static measurement; no Poisson protocol | VERIFIED (project page; PDF already in the claude folder) |
| Ding et al. arXiv:2307.12360 (simulation) | **each end region tethered by a penalty energy to a time-dependent affine target** ("used to apply the constant pulling velocity in the end regions", App. A.4); quasi-static, critically damped, global drag; **force = total force applied in each tethered region** | the same idea as the model's jaws (displacement control), with a penalty instead of a hard mask. Force read as a reaction, as here. They do NOT measure lateral contraction or nu. | VERIFIED (arXiv HTML) |
| Singal et al. 2024 (simulation) | periodic cell: "numerically minimize the total yarn energy, while varying simulation box dimensions" (strain control of a periodic box) | energy minimisation at prescribed strain = displacement control; periodic (K excludes infinite versions, task 77) | VERIFIED (PMC full text) |
| Sperl, Narain & Wojtan 2020, "Homogenized yarn-level cloth", ACM TOG 39(4) 48 | many periodic yarn-level simulations at prescribed deformations build an energy density; the shell then uses it | the prescribed-deformation probe of a periodic cell, at scale; removes the fold mechanism (6.28) | VERIFIED (ISTA record / SIGGRAPH archive, abstract level) |
| Michel, Faulconnier, Steinberger, Poincloux & Crassous 2026, arXiv:2610.07372, "Mechanics of a model frictional knitted fabric" | uniaxial force-deformation curves from a loop (elastica) model vs nylon knits | **friction gives several stable rest shapes**: the state at "zero force" depends on history. Supports the lagged-friction caveat of Method C. | VERIFIED (arXiv abstract); PDF saved |
| Crassous & Poincloux, arXiv:2404.07811 | frictional jersey (mu 0.5): rest shape depends on the initial state | same as above | SECONDARY (search summary; PDF already in the claude folder) |
| Poincloux, Adda-Bedia & Lechenault 2018, PRL 121, 058002 | stretching a knit gives avalanche-like force drops from collective contact slips (stick-slip) | under displacement control the force signal is jerky. A tangent probe sees only the stick branch between slips. | VERIFIED (arXiv / APS abstract) |
| Poincloux et al. 2018, PRX 8, 021075 | - | knits conserve area, geometric nu ~0.46 (6.46) | VERIFIED in session 2 |

### 1.3 Computational mechanics: force control, displacement control, continuation, relaxation
- **Load (force) control vs displacement control, limit points.** Under load control an incremental solver fails at a *load limit point*, a force
  maximum (snap-through). Under displacement control it fails at a *displacement limit point* (snap-back). Arc-length (Riks-Wempner; Crisfield 1981,
  Comput. Struct. 13) treats the load factor as an extra unknown and follows the path through both kinds. SECONDARY: NASA NTRS 20060020675 review,
  Abaqus "Unstable collapse and postbuckling" documentation and PTC Creo help, all read as search summaries; Crisfield 1981 itself not read. For this
  model: the fabric's force rises monotonically with jaw travel up to the first break in every pull so far (stretch_curve.csv, 6.42 / 6.47), so
  displacement control meets no limit point before the break. Arc-length is not needed.
- **Dead loads and symmetry breaking.** An elastic sheet under equal dead (force-controlled) biaxial loads can take an asymmetric state (the
  Treloar-Kearsley instability; Kearsley 1986, IJSS 22(2) 111-119, record only). Wang, Jin & Fu (arXiv:2112.10466, 2021): "the TK instability should
  occur first under force control" but "when the edge displacement is controlled the TK instability is suppressed". VERIFIED (arXiv abstract); PDF
  saved. Reading for the model (an inference, not shown for knits): a dead-loaded bar on a folded, nearly zero-stiffness fabric invites branch
  switching (one side unfolds first) that a displacement-controlled bar suppresses.
- **Predictor-corrector continuation** (Allgower & Georg 1990): already in the project as `--predictor secant` (6.28). A *tangent* predictor, the
  first-order response at the last equilibrium, is the textbook alternative. Method C computes exactly that vector.
- **Dynamic relaxation** (Day 1965, The Engineer 219:218-221; kinetic damping attributed to Cundall): quasi-static equilibrium by damped pseudo-dynamics.
  The project's FIRE (Bitzek 2006) is a member of this family. SECONDARY (Wikipedia and IStructE history pages). Ding et al. use the same idea
  (critically damped, global drag).
- **Hessian-vector products** (Pearlmutter 1994, Neural Computation 6(1) 147-160): Hv exactly, at about the cost of one gradient, without forming H.
  VERIFIED (Maynooth repository abstract); PDF saved. This is what makes Method C cheap in JAX (`jax.jvp` of `jax.grad`).
- **Incremental vs secant Poisson's ratio** (Smith, Wootton & Evans 1999, Exp. Mech. 39, 356; abstract read in session 2, 6.30): for nonlinear
  materials nu is a function of strain, and secant and incremental definitions differ. A comparison must use the paper's own definition. The
  benchmarks are secant (6.30). So a tangent probe value must be shown *beside* the secant curve, never mixed into it.

### 1.4 Auxetic / origami mechanics (already in REPORT_NOTES)
Schenk & Guest 2013 and Wei et al. 2013 (6.45): the Miura has negative in-plane nu but positive bending nu. Liu eq. 3 / 5 rigid bounds (6.29). These give
*kinematic* nu with no force. They remain the cheap bounds the model's nu must lie within; they are not a loading method.

---

## 2. Candidate methods for this code

Notation: x = all vertex coordinates (3N), E(x) = `relax_solver._energy` (stretch, bend, contact, soft layer, lagged friction, corotated rest
curvature), ax = pull axis, near / far = the jaw (bar) vertex sets from `grip_sets`, M = tape rectangle, u = far-bar travel along ax.

### Method A: force control (dead load) on a rigid bar
**Physics.** The far bar is one rigid body with one degree of freedom u along the pull (its other coordinates are held, as now). A constant force F acts
on it. Equilibrium minimises the total potential Pi(x_free, u) = E(x(x_free, u)) - F u, with x_bar,ax = x_bar,ax(0) + u. F is ramped 0 -> F_break in
steps. Equilibrium is stable only where dF/du > 0.

**Mapping onto the code.**
- New `relax_solver.relax_dead_load(sim, E, kc, F, bar_idx, ax, fixed, ...)`: a copy of the L-BFGS branch of `relax` over reduced variables
  z = (free coordinates, u). The map x(z) is linear (selection plus a column of ones for the bar's ax-coordinates), so no JAX change is needed:
  E(z) = _vg(x(z)) - F u, with grad_u = sum of grad_x over the bar's ax-coordinates - F, and grad_free = grad_x[free]. The contact rebuild and the
  CONTACT_STEP box are applied to x as in `relax`. About 40 lines. FIRE: not done (Kaggle CPU = L-BFGS).
- stretch_test: `--control force --force-step dF`. The step loop ramps F instead of eg and records u, the tape strains and the near-jaw reaction.

**What it fixes.** It is literally "induce force": F is the input and the far-bar reaction equals F by construction, so the far half of the jaw
imbalance goes away (the near jaw still shows the slow mode). It gives a uniform force axis for K's three graphs. It allows a CRL-type comparison
(ASTM D76) if one is ever wanted.

**What it breaks or costs.**
- **Toe region.** While the folds open the force is ~0 (Liu half course pull: ~0 N to 48 % strain; Anas 12 x 12: 4.9-6.4 N at the break, most of it
  late). A force step of a few % of F_break moves the bar through most of the auxetic range in one solve. The step bound (CONTACT_STEP x R per
  round) then forces many rounds per step, and the small-strain points (the headline) are lost or noisy. Removing this needs a force ramp that is
  adaptive in u, which is displacement control again.
- It cannot pass a force maximum, and the first break is a load drop. Under dead load the break is a runaway, and the precut state and the break
  location (`first_break`) are less well defined than under displacement control.
- It invites branch switching (Treloar-Kearsley, section 1.3) on a nearly zero-stiffness folded piece.
- It adds a second solver path to maintain (L-BFGS only).

**Cost.** Code ~40 + 30 lines plus tests. Runtime: at least that of the present pull, likely more (big uncontrolled moves in the toe). UNSOURCED estimate.
**Verdict.** Not recommended as the driver. If the force axis is wanted, resample the displacement-controlled curve at force levels
(stretch_report: interpolate eps_long, eps_trans and nu at F = 0.5, 1, 2, ... N up to the break). Same graphs, no solver change.

### Method B: displacement control with rigid bars (the present method), finished
**Physics.** CRE: the far bar translates by u (prescribed) and the fabric relaxes. F(u) = dE/du = the reaction (`force()`); nu is secant from the tape
rectangle. This is ISO 13934-1 / Liu / Anas / Hu / Singal / Ding.

**Mapping onto the code (all small; most already exist).**
- B1 (exists): bars in the fold (`shell_fold --bar-ends`), the same rows gripped in the pull (`stretch_test --grip N`, no `--clamp-flat`), balance loop,
  `--stop-at-break`, tape / grip_marks / grip_width protocols (6.30).
- B2 (optional, low value per 0.3): make the bar rigid along the pull during the fold. After each fold stage, replace the bar points' ax-coordinates by
  their flat values plus the bar's mean shift (a projection onto one rigid translation), then hold them. About 10 lines in shell_fold. The measured
  non-rigidity is std 0.03-0.04 mm, so not urgent.
- B3 (post-processing, ~15 lines): a force-indexed table in stretch_report (nu, eps_long, eps_trans at F levels, tared force), so "from zero force to
  break" reads in force as well as strain.

**What it fixes.** Nothing new physically; it is already the faithful test. **Cost.** Hours per pull (as now). **Risks.** As now: resolution
sensitivity, cost, slow mode.

### Method C: linear-response (tangent) probe at an equilibrium
**Physics.** At an equilibrium x* (free gradient ~0), a small prescribed far-bar travel delta along ax, with the near bar held, gives the first-order
response of the free coordinates:

    H_ff dx_f = - H_fb e_b          (e_b = 1 on the far bar's ax-coordinates, 0 elsewhere; H = Hessian of E at x*)

From dx = e_b + dx_f (per unit delta):
- incremental stiffness k_t = dF/du = e_b . H (e_b + dx_f)  [N/mm], and the near-bar reaction increment (it must equal -k_t: a balance check),
- incremental strains d eps_long/du and d eps_trans/du from the tape rectangle, by finite difference of `tape_measure` along dx (pure numpy),
- **incremental (tangent) Poisson's ratio nu_t = -(d eps_trans/du) / (d eps_long/du)**, the definition of Smith, Wootton & Evans for nonlinear
  materials,
- optionally the lowest eigenpair of H_ff (Lanczos): a negative value means the state is not a minimum (a saddle, or an unsettled snapshot). The
  eigenvector is the slow interior mode behind the jaw imbalance (6.25).

Each product H v is one `jax.jvp` of `jax.grad(_energy)` (Pearlmutter 1994): about 2-3 gradient costs, no matrix stored. The linear system is solved by
MINRES (`scipy.sparse.linalg.minres` with a `LinearOperator`). MINRES is chosen over CG because an unsettled snapshot can make H_ff indefinite and
MINRES tolerates that.

**Friction (essential caveat).** The lagged friction energy makes every contact a stick spring (~mu Fn / eps, eps = 0.01 R) for moves below eps. A
probe therefore gives the **stick** (no-slip) response: the initial, frictionally locked response between slip events (Poincloux 2018 PRL). Run the
probe twice:
- `stick`: E with friction, as in the pull;
- `free`: E with `fr=None`, i.e. no friction, all contacts sliding freely.
The real incremental response lies between the two. That this bracket holds for this model is an expectation (UNSOURCED); the test in section 3
checks it. The secant pull, which slips, should track `free` more closely at large steps. That too is a hypothesis to test.

**Mapping onto the code.**
- `relax_solver.energy_args(sim, kc, E, friction=True)`: returns the argument tuple that `relax` builds (pack, near_pairs, baseline_curvature,
  shell_args, twist_args, friction_args, bend_friction_args, corot_args), with the friction memory snapshotted and restored as in
  `energy_function`. About 15 lines. It is a refactor-free addition: `relax` is not touched.
- `relax_solver.hvp_operator(args, free_mask)`: jitted `w -> (H P_f w)_f` via `jax.jvp(jax.grad(_energy))`. The existing `_FIRE['hvp']` already does
  the jvp. About 10 lines.
- `stretch_test --probe` (with `--resume`, like `--hold`): load the checkpoint, build `fixed` as for a step, and solve the system once for `stick` and
  once for `free` (`--probe-friction stick|free|both`, default both). Write **`stretch_probe.csv`** (the `stretch_` prefix makes `yarn_kaggle fetch`
  bring it back: FETCH_PREFIX) with: eps_grip, mode, k_t_N_per_mm, near_reaction_incr, deps_long_du, deps_trans_du, nu_t, iterations, rel_residual,
  min_eig (if `--probe-eig`), seconds. Options: `--probe-tol` (default 1e-6 relative residual; UNSOURCED), `--probe-maxiter` (default 5000; UNSOURCED),
  `--probe-eig`. The run is not advanced (no checkpoint written), as with `--hold`.
- `--probe-every` (in a normal pull): run the probe after each *balanced* step, so nu_t(eps) is recorded along the curve at no extra pull steps.
- Probing a fold without a pull: `stretch_test --src <fold> --out <dir> --grip N --max-strain 0` settles step 0, writes the checkpoint and exits (the
  step loop `while eg < max_strain` does not run). Then `--resume --probe`. No new code is needed for this.

**What it fixes.**
- **Cost of the small-strain question.** The disputed number (the sign of nu at small strain, 6.44) is obtained at step 0 from one linear solve per
  friction mode, instead of a 2.5-5 h pull. This makes the 0.25 R convergence check of 6.44 affordable on the pull side (the 0.25 R fold still has to
  be made).
- **Discretisation noise.** The probe is solved to a residual tolerance, not stopped by the stall rule, so the tiny-step noise of a short secant pull
  does not enter.
- **The jaw imbalance.** The lowest eigenvector of H_ff names the slow mode. A later extension can add one Newton correction along it, which could
  replace most of the up to 10 balance solves.
- **Continuation.** dx is the tangent predictor. `--predictor tangent` = start each step from x + d*Lg*dx, a cheap upgrade of the secant predictor
  (6.28). Optional.

**What it does not fix.** It does not change the physics. If nu_t at 0.5 R is ~0, the probe will say so, faster. It does not give the large-strain
curve, the force at break or the break itself; those still need the pull (Method B). The tangent nu at eps -> 0 is not the benchmarks' secant
nu at 10 % (Anas) or 33 % (Liu), so it must be plotted separately (section 1.3).

**Cost estimate (UNSOURCED, to be measured by the first Kaggle probe).** The Hessian is stiff: the contact core, the stick springs mu Fn / eps, and
EA vs EI. MINRES may need 10^2-10^4 products. At 2-3 gradient costs each that is roughly 10^3-3x10^4 gradient evaluations. One pull step is 20
rounds x up to `maxiter` L-BFGS iterations, plus balance solves, i.e. of the order 10^4 gradients. So one probe costs roughly one pull step, against the
30-50 steps of a pull. A Jacobi preconditioner (the diagonal of the stretching and contact terms, computable in numpy) is the first remedy if MINRES
stalls.

**Risks.**
1. Non-smooth terms (`maximum(0, ...)` in the contact core, spacing, BEND_MIN and STRAIN_LIMIT penalties) have kinks. At a kink the Hessian is
   one-sided. Expected to be rare at equilibrium; detected by a residual that does not fall.
2. Unsettled states (task 77 (d), every number is a snapshot) give an indefinite H_ff. MINRES still returns a solution, but nu_t is then the response
   of a non-equilibrium. Report min_eig and probe only balanced steps.
3. The corotated rest curvature inside the energy (`_corot_inside`, a polar decomposition with a custom VJP, `_polar_f / _polar_b`) has to support
   `jvp`-of-`grad` (forward-over-reverse). **Not checked.** If the custom VJP has no JVP rule, use reverse-over-reverse (`jax.grad` of
   `w . grad E`), or a central difference of the gradient, `(g(x + h w) - g(x - h w)) / 2h`. The latter is always available, at 2 gradients per
   product.
4. Memory of the corotation neighbourhoods (~150 MB per 100k vertices, code comment) doubles under the jvp. Fine for the 12 x 12 / 24 x 24 pieces.

---

## 3. Recommendation and implementation plan

**Chosen: Method B as the loading (unchanged CRE pull with K's rigid bars), plus Method C as the one new piece of code (`stretch_test --probe`).**
This is the most codeable choice. Method C adds about 120 lines in two files and touches no existing solver path. Every setup line of the pull is
reused through the `--resume` pattern, and the new output travels through the existing Kaggle fetch. Method A is not built; its only benefit (a force
axis) is delivered by B3.

### Step-by-step
1. **`relax_solver.energy_args(sim, kc, E, friction=True)`** (new). Return the `_energy` argument tuple exactly as `relax` builds it, with the friction
   memory snapshotted and restored. Test: `_energy(x, *energy_args(sim, ...))` equals `energy_function(sim, ...)[0](x)` to 1e-12 relative, on the
   fixture of tests/test_stretch_rupture.py.
2. **`relax_solver.hessian_vp(args)`** (new). A jitted `(x, w) -> H(x) w`, with jvp-of-grad first and a central difference of `_vg` as the fallback
   (risk 3). Test: on a small random vector, matches `(g(x + h w) - g(x - h w)) / 2h` to 1e-5 relative with corotation inside, and the symmetry
   `v . Hw = w . Hv`.
3. **`stretch_test --probe` / `--probe-friction` / `--probe-tol` / `--probe-maxiter` / `--probe-eig` / `--probe-every`** (new options; the code path
   sits next to `--hold`). Build `e_b` from `farv`, the free mask `~(near | far)` per coordinate, right-hand side `-(H e_b)_f`, then MINRES. Compute
   k_t, the near-reaction increment, the tape-strain derivatives (`tape_measure` at x +- s dx, s = 1e-3 mm: UNSOURCED, a numerical choice) and nu_t.
   Write `stretch_probe.csv`.
4. **Tests: `tests/test_stretch_probe.py`** (new; small fixtures only, no Kaggle):
   a. *One straight yarn pulled at both ends* (stretch only): k_t = EA / L to 1e-6, nu_t defined as 0 (no transverse marks); checks e_b, the free
      mask and the reaction sum.
   b. *Probe vs tiny secant step* on the rupture fixture: probe nu_t and k_t, then one real step of `--step 1e-4` relaxed to convergence with
      `relax`. Agreement within 5 % (UNSOURCED tolerance) for `stick`. This is the check that the linearisation is the limit of the code's own pull.
   c. *Balance*: near-reaction increment = -k_t within the MINRES tolerance.
   d. *Bracket*: k_t(stick) >= k_t(free) on the fixture (expected; if it fails, the friction caveat in section 2 must be rewritten).
   e. *No side effects*: the state file, the positions and the friction memory are unchanged after `--probe` (as tested for `--hold`).
5. **stretch_report**: read `stretch_probe.csv` if present and draw nu_t(eps) as a separate series, "tangent (model, stick / free)", on the nu panel
   beside the secant curves. Add B3, the force-indexed table `nu_at_force.csv`. Update `tests/test_stretch_report.py`.
6. **Validation runs (Kaggle CPU only, L-BFGS):**
   a. *Resolution of the small-strain sign.* `--max-strain 0` then `--resume --probe` on fold-bar-anas12-c (1.0 R) and fold-bar-anas12-d05 (0.5 R),
      and on the folded-clamp pieces (fold-res-anas12-d10 / -d05). Question: do nu_t(0) at 1.0 R and 0.5 R agree, and with the sign of the secant
      values at 5-10 % (1.0 R: -0.05; 0.5 R: +0.003)? If 1.0 R and 0.5 R still disagree, fold at 0.25 R and probe it (6.44's spot check, now
      without a pull).
   b. *Self-consistency along a pull.* With `--probe-every` on the running bar pulls (stretch-bar-anas12-d05 resume), integrate
      eps_trans(eps_long) = -int nu_t d eps_long from the probe and compare with the secant tape curve. Agreement within the stick / free bracket
      validates the probe as a measurement.
   c. *Benchmarks (data/benchmarks/).* Anas 2022 Fig. 14 (anas2022_fig14_cotton_zigzag_course.csv, protocol grip_width, first point nu -0.199 at
      0.10): the model's comparison stays the SECANT pull read by Anas's protocol. The probe adds the slope at 0, which must have the same sign as
      Anas's initial slope (eps_trans / eps_long = +0.0199 / 0.10 at the first point, i.e. widening) for a sign claim. Liu 2010 Fig. 6
      (liu2010_fig6_c12w12_course.csv, tape protocol, -0.50 at 0.33): the Liu bar pull (fold-bar-liuhalf-c then `--grip 1.4`) gives the secant
      curve. The probe at step 0 says whether the Liu half piece starts auxetic along the courses at all (6.29: the rigid bound of its one-way fold is
      only -0.03, so a near-zero nu_t is the expected, honest outcome). Also check every model nu against Liu eq. 5's rigid bound
      (liu2010_eq5_c12w12_theory_course.csv, anas2022_zigzag_model_fold_theory_course.csv): the model must lie between 0 and the bound.
7. **Report.** A REPORT_NOTES entry (definitions: secant vs tangent nu, stick vs free; numbers; cost per probe as measured). SOURCES.md entries for
   the new sources below. PARAMETER_TABLE: the probe tolerances and s (UNSOURCED numerical).

### What success looks like
- Tests 4a-4e pass on the laptop suite (light: small fixtures, seconds; not a solver job).
- On Kaggle: one probe costs no more than ~2 pull steps (measured, not assumed), and nu_t(0) agrees between 0.5 R and the next finer resolution
  within 0.02 (UNSOURCED criterion). Then the small-strain sign is a resolution-converged number, whichever sign it has.

---

## 4. Sources used here (for SOURCES.md; [claude folder] = PDF saved this session)
- ISO 13934-1:2013, Textiles - Tensile properties of fabrics - Part 1: strip method (CRE only). ISO / ANSI listings, https://www.iso.org/standard/60676.html (paywalled; scope read).
- ASTM D76/D76M-21, Standard Specification for Tensile Testing Machines for Textiles (CRE, CRT, CRL). https://store.astm.org/d0076_d0076m-21.html (scope read).
- KES-FB1-A specification (rate 0.05-0.5 mm/s, specimen 20 x 20 cm), ICAR-CIRCOT, https://circot.icar.gov.in/kawabata-evaluation-system-kes-fb1-tensile-and-shear-tester.
- Singal K. et al. (2024) Programming mechanics in knitted materials, stitch by stitch. Nat. Commun. 15, 2622, doi:10.1038/s41467-024-46498-z (PMC10960873 read; PDF already in folder).
- Ding X., Sanchez V., Bertoldi K., Rycroft C.H., arXiv:2307.12360 (HTML read, App. A.4, B.6; PDF already in folder).
- Kaldor J., James D.L., Marschner S. (2008) Simulating knitted cloth at the yarn level. ACM TOG 27(3) (SIGGRAPH) (project page; PDF already in folder).
- Sperl G., Narain R., Wojtan C. (2020) Homogenized yarn-level cloth. ACM TOG 39(4) 48, doi:10.1145/3386569.3392412 (record read).
- Michel L., Faulconnier A., Steinberger A., Poincloux S., Crassous J. (2026) Mechanics of a model frictional knitted fabric. arXiv:2610.07372 (abstract read) [claude folder: "Michel's Mechanics of a Model Frictional Knitted Fabric.pdf"].
- Poincloux S., Adda-Bedia M., Lechenault F. (2018) Crackling dynamics in the mechanical response of knitted fabrics. PRL 121, 058002 (abstract read; PDF already in folder).
- Wang M., Jin L., Fu Y. (2021) Axisymmetric necking versus Treloar-Kearsley instability in a hyperelastic sheet under equibiaxial stretching. arXiv:2112.10466 (abstract read) [claude folder: "Wang's Axisymmetric necking versus Treloar-Kearsley instability in a hyperelastic sheet under equibiaxial stretching.pdf"].
- Kearsley E.A. (1986) Asymmetric stretching of a symmetrically loaded elastic sheet. IJSS 22(2) 111-119, doi:10.1016/0020-7683(86)90001-6 (record only: SECONDARY).
- Pearlmutter B.A. (1994) Fast exact multiplication by the Hessian. Neural Computation 6(1) 147-160, doi:10.1162/neco.1994.6.1.147 (abstract read) [claude folder: "Pearlmutter's Fast Exact Multiplication by the Hessian.pdf"].
- Crisfield M.A. (1981) A fast incremental/iterative solution procedure that handles snap-through. Comput. Struct. 13 (SECONDARY: cited in NASA NTRS 20060020675 and the Abaqus / PTC documentation; not read).
- Day A.S. (1965) An introduction to dynamic relaxation. The Engineer 219, 218-221 (SECONDARY: Wikipedia and IStructE history, 2019).
- Already in the project: Liu 2010, Anas 2022, Hu 2011, Luan 2023, Smith-Wootton-Evans 1999, Allgower & Georg 1990, Schenk & Guest 2013, Poincloux 2018 PRX, Bitzek 2006.

**Checked 14 Dec 15:45 (session 2):** forward-over-reverse `jax.jvp(jax.grad(E), (x,), (v,))` works through `relax_solver._polar` and matches a
central difference; reverse-over-reverse fails (`lax.while_loop` in `_polar_f`). Use jvp-of-grad for `hessian_vp`.
