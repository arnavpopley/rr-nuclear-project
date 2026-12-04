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
