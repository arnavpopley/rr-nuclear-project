"""Hand-calculable inventories: volumes, masses and counts.

These are the numbers quoted in BASELINE.md. Each comes from params.py
and the same material definitions the transport models use, so the
team sheet and the models cannot drift apart. tests/ checks them.

Usage:
    python inventory.py
"""

import math

import block
import core
import params as p
import unit_cell


def particle_volume():
    """Return the volume of one TRISO particle in cm3."""
    return 4.0 / 3.0 * math.pi * p.TRISO_OUTER_RADIUS ** 3


def kernel_volume():
    """Return the volume of one fuel kernel in cm3."""
    return 4.0 / 3.0 * math.pi * p.KERNEL_RADIUS ** 3


def compact_volume_per_block():
    """Return the compact volume in one fuel block in cm3.

    The model fills each fuel hole with compact over the full block
    height (see the assumptions log).
    """
    n_fuel = block.count_sites()["fuel"]
    return n_fuel * math.pi * p.COMPACT_RADIUS ** 2 * p.BLOCK_HEIGHT


def particles_per_block():
    """Return the number of TRISO particles in one fuel block."""
    return (p.PACKING_FRACTION * compact_volume_per_block()
            / particle_volume())


def heavy_metal_per_block(kernel=None, enrichment=None):
    """Return (uranium mass, U-235 mass) in one fuel block in grams."""
    fuel = unit_cell.make_materials(kernel, enrichment)["fuel"]
    fuel.volume = particles_per_block() * kernel_volume()
    uranium = sum(fuel.get_mass(n) for n in fuel.get_nuclides()
                  if n.startswith("U"))
    return uranium, fuel.get_mass("U235")


def coolant_flow_area_per_block():
    """Return the helium flow area of one fuel block in cm2."""
    sites = block.count_sites()
    return math.pi * (sites["coolant"] * p.COOLANT_HOLE_RADIUS ** 2
                      + sites["small coolant"]
                      * p.SMALL_COOLANT_HOLE_RADIUS ** 2)


def block_hole_area():
    """Return the area of every hole in one fuel block in cm2."""
    n_fuel = block.count_sites()["fuel"]
    return (n_fuel * math.pi * p.FUEL_HOLE_RADIUS ** 2
            + coolant_flow_area_per_block())


def block_mass():
    """Return the mass of one fuel block with its compacts in grams."""
    hex_area = math.sqrt(3.0) / 2.0 * p.BLOCK_FLAT_TO_FLAT ** 2
    graphite = ((hex_area - block_hole_area()) * p.BLOCK_HEIGHT
                * p.GRAPHITE_DENSITY)
    return graphite + compact_mass_per_block()


def compact_mass_per_block():
    """Return the mass of the compacts in one fuel block in grams."""
    mats = unit_cell.make_materials()
    radii = [0.0, p.KERNEL_RADIUS, p.BUFFER_RADIUS, p.IPYC_RADIUS,
             p.SIC_RADIUS, p.OPYC_RADIUS]
    keys = ["fuel", "buffer", "ipyc", "sic", "opyc"]
    per_particle = sum(
        4.0 / 3.0 * math.pi * (radii[i + 1] ** 3 - radii[i] ** 3)
        * mats[k].get_mass_density() for i, k in enumerate(keys))
    matrix = ((1.0 - p.PACKING_FRACTION) * compact_volume_per_block()
              * p.MATRIX_DENSITY)
    return particles_per_block() * per_particle + matrix


def core_masses():
    """Return (graphite mass, compact mass) of the core in grams.

    Graphite fills the cylinder of the side reflector from the bottom
    of the bottom reflector to the top of the top reflector, less the
    holes in the fuel blocks and the control columns. Compacts are the
    fuel compacts in every fuel block.
    """
    height = core.active_height() + 2 * p.AXIAL_REFLECTOR_HEIGHT
    cylinder = math.pi * p.CORE_OUTER_RADIUS ** 2 * height
    n_blocks = core_fuel_blocks()
    holes = n_blocks * block_hole_area() * p.BLOCK_HEIGHT
    if p.BURNABLE_POISON:
        holes += (n_blocks * block.count_sites(True)["poison"] * math.pi
                  * p.BP_HOLE_RADIUS ** 2 * p.BLOCK_HEIGHT)
    control = (core.count_columns()["control"] * p.CONTROL_HOLES_PER_BLOCK
               * math.pi * p.CONTROL_HOLE_RADIUS ** 2 * core.active_height())
    graphite = (cylinder - holes - control) * p.GRAPHITE_DENSITY
    return graphite, n_blocks * compact_mass_per_block()


def core_fuel_blocks():
    """Return the number of fuel blocks in the core."""
    return core.count_columns()["fuel"] * p.FUEL_BLOCKS_PER_COLUMN


def power_per_particle():
    """Return the core-average power of one TRISO particle in W."""
    return (p.THERMAL_POWER_MWT * 1.0e6
            / (core_fuel_blocks() * particles_per_block()))


def main():
    uranium, u235 = heavy_metal_per_block()
    n_blocks = core_fuel_blocks()
    print(f"Particles per block:  {particles_per_block() / 1e6:.2f} million")
    print(f"Uranium per block:    {uranium / 1e3:.2f} kg "
          f"(U-235 {u235 / 1e3:.3f} kg)")
    print(f"Uranium in core:      {uranium * n_blocks / 1e3:.0f} kg "
          f"(U-235 {u235 * n_blocks / 1e3:.0f} kg)")
    print(f"Coolant area / block: {coolant_flow_area_per_block():.1f} cm2")
    print(f"Fuel block mass:      {block_mass() / 1e3:.1f} kg")
    graphite, compacts = core_masses()
    print(f"Core graphite:        {graphite / 1e6:.1f} t, compacts "
          f"{compacts / 1e6:.1f} t")
    power_per_block = p.THERMAL_POWER_MWT * 1e3 / n_blocks
    print(f"Power per block:      {power_per_block:.0f} kW")
    print(f"Specific power:       "
          f"{p.THERMAL_POWER_MWT * 1e6 / (uranium * n_blocks):.1f} W/gU")
    print(f"Power per particle:   {power_per_particle() * 1e3:.0f} mW "
          f"(core average)")


if __name__ == "__main__":
    main()
