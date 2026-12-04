# Core baseline v0.2 (4 Dec 2026, evening)

Changes from v0.1: block and reflector graphite density corrected to
1.85 g/cm3 and compact matrix to 1.45 g/cm3 (both cited from the
MHTGR-350 benchmark); graphite and block masses, coolant area and the
core k-effective updated to match. Geometry is unchanged.

Working design point for the 20 MWe prismatic HTGR, data centre option.
Use these numbers to start. They are a first pass and will move, so
quote the version when you use them. Every value is in `params.py` in
the `rr-nuclear-project` repo.

## Design point

| Item | Value | Status |
|---|---|---|
| Electrical output | 20 MWe | Fixed by the brief |
| Thermal power | 50 MWt | Assumes 40% cycle efficiency. **Nathan to confirm** |
| Fuel | UCO TRISO, 15.5 wt% U-235, 425 um kernel, 35% packing in the compact | Working case. **Helena to confirm** |
| Fuel block | Hexagonal H-451 graphite at 1.85 g/cm3, 36 cm across flats, 79.3 cm tall, 210 fuel holes, 108 coolant holes | Reference: MHTGR-350 standard block, checked against the benchmark specification |
| Core | 18 fuel columns x 5 blocks = 90 fuel blocks | Placeholder, to be tuned |
| Active height | 3.97 m | Placeholder |
| Fuel region diameter | 1.65 m (equivalent) | Placeholder |
| Control columns | 7 (1 central, 6 in the reflector) | Placeholder, rod study pending |
| Reflector | Graphite, 0.88 m at the side, 0.79 m top and bottom | Placeholder |
| Power density | 6.24 W/cm3 | Follows from the above |
| Mean power per fuel block | 556 kW | Follows from the above |
| Helium pressure | 7 MPa | Assumed. **Nathan to confirm** |
| Temperatures | 900 K everywhere in the neutronics | Assumed. **Nathan to give inlet and outlet** |

## Numbers you can use now

| Item | Value |
|---|---|
| Coolant flow area | 209.6 cm2 per block, 0.377 m2 for the core |
| Coolant channels | 108 per column (102 at 15.9 mm, 6 at 12.7 mm), 1,944 in total |
| Uranium loading | 8.1 kg per block, 731 kg in the core, of which 113 kg is U-235 |
| TRISO particles | About 21.7 million per block |
| Specific power | 68.4 kW per kg of uranium |
| Burn-up rate | 25 GWd/tU for each year at full power |
| Core envelope (graphite only) | 3.40 m diameter, 5.55 m tall |
| Core mass (graphite and fuel only) | About 89 t (85 t graphite, 3.6 t fuel compacts) |
| One fuel block | About 135 kg |

The envelope and mass cover the graphite core only. There is no vessel,
core barrel, or shielding in them yet.

## Neutronics results so far (900 K, ENDF/B-VIII.0, OpenMC)

- Whole core, all rods out, explicit TRISO (v0.2 densities):
  **k-effective 1.3095 +/- 0.0008**, leakage 8.8%. That is an excess
  reactivity of about 23,600 pcm, which the control rods and burnable
  poison must hold down. Rod worth and the accident cases are next.

The fuel comparison below was run with the v0.1 densities. The
differences between fuels still hold; the absolute values are about
0.01-0.02 low.

k-infinity of the fuel in an infinite lattice, explicit TRISO particles:

| Enrichment | UO2 | UCO |
|---|---|---|
| 10 wt% | 1.2926 | 1.2882 |
| 15.5 wt% | 1.3268 | 1.3238 |
| 19.75 wt% | 1.3474 | 1.3419 |

Statistical uncertainty is about 0.001 on each value.

- Whole fuel block, UCO 15.5 wt%: k-infinity 1.3975 +/- 0.0009.
- UO2 and UCO differ by 0.003 to 0.006. Neutronics does not separate
  them, so the kernel choice rests on fuel performance, supply, and
  licensing.
- Going from 10 to 15.5 wt% adds about 360-380 pcm per percentage
  point. From 15.5 to 19.75 wt% adds about 240-270.
- Fresh fuel has a large reactivity surplus in every case. Enrichment
  will be set by core lifetime, which is not calculated yet.
- Smearing the TRISO particles into the compact underestimates k by
  about 3,000 to 4,400 pcm, so reported values use explicit particles.

## What each of you can start on

- **Helena (fuel choice):** the table above is the neutronics input to
  your justification. Take the qualified burn-up limit for your chosen
  fuel and divide by 25 GWd/tU per year. That is the longest a core
  load can stay in at full power, before reactivity is considered.
- **Nathan (power conversion, waste):** flow area, channel count,
  block power, and pressure are above. I need the cycle efficiency and
  the helium inlet and outlet temperatures back from you. Efficiency
  sets the thermal power, so it changes every number on this page.
  For waste, 731 kg of uranium per core load and the burn-up rate
  give the spent fuel per refuelling.
- **Alan (transport, thermal storage):** envelope, mass, and block mass
  are above. The 3.40 m graphite diameter is before the vessel and
  shielding, so check it against road and rail limits early. Thermal
  power for storage sizing is 50 MWt.
- **Aarna (siting):** envelope, mass, thermal power, and the uranium
  inventory are above.

## Not available yet, in the order it will arrive

1. Core k-effective with leakage, rods out: done (above)
2. Control rod worth and the three accident cases (flooding, loss of
   coolant, one rod missing)
3. Temperature coefficient of reactivity
4. Core lifetime and refuelling interval
5. Passive decay heat removal: peak fuel temperature against time
6. Power distribution across the core

Items 3 and 4 are what the load-following and dispatch work needs.
Item 5 may force a lower power density, which would change the core
size on this page.
