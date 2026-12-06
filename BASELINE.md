# Core baseline v0.9 (6 Dec 2026)

Changes in v0.9: the tightest stuck-rod point is 167 days, not 200;
worst margin 4,303 pcm, still passes; design unchanged. Changes in v0.8: shutdown margins confirmed at the peak of excess
reactivity; end-of-life temperature coefficients and power shape;
design unchanged. Changes in v0.7: core lifetime 335 full-power days; refuelling every
300 full-power days; two units for 100% availability (D016). Changes in v0.6: k over the first 200 days and shutdown margins at 200
days added; design unchanged. Changes in v0.5: power shape and decay heat added. Changes in v0.4 (from v0.3): TRISO packing 8% (was 10%), set by partial flooding
(DECISIONS.md D013). Uranium inventory, particle count and burn-up rate
are updated. Neutronics results below are all for this design (model
r5), explicit TRISO.

## Design point

| Item | Value | Status |
|---|---|---|
| Electrical output | 20 MWe | Fixed by the brief |
| Thermal power | 50 MWt | Assumes 40% cycle efficiency. **Nathan to confirm** |
| Fuel | UCO TRISO, 19.75 wt% U-235 (HALEU), 425 um kernel, **8% packing** in the compact | Set by the flooding case (D012, D013). **Helena: HALEU supply and burn-up limit needed** |
| Fuel block | Hexagonal H-451 graphite at 1.85 g/cm3, 36 cm across flats, 79.3 cm tall, 210 fuel holes, 108 coolant holes | Reference: MHTGR-350 standard block, checked against the benchmark specification |
| Core | 18 fuel columns x 5 blocks = 90 fuel blocks | Placeholder, to be tuned |
| Active height | 3.97 m | Placeholder |
| Fuel region diameter | 1.65 m (equivalent) | Placeholder |
| Control columns | 19 (1 central, 18 in the first reflector ring), HTTR rod pairs and reserve shutdown channels | Set by the stuck-rod case (D009) |
| Burnable poison | B4C particle compacts in the 6 corner holes of every fuel block, 2% particle packing | Kept after the burn-up study (D015) |
| Reflector | Graphite, 0.88 m at the side, 0.79 m top and bottom | Placeholder |
| Power density | 6.24 W/cm3 | Follows from the above |
| Mean power per fuel block | 556 kW | Follows from the above |
| Helium pressure | 7 MPa | Assumed. **Nathan to confirm** |
| Temperatures | 900 K everywhere at the design point; 293.6 K for the cold shutdown cases | Assumed. **Nathan to give inlet and outlet** |

## Numbers you can use now

| Item | Value |
|---|---|
| Coolant flow area | 209.6 cm2 per block, 0.377 m2 for the core |
| Coolant channels | 108 per column (102 at 15.9 mm, 6 at 12.7 mm), 1,944 in total |
| Uranium loading | 1.86 kg per block, 167 kg in the core, of which 33 kg is U-235 |
| TRISO particles | About 5.0 million per block |
| Specific power | 299 kW per kg of uranium |
| Burn-up rate | 109 GWd/tU for each year at full power |
| Core envelope (graphite only) | 3.40 m diameter, 5.55 m tall |
| Core mass (graphite and fuel only) | About 85 t (82 t graphite, 2.9 t fuel compacts) |
| One fuel block | About 127 kg |

The envelope and mass cover the graphite core only. There is no vessel,
core barrel, or shielding in them yet.

## Neutronics results so far (ENDF/B-VIII.0, OpenMC, explicit TRISO, r5)

- Whole core, all rods out, 900 K: **k-effective 1.06394 +/- 0.00072**,
  an excess reactivity of 6,010 +/- 63 pcm. Cold (293.6 K): 1.13700 +/-
  0.00079.
- Total rod worth: 47,141 +/- 155 pcm hot, 38,548 +/- 138 pcm cold.
- Shutdown margins, all rods in, cold (pass needs k below 1; target
  1,000 pcm):

| Case | k-effective | Margin (pcm) |
|---|---|---|
| Nominal | 0.79052 +/- 0.00077 | 26,498 +/- 124 |
| Flooded, worst water density (0.4 g/cm3) | 0.96259 +/- 0.00072 | 3,887 +/- 78 |
| Helium removed | 0.78926 +/- 0.00071 | 26,701 +/- 114 |
| Central rod pair stuck out | 0.94353 +/- 0.00075 | 5,985 +/- 84 |

- Temperature coefficient, rods out: fuel -2.9 to -4.3 pcm/K, graphite
  including thermal expansion -4.0 to -4.8 pcm/K, total -7.8 to -8.6
  pcm/K from 293.6 to 1500 K. Negative throughout. Fresh fuel; end of
  life below.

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
  fuel and divide by 109 GWd/tU per year. That is the longest a core
  load can stay in at full power, before reactivity is considered.
- **Nathan (power conversion, waste):** flow area, channel count,
  block power, and pressure are above. I need the cycle efficiency and
  the helium inlet and outlet temperatures back from you. Efficiency
  sets the thermal power, so it changes every number on this page.
  For waste, 167 kg of uranium per core load, reloaded every 300
  full-power days (73 loads per unit over 60 years).
- **Alan (transport, thermal storage):** envelope, mass, and block mass
  are above. The 3.40 m graphite diameter is before the vessel and
  shielding, so check it against road and rail limits early. Thermal
  power for storage sizing is 50 MWt.
- **Aarna (siting):** envelope, mass, thermal power, and the uranium
  inventory are above.

- Power shape (fresh fuel): axial peak 1.22 at the mid-plane; inner
  ring of fuel columns 1.10 times the mean, outer ring 0.95; hottest
  block 1.34 times the mean block (556 kW mean, so about 750 kW).
- Passive decay heat (depressurised loss of cooling, no power, no
  operator): peak fuel 1,279 C at 8 h against a 1,600 C limit. The
  limit is reached at about 75 MWt, so there is headroom on power.
  Uses placeholder helium temperatures (Nathan).

- Through life (full core, burnt fuel): k starts at 1.065, dips to
  1.031 at 10 days, rises to 1.091 at 200 days, and falls after that
  (measured; the likely causes are xenon and samarium build-up, then
  burnable poison burnout, not separated by a run), and reaches 1 at **335 full-power days
  (100 GWd/tU)**.
- **Refuelling: whole core every 300 full-power days** (90 GWd/tU),
  keeping about 10% in hand. 73 core loads per unit over 60 years,
  about 12 t of uranium per unit.
- **Availability:** one core must stop to refuel, so 100% capacity
  factor needs two units refuelled at different times (D016). This
  changes the unit count for transport, siting and waste. Team call
  on 2 x 20 MWe or 2 x 10 MWe plus storage.
- Shutdown margins at the peak of excess reactivity (200 days), cold:
  rods in 28,946 +/- 116 pcm; flooded, worst water density 11,140 +/-
  85 pcm; central pair stuck 4,861 +/- 87 pcm. All pass. Worst
  through life: flooding 3,887 pcm (fresh fuel), stuck rod 4,303 +/-
  77 pcm (167 days, from a scan of 117-234 days).
- End of life (334 days): temperature coefficient still negative
  everywhere, total -4.9 to -8.3 pcm/K (was -7.8 to -8.6 fresh).
  Inner columns at 1.13 times the mean (1.10 fresh), hottest block
  1.38 (1.34 fresh); decay heat peak with that shape 1,285 C.

## Not available yet

1. Helena: the fuel's qualified burn-up limit, which may shorten the
   300-day interval
2. Nathan: cycle efficiency and helium temperatures (every number here
   scales with thermal power)
