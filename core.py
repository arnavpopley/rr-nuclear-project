"""Full 3D core of the prismatic HTGR, control rods withdrawn.

Fuel columns stand on a hexagonal lattice around a central control
column, with replaceable reflector columns, a permanent side reflector
and top and bottom reflectors, all graphite. The outer surfaces are
vacuum, so the result is k-effective with leakage.

Usage:
    python core.py                   # homogenised compacts (scoping)
    python core.py --explicit        # explicit TRISO (reference), slow
    python core.py --plot-only       # geometry plot, no transport
"""

import argparse
import csv
import math
import os
from pathlib import Path

import openmc

import block
import params as p
import unit_cell

ACTIVE_HEIGHT = p.FUEL_BLOCKS_PER_COLUMN * p.BLOCK_HEIGHT


def classify_column(ring, offset):
    """Return what stands at a column site: fuel, control or reflector.

    ring is the hexagonal ring of columns (0 at the centre) and offset
    is the position along a side of that ring, counted from a corner.
    """
    if ring == 0:
        return "control"
    if ring in p.CORE_FUEL_RINGS:
        return "fuel"
    if ring == max(p.CORE_FUEL_RINGS) + 1 and offset == 0:
        return "control"
    return "reflector"


def count_columns():
    """Return how many columns of each kind the core holds."""
    counts = {classify_column(0, 0): 1}
    for ring in range(1, p.CORE_COLUMN_RINGS + 1):
        for offset in range(ring):
            kind = classify_column(ring, offset)
            counts[kind] = counts.get(kind, 0) + 6
    return counts


def core_summary():
    """Return fuel block count, fuel volume (cm3) and power density."""
    n_blocks = count_columns()["fuel"] * p.FUEL_BLOCKS_PER_COLUMN
    block_area = math.sqrt(3.0) / 2.0 * p.BLOCK_FLAT_TO_FLAT ** 2
    volume = n_blocks * block_area * p.BLOCK_HEIGHT
    power_density = p.THERMAL_POWER_MWT * 1.0e6 / volume
    return n_blocks, volume, power_density


def make_reflector_material():
    """Return the graphite used for every reflector region."""
    graphite = openmc.Material(name="reflector graphite")
    graphite.add_element("C", 1.0)
    graphite.set_density("g/cm3", p.GRAPHITE_DENSITY)
    graphite.add_s_alpha_beta("c_Graphite")
    graphite.temperature = p.REFLECTOR_TEMPERATURE
    return graphite


def make_control_universe(mats, reflector):
    """Return a control column: graphite with three empty rod holes."""
    cells = []
    graphite_region = None
    for i in range(p.CONTROL_HOLES_PER_BLOCK):
        angle = 2.0 * math.pi * i / p.CONTROL_HOLES_PER_BLOCK
        hole = openmc.ZCylinder(x0=p.CONTROL_HOLE_OFFSET * math.cos(angle),
                                y0=p.CONTROL_HOLE_OFFSET * math.sin(angle),
                                r=p.CONTROL_HOLE_RADIUS)
        cells.append(openmc.Cell(name=f"rod hole {i}", fill=mats["helium"],
                                 region=-hole))
        graphite_region = (+hole if graphite_region is None
                           else graphite_region & +hole)
    cells.append(openmc.Cell(name="control block graphite", fill=reflector,
                             region=graphite_region))
    return openmc.Universe(cells=cells)


def make_column_lattice(columns):
    """Return the lattice of columns, outermost ring first."""
    rings = []
    for ring in range(p.CORE_COLUMN_RINGS, 0, -1):
        rings.append([columns[classify_column(ring, k % ring)]
                      for k in range(6 * ring)])
    rings.append([columns[classify_column(0, 0)]])

    lattice = openmc.HexLattice()
    lattice.center = (0.0, 0.0)
    lattice.pitch = (p.BLOCK_FLAT_TO_FLAT,)
    # Blocks meet across their flats. The block's holes use the "x"
    # orientation, so the columns use "y".
    lattice.orientation = "y"
    lattice.universes = rings
    lattice.outer = columns["reflector"]
    return lattice


def build_model(kernel=p.KERNEL_MATERIAL, enrichment=p.ENRICHMENT_WT_PCT,
                homogenised=True):
    """Return the OpenMC model of the whole core, rods withdrawn."""
    mats = unit_cell.make_materials(kernel, enrichment)
    reflector = make_reflector_material()
    half_active = ACTIVE_HEIGHT / 2.0

    columns = {
        "fuel": block.make_block_universe(mats, homogenised, ACTIVE_HEIGHT),
        "control": make_control_universe(mats, reflector),
        "reflector": openmc.Universe(cells=[openmc.Cell(fill=reflector)]),
    }

    side = openmc.ZCylinder(r=p.CORE_OUTER_RADIUS, boundary_type="vacuum")
    z_bottom = openmc.ZPlane(z0=-half_active - p.AXIAL_REFLECTOR_HEIGHT,
                             boundary_type="vacuum")
    z_active_bottom = openmc.ZPlane(z0=-half_active)
    z_active_top = openmc.ZPlane(z0=half_active)
    z_top = openmc.ZPlane(z0=half_active + p.AXIAL_REFLECTOR_HEIGHT,
                          boundary_type="vacuum")

    active = openmc.Cell(name="active core and side reflector",
                         fill=make_column_lattice(columns),
                         region=-side & +z_active_bottom & -z_active_top)
    bottom = openmc.Cell(name="bottom reflector", fill=reflector,
                         region=-side & +z_bottom & -z_active_bottom)
    top = openmc.Cell(name="top reflector", fill=reflector,
                      region=-side & +z_active_top & -z_top)
    geometry = openmc.Geometry(openmc.Universe(cells=[active, bottom, top]))

    # Source box around the fuel rings; fuel-only sampling trims it.
    extent = (max(p.CORE_FUEL_RINGS) + 0.6) * p.BLOCK_FLAT_TO_FLAT
    settings = unit_cell.make_settings(extent, half_active)
    settings.particles = p.CORE_PARTICLES
    settings.batches = p.CORE_BATCHES
    settings.inactive = p.CORE_INACTIVE_BATCHES
    # Shannon entropy of the fission source, printed per batch, shows
    # whether the source has settled before the active batches start.
    mesh = openmc.RegularMesh()
    mesh.lower_left = (-extent, -extent, -half_active)
    mesh.upper_right = (extent, extent, half_active)
    mesh.dimension = (8, 8, 10)
    settings.entropy_mesh = mesh
    return openmc.Model(geometry=geometry, settings=settings)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kernel", default=p.KERNEL_MATERIAL,
                        choices=["UCO", "UO2"])
    parser.add_argument("--enrichment", type=float,
                        default=p.ENRICHMENT_WT_PCT)
    parser.add_argument("--explicit", action="store_true")
    parser.add_argument("--plot-only", action="store_true")
    args = parser.parse_args()

    n_blocks, volume, power_density = core_summary()
    print("Columns:", count_columns())
    print(f"Fuel blocks: {n_blocks}, fuel region {volume / 1.0e6:.2f} m3, "
          f"{power_density:.2f} W/cm3 at {p.THERMAL_POWER_MWT:.0f} MWt")

    model = build_model(args.kernel, args.enrichment, not args.explicit)
    unit_cell.plot_geometry(model, "core.png", pixels=500,
                            half=p.CORE_OUTER_RADIUS + 5.0)
    if args.plot_only:
        return

    mode = "explicit" if args.explicit else "homogenised"
    run_dir = f"runs/core_{args.kernel}_{args.enrichment}_{mode}"
    os.makedirs(run_dir, exist_ok=True)
    statepoint = model.run(cwd=run_dir)
    with openmc.StatePoint(statepoint) as sp:
        k = sp.keff

    Path("results").mkdir(exist_ok=True)
    csv_path = Path("results/core_keff.csv")
    new_file = not csv_path.exists()
    with open(csv_path, "a", newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["case", "kernel", "enrichment_wt_pct",
                             "compact_model", "fuel_blocks", "k_eff",
                             "sigma"])
        writer.writerow(["rods out", args.kernel, args.enrichment, mode,
                         n_blocks, k.nominal_value, k.std_dev])
    print(f"Core, rods out, {args.kernel} {args.enrichment} wt%, {mode}: "
          f"k_eff = {k.nominal_value:.5f} +/- {k.std_dev:.5f}")


if __name__ == "__main__":
    main()
