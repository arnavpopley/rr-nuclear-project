# Requirements

Taken from the competition brief (v0.91), Option 1: data centre. Keep
the status and evidence columns current. Status is one of: met, not
met, in progress, not done.

## Customer requirements (Table 1 of the brief)

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| C1 | Grid-independent data centre campus, commission date 2040 | in progress | Technology and fuel choices in `DECISIONS.md` |
| C2 | Facility life 60 years | in progress | Whole-core reload every 300 full-power days; 73 core loads over 60 years for the plant in total, shared between its units (D016). Graphite and vessel life not assessed |
| C3 | Electrical demand 20 MWe | in progress | 50 MWt at an assumed 40% efficiency (teammate input) |
| C4 | Facility capacity factor 100%, no planned outage accepted | in progress | Not met by one core (refuelling outage). Strategy: two units with staggered reloads (D016), depends on teammate input |
| C5 | Manage a step of 10% of rated output (2 MWe) without breaching safe operational limits | not done | Temperature coefficients exist (S7); needs kinetics and a transient model, not started |
| C6 | Ramp at 2% of rated output per minute (0.4 MWe/min) without breaching safe operational limits | not done | Temperature coefficients exist (S7); needs kinetics and a transient model, not started |
| C7 | Load profile from literature, not flat, with maximum-rate steps and ramps up and down | not done | Unassigned in the team |
| C8 | Site reachable by road to deep water ports and airports, next to residential and business buildings, no reliable water source, limited local construction materials | in progress | Core envelope and mass in `BASELINE.md` |
| C9 | Prismatic high-temperature gas reactor | met | `block.py`, `core.py` |

## Arnav's scope items

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| S1 | Core design: geometry, moderator and reflector selection, control and shut-down mechanisms | in progress | `core.py`, `accidents.py`; 19 HTTR-type control columns with reserve shutdown channels, burnable poison (D009-D013) |
| S2 | Criticality and burn-up calculations, reporting the effective multiplication factor over life, not only at beginning of life | met | Full explicit core with burnt fuel at 11 points, 0-501 days: 1.065 fresh, minimum 1.031 at 10 d, peak 1.091 at 200 d, **k = 1 at 335 full-power days (100 MWd/kg)** (README depletion log, `results/depletion_core_with_poison_r5.csv`, `figures/depletion_r5.png`). Core-average burnt composition in every kernel (no spatial burn-up), isothermal 900 K |
| S3 | k-effective below unity with the shut-down mechanism inserted during reactor core water ingress and flooding | met (through life) | r5 explicit, rods in, cold. Bounding case: fresh fuel, water in the fuel blocks only (control columns dry), worst density 0.4 g/cm3 from a sweep of 0.2-0.998: k = 0.96731 +/- 0.00070, **margin 3,379 +/- 75 pcm**. Water in every gas space: 0.96259 +/- 0.00072, 3,887 +/- 78 pcm fresh; at the peak-excess point (200 d, burnt fuel, no xenon), re-swept 0.02-0.998 g/cm3, worst 0.89977 +/- 0.00069 at 0.2, 11,140 +/- 85 pcm. Fuel-only arrangement run on fresh fuel only; part-height flooding and pore water not modelled. README shutdown log |
| S4 | k-effective below unity with the shut-down mechanism inserted during loss of coolant | met (BOL); through life by argument | r5 explicit, helium removed, cold: k = 0.78926 +/- 0.00071. Not rerun with burnt fuel: at BOL it equals rods in cold within 1.5 sigma, and rods in cold at the peak-excess point (200 d) is 0.77552 +/- 0.00070 |
| S5 | Reactor remains subcritical with a partial shut-down mechanism failure (one absent rod) | met (through life) | r5 explicit, highest-worth (central) pair out, cold; rods only, reserve pellets not counted. BOL 0.94353 +/- 0.00075; at the peak-excess point (200 d) 0.95364 +/- 0.00079, margin 4,861 +/- 87 pcm. Burn-up scan 117-234 d (Np-239 decayed): tightest at 167 d, 0.95874 +/- 0.00070, **margin 4,303 +/- 77 pcm**; flat 4,300-4,560 pcm from 134 to 167 d. Hot (900 K) BOL 16,826 +/- 108 pcm, so cold bounds. README shutdown log |
| S6 | Report the calculated reactivity margin in each of S3 to S5, not an assertion | met | Worst through life: flooding 3,379 +/- 75 (BOL, water in the fuel blocks only; 3,887 +/- 78 with water everywhere), helium removed 26,701 +/- 114 (BOL), stuck rod 4,303 +/- 77 pcm (167 d; burn-up scan, 17-day steps). `results/accidents.csv` |
| S7 | Thermal runaway physically precluded: temperature coefficient of reactivity (fuel Doppler broadening, moderator, and expansion feedback) quantified across the whole operating range and negative throughout | met for the dry operating core; expansion bounded, not resolved per interval | `feedback.py`, `results/feedback_coefficients.csv`, `figures/feedback_r5.png`: explicit r5 core, rods out, 293.6-1500 K. Fresh fuel: fuel compact (kernel Doppler plus matrix) -2.9 to -4.3 pcm/K, graphite with expansion -4.0 to -4.8 pcm/K, total -7.8 to -8.6 pcm/K, every interval resolved at 3 sigma. End of life (334 d): total -4.9 to -8.3 pcm/K (`results/feedback_coefficients_step24.csv`). Expansion alone: negative, about -0.25 pcm/K on average, resolved at 3 sigma only at 1500 K. Not measured: coefficients with rods partly in at equilibrium xenon mid-cycle, and for a flooded core |
| S8 | Decay heat removed passively, with no operator action, no external power, and ideally no moving parts, for the full period over which it matters | met, with placeholder inputs | `decay_heat.py`, `results/decay_heat_summary.csv`, `figures/decay_heat.png`: depressurised loss of forced cooling, no operator, no power, no moving parts (conduction and radiation to a passive cavity cooling system). Peak fuel **1,339 C at 10.5 h** against 1,600 C (corrected model, 6 Dec; was 1,279 C). Every one-at-a-time sensitivity passes; the worst, axial peaking 1.6, reaches 1,579 C, 21 C under the limit, so two adverse inputs together would not pass in this model (end-of-life power shape 1,344 C; hotter start 1,489 C). 1D radial model with no axial conduction; the power shape is for rods fully out; initial fuel temperature and helium temperatures are placeholders pending Nathan |
| S9 | Shared: transport, installation, and decommissioning justified, including the mass and envelope of the shielding that travels with the unit; movable on a standard road or rail load | in progress | Graphite core envelope and mass only |
| S10 | Shared: thermal storage arrangement and its interfaces with the primary circuit and the power conversion system | not done | |

## Assessment criteria that apply to this work

| ID | Criterion | How this repo answers it |
|---|---|---|
| A1 | Operating requirement evidenced, not asserted | Every claim traces to a run in `results/` |
| A2 | Passive safety favoured; fewer or smaller hazards; less reliance on operator action | S7 and S8 |
| A3 | Modelling approach: thoroughness, quality, PEP8 | `ruff`, `tests/`, geometry checks |
| A4 | Modelling fidelity justified; assumptions captured | README assumptions log |
| A5 | Depth of research and strength of design justifications | `DECISIONS.md` with cited sources |
| A6 | Completeness against the scope | This file |
| A7 | Key points of learning and how they are recorded | README lessons log |
| A8 | Novelty of the fuel, core, cooling, or storage concept | Open |
| A9 | Realism of fabrication, fuel availability, transport, and licensing assumptions | Reference designs preferred in `DECISIONS.md` |
| A10 | Project management: planning, recording, communication, risk capture | `BASELINE.md` versions, open risks list |

## Deliverable limits

- Phase 1: online progress presentation, early January 2027. Judged on
  quality of work and range of scope delivered to date.
- Phase 2: report of no more than 8 pages (title, contents, and
  references excluded; appendix allowed but not scored), covering
  concept, method of development, evidence of initial V&V, and key
  lessons learned. Short code snippets in the appendix are recommended.
