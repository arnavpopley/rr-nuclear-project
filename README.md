# rr-nuclear-project

Core neutronics for the Rolls-Royce Advanced Modular Nuclear Reactor
Competition: a 20 MWe prismatic HTGR for a data centre (Option 1).

## Key results at a glance

One page for the team: the current design (r5) and every number to work
from, as of 6 Dec 2026. The numbers are the same as in
[BASELINE.md](BASELINE.md) v1.1, which adds the change history and the
caveats in full.

How firm a number is: **Firm** = counted, or taken from the benchmark
documents and checked by tests. **Working** = right for the model, and
scales with the 50 MWt assumption. **Placeholder** = assumed until an
input or a study replaces it.

### Design

| Item | Value | How firm | Where it is written |
|---|---|---|---|
| Output | 20 MWe; 50 MWt on an assumed 40% cycle efficiency | Working, Nathan to confirm | [DECISIONS.md](DECISIONS.md) D007 |
| Fuel | UCO TRISO, 425 um kernel, 19.75 wt% U-235 (HALEU), 8% packing in the compact | Enrichment and packing are set by the flooding case; the kernel is a working case, Helena to confirm | D002, D012, D013 |
| Fuel block | MHTGR-350 standard block: 36 cm across flats, 79.3 cm tall, 210 fuel holes, 108 coolant holes, H-451 graphite | Firm | D001; [REFERENCES.md](REFERENCES.md) |
| Core | 18 fuel columns x 5 blocks = 90 fuel blocks; active height 3.97 m; fuel region 1.65 m across | Working design, not optimised | D006 |
| Control | 19 control columns (1 central, 18 around the fuel), each with a rod pair and a reserve shutdown channel | Set by the stuck-rod case | D009 |
| Burnable poison | B4C particles in the 6 corner holes of every fuel block, 2% packing | Kept after the burn-up study | D010, D015 |
| Reflector | Graphite, 0.88 m at the side, 0.79 m top and bottom | Placeholder | `params.py` |
| Helium | 7 MPa; 900 K everywhere in the neutronics | Placeholder, Nathan to confirm | `params.py` |

### Life and refuelling

| Item | Value | How firm | Where it is written |
|---|---|---|---|
| **Core life** | **335 full-power days** (100 GWd/tU): where the core can no longer stay critical | Working | [Depletion log](#depletion-results-log-depletionpy); `results/depletion_core_with_poison_r5.csv` |
| **Refuelling interval** | **Whole core every 300 full-power days** (90 GWd/tU average at discharge) | Working; shortens if Helena's burn-up limit is below 90 | D016 |
| Continuous operation | One core must stop to refuel, so 100% availability needs two units refuelled at different times | Team decision pending: 2 x 20 MWe, or 2 x 10 MWe plus storage | D016; [REQUIREMENTS.md](REQUIREMENTS.md) C4 |
| Fuel over 60 years | 73 core loads, about 12 t of uranium, for the plant in total | Working | D016 and its final audit amendment |
| Burn-up rate | 109 GWd/tU for each year at full power; specific power 299 kW per kg of uranium | Working | `inventory.py` |
| Burn-up of the hottest block | Up to about 120 GWd/tU at the reload | Upper estimate; burn-up is not tracked block by block | [BASELINE.md](BASELINE.md) |

### Safety results

| Item | Value | How firm | Where it is written |
|---|---|---|---|
| Excess reactivity, rods out, hot | k = 1.06394 +/- 0.00072 fresh (6,010 pcm); lowest 1.031 at 10 days; highest 1.091 at 200 days | Working | [Depletion log](#depletion-results-log-depletionpy) |
| Total rod worth | 47,141 +/- 155 pcm hot, 38,548 +/- 138 pcm cold | Working | [Shutdown log](#shutdown-results-log-accidentspy) |
| Shutdown margin, flooded | 3,379 +/- 75 pcm (worst arrangement and water density) | Working | [Shutdown log](#shutdown-results-log-accidentspy); `results/accidents.csv` |
| Shutdown margin, one rod pair stuck | 4,303 +/- 77 pcm (worst point in life, 167 days) | Working | [Shutdown log](#shutdown-results-log-accidentspy) |
| Shutdown margin, loss of coolant | 26,701 +/- 114 pcm | Working | [Shutdown log](#shutdown-results-log-accidentspy) |
| Temperature coefficient | Negative throughout: -7.8 to -8.6 pcm/K fresh, -4.9 to -8.3 pcm/K at end of life | Working | [Feedback log](#feedback-results-log-feedbackpy); `results/feedback_coefficients.csv` |
| **Maximum fuel temperature, accident** | **1,339 C** at 10.5 h in a depressurised loss of cooling, against a 1,600 C limit; the limit is reached at about 67 MWt | Working; helium temperatures are placeholders | [Decay heat log](#decay-heat-results-log-decay_heatpy-no-openmc); `results/decay_heat_summary.csv` |
| Maximum fuel temperature, normal operation | Not calculated yet (needs the helium temperatures). Placeholders: 900 C in the fuel zone at the hottest plane as the start of the accident case; 900 K everywhere in the neutronics | Placeholder | `params.py` (`INITIAL_FUEL_ZONE_C`, `FUEL_TEMPERATURE`); [Assumptions log](#assumptions-log) |

All shutdown margins are with every rod in, cold, no xenon; the pass
mark is k below 1 and the target is 1,000 pcm.

### Numbers for the team

| Item | Value | How firm |
|---|---|---|
| Coolant flow area | 209.6 cm2 per block, 0.377 m2 for the core | Firm |
| Coolant channels | 108 per column (102 at 15.9 mm, 6 at 12.7 mm), 1,944 in total | Firm |
| Power density | 6.24 W/cm3 | Working |
| Power per fuel block | 556 kW on average; about 750 kW in the hottest block (765 kW at end of life) | Working |
| Power shape | Axial peak 1.22 at the mid-plane; inner ring of fuel columns 1.10 times the mean, outer ring 0.95; hottest block 1.34 (1.38 at end of life) | Working; for rods fully out |
| Power per TRISO particle | About 112 mW on average, 150 mW in the hottest block | Working |
| Uranium | 1.86 kg per block, 167 kg in the core, of which 33 kg is U-235 | Firm; assumes fuel over the full block height |
| TRISO particles | About 5.0 million per block | Firm |
| Core envelope | 3.40 m diameter, 5.55 m tall: graphite only, no vessel, barrel or shielding | Placeholder |
| Core mass | About 85 t (82 t graphite, 2.9 t fuel compacts): graphite and fuel only | Placeholder |
| One fuel block | About 127 kg | Firm |

### Still needed from the team

| From | What | Why it matters |
|---|---|---|
| Nathan | Cycle efficiency; helium inlet and outlet temperatures; helium pressure | Efficiency sets the thermal power, so every Working number scales with it; the temperatures set the fuel temperature in normal operation |
| Helena | Kernel choice; qualified limits on burn-up, particle power and fuel temperature; whether compacts at 8% packing have been made; HALEU supply for 2040 | A burn-up limit below 90 GWd/tU shortens the refuelling interval; the other limits confirm the fuel can take this core |
| Alan | Whether 3.40 m plus vessel and shielding fits road and rail limits; the thermal storage choice | A tighter limit means a smaller core diameter; storage decides whether smaller units are possible |
| Aarna | Any limit on the number of units or the footprint | Two units are needed for 100% availability |
| Whole team | 2 x 20 MWe, or 2 x 10 MWe plus storage | Sets the unit size and count; the core here is the 50 MWt (20 MWe) unit |

### Not done yet

- Fuel temperature in normal operation.
- Load step (10%) and ramp (2% per minute): needs a kinetics model.
- Control rod position at power, which raises the axial power peak.
- A run of the model against a measured core, such as the HTTR.
- Vessel, core barrel and shielding (envelope, mass and neutronics).

## Where everything is

| File or folder | What it holds | Go here for |
|---|---|---|
| [BASELINE.md](BASELINE.md) | The same team numbers as the key results above, with the change history, the caveats in full and a note for each teammate | What changed between versions, and why |
| [REQUIREMENTS.md](REQUIREMENTS.md) | Every requirement from the brief, its status (met, in progress, not done) and the evidence | Whether a requirement is met, and by what |
| [DECISIONS.md](DECISIONS.md) | Each design decision (D001 to D016, then amendments): options, evidence, reason, likely question | Why the design is the way it is |
| This README | The logs: [computational record](#computational-record), [assumptions](#assumptions-log), results ([core](#core-and-safety-results-log), [shutdown](#shutdown-results-log-accidentspy), [feedback](#feedback-results-log-feedbackpy), [burn-up](#depletion-results-log-depletionpy), [power](#power-distribution-results-log-powerpy), [decay heat](#decay-heat-results-log-decay_heatpy-no-openmc)) and [lessons](#lessons-log) | What was run, with the exact command; what was assumed; what went wrong and how it was caught |
| [REFERENCES.md](REFERENCES.md) | Every source cited, with links, and the conflicts between sources | Where a dimension or property comes from |
| `params.py` | Every input number, each with its source or marked PLACEHOLDER | The value behind any result |
| `results/` | One CSV per study; `run_checks.csv` holds the statistical checks of every run | The raw numbers behind a table |
| `figures/` | Plots of the shutdown cases, temperature feedback, burn-up, power shape and decay heat | Slides |
| `unit_cell.py`, `block.py`, `core.py` | The model, from one coolant cell to the whole core | How the geometry and materials are built |
| `accidents.py`, `feedback.py`, `depletion.py`, `power.py`, `decay_heat.py` | One script per study: shutdown cases, temperature coefficients, burn-up and lifetime, power shape, passive decay heat | Rerunning a result |
| `inventory.py`, `checks.py`, `compute_record.py`, `tests/` | Masses and counts for the team sheet; geometry and statistics checks; the run-time record; the tests | Checking the model |

## Setup

Needs OpenMC with the ENDF/B-VIII.0 HDF5 library, and
`OPENMC_CROSS_SECTIONS` pointing at its `cross_sections.xml`.

```
ruff check .                         # PEP8 check before every commit
python unit_cell.py --plot-only      # check the geometry first
python unit_cell.py                  # explicit TRISO, k_inf
python unit_cell.py --homogenised    # smeared compact, k_inf
python fuel_sweep.py --homogenised   # 6 cases, about 1 minute each
python fuel_sweep.py                 # same 6 cases, explicit TRISO, slow
python block.py --plot-only          # full fuel block, check the hole map
python block.py                      # block k_inf, homogenised compacts
python block.py --explicit           # block k_inf, explicit TRISO, slow
python core.py --plot-only           # full core, check the layout
python core.py                       # core k_eff, rods out, homogenised
python core.py --explicit            # core k_eff, rods out, explicit TRISO
python core.py --set NAME=VALUE      # one-parameter sensitivity run
python checks.py runs/<case>/statepoint.250.h5   # entropy, estimators
python inventory.py                  # masses, counts, flow areas
python -m pytest                     # countable facts and areas
```

Each run writes its OpenMC files to its own folder under `runs/`.

## Computational record

What each study cost to run, so that any result can be repeated with a
realistic time budget, and so the choice between explicit and
homogenised models can be judged against its cost. All runs were on one
laptop (Apple M5, 10 cores, 16 GB), one OpenMC job at a time.
Regenerate the table with `python compute_record.py` (writes
`results/compute_record.csv`).

| Study | Transport solves | Neutron histories | Hours |
|---|---|---|---|
| Fuel block burn-up (depletion) | 101 | 35 million | 16.9 |
| Shutdown and flooding cases | 133 | 334 million | 8.5 |
| Temperature coefficients | 25 | 66 million | 4.8 |
| Burnt-fuel full core (k over life) | 13 | 32 million | 3.4 |
| Core reference runs | 6 | 15 million | 0.6 |
| Power distribution | 2 | 5 million | 0.4 |
| **Total** | **280** | **488 million** | **34.7** |

- A transport solve is one OpenMC eigenvalue calculation. Histories
  count every batch, inactive ones included.
- The burn-up runs dominate the time: every step needs two full
  transport solves of the explicit block (predictor and corrector), and
  the poisoned block, with about 550 nuclides per burnt material, runs
  about twice as slow per solve as the fresh one.
- Homogenised runs (1-2 minutes each for the core) were used to scan
  designs and pick worst cases; every reported number was then rerun
  with explicit TRISO (about 10-15 minutes each for the core). Of the
  shutdown runs above, the homogenised scans are most of the count and
  little of the time.
- Not counted: the unit-cell, block and fuel-sweep runs of 2-4 Dec,
  which predate the run log, and the decay-heat model (no OpenMC, about
  6 minutes a run).

## Assumptions log

Every number is defined in `params.py`. Record every change of
assumption here with the date and the reason.

| Date | Assumption | Value | Source or reason | Status |
|---|---|---|---|---|
| 2026-12-02 | Cycle efficiency | 0.40 | Typical helium Brayton | Placeholder until power cycle is fixed |
| 2026-12-02 | Kernel and enrichment | UCO, 15.5 wt% | Reference prismatic design | Placeholder until fuel sweep |
| 2026-12-02 | TRISO layers | 425 um kernel, 100/40/35/40 um | AGR-style particle | Reference |
| 2026-12-02 | Packing fraction | 0.35 | Typical prismatic compact | Placeholder |
| 2026-12-02 | Block geometry | 1.8796 cm pitch, 12.7/15.875 mm holes | GT-MHR standard block | Reference |
| 2026-12-02 | All temperatures | 900 K | First guess | Until thermal-hydraulics is coupled |
| 2026-12-02 | Unit cell | 1 coolant + 2 fuel, reflective | Exact for an infinite lattice | Ignores block edges, rods and reflector |
| 2026-12-02 | Homogenised compact scattering | Graphite S(a,b) on all carbon | OpenMC cannot mix S(a,b) materials | Includes SiC carbon; small bias, measured by explicit vs homogenised |
| 2026-12-02 | U-234 content | OpenMC default U-234/U-235 ratio | add_element enrichment | Approximate above 5 wt%; minor effect on k |
| 2026-12-03 | Cross-section library | ENDF/B-VII.1 (`nndc_data`), all data at 294 K | Only library installed; OpenMC log reports min and max data temperature 294 K | Temporary: k is too high (no Doppler broadening, cold graphite). Replace with official ENDF/B-VIII.0 multi-temperature library before the fuel decision and the temperature coefficient. Superseded 2026-12-04 |
| 2026-12-03 | Temperature treatment | Nearest, tolerance 1000 K | Lets the 900 K model run on 294 K data | Temporary: switch back to interpolation with the new library. Superseded 2026-12-04 |
| 2026-12-04 | Cross-section library | Official OpenMC ENDF/B-VIII.0 HDF5 (`~/endfb-viii.0-hdf5`) | Neutron data at 250, 293.6, 600, 900, 1200 and 2500 K (openmc.org/data) | Current. All 2026-12-03 results used the old 294 K library and are trend-only |
| 2026-12-04 | Temperature treatment | Interpolation between tabulated temperatures | Model temperatures (900 K) now fall inside the library range | Current |
| 2026-12-04 | Block hole map | 210 fuel, 102 large and 6 small coolant holes on a 1.8796 cm pitch, 36 cm across flats | GT-MHR standard fuel block; counts reproduced by `block.count_sites()` | Reference |
| 2026-12-04 | Block centre and ring 1 | Solid graphite | The handling hole only exists at the top of the block; the model is a mid-height slice | Simplification |
| 2026-12-04 | Block corner sites | Graphite, no burnable poison | Poison loading is a later design choice once excess reactivity is known | Placeholder |
| 2026-12-04 | Block model | 2 cm axial slice, reflective on all sides, no gap between blocks | Infinite lattice of identical blocks; ignores dowels, inter-block gaps and axial leakage | Simplification |
| 2026-12-04 | Sweep temperature setting | The 12 sweep runs of 2026-12-04 used nearest-temperature data | The interpolation change had not been applied yet | Checked: interpolation minus nearest is -0.0011 +/- 0.0013 on the homogenised cell, so no rerun |
| 2026-12-04 | Core layout | 18 fuel columns (rings 1-2) x 5 blocks, 7 control columns (centre plus 6 in ring 3), reflector columns to ring 4, permanent reflector to 170 cm | Sized for 50 MWt at about 6 W/cm3 (90 blocks, 6.24 W/cm3); HTTR-style arrangement | Placeholder baseline, to be tuned on k_eff and decay heat |
| 2026-12-04 | Axial reflectors | 79.3 cm solid graphite top and bottom | One block each; coolant holes through them ignored | Placeholder |
| 2026-12-04 | Control columns | Graphite with three 12.3 cm holes, empty (rods out) | HTTR-style, dimensions from memory | To verify against the HTTR benchmark before the rod study |
| 2026-12-04 | Core boundary | Vacuum at the reflector surface | No core barrel, vessel or cavity in the neutronics model | Simplification |
| 2026-12-04 | Core temperatures | Fuel, graphite and reflector all at 900 K | No thermal-hydraulic feedback yet | Placeholder |
| 2026-12-04 | Explicit TRISO in 3D | One packed 2 cm slice repeated up the column, same slice in every compact | Packing every particle in the core separately is not practical | Simplification: thin particle-free layer at each slice boundary |
| 2026-12-03 | Source acceptance | `source_rejection_fraction = 0.001` | Kernels fill about 0.4% of the source box | Explicit TRISO only needs it; harmless otherwise |
| 2026-12-02 | Geometry check | Rasterised material map | Areas match hand values within pixel size | Passed. Superseded 2026-12-04 by random-point sampling in `checks.sample_areas` (no aliasing), run by `tests/` |
| 2026-12-04 | Block and reflector graphite density | 1.85 g/cm3 (was 1.74) | [N] Table I.3, [S2] Table 2 and D-1 | Reference, cited (model r2) |
| 2026-12-04 | Compact matrix density | 1.45 g/cm3 (was 1.74) | [S2] Table 2, D-1, D-2 (neutronics value) | Reference, cited (model r2) |
| 2026-12-04 | Large coolant hole radius | 0.794 cm (was 0.79375) | [N] Table I.3 | Reference, cited (model r2) |
| 2026-12-04 | TRISO inner PyC | 40 um | [S2] Table 1; [N] gives 35 um | Conflict between sources, logged in `REFERENCES.md` |
| 2026-12-04 | Graphite thermal scattering | `c_Graphite` (ideal crystal) for 1.85 g/cm3 graphite | Library also has 10% and 30% porous graphite tables; nuclear graphite at 1.85 g/cm3 is about 18% porous | Simplification; effect not yet measured |
| 2026-12-04 | Control rods | HTTR rod: B4C/C annulus 7.5/10.5 cm, 30 wt% natural boron at 1.9 g/cm3, Alloy 800H sleeves, two per control column; full active height when in | [H] pp.73-75, Table 3.7, Table 2.51 | Reference rod; absorber length is our design choice |
| 2026-12-04 | Control rod axial extent | Absorber over the full active height only; top and bottom reflectors have no rod holes | Simplification | Ignores rod tips and the rod-out position above the core |
| 2026-12-04 | Flooding water | Fills every gas space; graphite pores stay dry | D008 | Simplification: pore water would add moderation, listed as an open risk |
| 2026-12-06 | Decay heat source term | ANS-1973 U-235 fission-product curve x 1.10 | [G]; actinide (U-239, Np-239) decay heat and plutonium fissions not included | Simplification; may run cold, part of the 10% margin. Found by the independent review |
| 2026-12-06 | Cavity cooling and vessel | Fixed 30 C sink, no failure case; vessel peak not checked against a steel limit | Not studied | Simplification |
| 2026-12-06 | Fitted property and decay constants in `decay_heat.py` | Graphite conductivity and specific heat fits, ANS and Way-Wigner constants, MHTGR check geometry | Sourced in the docstrings, but held in the script, not in `params.py` | Deviation from the repo rule, logged rather than moved |
| 2026-12-06 | Burnt fuel in the core | Every kernel carries the core-average composition; core isothermal at 900 K; rods out for k over life | No spatial burn-up or thermal feedback | Simplification; lifetime error not quantified |
| 2026-12-06 | Graphite scattering data | Ideal-crystal `c_Graphite` for 1.85 g/cm3 graphite; no pore water when flooded | ENDF/B-VIII.0 offers porous-graphite data that were not tested | Simplification; effect not measured |
| 2026-12-06 | Decay heat model geometry | Ring of control columns: conductivity x (1 - f)/(1 + f) and heat capacity x (1 - f), f = 0.318 hole fraction; inserted rods not counted as a heat path or heat capacity | Maxwell estimate for holes in a 2D conductor | Simplification, errs hot. Replaces solid graphite there (lessons log) |
| 2026-12-06 | Power shape for decay heat and block peaking | From runs with every rod fully out | The rod position that holds the operating excess (up to about 8,300 pcm hot) is not calculated | Simplification; rods part-way in raise the axial peak. Covered only by the axial peaking 1.6 sensitivity |
| 2026-12-06 | Fuel compact height | Compacts fill each fuel hole over the full 79.3 cm block height | A real block closes its fuel holes with graphite plugs, so the fuel stack is shorter than the block; the stack height has not been taken from a source and is not modelled | Simplification: uranium per block (1.86 kg) is the model's; a real block at the same packing would hold somewhat less |
| 2026-12-06 | Energy per fission in the burn-up run | OpenMC's fission Q-values: 194-195 MeV per fission (worked out from the results: heavy metal lost against burn-up) | `openmc.deplete` default normalisation; energy from neutron capture is not credited | Simplification, errs short: the model uses about 3% more fissions per MWd than a 200 MeV accounting, so the 335-day lifetime is slightly pessimistic |
| 2026-12-06 | Flooding arrangement | S3 judged on water in the fuel blocks only, at the worst density (0.4 g/cm3); even flooding of every gas space and control-column-only flooding also run | Shutdown log, uneven flooding | Bound on how the water is spread at full core height; a part-height flood and pore water are not modelled |

## Results log

| Date | Case | k_inf | Notes |
|---|---|---|---|
| 2026-12-03 | UCO 15.5 wt%, explicit TRISO | 1.41561 +/- 0.00088 | 294 K data, 10,000 x 150 (50 inactive), leakage 0 |
| 2026-12-03 | UCO 15.5 wt%, homogenised | 1.35760 +/- 0.00087 | Same settings, 63 s, 23,800 particles/s |
| 2026-12-03 | Homogenised fuel sweep, 6 cases | See `results/fuel_sweep_homogenised.csv` | 294 K data. UO2 above UCO by about 0.005 at 15.5 and 19.75 wt%; gain per wt% falls from about 370 to 217 pcm (UO2) |
| 2026-12-04 | Fuel sweeps at 900 K, ENDF/B-VIII.0, 12 cases | See `results/fuel_sweep_explicit.csv` and `results/fuel_sweep_homogenised.csv` | Explicit: UO2 1.2926 / 1.3268 / 1.3474 and UCO 1.2882 / 1.3238 / 1.3419 at 10 / 15.5 / 19.75 wt% |
| 2026-12-04 | Unit cell, UCO 15.5 wt%, homogenised, interpolation | 1.26025 +/- 0.00090 | 33 s |
| 2026-12-04 | Block, UCO 15.5 wt%, homogenised | 1.34022 +/- 0.00111 | Infinite lattice of blocks |
| 2026-12-04 | Block, UCO 15.5 wt%, explicit TRISO | 1.39750 +/- 0.00092 | 9.1 min, 2,625 particles/s. Model r1; superseded as an absolute value by r2 densities (the block is rerun at step 0 of the depletion) |

## Core and safety results log

Every row gives the exact command. Checks are from `checks.py` and are
appended to `results/run_checks.csv`: largest pairwise z-score of the
three k estimators, and the z-score of the last inactive window of 25
batches against the active mean for the source entropy and for k by
generation. All three must be below 3.

| Date | Case | Command | k_eff | Leakage | Checks | Notes |
|---|---|---|---|---|---|---|
| 2026-12-04 | Core, rods out, UCO 15.5 wt%, homogenised | `python core.py` | 1.25783 +/- 0.00071 | 9.56% | estimators 0.72, entropy 1.95, k_gen 0.07: pass | 2.2 min. Logged here on 4 Dec evening; before that it was only in D006 and `results/core_keff.csv` |
| 2026-12-04 | Core, rods out, UCO 15.5 wt%, explicit TRISO | `python core.py --explicit` | 1.29485 +/- 0.00084 | 9.63% | estimators 0.93, entropy 1.56, k_gen 0.86: pass | Model r1. 13.4 min (801.6 s), 10,000 x 250 (100 inactive), seed 1. Excess reactivity 22,771 +/- 50 pcm. Entropy 8.796 in batches 1-25, 8.789 in 76-100, 8.792 active (sd of a 25-batch mean 0.0024). Superseded by the r2 row below (cited densities) |
| 2026-12-04 | Refactor check: r1 homogenised core rebuilt with the new `core.py` (CoreState, rods, coolant options) | inline script, `runs/regression_core_homogenised` | 1.2578271117284352 | | | Same k as the r1 run to 14 digits: the refactor changes no physics |
| 2026-12-04 | Core, rods out, homogenised, model r2 | `python core.py` | 1.27469 +/- 0.00074 | 8.77% | 0.72, 2.47, 0.58: pass | 73 s. Scoping only |
| 2026-12-04 | As above with GRAPHITE_DENSITY=1.74 | `python core.py --set GRAPHITE_DENSITY=1.74` | 1.25405 +/- 0.00080 | 9.83% | 0.67, **3.29**, 0.88: entropy flag | Graphite 1.74 to 1.85 g/cm3 is worth +1,291 +/- 69 pcm. Entropy flag investigated: 25-batch means 8.799, 8.797, 8.797, **8.805** (batches 76-100), then 8.800, 8.796, 8.793, 8.799, 8.795, 8.796; no trend, one high window, k by generation level. Judged a fluctuation; see lessons log |
| 2026-12-04 | As above with MATRIX_DENSITY=1.74 | `python core.py --set MATRIX_DENSITY=1.74` | 1.27785 +/- 0.00074 | 8.55% | 0.35, 1.70, 0.34: pass | Matrix 1.74 to 1.45 g/cm3 is worth -194 +/- 64 pcm (3.0 sigma). Sum of the two, +1,097 pcm, matches the r1 to r2 homogenised change, +1,052 pcm |
| 2026-12-04 | **Core, rods out, explicit TRISO, model r2 (reference)** | `python core.py --explicit` | **1.30952 +/- 0.00078** | 8.79% | 1.04, 0.66, 0.58: pass | 14.5 min (870.6 s), same settings and seed. Excess reactivity 23,636 +/- 45 pcm. r1 to r2 is +865 +/- 68 pcm. Explicit minus homogenised (r2) 2,087 +/- 64 pcm. Run folder `runs/core_UCO_15.5_explicit_r2`; the r1 folder is kept |

## Shutdown results log (`accidents.py`)

Margin = -rho = (1 - k)/k in pcm; pass if k + 3 sigma < 1 (D008).
Homogenised rows are scoping only; every row is in `results/accidents.csv`.

| Date | Design | Case | Command | k_eff | Margin (pcm) | Verdict |
|---|---|---|---|---|---|---|
| 2026-12-04 | r2 (7 columns, no poison) | Rods in cold, explicit | `python accidents.py --cases "rods in cold" "stuck rod"` | 1.16992 +/- 0.00083 | -14,524 +/- 60 | **Failed** |
| 2026-12-04 | r2 | Central pair stuck, cold, explicit | same command | 1.28300 +/- 0.00083 | -22,058 +/- 51 | **Failed** |
| 2026-12-04 | r2 | Rods in hot / helium removed cold, homogenised | `python accidents.py --homogenised --cases ...` | 1.071 / 1.137 | | Failed (scoping) |

| 2026-12-05 | r3 (19 columns, poison 0.05, packing 0.35, 15.5 wt%) | Water sweep, rods in cold, homogenised | `python accidents.py --homogenised --water-sweep` | 0.854 (0.02 g/cm3) rising to 1.239 (0.998) | -19,287 at full density | **Failed** (scoping, far outside uncertainty) |
| 2026-12-05 | r3 variants | Flooded with reserve pellets also in; plus 90% B-10 | `... --cases flooded --set SHUTDOWN_USES_RSS=True [ROD_B10_ATOM_FRACTION=0.9]` | 1.228; 1.223 | | Failed: absorber in the control columns barely helps a flooded core |
| 2026-12-05 | Packing and enrichment scan | Rods out hot and flooded, homogenised | `... --set PACKING_FRACTION=x ENRICHMENT_WT_PCT=y BP_PACKING_FRACTION=z` | see `results/accidents.csv` | | Packing 0.10, 19.75 wt%, poison 0.02: hot 1.086, flooded 0.972, centre stuck 0.959. Packing 0.12 and above: flooded above 1 |

| 2026-12-05 | r4 (packing 0.10, 19.75 wt%, poison 0.02) | Water sweep, homogenised | `python accidents.py --homogenised --water-sweep` | peak 1.037 at 0.4 g/cm3 | | Failed (scoping): partial flooding is worst |
| 2026-12-05 | r4 | Flooded at 0.4 g/cm3, explicit | `python accidents.py --cases flooded --set FLOOD_WATER_DENSITY=0.4` | 1.03635 +/- 0.00071 | -3,507 +/- 66 | **Failed** |

| 2026-12-05 | r5 (packing 0.08, 19.75 wt%, poison 0.02, 19 columns) | Water sweep and stuck-rod scan, homogenised | `python accidents.py --homogenised --water-sweep` / `--stuck-rod-scan` | flooding peak 0.966 at 0.4 g/cm3; centre stuck 0.919, ring sites 0.770-0.775 | | Scoping: worst density 0.4, highest-worth pair the centre |
| 2026-12-05 | **r5** | Rods out hot (reference) | `python accidents.py --set FLOOD_WATER_DENSITY=0.4` (all seven rows) | 1.06394 +/- 0.00072 | excess 6,010 +/- 63 | Checks flagged (entropy z 3.21, k_gen z 2.97): windows show the source settled by batch 26 and scatter after; kept |
| 2026-12-05 | **r5** | Rods out cold | same | 1.13700 +/- 0.00079 | excess 12,050 +/- 61 | |
| 2026-12-05 | **r5** | Rods in hot | same | 0.70856 +/- 0.00071 | 41,131 +/- 141 | **Pass** |
| 2026-12-05 | **r5** | Rods in cold (nominal, S6) | same | 0.79052 +/- 0.00077 | 26,498 +/- 124 | **Pass** |
| 2026-12-05 | **r5** | Flooded, water 0.4 g/cm3, rods in, cold (S3) | same | 0.96259 +/- 0.00072 | **3,887 +/- 78** | **Pass**, meets the 1,000 pcm target. Water in every gas space; the bounding arrangement (fuel blocks only) gives 3,379 +/- 75, see "Uneven flooding" below |
| 2026-12-05 | **r5** | Helium removed, rods in, cold (S4) | same | 0.78926 +/- 0.00071 | **26,701 +/- 114** | **Pass** |
| 2026-12-05 | **r5** | Centre rod pair stuck out, cold (S5) | same | 0.94353 +/- 0.00075 | **5,985 +/- 84** | **Pass**, meets the 1,000 pcm target |

Total rod worth (r5): 47,141 +/- 155 pcm hot, 38,548 +/- 138 pcm cold.
Finer water points (r5, homogenised, `python accidents.py --homogenised
--set "WATER_SWEEP_DENSITIES=(0.3, 0.5)" --water-sweep`): k 0.96042 +/-
0.00072 at 0.3 g/cm3 and 0.96052 +/- 0.00076 at 0.5, against 0.96562 +/-
0.00067 at 0.4. 0.4 g/cm3 is the worst density sampled, so the explicit
flooded case stands.
Figure: `figures/accidents_explicit_r5.png`.

Through life (r5, burnt fuel of depletion step 20, 200.5 full-power
days, 60 MWd/kg; cold, Xe-135 removed as after a long shutdown, Sm-149
kept; `python accidents.py --cases "rods out cold" "rods in cold"
flooded "stuck rod" --set BURNT_STEP=20 BURNT_XENON=False
FLOOD_WATER_DENSITY=0.4`):

| Case | k_eff | Margin (pcm) | Fresh (BOL) margin | Verdict |
|---|---|---|---|---|
| Rods out cold | 1.18133 +/- 0.00079 | excess 15,350 +/- 57 | excess 12,050 +/- 61 | |
| Rods in cold (S6 nominal) | 0.77552 +/- 0.00070 | **28,946 +/- 116** | 26,498 +/- 124 | **Pass** |
| Flooded 0.4 g/cm3, rods in (S3) | 0.88987 +/- 0.00063 | **12,376 +/- 80** | 3,887 +/- 78 | **Pass** |
| Centre pair stuck out (S5) | 0.95364 +/- 0.00079 | **4,861 +/- 87** | 5,985 +/- 84 | **Pass**, above the 1,000 pcm target |

- The stuck-rod margin shrinks by 1,124 +/- 121 pcm as the cold excess
  grows; it is now the tightest case. Flooding becomes far less severe
  in burnt fuel (measured; why is not yet investigated).
- Helium removed was not rerun: at BOL it differs from rods in cold by
  203 +/- 168 pcm, under 1.5 sigma.
- Water re-swept for burnt fuel, explicit, same conditions (`python
  accidents.py --cases flooded --set BURNT_STEP=20 BURNT_XENON=False
  FLOOD_WATER_DENSITY=x`):

| Water (g/cm3) | 0.02 | 0.05 | 0.1 | 0.2 | 0.4 | 0.7 | 0.998 |
|---|---|---|---|---|---|---|---|
| k_eff | 0.80176 | 0.83422 | 0.86812 | **0.89977** | 0.88987 | 0.82595 | 0.75419 |
| Margin (pcm) | 24,726 +/- 115 | 19,873 +/- 104 | 15,191 +/- 105 | **11,140 +/- 85** | 12,376 +/- 80 | 21,072 +/- 89 | 32,593 +/- 115 |

  The worst sampled density moves to 0.2 g/cm3 in burnt fuel; the
  worst margin through life is **11,140 +/- 85 pcm**, far above BOL's
  3,887. BOL stays the bounding point for flooding. The 0.02 g/cm3 run
  was flagged (k by generation z 5.14); its active k halves agree
  (0.80195, 0.80209, sigma of the mean 0.00145) and the case is not the
  worst one. Kept. These seven runs shared one folder, so only the last
  statepoint survives; the values are in `results/accidents.csv`
  (lessons log).
- Peak of excess: direct core runs at steps 18 and 21 (`python
  depletion.py --core-series --poison --steps 18 21`) give 1.08783 +/-
  0.00070 at 167 d and 1.07901 +/- 0.00069 at 234 d, both below step
  20's 1.09101 +/- 0.00066. Step 20 is the highest-excess point
  sampled, so these are the through-life worst cases for the stuck rod
  and rods in. **Superseded for the stuck rod** (next bullet): the
  highest rods-out hot excess is not the lowest stuck-rod margin.
- Stuck rod at neighbouring steps, cold, Xe-135 removed, Np-239
  decayed to Pu-239 (`python accidents.py --cases "stuck rod" --set
  BURNT_STEP=n BURNT_XENON=False BURNT_NP239_DECAY=True`):

| Step | Days | k_eff | Margin (pcm) |
|---|---|---|---|
| 15 | 117.0 | 0.95428 +/- 0.00077 | 4,791 +/- 84 (flagged, see below) |
| 16 | 133.7 | 0.95830 +/- 0.00074 | 4,351 +/- 81 |
| 17 | 150.4 | 0.95641 +/- 0.00079 | 4,558 +/- 86 |
| 18 | 167.1 | 0.95874 +/- 0.00070 | **4,303 +/- 77** |
| 20 | 200.5 | 0.95427 +/- 0.00079 | 4,792 +/- 86 |
| 21 | 233.9 | 0.94219 +/- 0.00079 | 6,136 +/- 89 |

  Step 18 is 489 +/- 115 pcm below step 20 (4.2 sigma), so the
  tightest stuck-rod point lies at or before 167 d, although the hot
  rods-out excess peaks at 200 d. Measured; the cause is not separated
  by a run (the cold, xenon-free state and the central rod's share of
  worth both change with burn-up). Steps 15 to 17 were then run to find
  the minimum: the margin has a flat bottom of 4,300-4,560 pcm from 134
  to 167 d (steps 16 and 18 differ by 48 +/- 112 pcm; step 17's higher
  value is 2 sigma from its neighbours) and rises on both sides (117 d
  and 200 d, both about 4,790, each more than 4 sigma above step 18).
  **Worst stuck-rod margin through life: 4,303 +/- 77 pcm at 167 d**,
  the lowest point sampled; with 17-day steps and about 80 pcm per
  point, the true minimum may lie up to about 250 pcm lower (3 sigma),
  still over 4,000 pcm and four times the 1,000 pcm target. Step 15
  was flagged (k by generation z 3.24, limit 3; entropy level, z 2.92)
  and is not the limiting point, so it was kept and not rerun.
- Hot stuck rod, BOL (central pair out, 900 K, fresh fuel; `python
  accidents.py --cases "stuck rod hot"`): 0.85597 +/- 0.00079, margin
  16,826 +/- 108 pcm, against 5,985 +/- 84 cold. Cold is the bounding
  state, as D008 assumed.
- Np-239 decay after shutdown (one change, step 20): stuck rod 4,792
  +/- 86 against 4,861 +/- 87 without, a difference of -69 +/- 122 pcm,
  not significant. Flooded 0.2 g/cm3: 0.89982 +/- 0.00069, 11,133 +/-
  85 pcm, against 11,140 +/- 85. The Pu-239 from Np-239 decay is kept
  in all later shutdown runs as the physically correct state.
- BOL partial flooding at the lower densities, explicit (`python
  accidents.py --cases flooded --set FLOOD_WATER_DENSITY=x`): 0.2
  g/cm3 0.94551 +/- 0.00076, 5,763 +/- 85 pcm; 0.3 g/cm3 0.96097 +/-
  0.00077, 4,061 +/- 83 pcm. Both above the 0.4 g/cm3 margin of 3,887
  +/- 78, so 0.4 g/cm3 stays the worst BOL density (0.3 is 174 +/- 114
  pcm higher, 1.5 sigma; a minimum between 0.3 and 0.4 cannot be
  excluded at that resolution but would lie within about 200 pcm of
  3,887).
- Hot flooded case (rods in, 900 K, water in the coolant holes): not
  run. The library has no thermal scattering data for hydrogen in water
  at 900 K, and liquid water cannot exist at 900 K and 7 MPa; ingress
  into a hot core is steam, bounded by the low-density cold cases.
- Flagged-run reruns with longer settling (`--set
  CORE_INACTIVE_BATCHES=200 CORE_BATCHES=350`), each against its
  original:

| Run | Original | Rerun | Difference (sigma) |
|---|---|---|---|
| Rods out hot, BOL | 1.06394 +/- 0.00072 | 1.06585 +/- 0.00067 | 1.9 |
| Flooded 0.02 g/cm3, step 20 | 0.80176 +/- 0.00074 | 0.80091 +/- 0.00086 | 0.7 |
| Fuel 1200 K (feedback) | 1.05086 +/- 0.00081 | 1.05230 +/- 0.00076 | 1.3 |
| Fuel 1500 K (feedback) | 1.04118 +/- 0.00068 | 1.04047 +/- 0.00075 | 0.7 |
| Graphite 293.6 K, step 24 | 1.01122 +/- 0.00070 | 1.01063 +/- 0.00078 | 0.6 |

  Every rerun passes the checks and agrees within 2 sigma, so the
  original values stand and the tables above are unchanged. The
  flooded rerun had Np-239 decay off to match its original.

Uneven flooding (6 Dec, final audit). Every flooded run above puts
water at one density in every gas space. Two other arrangements were
run, fresh fuel, rods in, cold, explicit: water in the fuel blocks only
(coolant holes and compact gaps; control columns in helium) and water
in the control columns only (`python accidents.py --cases "flooded fuel
only" --set FLOOD_WATER_DENSITY=x`, and `"flooded control only"`):

| Water (g/cm3) | 0.2 | 0.3 | 0.4 | 0.5 | 0.7 | 0.998 |
|---|---|---|---|---|---|---|
| Fuel blocks only, k_eff | 0.94773 +/- 0.00076 | 0.96567 +/- 0.00072 | **0.96731 +/- 0.00070** | 0.95961 +/- 0.00073 | 0.93035 +/- 0.00078 | 0.87465 +/- 0.00072 |
| Fuel blocks only, margin (pcm) | 5,516 +/- 85 | 3,555 +/- 78 | **3,379 +/- 75** | 4,209 +/- 79 | 7,487 +/- 90 | 14,332 +/- 94 |
| Every gas space, margin (pcm) | 5,763 +/- 85 | 4,061 +/- 83 | 3,887 +/- 78 | | | |
| Fuel only minus every space (pcm) | +248 +/- 120 | +506 +/- 114 | +507 +/- 108 | | | |

- Water in the fuel blocks only is the more reactive arrangement: about
  +500 pcm at 0.3 and 0.4 g/cm3 (4.5 and 4.7 sigma). **The worst
  flooded margin is 3,379 +/- 75 pcm**, at 0.4 g/cm3, with 0.3 and 0.5
  on either side of it (0.4 is 176 +/- 108 pcm above 0.3 and 830 +/-
  109 above 0.5). It passes (k + 3 sigma = 0.96941) and meets the
  1,000 pcm target (margin less 3 sigma: 3,154 pcm). With 0.1 g/cm3
  steps and about 80 pcm per point, the true worst density could cost
  another 200 pcm or so.
- Water in the control columns only changes little: 0.79504 +/- 0.00072
  at 0.4 g/cm3 (25,779 +/- 115 pcm; +719 +/- 168 pcm on the dry core)
  and 0.78775 +/- 0.00068 at 0.998 (26,944 +/- 110; -445 +/- 165).
- Measured: taking the water out of the control columns of a flooded
  core adds reactivity. A likely reason, not tested: water round the
  rods absorbs neutrons there, so a dry control column costs less.
- A core with wet fuel blocks and dry control columns is hard to reach
  in practice, because both open to the same plena; it is reported as
  the bound on how the water is spread, not as a scenario. Water
  filling only part of the core height was not run.
- The 0.2 g/cm3 fuel-only run was flagged (entropy z 4.89; k by
  generation z 0.18, estimators 0.97). It is not the limiting density,
  so it was kept and not rerun.
- Not rerun with burnt fuel: with water in every space the 200-day
  margin is 11,140 +/- 85 pcm, so a shift of about 500 pcm does not
  move the bounding point from fresh fuel.

The r2 design fails by far more than any statistical or modelling
uncertainty, so its flooded and helium-removed cases were scoped
(homogenised) rather than run explicitly; explicit runs went to the
redesign (D009, D010), where every case is run.

## Feedback results log (`feedback.py`)

r5 core, rods out, explicit TRISO, 10,000 particles x 250 batches (100
inactive) per point. One temperature changes at a time; the other stays
at 900 K. "Expanded" moves graphite temperature together with its
thermal expansion (density and every graphite length, fuel mass kept).
Coefficient = reactivity difference / temperature difference; every
interval is resolved at 3 sigma. Command: `python feedback.py --series
fuel graphite expanded packing`, then `python feedback.py --summary`.
Table: `results/feedback_coefficients.csv`; figure:
`figures/feedback_r5.png`.

| Date | Interval (K) | Fuel (pcm/K) | Graphite (pcm/K) | Graphite with expansion (pcm/K) | Total, fuel + expanded graphite (pcm/K) |
|---|---|---|---|---|---|
| 2026-12-05 | 293.6-600 | -4.12 +/- 0.29 | -3.46 +/- 0.31 | -3.97 +/- 0.30 | **-8.09 +/- 0.42** |
| 2026-12-05 | 600-900 | -4.29 +/- 0.30 | -4.62 +/- 0.31 | -4.30 +/- 0.33 | **-8.59 +/- 0.44** |
| 2026-12-05 | 900-1200 | -3.90 +/- 0.32 | -4.16 +/- 0.32 | -4.48 +/- 0.34 | **-8.38 +/- 0.47** |
| 2026-12-05 | 1200-1500 | -2.95 +/- 0.32 | -4.33 +/- 0.33 | -4.82 +/- 0.34 | **-7.77 +/- 0.47** |

- Second TRISO packing seed minus the reference, 900 K: -9 +/- 90 pcm.
  The particle arrangement does not change k at this precision.
- Sanity: the isothermal rods-out change from 293.6 K to 900 K
  (accidents runs, both explicit) is -6,039 +/- 88 pcm, about -10 pcm/K.
  Fuel and graphite moved separately sum to -4,997 pcm over the same
  range; the two effects are not additive (each shifts the spectrum the
  other acts on), so the isothermal value is the one to quote for a
  uniform heat-up. The MHTGR-350 supercell gives -4,057 pcm cold to hot
  ([R] p.63); r5 is over-moderated and carries poison, which both raise
  the graphite term.
- The total is the sum of two separately measured effects; it is not a
  run of both heated together.
- Thermal expansion on its own is small and mostly not resolved.
  Expanded minus unexpanded graphite at the same temperature: -156 +/-
  94 pcm at 600 K, -58 +/- 97 at 900 K, -154 +/- 99 at 1200 K, -302 +/-
  101 at 1500 K (only the last reaches 3 sigma). Expansion is negative
  and worth about -0.25 pcm/K on average from 293.6 to 1500 K; the
  interval coefficients are not sharp enough to give it per interval
  (in 600-900 K the expanded series even reads less negative, -4.30
  against -4.62, inside the noise). Found by the independent review;
  the earlier text implied expansion was quantified per interval.
- "Fuel" in this table heats the whole fuel compact: kernel, buffer,
  PyC and compact matrix graphite (`unit_cell.make_materials`). It is
  kernel Doppler plus a small moderator effect from the matrix, not
  Doppler alone.
- All coefficients are for the dry core, rods out, at the fuel state
  named. Coefficients for a flooded or rods-in core are not measured;
  the hot flooded and hot stuck-rod cases (shutdown log) test whether
  cold bounds those cases.
- Two fuel points (1200 K, 1500 K) flagged on the entropy level test
  (z 3.46 and 4.04; k by generation z 0.40 and 0.32). The 25-batch
  window means are flat to +/- 0.006 from batch 26 on, and the flag
  comes from one high window just before the active batches start.
  Kept; see the lessons log.

End of life (r5, burnt fuel of depletion step 24, 334 d, 100 MWd/kg,
core k 1.00111 +/- 0.00072; equilibrium xenon; same model and seed
otherwise; `python feedback.py --series fuel expanded --set
BURNT_STEP=24`, then `--series graphite --temperatures 293.6`, then
`--summary --set BURNT_STEP=24`; `results/feedback_coefficients_step24.csv`,
`figures/feedback_r5_step24.png`):

| Interval | Fuel (pcm/K) | Expanded graphite (pcm/K) | Total (pcm/K) | Total at BOL (pcm/K) |
|---|---|---|---|---|
| 293.6-600 K | -3.17 +/- 0.33 | -1.71 +/- 0.31 | **-4.88 +/- 0.46** | -8.09 +/- 0.42 |
| 600-900 K | -3.51 +/- 0.33 | -2.02 +/- 0.33 | **-5.53 +/- 0.47** | -8.59 +/- 0.44 |
| 900-1200 K | -2.45 +/- 0.33 | -2.76 +/- 0.33 | **-5.21 +/- 0.47** | -8.38 +/- 0.47 |
| 1200-1500 K | -3.15 +/- 0.33 | -5.16 +/- 0.32 | **-8.31 +/- 0.46** | -7.77 +/- 0.47 |

- Negative throughout at end of life too; every total resolved at over
  10 sigma, every single-effect interval at over 5 sigma. The total weakens by about 3 pcm/K below 1200 K, almost
  all from the graphite: burnt fuel has plutonium, whose 0.3 eV
  resonance gains as the spectrum warms. That is an explanation, not
  tested here.
- The first summary paired fuel and graphite intervals in order rather
  than by temperature and, with the 293.6 K graphite point not yet run,
  printed wrong totals. Caught on reading the output; the code now
  matches intervals by temperature and stops if one is missing (lessons
  log).
- The 293.6 K graphite run was flagged (entropy z 3.66, k by
  generation z 2.03). 25-batch windows: entropy 8.692-8.705 with no
  trend, active k halves 1.01104 and 1.01205 against a 0.00135 sigma of
  the mean. Kept.

## Depletion results log (`depletion.py`)

Block: explicit TRISO, 900 K, 299 W/gU, CECM, ENDF/B-VIII.0 thermal
chain, 5,000 particles x 50 active batches per solve. Core: full
explicit r5 core, hot, all rods out, equilibrium xenon, every kernel and
B4C particle given the block-average burnt composition.

| Date | Case | Command | Result | Notes |
|---|---|---|---|---|
| 2026-12-05 | Block, no poison, 0-60 MWd/kg | `python depletion.py` | k-inf 1.71934 +/- 0.0020 fresh, 1.47825 +/- 0.0014 at 60 MWd/kg (200.5 d) | 321.9 min. `results/depletion_no_poison_r5.csv` |
| 2026-12-05 | Block, with poison (r5), 0-60 MWd/kg | `python depletion.py --poison` | k-inf 1.33900 fresh, minimum 1.29395 at 3 MWd/kg (10 d), then **rising** to 1.39670 +/- 0.0015 at 60 MWd/kg | 582 min. The poison loses worth faster than the fuel loses reactivity. At 60 MWd/kg the gap to the no-poison run is still about 8,000 pcm in k-inf (1.478 against 1.397), so poison is left |
| 2026-12-05 | Full core, no poison, fresh | `core_keff.csv` row "rods out (BURNABLE_POISON=False)" | 1.35622 +/- 0.00068 | Fresh poison worth in the core about 20,300 pcm |
| 2026-12-06 | Full core over life, with poison (r5) | `python depletion.py --core-series --poison --steps 0 2 5 8 12 16 20` | see table below | About 15 min per run (550 nuclides per burnt material). All run checks pass |
| 2026-12-06 | Block, with poison, extended 60-150 MWd/kg | `python depletion.py --extend --poison` | k-inf peaks at 1.3967 (60 MWd/kg) and 1.3950 (70), then falls to 1.06945 +/- 0.0016 at 150 MWd/kg | 108 min, restart from step 20 (first value reproduces 1.39670 exactly) |
| 2026-12-06 | Full core, extended steps | `python depletion.py --core-series --poison --steps 22 24 26 29` | see table below | All run checks pass |
| 2026-12-06 | **Lifetime (r5)** | `python depletion.py --summary` | **k_core reaches 1 at 335.1 full-power days (100.3 MWd/kg)**, statistical 3-sigma range 333.1 to 336.7 d | Interpolated between steps 24 (1.00111 +/- 0.00072, 334.2 d) and 26. The ratio estimate gives 398.6 d: 19% long |

| Step | Days | Burn-up (MWd/kg) | Block k-inf | Core k, direct | Core k, ratio estimate | Direct minus ratio (pcm) |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1.33900 | 1.06515 +/- 0.00074 | 1.06394 | +114 |
| 2 | 1.7 | 0.5 | 1.29785 | 1.03505 +/- 0.00067 | 1.03124 | +369 |
| 5 | 10.0 | 3 | 1.29395 | 1.03064 +/- 0.00077 | 1.02815 | +242 |
| 8 | 33.4 | 10 | 1.30865 | 1.03965 +/- 0.00073 | 1.03982 | -16 |
| 12 | 66.8 | 20 | 1.32909 | 1.05387 +/- 0.00066 | 1.05607 | -208 |
| 16 | 133.7 | 40 | 1.37139 | 1.08048 +/- 0.00070 | 1.08968 | -844 |
| 20 | 200.5 | 60 | 1.39670 | 1.09101 +/- 0.00066 | 1.10979 | -1,692 |
| 22 | 267.4 | 80 | 1.38412 | 1.06198 +/- 0.00073 | 1.09979 | -3,438 |
| 24 | 334.2 | 100 | 1.33374 | 1.00111 +/- 0.00072 | 1.05976 | -5,534 |
| 26 | 401.1 | 120 | 1.25519 | 0.91385 +/- 0.00067 | 0.99735 | -8,372 |
| 29 | 501.4 | 150 | 1.06945 | 0.72416 +/- 0.00060 | 0.84977 | -14,782 |

(Direct minus ratio in pcm is (k_direct - k_ratio)/k_ratio, rounded;
the ratio estimate carries the block's 0.0015-0.002 sigma.)

- Step 0 with the burnt-fuel route gives 1.06515 +/- 0.00074 against the
  fresh-fuel core's 1.06394 +/- 0.00072: 1.2 sigma apart, so swapping in
  the depleted compositions works.
- The core runs out of reactivity at **335 full-power days, 100
  MWd/kg** (about 10.5% FIMA, taking 948 MWd/kgU per 100% FIMA). The
  highest core k is at 200 days (step 20), 1.09101; steps 18 (1.08783)
  and 21 (1.07901) bracket it. This is hot, equilibrium-xenon k.
- The 3-sigma range of 333-337 d is statistical only. Larger, not
  quantified: every kernel carries the core-average composition (the
  inner ring really burns about 10% faster than average, the outer ring
  5% slower), the core is isothermal at 900 K, and rods are fully out.
- The ratio estimate drifts from slightly low early to 14,800 pcm high
  at 150 MWd/kg, and would have put the lifetime at 399 d. Measured
  fact: core k falls faster than block k-inf. A likely reason, not
  tested: losses outside the fuel (leakage, absorption in reflector and
  control column graphite) stay roughly fixed while absorption in the
  fuel falls as B-10 and U-235 burn out, so they become a larger share.
  Lesson: use the direct series for the lifetime.
- Figure: `figures/depletion_r5.png`.

Poison redesign scoping (homogenised fuel, explicit B4C particles,
fresh block, `python depletion.py --poison --homogenised --bol --set
...`; ran before D015 set the redesign aside, kept for if it returns):

| B4C kernel radius | Packing | Block k-inf |
|---|---|---|
| no poison | | 1.64347 +/- 0.00152 |
| 100 micrometres (r5) | 0.02 | 1.28988 +/- 0.00155 |
| 150 micrometres | 0.02 / 0.03 / 0.04 | 1.24797 / 1.14530 / 1.07366 (+/- 0.002) |
| 250 micrometres | 0.03 / 0.05 / 0.07 | 1.12637 / 0.99947 / 0.92101 (+/- 0.002) |

Matching the r5 holddown needs below 2% packing of 150 micrometre
kernels, or below 3% of 250 micrometre kernels. The homogenised
depletion of the redesign was stopped (see lessons log).

## Power distribution results log (`power.py`)

| Date | Case | Command | Result | Notes |
|---|---|---|---|---|
| 2026-12-06 | r5, fresh fuel, hot, rods out, explicit TRISO | `python power.py` | Axial peak **1.215 +/- 0.005** (8 cm bins, at the mid-plane); column peak **1.108** (ring 1), lowest 0.920 (ring 2 corner); block peak **1.343** (ring 1, middle layer) | k = 1.06394 +/- 0.00072, identical to the rods-out hot run with the same seed, as it should be: tallies do not change the random walk. 9 min. Power outside fuel columns 3.5e-7 of the total. Ring 1 averages 1.103, ring 2 0.949. Ring 2 splits in two: columns facing a corner of the control ring (three control neighbours) run at 0.92-0.94, the others at 0.96-0.97 |
| 2026-12-06 | r5, end of life (step 24, 334 d), hot, rods out, explicit | `python power.py --set BURNT_STEP=24` | Axial peak **1.217 +/- 0.005**; column peak **1.139** (ring 1), lowest 0.897; block peak **1.377** | k = 1.00111 +/- 0.00072, identical to the step 24 core-series run (same seed). Ring 1 averages 1.133, ring 2 0.934: the poison has burnt out, so the centre gains. Every kernel has the core-average composition, so the real ring 1, which burns faster, would sit lower; this overstates the tilt. `results/power_columns_BURNT_STEP24_r5.csv`, `figures/power_BURNT_STEP24_r5.png` |

- The six ring-1 columns should be equal by symmetry; they spread over
  1.097-1.108, about 8 times the quoted tally sigma of 0.0014. Tally
  sigmas in eigenvalue Monte Carlo ignore batch-to-batch correlation,
  so they understate the true error. The spread between symmetric
  columns, about +/- 0.005, is the realistic uncertainty on a column
  value.
- The flagged run check is the same entropy flag as the rods-out hot
  run (same model and seed), inspected and kept there.
- The end-of-life shape is in the second row of the table.
- Table: `results/power_columns_fresh_r5.csv` (column and block
  powers), `results/power_axial_fresh_r5.csv`; figure
  `figures/power_fresh_r5.png`.

## Decay heat results log (`decay_heat.py`, no OpenMC)

| Date | Case | Command | Result | Notes |
|---|---|---|---|---|
| 2026-12-04 | *Superseded by the r5 row below.* DLOFC, reference and six one-at-a-time sensitivities, r3 core | `python decay_heat.py` | Peak fuel 1,313 C at 8.8 h; vessel 394 C. **Passes** the 1,600 C limit | Sensitivities: unirradiated graphite 1,088 C; 8e25 n/m2 1,335 C; no margin 1,254 C; Way-Wigner 1,256 C; axial peaking 1.6 1,411 C; initial fuel 1,100 C 1,468 C. Power that just reaches 1,600 C: 69.7 MWt (8.70 W/cm3). Energy balance error below 1e-12. 7.9 min. Axial peaking 1.4 and helium temperatures are placeholders |
| 2026-12-04 | MHTGR-350 check | `python decay_heat.py --mhtgr` | 1,453 C at 90 h (peaking 1.0); 1,879 C at 105 h (1.4) | Published about 1,370 C at 55 h ([K89]); the model reads high, as expected without axial conduction |
| 2026-12-06 | *Superseded by the corrected-model row below.* DLOFC, r5 core, measured power shape | `python decay_heat.py` | Peak fuel 1,279 C at 8.1 h; vessel 383 C. **Passes** the 1,600 C limit | Axial peaking 1.22 and ring powers 1.103 / 0.949 from `power.py` (was a uniform annulus at a placeholder 1.4). Sensitivities: unirradiated graphite 1,074 C; 8e25 n/m2 1,299 C; no margin 1,225 C; Way-Wigner 1,223 C; axial peaking 1.6 1,476 C; initial fuel 1,100 C 1,436 C. Power that just reaches 1,600 C: 74.6 MWt (9.31 W/cm3). Energy error below 1e-12. 6.4 min. The change from the r3 row mixes three changes (fuel loading, axial peaking, radial split), so it is not attributed to any one. Still placeholders: initial fuel temperature 900 C, helium temperatures, operating time |
| 2026-12-06 | *Superseded by the corrected-model row below.* DLOFC, end-of-life power shape added as a sensitivity | `python decay_heat.py` | Reference unchanged at 1,279 C; end-of-life shape 1,285 C at 8.1 h. Passes | Ring powers 1.133 / 0.934 and axial peaking 1.22 from the step 24 power run (`params.RING_POWER_EOL`). Other rows reproduce the line above exactly |
| 2026-12-06 | **DLOFC, r5 core, corrected model**: radiation gaps at the barrel and the vessel, and the ring of 18 control columns given its holes | `python decay_heat.py` | Peak fuel **1,339 C at 10.5 h**; vessel 373 C. **Passes** the 1,600 C limit by 261 C | Sensitivities, one at a time: unirradiated graphite 1,099 C; 8e25 n/m2 1,362 C; no decay heat margin 1,276 C; Way-Wigner 1,288 C; **axial peaking 1.6: 1,579 C at 18 h, 21 C under the limit**; initial fuel 1,100 C 1,489 C; end-of-life power shape 1,344 C. All pass. Power that just reaches 1,600 C: 66.9 MWt (8.35 W/cm3; was 74.6). Energy error below 1e-12. The two corrections one at a time: gaps in the right place alone give 1,259 C at 7.0 h (-20 C); the holes in the control ring then add 80 C. Two adverse inputs together (for example peaking 1.6 and a hotter start) would exceed the limit in this model; not run as a combined case |
| 2026-12-06 | MHTGR-350 check, rerun | `python decay_heat.py --mhtgr` | 1,458 C at 88 h (peaking 1.0); 1,888 C at 102 h (1.4) | Published about 1,370 C at 55 h ([K89]). 5 C above the 4 Dec row because the check takes its fuel-zone heat capacity from this repo's block mass, which fell with the r5 fuel loading; the gap correction does not touch this case (its gaps were already in the right place) |

- What the corrected model still leaves out, each of which would lower
  the peak: axial conduction, radiation across the coolant and control
  holes, and the inserted rods themselves as a heat path. What would
  raise it: actinide decay heat (assumptions log) and an axial power
  peak above 1.22. The power shape comes from a rods-out run; rods
  partly inserted from the top to hold the excess reactivity push power
  down the core and raise the axial peak. The operating rod position is
  not calculated, so the 1.6 case is the cover for it, and it passes by
  21 C only.

## Lessons log

| Date | What we found | What we did about it |
|---|---|---|
| 2026-12-03 | Smearing the TRISO particles into the compact lowers k_inf by 0.058 (4.1%, 3018 +/- 64 pcm in reactivity, 47 sigma). Clumped fuel self-shields the U-238 resonances; smearing removes that. | Homogenised compacts cannot be used as-is for margins. Plan: calibrate a reactivity-equivalent homogenisation against explicit TRISO before the full core |
| 2026-12-03 | Explicit TRISO costs roughly 20 times the run time of the homogenised cell | Use explicit only for reference cases and calibration |
| 2026-12-03 | The installed library has one temperature, so a 900 K model silently needs "nearest" to run | Logged as a temporary assumption; install the multi-temperature library |
| 2026-12-04 | The homogenisation error depends on enrichment: about 4,300-4,400 pcm at 10 wt% falling to 3,400-3,500 pcm at 19.75 wt% (unit cell, 900 K) | A single fixed correction would be wrong; use explicit TRISO for reference numbers |
| 2026-12-04 | The block is 4,735 +/- 84 pcm more reactive than the unit cell (homogenised); it has 32% more graphite per unit of fuel | The unit cell is used for fuel comparisons only, never for absolute k |
| 2026-12-04 | The explicit block run took 9 minutes, and the block-level homogenisation error is 3,058 +/- 78 pcm | Dropped the plan to calibrate a corrected fast model; homogenised for scoping, explicit for reported numbers |
| 2026-12-04 | A patch was skipped without anyone noticing, so 12 runs used a different temperature setting from the one logged | Measured the effect (within noise) and logged it; check `git log` after applying changes |
| 2026-12-04 | At core level, explicit minus homogenised is 2,273 +/- 67 pcm, against 3,058 +/- 78 pcm for the infinite block. The homogenisation error depends on the neutron spectrum, which the reflector and leakage change | Confirms D004: no fixed correction; every reported core number is explicit |
| 2026-12-04 | The source starts uniform over the fuel box, which is already close to the converged shape, so a level entropy trace is weak evidence on its own | `checks.py` also tests k by generation for the same levelling, and both are logged per run |
| 2026-12-04 | The rules require `ruff` and `pytest`, but neither was installed in `openmc-env` (caught when the first check was run) | Installed both with pip (ruff 0.17.6, pytest 9.2.0); `tests/` now exists and runs in about 12 s |
| 2026-12-04 | Two densities entered from memory were wrong: block graphite 1.74 instead of 1.85 g/cm3 (6%) and compact matrix 1.74 instead of 1.45 (the thermal-property value, not the neutronics one). Caught by checking every dimension against the MHTGR-350 benchmark documents. Together worth +865 +/- 68 pcm on the explicit core | Corrected with citations (model r2), each effect measured one at a time, all r1 numbers kept and marked superseded. Every value in `params.py` now names its source |
| 2026-12-04 | The two MHTGR-350 benchmark documents disagree on the inner PyC layer (35 or 40 um) and the buffer density (1.0 or 1.05) | Kept the later [S2] values, which the model already used, and logged the conflict in `REFERENCES.md` so a reviewer can see it was noticed |
| 2026-12-04 | The core is under-moderated: more graphite raises k (+1,291 pcm for +6% density). So adding a moderator, such as water in a flood, may raise k | Made the flooding case a water density sweep, not just full flooding (D008) |
| 2026-12-04 | The entropy level test flagged one homogenised run (z = 3.29). With only six active 25-batch windows to estimate the noise, a single high window can trip a 3-sigma test | Looked at every window: no trend, so kept the run and logged the flag. The test is left as it is; a flagged reported run gets the same inspection or a rerun with more inactive batches |
| 2026-12-05 | Flooding, not the stuck rod, is the hardest shutdown case. The reference MHTGR fuel loading (35% packing, 15.5 wt%) is under-moderated, so water in the coolant holes adds about +29,000 pcm with the rods in; water thermalises neutrons inside each block, so rods in the control columns hardly see them (pellets and enriched boron changed k by under 0.02) | Moved the fuel to the over-moderated side (lower packing, 19.75 wt%) and kept poison in the blocks, where it gains worth when flooded. Lesson: check the moderation ratio against water ingress before fixing the fuel loading |
| 2026-12-05 | Function defaults such as `enrichment=p.ENRICHMENT_WT_PCT` are bound when the module loads, so a later params override is silently ignored. Caught before any run used it, when planning the first enrichment override | Defaults now `None` and read at call time; a test build at 19.75 wt% confirmed the U-235 atom fraction 0.200 |
| 2026-12-04 | A new model run would have overwritten the user's reference statepoint, because run folders were named by case only | Run folders and result rows now carry `params.MODEL_REVISION` |
| 2026-12-04 | Bug: the homogenised compact took its temperature from `params.FUEL_TEMPERATURE` (900 K) instead of the core state, so the first three homogenised "cold" scoping cases had cold graphite but hot fuel. Caught by the sanity check: rods-out cold minus hot came out +7 +/- 61 pcm, where the MHTGR-350 supercell gives -4,057 pcm cold to hot ([R] p.63). Explicit runs were never affected | Fixed in `unit_cell.make_homogenised_compact`; `tests/test_geometry.py` now checks every material's temperature against the core state for both compact models. The three rows in `results/accidents.csv` (homogenised, before 20:17) are superseded and their run folders moved to `runs/superseded_homog_fuel_at_900K/` |
| 2026-12-05 | The entropy level test flagged two of the twelve explicit feedback runs, both in the hot-fuel series. Each time the high window is the last inactive one, and the active windows are flat | Kept both after inspecting the windows (the k by generation test passed). Lesson: with ten 25-batch windows the 3-sigma entropy test fires on ordinary scatter often enough that every flag needs a look, not an automatic rerun |
| 2026-12-05 | The depletion scope run took 13.3 min for one CECM step (three transport solves, about 4.4 min each). The planned 30 steps to 120 MWd/kg would have taken about 4.5 h per case, over the 4 h limit | Cut the burn-up range to 60 MWd/kg in 20 steps (D014), about 3 h per case. At 299 W/gU that is still 200 days, well past where the r5 core is expected to run out |
| 2026-12-06 | D014 expected the r5 core to run out well before 60 MWd/kg, from the no-poison k-inf. With poison, the core k rises from day 10 and is still 1.091 at 200 days | The direct core series. Extended the run by restart (`--extend`) instead of rerunning from zero, as D014 allowed |
| 2026-12-06 | The block-to-core ratio estimate was 1,690 pcm optimistic at 200 days against the direct core runs, and 14,800 pcm at 150 MWd/kg. Lifetime from the ratio would have been 399 d instead of 335 d | Running the direct core series alongside the cheap estimate. Lifetime is now taken from the direct series only |
| 2026-12-06 | The first draft of the direct-minus-ratio column was worked out by hand and was wrong by up to 140 pcm | Recomputed in Python before commit. Derived numbers in the logs are computed, not done by hand |
| 2026-12-06 | A queued scoping job (poison redesign) started on its own when the previous queue ended, so two OpenMC jobs ran together for about 5 minutes, against the one-job rule | Process list check. Stopped the redesign queue, which D015 had made unnecessary. Results are unaffected (fixed seeds, separate folders); only speed suffers. Queues now get checked for pending waits before a new job is launched |
| 2026-12-06 | An OpenMC depletion restart writes a new results file whose slots before the restart point are empty (time and k zero), not a copy of the history. Reading only that file would have put the extension's early steps at day 0 | Checked the first restart output by hand before any summary ran. `depletion.load` now joins the main file and the extension; `results_file(poison, step)` picks the file that holds a step |
| 2026-12-06 | The end-of-life feedback summary paired the fuel and graphite intervals by position, so with one graphite point missing every total was matched to the wrong interval (for example fuel 293.6-600 K with graphite 600-900 K) | Reading the printed intervals against each other. Totals are now matched by temperature, and a missing interval stops the summary with a message; the BOL table reproduces unchanged |
| 2026-12-06 | Flooded runs at different water densities shared one run folder, because the density is a results column, not part of the case name. Six statepoints were overwritten; the k values were already in `results/accidents.csv` | Noticed when inspecting a flagged run. Water cases now carry the density in the folder name |
| 2026-12-06 | Homogenised compacts read high, not low, when flooded: at 0.4 g/cm3 homogenised 0.96562 against explicit 0.96259. The 3,000-4,400 pcm underestimate holds only for the dry core, so the homogenised water sweep that picked the worst density was a scoping guide, not a bound | Independent review. Explicit BOL runs at 0.2 and 0.3 g/cm3 added |
| 2026-12-06 | The stuck-rod case was run only at the step with the highest hot, rods-out excess (200 d), assuming that point is also the tightest for the stuck rod. A neighbouring step (167 d) gave a margin 489 +/- 115 pcm lower | Running the neighbouring steps the independent review asked for. The scan was extended to earlier steps; the worst case is now taken from a scan in the shutdown state itself, not from a proxy |
| 2026-12-06 | Bug in the decay heat model, in every run since the fuel zone was split into two rings (commit 797920f): the radiation gaps were looked up by zone position, so the extra zone moved them inwards by one. A radiation gap sat between the replaceable and permanent reflector, which touch, and the barrel-to-vessel gap across the downcomer was treated as solid contact. Net effect on the peak: 20 C too hot | A line-by-line read of the model during the final audit; the energy balance and the analytic tests could not see it. Gaps are now keyed by zone name, and a test checks that the two gaps are the two physical gaps in both models |
| 2026-12-06 | The decay heat model treated the first ring outside the fuel as solid graphite. Since D009 that ring is 18 control columns with three 12.3 cm holes each (32% of the area), like the central column, which did have its holes. Peak fuel temperature was 80 C too low (1,259 C against 1,339 C) | The same audit. The ring is now its own zone, with the hole fraction taken from `core.column_sites`, so it follows any change of control layout; a test compares it with the central column. Lesson: when a design change (D009) moves holes into a region, every model that has that region must be revisited, not only the neutronics |
| 2026-12-06 | Every flooded case put water in every gas space at once, and the density sweep was the only variation. Water in the fuel blocks only, with dry control columns, is about 500 pcm more reactive: the reported worst flooding margin (3,887 pcm) was not the worst arrangement | The final audit asked where the water was put and ran the two other arrangements. The S3 margin is now 3,379 +/- 75 pcm. Lesson: a bounding case has to bound every free choice in it (here, where the water sits), not only the one that was swept |
| 2026-12-06 | The team sheet and D016 gave the 60-year fuel use as 73 core loads per unit. The number follows from the energy delivered (50 MWt for 60 years), so it is 73 loads for the plant however many units share the load; with two units the old wording would have doubled the fuel and waste figures | Read during the final audit against the two-unit strategy in the same document. Reworded in `BASELINE.md` v1.0, D016 and C2 |
| 2026-12-06 | The worst burnt-fuel flood density was reported as below 0.2 g/cm3 before the lower densities had run; the runs then put it between 0.2 and 0.4 | The runs themselves. A result is now stated only once the run that gives it has finished |

