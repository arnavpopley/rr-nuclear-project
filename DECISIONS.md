# Design and modelling decisions

One entry per decision, in order, written when it is made. Each entry
says what was chosen, why, on what evidence, and what a reviewer might
ask about it. Entries are never deleted. A decision that is overturned
gets a new entry that names the one it replaces.

Entry format:

- **Decision:** what was chosen
- **Requirement:** the ID in `REQUIREMENTS.md` it serves
- **Options considered:** including the ones rejected
- **Evidence:** the run, file, or cited source
- **Why:** in plain language
- **Effect:** what else changes because of it
- **Confidence and what would change it**
- **Likely question, and the answer**

---

## D001: Prismatic block and TRISO particle taken from reference designs

- **Date:** 2 Dec 2026
- **Decision:** Use the GT-MHR style standard fuel block (36 cm across
  flats, 79.3 cm tall, 210 fuel holes, 108 coolant holes, 1.8796 cm
  pitch) and an AGR-style TRISO particle (425 um kernel, 100/40/35/40
  um layers, 35% packing).
- **Requirement:** C9, S1, A9
- **Options considered:** Design a new block and particle; adopt a
  published one.
- **Evidence:** Geometry values in `params.py`. The hole counts are
  reproduced by `block.count_sites()`. The dimensions were entered
  from memory of the published designs and have not yet been checked
  against a source document.
- **Why:** The brief scores realism of fabrication, fuel supply, and
  licensing. A block and particle that have been made and tested need
  no new qualification argument.
- **Effect:** Fixes the fuel-to-moderator ratio and the coolant flow
  area per block.
- **Confidence and what would change it:** Medium until the dimensions
  are checked against a cited source. That check is outstanding.
- **Likely question, and the answer:** "Why not optimise the block?"
  Because a new block geometry would need its own fuel qualification,
  which does not fit a 2040 commission date.
- **Update, 4 Dec 2026 (evening): dimensions checked against sources.**
  Every block, particle and control column value in `params.py` now
  carries a citation; full references are in `REFERENCES.md`.
  - Confirmed: block 36 cm across flats, 79.3 cm tall, 1.8796 cm hole
    pitch, 0.635 cm fuel and small coolant holes, 210 fuel, 102 large
    and 6 small coolant holes, six corner burnable poison holes ([N]
    Table I.3). Particle 425 um UCO kernel at 10.5 g/cm3 and 15.5 wt%,
    layers 100/40/35/40 um, 35% packing, 0.6225 cm compact ([S2]
    Table 1, [N] Table I.4). HTTR control column: three 12.3 cm holes,
    centres 10.8 cm from the axis, two for a rod pair and one for the
    reserve shutdown system ([H] pp.70, 80, 247).
  - Corrected: block and reflector graphite 1.74 to 1.85 g/cm3 ([N]
    Table I.3, [S2] Table 2 and Table D-1 note a); compact matrix 1.74
    to 1.45 g/cm3 ([S2] Table 2 and D-2; 1.74 is the thermal-property
    value in [N]); large coolant hole radius 0.79375 to 0.794 cm.
  - Conflict kept open: [N] gives a 35 um inner PyC layer, [S2] 40 um.
    The model keeps 40 um ([S2], the later specification, and the
    value the model already used), so the particle is unchanged.
  - The block is the MHTGR-350 standard element, a GA design that
    shares the GT-MHR block geometry. "GT-MHR" in earlier text means
    this block.
  - Effect: model revision r2 (`params.MODEL_REVISION`). All r1 core,
    block and unit cell values are superseded as absolute numbers;
    the comparisons between them (fuel sweep trends, homogenisation
    error) remain valid as r1 results. The effect of each correction
    on core k is measured in the README results log.
  - Confidence now: high for geometry and densities. The block
    reproduces a published benchmark design; it is not the team's own
    optimised design.

## D002: Working fuel is UCO at 15.5 wt%

- **Date:** 2 Dec 2026, confirmed as working case 4 Dec 2026
- **Decision:** Carry UCO kernels at 15.5 wt% U-235 as the working
  case. Not final.
- **Requirement:** S1, S2, A9
- **Options considered:** UO2 or UCO; 10, 15.5, or 19.75 wt%.
- **Evidence:** `results/fuel_sweep_explicit.csv`. At 900 K, UO2 is
  above UCO by 0.003 to 0.006 in k-infinity. Enrichment adds about
  360 to 380 pcm per percentage point up to 15.5 wt% and 240 to 270
  above it.
- **Why:** Neutronics does not separate the kernels, so the choice
  rests on fuel performance and supply, which a teammate owns. 15.5
  wt% is the mid case and matches the reference particle.
- **Effect:** Sets the uranium loading (731 kg) and burn-up rate
  (25 GWd/tU per full-power year) in `BASELINE.md`.
- **Confidence and what would change it:** Low as a final choice. The
  depletion run decides enrichment, because it sets core lifetime.
- **Likely question, and the answer:** "Why 15.5%?" It is a working
  value until lifetime is calculated; the sweep shows what moving it
  costs or gains.

## D003: Nuclear data library is ENDF/B-VIII.0, official OpenMC build

- **Date:** 4 Dec 2026 (replaces the ENDF/B-VII.1 single-temperature
  library used on 3 Dec)
- **Decision:** Use the official OpenMC ENDF/B-VIII.0 HDF5 library,
  with temperatures interpolated between tabulated values.
- **Requirement:** S2, S7, A3, A4
- **Options considered:** Keep the installed ENDF/B-VII.1 library,
  which had data at 294 K only; install a multi-temperature library.
- **Evidence:** OpenMC log on 3 Dec reported minimum and maximum data
  temperature of 294 K. The 3 Dec results are logged as superseded.
- **Why:** A reactor at 900 K cannot be modelled with room-temperature
  data, and a temperature coefficient needs several temperatures.
- **Effect:** k-infinity for the homogenised cell fell from 1.3576 to
  1.2613. That change mixes temperature and library, so it is not
  quoted as a temperature effect.
- **Confidence and what would change it:** High.
- **Likely question, and the answer:** "How sensitive are you to the
  data library?" Not yet measured on its own. It can be, by rerunning
  one case with a second library.

## D004: Reported numbers use explicit TRISO particles

- **Date:** 4 Dec 2026 (replaces an earlier plan to calibrate a
  corrected homogenised model)
- **Decision:** Homogenised compacts for scoping only. Every reported
  value comes from a model with explicit particles.
- **Requirement:** S2 to S7, A4
- **Options considered:** Homogenise and accept the bias; homogenise
  and apply a fixed correction; calibrate a reactivity-equivalent
  model; model the particles explicitly.
- **Evidence:** Explicit minus homogenised is 3,058 +/- 78 pcm for the
  block and 3,362 to 4,399 pcm for the unit cell, rising as enrichment
  falls (README lessons log). The explicit block run takes 9 minutes.
- **Why:** The bias is larger than the safety margins it would be used
  to demonstrate, and it is not constant, so a fixed correction would
  be wrong. Explicit runs are fast enough to use directly.
- **Effect:** Reference runs take several times longer than scoping
  runs (unit cell: about 14 minutes against about 1).
- **Confidence and what would change it:** High.
- **Likely question, and the answer:** "Did you account for double
  heterogeneity?" Yes, by modelling the particles, and the size of the
  effect was measured at cell and block level.

## D005: One packed slice of particles is repeated up each column

- **Date:** 4 Dec 2026
- **Decision:** Pack particles once in a 2 cm tall slice of compact
  and repeat that slice axially, with the same slice in every fuel
  hole.
- **Requirement:** A4
- **Options considered:** Pack every particle in the core separately
  (about 2 billion); pack one slice and repeat it.
- **Evidence:** Sampling the 3D explicit core gives a particle volume
  fraction of 0.350 overall and 0.345 to 0.350 in each axial quarter,
  against a target of 0.35.
- **Why:** Separate packing is not practical and adds nothing to k.
- **Effect:** A thin particle-free layer at each slice boundary, and
  identical particle positions in every compact.
- **Confidence and what would change it:** Medium to high. The effect
  on k has not been measured; it could be, by changing the slice
  height or the packing seed and comparing.
- **Likely question, and the answer:** "Is your particle distribution
  random?" Within a slice, yes. Between slices it repeats, and the
  sensitivity to that is a test still to run.

## D006: Baseline core is 18 fuel columns of 5 blocks

- **Date:** 4 Dec 2026
- **Decision:** 18 fuel columns in two rings around a central control
  column, 5 blocks high (90 fuel blocks, 3.97 m active height), six
  more control columns in the first reflector ring, graphite reflector
  to 1.70 m radius and 0.79 m top and bottom.
- **Requirement:** C3, S1, S8
- **Options considered:** Fewer, taller columns; more, shorter columns;
  an annular core.
- **Evidence:** 50 MWt at about 6 W/cm3, a typical prismatic HTGR
  power density, needs about 93 blocks. This layout gives 90 blocks at
  6.24 W/cm3. `results/core_keff.csv`: k-effective 1.25783 +/- 0.00071
  with rods out (homogenised), leakage 9.56%.
- **Why:** A first layout to get a full-core result. A tall, slender
  core helps passive heat removal because heat has a short path to the
  vessel wall.
- **Effect:** Sets every envelope and mass figure in `BASELINE.md`.
- **Confidence and what would change it:** Low. The power density is
  borrowed, not derived. The decay heat calculation (S8) decides
  whether it stands, and the rod study decides the control columns.
- **Likely question, and the answer:** "Why this power density?" It is
  the starting value from comparable designs; the passive cooling
  result is what justifies or changes it.

## D007: Thermal power is 50 MWt, on an assumed 40% efficiency

- **Date:** 2 Dec 2026
- **Decision:** Size the core for 50 MWt.
- **Requirement:** C3. Depends on teammate input.
- **Options considered:** None yet; the cycle is a teammate's task.
- **Evidence:** 20 MWe divided by an assumed 0.40.
- **Why:** A thermal power is needed to size anything.
- **Effect:** Every power-dependent number scales with it.
- **Confidence and what would change it:** Low until the power
  conversion owner gives the efficiency and helium temperatures.
- **Likely question, and the answer:** "Where does 40% come from?" It
  is a placeholder for a helium Brayton cycle, awaiting the cycle
  design.

## D008: How the shutdown cases are defined and judged

- **Date:** 4 Dec 2026
- **Decision:** Judge S3 to S5 on the full 3D core with explicit TRISO,
  fresh fuel and no xenon, at the cold state (293.6 K everywhere),
  which is the most reactive state a shut-down core reaches if the
  temperature coefficient is negative (S7 checks that). A case passes
  when k + 3 sigma < 1. The design target is a margin of at least
  1,000 pcm (1% dk/k) after 3 sigma, with the highest-worth rod pair
  stuck out. The cases:
  - flooding (S3): every gas space (coolant holes, compact gaps, empty
    rod holes and the gaps inside rods) full of water, at the density
    that gives the highest k, found by a density sweep;
  - loss of coolant (S4): every gas space void;
  - one rod missing (S5): the rod pair of the highest-worth control
    column fully out (a "rod" here is the pair in one column, which is
    stricter than one single rod), found by withdrawing each kind of
    site in turn;
  - nominal rods-in, hot (900 K) and cold, for reference and the total
    rod worth.
- **Requirement:** S3, S4, S5, S6
- **Options considered:** Hot state only (less reactive, so not
  bounding); cold state; equilibrium xenon (would flatter the margin
  and xenon decays after shutdown, so it was rejected); k < 1 on the
  mean alone (does not cover statistics); a 1% margin as the target,
  as HTTR and the MHTGR use.
- **Evidence:** HTTR design criterion: shutdown margin above 0.01
  dk/k with the highest-worth pair stuck out ([H] p.71). MHTGR: the
  required 1% shutdown margin ([N] p.13). Cold state and density sweep
  are standard bounding practice; the density sweep is needed because
  `results/core_keff.csv` shows the core gains reactivity with more
  graphite (+1,291 +/- 69 pcm for 1.74 to 1.85 g/cm3), so it is
  under-moderated and partial flooding may be the worst case.
- **Why:** The brief asks for k below 1; a reviewer will ask "at what
  temperature, with what xenon, and how sure". Cold, clean and 3 sigma
  answers all three on the safe side.
- **Effect:** Seven explicit core runs per design iteration (about 14
  minutes each). Water in graphite pores is not modelled (the graphite
  stays at its dry density); it is listed as an open risk.
- **Confidence and what would change it:** High for the method. A
  positive temperature coefficient anywhere below 900 K would mean the
  most reactive state is not cold and the cases would be rerun there.
- **Likely question, and the answer:** "Why cold and xenon-free?"
  Because that is the most reactive state the shut-down core can be
  in, so a margin there covers every other shut-down state.

## D009: Nineteen control columns: the centre plus all 18 first-ring reflector sites

- **Date:** 4 Dec 2026
- **Decision:** Put an HTTR-type control column (two rods and a reserve
  shutdown channel) at every site of the first reflector ring (18) as
  well as the centre, instead of the centre plus six corners. 19 rod
  pairs in all. Replaces the control layout of D006.
- **Requirement:** S3, S4, S5, S1
- **Options considered:** Keep 7 columns; 90% B-10 rods; count the
  reserve shutdown pellets as part of the shutdown mechanism; put
  control columns inside the fuel rings (fewer fuel columns, higher
  power density, worse for S8); 19 columns.
- **Evidence:** Homogenised scoping, cold, `results/accidents.csv`
  (r2 rows tagged with the option). Baseline rods in: k = 1.140, rod
  worth about 12,600 pcm against about 24,900 pcm cold excess; the
  centre pair alone is worth about 7,800 pcm. One change at a time,
  rods in cold: 19 columns k = 0.949 (worth about 29,300 pcm); reserve
  pellets k = 1.094; 90% B-10 k = 1.126. HTTR uses 16 rod pairs, 9 of
  them in the reflector, for 30 fuel columns ([H] p.70); the MHTGR-350
  uses 30 rods for 66 columns ([N] Table I.2).
- **Why:** By far the largest gain, using a proven rod and column, with
  no change to the fuel. Enriched boron adds little because the rods
  are already nearly black to thermal neutrons.
- **Effect:** 19 drive mechanisms for 18 fuel columns, more than the
  reference plants per fuel column. The replaceable reflector ring is
  all control columns. Stuck-rod scan: centre out k = 1.107, ring sites
  0.951-0.957, so the centre stays the highest-worth pair and this
  layout alone does not pass S5 (needs D010).
- **Confidence and what would change it:** Medium. A full explicit
  rod worth confirms it. Fewer columns would do if the excess were
  lower (a lower enrichment, see task 4).
- **Likely question, and the answer:** "Isn't 19 rod drives a lot?"
  Yes for the core size; the alternative is less excess reactivity,
  which D010 also buys, and the count can come down once the burn-up
  study fixes the enrichment.

## D010: Burnable poison in every fuel block, working loading 0.05

- **Date:** 4 Dec 2026
- **Decision:** Fit the MHTGR-350 lumped burnable poison (B4C particles
  in graphite compacts, six corner holes per block) with a particle
  packing fraction of 0.05, less than half the MHTGR value of 0.109.
  Working value: task 5 sets the final loading from burn-up.
- **Requirement:** S5, S3, S2
- **Options considered:** No poison; MHTGR loading 0.109; 0.03; 0.05;
  count the reserve shutdown pellets in the shutdown cases instead.
- **Evidence:** Homogenised scoping with the D009 layout, cold unless
  stated:

  | Poison packing | Rods out hot | Centre stuck, rods only | Centre stuck, rods and pellets |
  |---|---|---|---|
  | 0.109 (7-column layout) | rods out cold 1.024 | | |
  | 0.03 | 1.107 | 0.982 | 0.868 |
  | 0.05 | 1.047 | 0.938 | 0.830 |

  The homogenised model reads about 2,000-2,300 pcm low (D004), so
  0.03 would fail the stuck-rod case with rods alone, and 0.109 would
  leave the hot core subcritical.
- **Why:** 0.05 lets the rods alone meet the stuck-rod case, so the
  reserve pellets stay an independent backup not counted in S5, as in
  the HTTR criterion. It keeps a hot excess (about 7,000 pcm explicit,
  estimated) for xenon and operation, and the poison burns out to give
  back reactivity later in life.
- **Effect:** BOL excess falls; task 5 must check the shutdown margin
  at the most reactive point in life, not only at BOL. Feedback and
  depletion now use the poisoned core.
- **Confidence and what would change it:** Low as a final value;
  medium as a direction. The burn-up study sets it.
- **Likely question, and the answer:** "Why not count the reserve
  shutdown system?" It is a backup; the rods alone pass, and with the
  pellets the margin is about 20,000 pcm more.

## D011: Decay heat model: ANS-1973 curve plus 10%, 1D radial at the peak plane

- **Date:** 4 Dec 2026
- **Decision:** For the depressurised loss of forced cooling, use the
  tabulated ANS-5.1/N18.6 curve for long operation times 1.10, and a 1D
  radial conduction model at the plane of peak power with no axial
  conduction, irradiated H-451 conductivity (3e25 n/m2), and radiation
  only (no gas conduction or convection) across the gaps and from the
  vessel to a 30 C RCCS.
- **Requirement:** S8, A4
- **Options considered:** Way-Wigner with the operating time; the ANS
  curve fit of Glasstone and Sesonske; the tabulated curve. 2D r-z
  model; 1D at the peak plane.
- **Evidence:** `tests/test_decay_heat.py`: the fit is 4-8% below the
  table between 1e3 and 1e5 s, and the solver matches the Bessel
  series for a cooling cylinder within 1%. MHTGR-350 check
  (`python decay_heat.py --mhtgr`): 1,453 C at 90 h at the average
  plane against about 1,370 C at 55 h published ([K89]), so the model
  reads high, as a model without axial conduction should.
- **Why:** The table is the standard itself, long operation covers any
  refuelling interval, and every simplification errs on the hot side.
- **Effect:** `results/decay_heat_summary.csv`: peak 1,313 C at 8.8 h,
  273 C under the limit; the vessel peaks at 394 C. The largest
  sensitivity is the initial fuel temperature (1,100 C start gives
  1,468 C), which depends on teammate helium temperatures.
- **Confidence and what would change it:** Medium. Axial peaking (task
  7) and the helium temperatures from the power cycle owner are still
  placeholders. Depends on teammate input.
- **Likely question, and the answer:** "Why does the peak come at 9
  hours, not 2-3 days as in the MHTGR?" The core is small (0.82 m
  equivalent radius against 1.75 m), so heat reaches the reflector in
  hours; the peak is set by stored heat and the first hours of decay
  heat.

## D012: Over-moderated fuel loading: 10% packing at 19.75 wt%, poison 0.02

- **Date:** 5 Dec 2026
- **Decision:** Cut the TRISO packing fraction from 0.35 to 0.10, raise
  enrichment from 15.5 to 19.75 wt% (the HALEU limit), and lower the
  burnable poison packing to 0.02. Replaces the fuel loading of D002
  and the poison loading of D010; keeps D009 (19 control columns).
- **Requirement:** S3 (flooding), S4, S5, C2
- **Options considered:** Keep 0.35 and add absorber (reserve pellets,
  90% B-10): flooded k 1.228 and 1.223, homogenised. Packing 0.20 at
  15.5 wt%: hot k 0.984, flooded 1.075. Packing 0.15 and 0.12 at 19.75
  wt%, with and without poison: flooded 1.002 to 1.206. Packing 0.10 at
  19.75 wt% with poison 0.02 or 0.03. Declare flooding not credible on
  a dry site (rejected: the brief asks for it, D008).
- **Evidence:** `results/accidents.csv` scan rows (homogenised), then
  explicit for the chosen point: rods out hot k = 1.11620 +/- 0.00077,
  flooded (full density, rods in, cold) k = 0.95823 +/- 0.00065, a
  margin of 4,359 +/- 70 pcm. Homogenised the same two were 1.086 and
  0.972.
- **Why:** At 35% packing the lattice is under-moderated, so water adds
  moderation next to the fuel and rods in the columns cannot reach the
  extra thermal neutrons. With far less fuel per unit of graphite the
  lattice is over-moderated: water then mainly absorbs, and the poison
  inside each block gains worth when the spectrum softens. 19.75 wt%
  restores the excess that the smaller fuel load loses.
- **Effect:** Uranium falls to roughly 210 kg (from 731), so specific
  power and burn-up rate rise about 3.5 times and the core lifetime
  shortens: tasks 4 and 5 measure it. HALEU at 19.75 wt% is the fuel
  the US programmes plan to supply, but supply is thinner than for
  lower enrichments (A9). Every r3 and earlier result is superseded as
  a design value.
- **Confidence and what would change it:** Medium. The water sweep and
  all seven explicit cases follow. A short lifetime may push towards a
  slightly higher packing with more poison, bounded by flooding.
- **Likely question, and the answer:** "Why so little fuel?" Because
  the brief requires subcriticality when flooded, and only an
  over-moderated lattice gets there with rods outside the fuel.

## D013: Packing fraction 0.08: partial flooding is the bounding case

- **Date:** 5 Dec 2026
- **Decision:** Lower the TRISO packing from 0.10 to 0.08, keeping 19.75
  wt% and poison 0.02. Replaces the packing in D012.
- **Requirement:** S3
- **Options considered:** At the worst water density of r4 (0.4 g/cm3),
  homogenised: poison 0.03 (hot 1.016, flooded 1.003); packing 0.08
  with poison 0.01 (1.146, 1.018) or 0.02 (1.038, 0.966); reserve
  pellets counted (1.086, 1.007).
- **Evidence:** r4 water sweep (homogenised): k 0.841 at 0.02 g/cm3,
  peak 1.037 at 0.4, 0.972 at full density. Explicit r4 at 0.4 g/cm3:
  k = 1.03635 +/- 0.00071, **failed**. Scan rows in
  `results/accidents.csv`.
- **Why:** Only the lower packing passes partial flooding. The scan
  shows the worst flooded k tracks the hot excess: the flooding
  requirement caps the reactivity the core can start with.
- **Effect:** Uranium about 167 kg; hot excess estimated at about 6,500
  pcm explicit; short cycles. The cycle length and the 100% availability
  strategy now hinge on the burn-up results (tasks 4 and 5).
- **Confidence and what would change it:** Medium; the r5 sweep and
  explicit cases follow. A different block design (smaller coolant
  holes, or poison designed to gain worth under flooding) could relax
  the cap; that is outside this repo's fixed reference block.
- **Likely question, and the answer:** "Why not count the reserve
  shutdown pellets?" They are in the control columns, which flooding
  decouples from the fuel: they only bought about 3,000 pcm.

## D014: Depletion burn-up range 60 MWd/kg in 20 steps

- **Date:** 5 Dec 2026
- **Decision:** Burn the block to 60 MWd/kg in 20 steps (finer from 10
  to 20 MWd/kg) instead of 120 MWd/kg in 30 steps.
- **Requirement:** S2 (k over life); the CLAUDE.md limit of 4 h per run.
- **Options considered:** Leave as is (about 4.5 h per case, needs a
  yes); fewer particles per solve (larger error on k, which sets the
  lifetime); shorter burn-up range (chosen).
- **Evidence:** `python depletion.py --scope`: 13.3 min for one step,
  three transport solves at 4.4 min. The block k fell from 1.719 to
  1.683 in the first 0.1 MWd/kg (xenon). The r5 core is critical when
  the block k falls to about 1.616 (k_core = k_block x 1.06394 /
  1.71934), so the core runs out long before 60 MWd/kg (200 full-power
  days at 299 W/gU).
- **Why:** Keeps each run under the 4 h limit without loosening the
  statistics on k.
- **Effect:** No change to `BASELINE.md`. If the lifetime estimate lands
  past about 50 MWd/kg, the range is extended by a restart.
- **Confidence and what would change it:** High.
- **Likely question, and the answer:** "Why stop at 60 MWd/kg when TRISO
  is qualified far beyond that?" The reactivity limit is reached first;
  the run only needs to pass the point where the core becomes subcritical.
- **Amendment, 5 Dec 2026 11:10:** the full run slowed to about 8 min
  per transport solve (the laptop throttles under sustained load), so
  each case takes about 5.5 h to 60 MWd/kg. Runs past the 4 h limit
  were approved; both cases run the full range above.
- **Amendment, 6 Dec 2026 02:45:** the expectation above was wrong for
  the poisoned core. Its k rises from day 10 and is 1.09101 +/- 0.00066
  at 60 MWd/kg (direct core run), so the lifetime lies past the main
  run. As planned under "Effect", the run is extended by restart:
  `python depletion.py --extend --poison`, 9 steps of 10 MWd/kg to 150
  MWd/kg (`params.DEPLETION_EXTEND_MWD_KG`), about 4-5 h. The answer to
  the likely question changes: the run stopped at 60 MWd/kg on a
  wrong expectation, which the direct core series caught.

## D015: Keep the r5 burnable poison; no redesign for now

- **Date:** 6 Dec 2026
- **Decision:** Keep B4C particles at 2% packing in the six corner holes
  (r5) rather than redesign the poison for slower burnout.
- **Requirement:** S3-S6 through life (shutdown margins at every point
  of the cycle); S2.
- **Options considered:** Leave as is (chosen); larger B4C kernels
  (150 or 250 micrometre radius) that burn out more slowly and flatten
  k over life; a flooding-limited short cycle.
- **Evidence:** The redesign was planned because the core excess rises
  with burn-up and partial flooding was the tightest case at BOL. The
  200-day shutdown runs (README shutdown log) show the opposite for
  flooding: margin 12,376 +/- 80 pcm against 3,887 +/- 78 at BOL. The
  stuck rod is now tightest at 4,861 +/- 87 pcm, still well above the
  1,000 pcm target. Every case passes at 200 days.
- **Why:** No requirement fails, and the poison is the MHTGR-350 lumped
  burnable poison design ([S2] Table 2), closer to a built design than a
  modified particle. A redesign would cost a full rerun of every case
  for no requirement gained.
- **Effect:** No change to `BASELINE.md` design numbers. The rising
  excess means the control rods carry more of the reactivity late in
  life (hot excess 6,010 pcm at BOL, 8,340 pcm at 200 days); rod worth
  covers it (47,141 +/- 155 pcm hot at BOL).
- **Confidence and what would change it:** Medium. 200 days is not the
  peak of the excess. If the shutdown cases at the peak-excess step of
  the extension fail or drop below 1,000 pcm, the poison redesign comes
  back. The flooding worst density was set on fresh fuel and not
  re-swept for burnt fuel.
- **Likely question, and the answer:** "Your excess rises through life;
  isn't that a control problem?" Yes, it is handled by rods, and the
  shutdown cases are checked at the burnt state. A flatter curve would
  need slower-burning poison; it is the known next step if margins fall.

- **Amendment (6 Dec 2026, stuck-rod burn-up scan):** The stuck rod was
  checked only at 200 days, the hot rods-out excess peak. Runs at 117 to
  234 days (Np-239 decayed, README shutdown log) show the tightest
  stuck-rod point is earlier: 4,303 +/- 77 pcm at 167 days, with a flat
  bottom of 4,300-4,560 pcm from 134 to 167 days. Still over four times
  the 1,000 pcm target, so the decision stands. The flooding worst
  density was re-swept for burnt fuel (worst 11,140 +/- 85 pcm at 0.2
  g/cm3), so the last sentence of the confidence item above no longer
  applies. `BASELINE.md` v0.9.

## D016: Refuelling interval 300 full-power days, whole core; availability needs a second unit

- **Date:** 6 Dec 2026
- **Decision:** Plan a whole-core reload every 300 full-power days
  (about 90 MWd/kgU). Meet the 100% capacity factor at plant level with
  two reactor units, refuelled at different times, rather than by the
  core alone. Provisional and **depends on teammate input** (thermal
  storage, Alan; plant layout and cost, team).
- **Requirement:** C4 (100% capacity factor, no planned outage), C2
  (60-year life), S2.
- **Options considered:**
  1. Leave as is (one reactor, whole-core reload): every reload is a
     planned outage, so C4 fails.
  2. A longer-life core: needs more uranium per block, and the packing
     is capped at 8% by partial flooding (D013), so the lifetime cannot
     be stretched much without failing S3. Reduces the number of
     outages but never removes them.
  3. Online refuelling: not available to a prismatic block core (C9
     fixes prismatic); a pebble bed would refuel online but breaks C9.
  4. Thermal storage carries the load through the outage: the outage
     length is not established in this repo (no source opened), and
     any refuelling outage of days or weeks at 20 MWe means very large
     storage. Kept as a partner to option 5, for short gaps.
  5. Two units with staggered reloads (chosen): the plant keeps
     producing while one unit refuels.
- **Evidence:** Lifetime 335.1 full-power days (100 MWd/kg), from the
  direct full-core series (README depletion log). Statistical 3-sigma
  range 333-337 d. The modelling simplifications (core-average burnt
  composition, isothermal 900 K, rods out) are not quantified and could
  move the lifetime by more than that. A published refuelling outage
  length was searched for but not obtained (the IAEA ARIS document
  returned 404), so no outage length is assumed.
- **Why:** 300 days keeps about 10% in hand against the unquantified
  modelling error. The availability choice follows from C4 alone: a
  single core that must stop to refuel cannot give 100%.
- **Effect:** `BASELINE.md` v0.7 gives the interval. Over 60 years at
  full power, that is 73 core loads per unit (167 kg U each, about
  12 t U per unit; amended in the final audit section: the total is
  per plant), which Nathan needs for waste. Two units double the
  core count for Alan (transport) and Aarna (siting). Whether each unit
  is 20 MWe (full redundancy) or 10 MWe (each smaller, with storage to
  cover) is a team decision; the core design here is for 50 MWt.
- **Confidence and what would change it:** Medium. A fuel burn-up limit
  below 90 MWd/kg (Helena) would shorten the interval. A refuelling
  outage short enough for thermal storage to cover would allow one
  unit.
- **Likely question, and the answer:** "Why not just build a bigger
  core that lasts longer?" The packing that would add lifetime makes a
  partially flooded core go critical with rods in (D013); a bigger core
  of the same packing changes leakage and needs the full safety set
  rerun. Neither removes the outage, so C4 needs a second unit either
  way.

## D011 amendment and D008 note, 6 Dec 2026 (independent review)

- **D011:** "every simplification errs on the hot side" was not
  supported and is withdrawn. Known gaps that could run cold: the
  ANS-1973 curve is for U-235 fission products only, so decay heat from
  U-239 and Np-239 and the plutonium share of fissions at 100 MWd/kg
  are not included (they use up part of the 10% margin); the cavity
  cooling system is a fixed 30 C sink with no failure case; the
  initial fuel temperature (900 C) does not match the 900 K neutronics
  state. The vessel peak (383 C; 373 C in the corrected model) has
  not been checked against a vessel
  steel limit from a source. Logged in the README assumptions log.
- **D008:** cold was taken as the bounding shutdown state using the
  dry, rods-out temperature coefficient. The hot flooded and hot
  stuck-rod cases are now run to test it (README shutdown log).

## Final audit amendments, 6 Dec 2026

A full read of the code, the model and every logged result, after the
independent review. Each item names the decision it amends. No design
value changes; three reported numbers do (`BASELINE.md` v1.0).

- **D011 (decay heat model): two errors corrected, peak 1,339 C.**
  (1) The radiation gaps were looked up by zone position. When the fuel
  zone was split into two rings, each gap moved one zone inwards: a gap
  appeared between the replaceable and permanent reflector, and the
  downcomer gap between barrel and vessel was treated as contact. (2)
  The first ring outside the fuel was solid graphite in the model; since
  D009 it is 18 control columns with 32% of their area in holes. With
  both corrected the reference case peaks at 1,339 C at 10.5 h (was
  1,279 C at 8.1 h): the gap error alone was worth -20 C, the holes
  +80 C. It still passes the 1,600 C limit, by 261 C. The limit is
  reached at 66.9 MWt (was 74.6). The tightest sensitivity, axial
  peaking 1.6, now reaches 1,579 C, so the decision's "passes with
  margin" holds for one adverse input at a time, not for two together.
  The power shape used is for rods fully out; the operating rod
  position, which raises the axial peak, is the main open item for S8.
  The earlier results in this entry (1,313 C, 1,279 C, 1,285 C) are
  superseded.
- **D008 (shutdown cases): the flooding case now bounds where the
  water sits.** D008 put water in every gas space at one density.
  Water in the fuel blocks only, with dry control columns, is about
  500 pcm more reactive (README shutdown log): worst margin 3,379 +/-
  75 pcm at 0.4 g/cm3, against 3,887 +/- 78 for even flooding. Water in
  the control columns only is close to the dry core. S3 is judged on
  the fuel-only arrangement from now on. It passes and meets the 1,000
  pcm target. A part-height flood is not modelled.
- **D013 (packing 0.08):** unchanged. The margin that packing 0.08
  buys is 3,379 pcm on the bounding arrangement, not 3,887.
- **D016 (refuelling and two units): fuel totals are per plant.** "73
  core loads per unit (about 12 t U per unit)" holds only for one unit
  carrying the whole load. The total follows from the energy delivered
  (50 MWt for 60 years at 90 MWd/kg discharge): 73 loads, about 12 t of
  uranium, for the plant, however many units share it. Two units take
  about 36 loads each, and each core then stays in for about twice as
  long in calendar time. Two units double the number of cores on site
  and in transport at any one time, not the fuel used.
- **D005 (repeated particle slice):** the sensitivity it said was
  still to run has been run: a second packing seed changes the core k
  by -9 +/- 90 pcm (README feedback log). Confidence: high.
- **D014 and S2 (burn-up):** the burn-up run normalises power with
  OpenMC's fission Q-values, 194 to 195 MeV per fission (worked out from
  the results). Energy from neutron capture is not credited, so the
  model burns about 3% more fuel per MWd than a 200 MeV accounting and
  the 335-day lifetime is slightly pessimistic. Logged as an
  assumption; no rerun.
- **Checked and found correct in the audit:** uranium mass in the
  burn-up model (46.82 g in the slice against 46.83 by hand), specific
  power 299.2 W/gU, burn-up to days conversion, the restart join of the
  extended run, the burnt-composition swap into the core (atom
  densities, xenon removal, Np-239 to Pu-239), every inventory number
  in `BASELINE.md` by independent hand formulas, rod worths from the
  logged k values, and all 30 explicit r5 rows of
  `results/accidents.csv` against the README tables.

