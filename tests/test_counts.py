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
    assert counts == {"control": 7, "fuel": 18, "reflector": 36}
    rings = p.CORE_COLUMN_RINGS
    assert sum(counts.values()) == 1 + 3 * rings * (rings + 1)


def test_core_fuel_blocks_and_power_density():
    n_blocks, volume, power_density = core.core_summary()
    assert n_blocks == 90
    hand_volume = 90 * math.sqrt(3) / 2 * 36.0 ** 2 * 79.3
    assert volume == pytest.approx(hand_volume)
    assert power_density == pytest.approx(50e6 / hand_volume)


def test_particles_per_block():
    # 0.35 x 210 x pi x 0.6225^2 x 79.3 / (4/3 pi 0.04275^3)
    hand = (0.35 * 210 * math.pi * 0.6225 ** 2 * 79.3
            / (4 / 3 * math.pi * 0.04275 ** 3))
    assert inventory.particles_per_block() == pytest.approx(hand)
    assert inventory.particles_per_block() == pytest.approx(21.68e6,
                                                            rel=1e-3)


def test_uranium_per_block():
    uranium, u235 = inventory.heavy_metal_per_block("UCO", 15.5)
    assert uranium == pytest.approx(8120.0, rel=2e-3)
    assert u235 / uranium == pytest.approx(0.155, rel=1e-3)


def test_coolant_flow_area():
    hand = math.pi * (102 * 0.79375 ** 2 + 6 * 0.635 ** 2)
    assert inventory.coolant_flow_area_per_block() == pytest.approx(hand)
    assert hand == pytest.approx(209.5, abs=0.05)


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
