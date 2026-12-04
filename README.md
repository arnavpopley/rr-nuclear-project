# rr-nuclear-project

Core neutronics for the Rolls-Royce Advanced Modular Nuclear Reactor
Competition: a 20 MWe prismatic HTGR for a data centre (Option 1).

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
```

Each run writes its OpenMC files to its own folder under `runs/`.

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
| 2026-12-03 | Source acceptance | `source_rejection_fraction = 0.001` | Kernels fill about 0.4% of the source box | Explicit TRISO only needs it; harmless otherwise |
| 2026-12-02 | Geometry check | Rasterised material map | Areas match hand values within pixel size | Passed |

## Results log

| Date | Case | k_inf | Notes |
|---|---|---|---|
| 2026-12-03 | UCO 15.5 wt%, explicit TRISO | 1.41561 +/- 0.00088 | 294 K data, 10,000 x 150 (50 inactive), leakage 0 |
| 2026-12-03 | UCO 15.5 wt%, homogenised | 1.35760 +/- 0.00087 | Same settings, 63 s, 23,800 particles/s |
| 2026-12-03 | Homogenised fuel sweep, 6 cases | See `results/fuel_sweep_homogenised.csv` | 294 K data. UO2 above UCO by about 0.005 at 15.5 and 19.75 wt%; gain per wt% falls from about 370 to 217 pcm (UO2) |

## Lessons log

| Date | What we found | What we did about it |
|---|---|---|
| 2026-12-03 | Smearing the TRISO particles into the compact lowers k_inf by 0.058 (4.1%, 3018 +/- 64 pcm in reactivity, 47 sigma). Clumped fuel self-shields the U-238 resonances; smearing removes that. | Homogenised compacts cannot be used as-is for margins. Plan: calibrate a reactivity-equivalent homogenisation against explicit TRISO before the full core |
| 2026-12-03 | Explicit TRISO costs roughly 20 times the run time of the homogenised cell | Use explicit only for reference cases and calibration |
| 2026-12-03 | The installed library has one temperature, so a 900 K model silently needs "nearest" to run | Logged as a temporary assumption; install the multi-temperature library |
