# rr-nuclear-project: working notes for Claude Code

Core neutronics and passive safety for the Rolls-Royce Advanced Modular
Nuclear Reactor Competition. The team designs a 20 MWe prismatic HTGR
for a grid-independent data centre (Option 1). Arnav owns the tasks
below. Phase 1 is an online progress presentation in early January 2027;
it is judged on quality and range of work done, so a first pass of every
task beats a polished version of one.

## Arnav's tasks from the brief

1. Core design: geometry, moderator, reflector, control and shutdown.
   Criticality and burn-up, with k-effective over life.
2. k-effective below 1 with the shutdown rods inserted for: water
   ingress and flooding, loss of coolant, and one rod missing. Report
   the reactivity margin for each case.
3. Temperature coefficient of reactivity (fuel Doppler, moderator)
   across the whole operating range, shown negative throughout.
4. Passive decay heat removal: no operator, no external power, ideally
   no moving parts, for the full period that matters.
5. Shared with a teammate: transport envelope and shielding mass, and
   the thermal storage interface.

Scored criteria that shape how to work: modelling quality and PEP8,
justified modelling fidelity with assumptions captured, and a record of
what was learnt and how it was applied.

## Environment

- macOS, MacBook Air (no fan). Run one OpenMC job at a time and keep
  the laptop plugged in. Long runs make it hot and it throttles.
- `conda activate openmc-env` before anything. OpenMC 0.16.x.
- `OPENMC_CROSS_SECTIONS` is set in that environment to
  `~/endfb-viii.0-hdf5/cross_sections.xml` (official ENDF/B-VIII.0,
  neutron data at 250, 293.6, 600, 900, 1200, 2500 K).
- No depletion chain file is installed yet. Script 7 needs one from
  openmc.org/data (ENDF/B-VIII.0, thermal spectrum).

## Rules for this repo

- Every number lives in `params.py` with a comment giving its source.
  Mark guesses as PLACEHOLDER. Never hard-code a number in a script.
- `ruff check .` must pass before every commit (line length 79).
- After every run that produces a result, update `README.md`:
  the results log, the assumptions log if anything was assumed, and the
  lessons log if something was learnt or went wrong. Keep superseded
  rows and mark them superseded; do not delete history.
- Results go to `results/*.csv`, figures to `figures/`. OpenMC working
  files go to `runs/<case>/`, which is git-ignored.
- Commit after each working step with a plain message, then push.
- Check geometry before transport. `unit_cell.plot_geometry` samples
  the materials in pure Python and needs no nuclear data. For a new
  model, also compare sampled areas with hand values on a grid finer
  than the smallest feature (a coarse grid aliases the 6 mm compacts).
- Use homogenised compacts for scoping and tuning only. Any number that
  is reported uses explicit TRISO (`--explicit`). The homogenised model
  underestimates k by about 3,000 to 4,400 pcm, and the error depends
  on enrichment.
- Report every k with its uncertainty, and every margin as a reactivity
  difference in pcm with a combined uncertainty.
- Compare two runs only when they differ in one thing.
- For core runs, check the source entropy is level before the active
  batches start; raise `CORE_INACTIVE_BATCHES` if it is not.
- State what was run and what was not. Never report a value that was
  not produced by a run in this repo.

## Decisions that are Arnav's or the team's

Stop and ask before changing any of these. Present the evidence and one
recommendation.

- Fuel kernel and enrichment (working case: UCO, 15.5 wt%)
- Thermal power and cycle efficiency (50 MWt at 40%, awaiting the
  power conversion owner's figure and helium temperatures)
- Core size, shape and power density (18 columns x 5 blocks, 6.24 W/cm3)
- Number and position of control rods
- Whether and how much burnable poison to use
- Refuelling interval and the strategy for 100% availability

## Status at 4 Dec 2026

Scripts 1 to 4 run. All values at 900 K, ENDF/B-VIII.0, UCO 15.5 wt%
unless stated. Full tables are in `README.md` and `results/`.

| Model | Homogenised | Explicit TRISO |
|---|---|---|
| Unit cell k-inf (`unit_cell.py`) | 1.26025 +/- 0.00090 | 1.32381 +/- 0.00097 |
| Fuel block k-inf (`block.py`) | 1.34022 +/- 0.00111 | 1.39750 +/- 0.00092 |
| Core k-eff, rods out (`core.py`) | 1.25783 +/- 0.00071, leakage 9.56% | not run yet |

- Fuel sweep (`fuel_sweep.py`): UO2 and UCO differ by 0.003 to 0.006;
  enrichment gives diminishing returns. See the README lessons log.
- Core excess reactivity is about 20,500 pcm homogenised, so the core
  needs burnable poison or a different fuel loading. Not yet decided.
- Explicit runs: unit cell about 14 min, block 9 min, at roughly
  2,600 particles/s. Homogenised core 2.2 min.

## Known placeholders and weak points

- Control column holes (three per column, 6.15 cm radius, 10.8 cm
  offset) are HTTR-style from memory. Check against the HTTR benchmark
  before trusting rod worths.
- No control rod absorber is modelled yet. Rods are empty holes.
- All temperatures are 900 K. No thermal-hydraulic feedback.
- The six corner sites of each fuel block are plain graphite.
- Axial reflectors are solid graphite with no coolant holes.
- Explicit TRISO in 3D repeats one packed 2 cm slice up the column.
- `add_element("U", enrichment=...)` uses OpenMC's default U-234
  ratio, which is approximate above 5 wt%.

## Next tasks, in order

Each task ends with results in `results/`, a figure where useful, the
README logs updated, and a commit.

1. **Explicit core reference.** `python core.py --explicit`. Record
   k-eff, leakage, and run time. Confirm source entropy has settled.
2. **Script 5, `accidents.py`.** Add a control rod absorber model
   (B4C in graphite, HTTR-style, every dimension in `params.py`).
   Run, explicit, with all rods inserted: nominal, coolant holes
   flooded with water, helium removed, and the highest-worth rod
   withdrawn. Also report total rod worth. Pass: every case below 1,
   with its margin. If a case fails, report it and propose a change;
   do not tune silently.
3. **Script 6, `feedback.py`.** Vary fuel temperature and graphite
   temperature separately over 300 to 1500 K at tabulated library
   temperatures. Fit the coefficient in pcm/K for each interval. Use
   enough histories that each interval's coefficient is resolved.
   Pass: negative throughout.
4. **Script 7, `depletion.py`.** Burn the fuel block at the core power
   density with `openmc.deplete`. Report k against time and burn-up,
   and the time at which the core's excess reactivity runs out after
   allowing for leakage. Scope the run time first and say how long it
   will take before starting.
5. **Burnable poison study.** Use the six corner sites. Show k against
   burn-up with and without poison. This informs a team decision.
6. **Script 8, `decay_heat.py`.** No OpenMC. Decay heat from ANS-5.1
   or Way-Wigner, 1D radial conduction through core, reflector, and
   vessel with temperature-dependent graphite conductivity, radiation
   to a reactor cavity cooling system. Report peak fuel temperature
   against time for a depressurised loss of forced cooling. Pass: below
   1600 C. If it fails, quantify the power density that would pass.
7. **Power distribution.** Mesh tally of fission power in the explicit
   core: axial profile and per-column peaking.
8. Keep `BASELINE.md` current for the team whenever a design number
   changes, and bump its version.

## What Arnav needs from the work

He defends this live in front of Rolls-Royce engineers. After each
task, give him a short plain-language summary: what was run, the
result, what it means for the design, and what is still assumed.
