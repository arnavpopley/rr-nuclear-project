"""Infinite lattice of prismatic HTGR fuel blocks.

One standard fuel block with its full hole map: 210 fuel holes, 102
large and 6 small coolant holes, on a triangular pitch. The block is a
thin axial slice with reflective boundaries on every side, so the
result is k-infinity for an endless array of identical blocks.

Usage:
    python block.py                  # homogenised compacts (default)
    python block.py --explicit       # explicit TRISO particles, slow
    python block.py --plot-only      # geometry plot, no transport
"""

import argparse
import math
import os
from collections import Counter

import openmc

import params as p
import unit_cell


def classify_site(ring, offset):
    """Return what sits at a lattice site of the block's hole map.

    ring is the hexagonal ring number (0 at the centre) and offset is
    the position along a side of that ring, counted from a corner. The
    map has six-fold and mirror symmetry, so (ring, offset) is enough
    and the answer does not depend on which corner the ring starts at.
    """
    if ring <= 1:
        return "graphite"
    if ring == p.BLOCK_RINGS and offset == 0:
        return "graphite"  # corner sites, reserved for burnable poison
    if (ring + offset) % 3 == 0:
        return "small coolant" if ring == 2 else "coolant"
    return "fuel"


def count_sites():
    """Return how many sites of each kind the hole map holds."""
    counts = Counter({classify_site(0, 0): 1})
    for ring in range(1, p.BLOCK_RINGS + 1):
        for offset in range(ring):
            counts[classify_site(ring, offset)] += 6
    return counts


def make_pin_universes(mats, homogenised, stack_height=None):
    """Return a dict of the universes that fill the lattice sites."""
    def hole(radius, fill):
        cyl = openmc.ZCylinder(r=radius)
        inside = openmc.Cell(fill=fill, region=-cyl)
        outside = openmc.Cell(fill=mats["graphite"], region=+cyl)
        return openmc.Universe(cells=[inside, outside])

    compact = unit_cell.make_compact_universe(mats, homogenised,
                                              stack_height)
    solid = openmc.Universe(cells=[openmc.Cell(fill=mats["graphite"])])
    return {
        "fuel": hole(p.FUEL_HOLE_RADIUS, compact),
        "coolant": hole(p.COOLANT_HOLE_RADIUS, mats["helium"]),
        "small coolant": hole(p.SMALL_COOLANT_HOLE_RADIUS, mats["helium"]),
        "graphite": solid,
    }


def make_hole_lattice(pins):
    """Return the hexagonal lattice of holes, outermost ring first."""
    rings = []
    for ring in range(p.BLOCK_RINGS, 0, -1):
        rings.append([pins[classify_site(ring, k % ring)]
                      for k in range(6 * ring)])
    rings.append([pins[classify_site(0, 0)]])

    lattice = openmc.HexLattice()
    lattice.center = (0.0, 0.0)
    lattice.pitch = (p.LATTICE_PITCH,)
    lattice.orientation = "x"
    lattice.universes = rings
    lattice.outer = pins["graphite"]
    return lattice


def make_block_universe(mats, homogenised, stack_height=None):
    """Return a fuel block as a universe of unlimited extent.

    The hole lattice sits in solid graphite; whoever places the block
    (a reflective prism here, a core lattice in core.py) cuts it to the
    block outline.
    """
    pins = make_pin_universes(mats, homogenised, stack_height)
    return openmc.Universe(cells=[openmc.Cell(fill=make_hole_lattice(pins))])


def build_model(kernel=p.KERNEL_MATERIAL, enrichment=p.ENRICHMENT_WT_PCT,
                homogenised=True):
    """Return the OpenMC model of one block in an infinite lattice."""
    mats = unit_cell.make_materials(kernel, enrichment)
    half_height = p.UNIT_CELL_HEIGHT / 2.0

    # The hole lattice and the block share an orientation: ring corners
    # point at the block corners.
    edge = p.BLOCK_FLAT_TO_FLAT / math.sqrt(3.0)
    prism = openmc.model.HexagonalPrism(
        edge_length=edge, orientation="x", boundary_type="reflective")
    bottom = openmc.ZPlane(z0=-half_height, boundary_type="reflective")
    top = openmc.ZPlane(z0=half_height, boundary_type="reflective")

    block = openmc.Cell(name="fuel block",
                        fill=make_block_universe(mats, homogenised),
                        region=-prism & +bottom & -top)
    geometry = openmc.Geometry(openmc.Universe(cells=[block]))
    settings = unit_cell.make_settings(edge, half_height)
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

    print("Hole map:", dict(count_sites()))
    model = build_model(args.kernel, args.enrichment, not args.explicit)
    unit_cell.plot_geometry(model, "block.png", pixels=500,
                            half=p.BLOCK_FLAT_TO_FLAT / math.sqrt(3.0) + 0.5)
    if args.plot_only:
        return

    mode = "explicit" if args.explicit else "homog"
    run_dir = f"runs/block_{args.kernel}_{args.enrichment}_{mode}"
    os.makedirs(run_dir, exist_ok=True)
    statepoint = model.run(cwd=run_dir)
    with openmc.StatePoint(statepoint) as sp:
        k = sp.keff
    label = "explicit TRISO" if args.explicit else "homogenised"
    print(f"Block, {args.kernel} {args.enrichment} wt%, {label}: "
          f"k_inf = {k.nominal_value:.5f} +/- {k.std_dev:.5f}")


if __name__ == "__main__":
    main()
