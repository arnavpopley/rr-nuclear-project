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
python fuel_sweep.py                 # 6 cases: UO2/UCO x 10/15.5/19.75 wt%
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
| 2026-12-02 | Geometry check | Rasterised material map | Areas match hand values within pixel size | Passed |

## Results log

| Date | Case | k_inf | Notes |
|---|---|---|---|
