# Core baseline v1.1 (6 Dec 2026)

Core neutronics and passive safety numbers for the team. Everything
here comes from a run or a calculation in this repo; the evidence for
each line is in `REQUIREMENTS.md`, `DECISIONS.md` and the README logs.

## What changed in v1.1

Two numbers added for the fuel owner: power per TRISO particle and the
burn-up of the hottest block. No existing number changed.

## What changed in v1.0

v1.0 follows a full audit of the model, the code and the results. The
design itself is unchanged. Three numbers moved:

- **Decay heat:** peak fuel temperature 1,339 C (was 1,279 C). Two
  errors in the heat-removal model were corrected. It still passes the
  1,600 C limit; the power headroom is now 67 MWt (was 75).
- **Flooding:** worst shutdown margin 3,379 pcm (was 3,887). Water in
  the fuel blocks only is worse than water in every gas space.
- **Fuel over 60 years:** 73 core loads (12 t of uranium) for the
  **plant in total**, however many units share the load. v0.7 to v0.9
  said "per unit", which double-counts if there are two units.

## How firm each number is

| Level | What it covers |
|---|---|
| **Firm** | Block and particle geometry, hole counts, flow area, uranium per block, block mass. Counted or taken from the MHTGR-350 and HTTR benchmark documents, and checked by tests |
| **Working** | Everything that scales with thermal power (50 MWt assumes 40% efficiency): power density, block power, burn-up rate, lifetime in days, decay heat. Also every reactivity result, which is right for the model but carries the simplifications listed at the end |
| **Placeholder** | Core and reflector size (so the 3.40 m envelope and 85 t mass), helium pressure and temperatures, vessel and barrel thickness |

## Design point

| Item | Value | Status |
|---|---|---|
| Electrical output | 20 MWe | Fixed by the brief |
| Thermal power | 50 MWt | Assumes 40% cycle efficiency. **Nathan to confirm** |
| Fuel | UCO TRISO, 19.75 wt% U-235 (HALEU), 425 um kernel, **8% packing** in the compact | Set by the flooding case (D012, D013). **Helena: HALEU supply and burn-up limit needed** |
| Fuel block | Hexagonal H-451 graphite at 1.85 g/cm3, 36 cm across flats, 79.3 cm tall, 210 fuel holes, 108 coolant holes | MHTGR-350 standard block, checked against the benchmark specification |
| Core | 18 fuel columns x 5 blocks = 90 fuel blocks | Working design, not optimised |
| Active height | 3.97 m | Follows from the above |
| Fuel region diameter | 1.65 m (equivalent, including the central control column) | Follows from the above |
| Control columns | 19 (1 central, 18 in the first reflector ring), each with an HTTR rod pair and a reserve shutdown channel | Set by the stuck-rod case (D009) |
| Burnable poison | B4C particle compacts in the 6 corner holes of every fuel block, 2% particle packing | Kept after the burn-up study (D015) |
| Reflector | Graphite, 0.88 m at the side, 0.79 m top and bottom | Placeholder |
| Power density | 6.24 W/cm3 | Follows from the above |
| Mean power per fuel block | 556 kW | Follows from the above |
| Helium pressure | 7 MPa | Assumed. **Nathan to confirm** |
| Temperatures | 900 K everywhere at the design point; 293.6 K for the cold shutdown cases | Assumed. **Nathan to give inlet and outlet** |
| Refuelling | Whole core every 300 full-power days | D016. May shorten with Helena's burn-up limit |

## Numbers you can use now

| Item | Value |
|---|---|
| Coolant flow area | 209.6 cm2 per block, 0.377 m2 for the core |
| Coolant channels | 108 per column (102 at 15.9 mm, 6 at 12.7 mm), 1,944 in total |
| Uranium loading | 1.86 kg per block, 167 kg in the core, of which 33 kg is U-235 |
| TRISO particles | About 5.0 million per block |
| Specific power | 299 kW per kg of uranium |
| Burn-up rate | 109 GWd/tU for each year at full power |
| Discharge burn-up | 90 GWd/tU at the 300-day reload (the core runs out at 100) |
| Core envelope (graphite only) | 3.40 m diameter, 5.55 m tall |
| Core mass (graphite and fuel only) | About 85 t (82 t graphite, 2.9 t fuel compacts) |
| One fuel block | About 127 kg |
| Hottest fuel block | About 750 kW fresh, 765 kW at end of life (mean 556 kW) |
| Power per TRISO particle | About 112 mW on average; about 150 mW in the hottest block (155 mW at end of life) |
| Burn-up of the hottest block | Up to about 120 GWd/tU at the 300-day reload, if that block kept its 1.34 share of power all cycle. An upper estimate: burn-up is not tracked block by block |

The envelope and mass cover the graphite core only. There is no vessel,
core barrel, or shielding in them yet. The uranium per block assumes
fuel over the full block height; a real block holds somewhat less.

## Results (ENDF/B-VIII.0, OpenMC, explicit TRISO, model r5)

**Reactivity and lifetime**

- Fresh core, all rods out, 900 K: k-effective 1.06394 +/- 0.00072
  (excess 6,010 +/- 63 pcm). Cold (293.6 K): 1.13700 +/- 0.00079.
- Through life (full core, burnt fuel): k dips to 1.031 at 10 days,
  rises to 1.091 at 200 days, then falls, and reaches 1 at **335
  full-power days (100 GWd/tU)**. The rise comes from the burnable
  poison burning out faster than the fuel (the same block without
  poison falls steadily).
- Total rod worth: 47,141 +/- 155 pcm hot, 38,548 +/- 138 pcm cold.

**Shutdown margins**, all rods in, cold, no xenon (pass needs k below
1; target 1,000 pcm):

| Case | Fresh fuel (pcm) | Worst through life (pcm) |
|---|---|---|
| Nominal | 26,498 +/- 124 | 26,498 (fresh) |
| Flooded, worst arrangement and water density | 3,379 +/- 75 | 3,379 +/- 75 (fresh; 11,140 at 200 days with water everywhere) |
| Helium removed | 26,701 +/- 114 | Not rerun with burnt fuel; follows the nominal case |
| Central rod pair stuck out | 5,985 +/- 84 | **4,303 +/- 77** (167 days) |

All pass. The flooded case is the one that set the fuel loading.

**Temperature coefficient**, rods out: negative over 293.6 to 1500 K.
Fresh fuel -7.8 to -8.6 pcm/K (fuel and graphite moved separately and
summed; a uniform heat-up from cold to 900 K gives about -10 pcm/K).
End of life -4.9 to -8.3 pcm/K. Not measured mid-cycle or with rods
partly in.

**Power shape**, rods out: axial peak 1.22 at the mid-plane; inner ring
of fuel columns 1.10 times the mean (1.13 at end of life), outer ring
0.95; hottest block 1.34 times the mean block (1.38 at end of life).
Rods partly inserted during operation will raise the axial peak; that
shape is not calculated yet.

**Passive decay heat** (depressurised loss of cooling, no power, no
operator, heat leaves by conduction and radiation to an air-cooled
cavity cooling system as in the MHTGR-350): peak fuel **1,339 C at
10.5 h** against the 1,600 C limit. The limit is reached at about 67
MWt. One-at-a-time sensitivities all pass; the tightest is an axial
power peak of 1.6, which reaches 1,579 C. Uses placeholder helium
temperatures (Nathan).

## Refuelling and availability

- Whole-core reload every 300 full-power days (90 GWd/tU), keeping
  about 10% in hand on the 335-day lifetime.
- 60 years at 20 MWe needs **73 core loads, about 12 t of uranium, for
  the plant in total**. One unit running alone would take all 73; two
  units sharing the load take about 36 each.
- One core must stop to refuel, so a 100% capacity factor needs two
  units refuelled at different times (D016). **Team decision:** 2 x 20
  MWe, or 2 x 10 MWe plus storage. This changes the unit count for
  transport and siting, not the total fuel.

## What each of you can use, and what is needed back

- **Helena (fuel):** UCO TRISO, 19.75 wt%, 8% packing; 300 full-power
  days in the core; discharge at 90 GWd/tU on average (the core runs
  out at 100), up to about 120 in the hottest block; about 112 mW per
  particle on average and 150 mW in the hottest block, roughly four
  times what the same block would give at the reference 35% packing,
  because fewer particles share the power; peak fuel 1,339 C in the
  decay heat case. Needed back: the kernel choice (UCO is a working
  case; enrichment and packing are fixed by the flooding case), the
  qualified limits on burn-up, particle power and fuel temperature in
  normal operation and in accidents (below 90 GWd/tU the 300-day
  interval shortens in proportion), whether compacts at 8% packing
  have been made, and whether HALEU supply is credible for 2040.
- **Nathan (power conversion, waste):** 50 MWt, flow area, channel
  count, block powers and 7 MPa are above. Needed back: cycle
  efficiency (it sets the thermal power, so it changes every working
  number here) and helium inlet and outlet temperatures. For waste:
  167 kg of uranium per core load, 73 loads over 60 years for the
  plant.
- **Alan (transport, thermal storage):** envelope, mass and block mass
  are above; the 3.40 m graphite diameter is before the vessel and
  shielding, so check it against road and rail limits early. Thermal
  power for storage sizing is 50 MWt. The two-unit question is partly
  yours: storage that covers a refuelling outage would allow smaller
  units.
- **Aarna (siting):** envelope, mass, thermal power and uranium
  inventory are above; possibly two units. The decay heat case assumes
  an air-cooled cavity cooling system, so it needs no water supply, but
  that system is taken from the MHTGR-350, not designed here.

## Not done yet, and known limits of the model

1. Helena's burn-up limit and Nathan's efficiency and temperatures
   (above).
2. Fuel temperature in normal operation: not calculated (the model is
   at 900 K everywhere).
3. Load step and ramp (10% step, 2% per minute): needs a kinetics
   model, not started.
4. Burnt fuel is the core average in every block; rods are fully out
   in the lifetime and power-shape runs. The lifetime could move by
   tens of days.
5. The model has not been run against a measured core (for example
   the HTTR start-up benchmark).
6. No vessel, barrel or shielding in the neutronics, envelope or mass.

## Version history

- v0.9: tightest stuck-rod point is 167 days, not 200 (4,303 pcm).
- v0.8: shutdown margins at the peak of excess reactivity; end-of-life
  temperature coefficients and power shape.
- v0.7: core lifetime 335 full-power days; refuelling every 300; two
  units for 100% availability (D016).
- v0.6: k over the first 200 days and shutdown margins at 200 days.
- v0.5: power shape and decay heat added.
- v0.4: TRISO packing 8% (was 10%), set by partial flooding (D013).
- v0.1 to v0.3: first block, fuel comparison and core layout.

## Historical: first fuel comparison (v0.1 model, superseded)

Run with the v0.1 densities and the 35% packing of the reference
block, before the design moved to 8% packing. The differences between
fuels still hold; the absolute values do not apply to this design.

k-infinity of the fuel in an infinite lattice, explicit TRISO
particles, uncertainty about 0.001 on each value:

| Enrichment | UO2 | UCO |
|---|---|---|
| 10 wt% | 1.2926 | 1.2882 |
| 15.5 wt% | 1.3268 | 1.3238 |
| 19.75 wt% | 1.3474 | 1.3419 |

- UO2 and UCO differ by 0.003 to 0.006. Neutronics does not separate
  them, so the kernel choice rests on fuel performance, supply, and
  licensing.
- Smearing the TRISO particles into the compact underestimates k by
  about 3,000 to 4,400 pcm in a dry lattice, so reported values use
  explicit particles.
