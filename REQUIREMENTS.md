# Requirements

Taken from the competition brief (v0.91), Option 1: data centre. Keep
the status and evidence columns current. Status is one of: met, not
met, in progress, not done.

## Customer requirements (Table 1 of the brief)

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| C1 | Grid-independent data centre campus, commission date 2040 | in progress | Technology and fuel choices in `DECISIONS.md` |
| C2 | Facility life 60 years | in progress | Whole-core reload every 300 full-power days, 73 loads per unit over 60 years (D016). Graphite and vessel life not assessed |
| C3 | Electrical demand 20 MWe | in progress | 50 MWt at an assumed 40% efficiency (teammate input) |
| C4 | Facility capacity factor 100%, no planned outage accepted | in progress | Not met by one core (refuelling outage). Strategy: two units with staggered reloads (D016), depends on teammate input |
| C5 | Manage a step of 10% of rated output (2 MWe) without breaching safe operational limits | not done | Needs temperature coefficient and kinetics |
| C6 | Ramp at 2% of rated output per minute (0.4 MWe/min) without breaching safe operational limits | not done | Needs temperature coefficient and kinetics |
| C7 | Load profile from literature, not flat, with maximum-rate steps and ramps up and down | not done | Unassigned in the team |
| C8 | Site reachable by road to deep water ports and airports, next to residential and business buildings, no reliable water source, limited local construction materials | in progress | Core envelope and mass in `BASELINE.md` |
| C9 | Prismatic high-temperature gas reactor | met | `block.py`, `core.py` |

## Arnav's scope items

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| S1 | Core design: geometry, moderator and reflector selection, control and shut-down mechanisms | in progress | `core.py`, `accidents.py`; 19 HTTR-type control columns with reserve shutdown channels, burnable poison (D009-D013) |
| S2 | Criticality and burn-up calculations, reporting the effective multiplication factor over life, not only at beginning of life | met | Full explicit core with burnt fuel at 11 points, 0-501 days: 1.065 fresh, minimum 1.031 at 10 d, peak 1.091 at 200 d, **k = 1 at 335 full-power days (100 MWd/kg)** (README depletion log, `results/depletion_core_with_poison_r5.csv`, `figures/depletion_r5.png`). Core-average burnt composition in every kernel (no spatial burn-up), isothermal 900 K |
| S3 | k-effective below unity with the shut-down mechanism inserted during reactor core water ingress and flooding | met (BOL) | r5 explicit, worst water density 0.4 g/cm3, cold: k = 0.96259 +/- 0.00072. README shutdown log. At 200 d (burnt fuel, no xenon): 0.88987 +/- 0.00063, margin 12,376 +/- 80 pcm. Peak-excess point still to come |
| S4 | k-effective below unity with the shut-down mechanism inserted during loss of coolant | met (BOL) | r5 explicit, helium removed, cold: k = 0.78926 +/- 0.00071. Not rerun at 200 d (equal to rods in cold within 1.5 sigma at BOL; rods in cold at 200 d is 0.77552 +/- 0.00070) |
| S5 | Reactor remains subcritical with a partial shut-down mechanism failure (one absent rod) | met (BOL) | r5 explicit, highest-worth (central) pair out, cold: k = 0.94353 +/- 0.00075; rods only, reserve pellets not counted. At 200 d: 0.95364 +/- 0.00079, margin 4,861 +/- 87 pcm |
| S6 | Report the calculated reactivity margin in each of S3 to S5, not an assertion | met (BOL) | Margins 3,887 +/- 78, 26,701 +/- 114, 5,985 +/- 84 pcm (`results/accidents.csv`) |
| S7 | Thermal runaway physically precluded: temperature coefficient of reactivity (fuel Doppler broadening, moderator, and expansion feedback) quantified across the whole operating range and negative throughout | met | `feedback.py`, `results/feedback_coefficients.csv`, `figures/feedback_r5.png`: explicit r5 core, rods out, 293.6-1500 K. Fuel -2.9 to -4.3 pcm/K, graphite with expansion -4.0 to -4.8 pcm/K, total -7.8 to -8.6 pcm/K, every interval resolved at 3 sigma. BOL only; end-of-life coefficients not run |
| S8 | Decay heat removed passively, with no operator action, no external power, and ideally no moving parts, for the full period over which it matters | met, with placeholder inputs | `decay_heat.py`, `results/decay_heat_summary.csv`, `figures/decay_heat.png`: depressurised loss of forced cooling, no operator, no power, no moving parts (conduction and radiation to a passive cavity cooling system). Peak fuel 1,279 C at 8.1 h against 1,600 C; every one-at-a-time sensitivity passes (worst 1,476 C, axial peaking 1.6). 1D radial model; initial fuel temperature and helium temperatures are placeholders pending Nathan |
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
