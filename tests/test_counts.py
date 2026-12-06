"""Countable facts: holes, columns, particles, masses, flow area."""

import math

import openmc
import pytest

import block
import core
import inventory
import params as p
import unit_cell


def test_block_hole_counts():
    counts = block.count_sites()
    assert counts["fuel"] == 210
    assert counts["coolant"] == 102
    assert counts["small coolant"] == 6
    # Centre, ring 1 (6) and the six corner sites.
    assert counts["graphite"] == 13
    assert sum(counts.values()) == 1 + 3 * p.BLOCK_RINGS * (p.BLOCK_RINGS
                                                          + 1)


def test_block_lattice_matches_count():
    """The lattice actually built holds the counted holes."""
    mats = unit_cell.make_materials()
    pins = block.make_pin_universes(mats, homogenised=True)
    lattice = block.make_hole_lattice(pins)
    names = {id(u): k for k, u in pins.items()}
    built = {}
    for ring in lattice.universes:
        for univ in ring:
            key = names[id(univ)]
            built[key] = built.get(key, 0) + 1
    assert built == dict(block.count_sites())


def test_core_column_counts():
    counts = core.count_columns()
    # D009: centre plus all 18 sites of ring 3.
    assert counts == {"control": 19, "fuel": 18, "reflector": 24}
    rings = p.CORE_COLUMN_RINGS
    assert sum(counts.values()) == 1 + 3 * rings * (rings + 1)


def test_core_fuel_blocks_and_power_density():
    n_blocks, volume, power_density = core.core_summary()
    assert n_blocks == 90
    hand_volume = 90 * math.sqrt(3) / 2 * 36.0 ** 2 * 79.3
    assert volume == pytest.approx(hand_volume)
    assert power_density == pytest.approx(50e6 / hand_volume)


def test_particles_per_block():
    # pf x 210 x pi x 0.6225^2 x 79.3 / (4/3 pi 0.04275^3), pf = 0.08
    hand = (0.08 * 210 * math.pi * 0.6225 ** 2 * 79.3
            / (4 / 3 * math.pi * 0.04275 ** 3))
    assert inventory.particles_per_block() == pytest.approx(hand)
    assert hand == pytest.approx(4.955e6, rel=1e-3)


def test_power_per_particle():
    # 50 MWt over 90 blocks of 4.955 million particles each.
    hand = 50.0e6 / (90 * 4.955e6)
    assert inventory.power_per_particle() == pytest.approx(hand, rel=1e-3)
    assert hand == pytest.approx(0.112, rel=5e-3)


def test_uranium_per_block():
    # Kernel volume 4.955e6 x 4.0194e-5 cm3 at 10.5 g/cm3; U is about
    # 88.8% of UC0.5O1.5 by mass.
    uranium, u235 = inventory.heavy_metal_per_block("UCO", 19.75)
    hand = 4.955e6 * 4 / 3 * math.pi * 0.02125 ** 3 * 10.5 * 0.888
    assert uranium == pytest.approx(hand, rel=3e-3)
    assert u235 / uranium == pytest.approx(0.1975, rel=1e-3)


def test_coolant_flow_area():
    hand = math.pi * (102 * 0.794 ** 2 + 6 * 0.635 ** 2)
    assert inventory.coolant_flow_area_per_block() == pytest.approx(hand)
    assert hand == pytest.approx(209.62, abs=0.01)


def test_explicit_packing_fraction():
    """The packed slice holds the intended particle volume fraction."""
    compact = openmc.ZCylinder(r=p.COMPACT_RADIUS)
    half = p.UNIT_CELL_HEIGHT / 2
    region = -compact & +openmc.ZPlane(z0=-half) & -openmc.ZPlane(z0=half)
    centres = openmc.model.pack_spheres(
        radius=p.TRISO_OUTER_RADIUS, region=region,
        pf=p.PACKING_FRACTION, seed=p.PACKING_SEED)
    slice_volume = math.pi * p.COMPACT_RADIUS ** 2 * p.UNIT_CELL_HEIGHT
    pf = len(centres) * inventory.particle_volume() / slice_volume
    assert pf == pytest.approx(p.PACKING_FRACTION, rel=2e-3)


def test_poison_sites_and_counts():
    counts = block.count_sites(poison=True)
    assert counts["poison"] == 6
    assert counts["graphite"] == 7
    assert counts["fuel"] == 210


def test_depletable_kernel_volume_matches_inventory():
    """Kernel volume in the 2 cm block slice = block value x 2/79.3."""
    vol = block.depletable_volumes()[f"{p.KERNEL_MATERIAL} kernel"]
    per_block = inventory.particles_per_block() * inventory.kernel_volume()
    assert vol == pytest.approx(per_block * p.UNIT_CELL_HEIGHT
                                / p.BLOCK_HEIGHT, rel=2e-3)


def test_poison_kernel_density():
    mats = block.make_poison_materials(900.0)
    # [N] Table I.5: B4C kernel 2.47 g/cm3.
    assert mats["kernel"].get_mass_density() == pytest.approx(2.47,
                                                              rel=2e-3)


def test_core_graphite_mass_hand_value():
    """Hand: cylinder less fuel-block holes and control holes."""
    height = 5 * 79.3 + 2 * 79.3
    cylinder = math.pi * 170.0 ** 2 * height
    holes = 90 * (210 * math.pi * 0.635 ** 2 + 102 * math.pi * 0.794 ** 2
                  + 6 * math.pi * 0.635 ** 2) * 79.3
    control = 19 * 3 * math.pi * 6.15 ** 2 * 5 * 79.3
    holes += 90 * 6 * math.pi * 0.635 ** 2 * 79.3  # poison holes, D010
    graphite, _ = inventory.core_masses()
    assert graphite == pytest.approx((cylinder - holes - control) * 1.85)
