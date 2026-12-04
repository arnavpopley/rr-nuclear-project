"""Sampled material areas against hand values.

Random points, not a grid, so the 0.125 mm helium gap round each compact
is not aliased. Each sampled area must sit within 4 sigma of the hand
value; sigma is the binomial error of the sample.
"""

import math

import pytest

import block
import checks
import core
import params as p
import unit_cell

N_POINTS = 400_000
GAP_AREA = math.pi * (p.FUEL_HOLE_RADIUS ** 2 - p.COMPACT_RADIUS ** 2)
COMPACT_AREA = math.pi * p.COMPACT_RADIUS ** 2
COOLANT_AREA = math.pi * p.COOLANT_HOLE_RADIUS ** 2
SMALL_COOLANT_AREA = math.pi * p.SMALL_COOLANT_HOLE_RADIUS ** 2


def assert_area(areas, name, hand):
    area, sigma = areas.get(name, (0.0, 0.0))
    assert abs(area - hand) < 4.0 * max(sigma, 1e-9), (
        f"{name}: sampled {area:.3f} +/- {sigma:.3f}, hand {hand:.3f}")


@pytest.fixture(scope="module")
def block_areas():
    model = block.build_model(homogenised=True)
    half = p.BLOCK_FLAT_TO_FLAT / math.sqrt(3.0)
    return checks.sample_areas(model.geometry, half, n_points=N_POINTS)


def test_block_compact_area(block_areas):
    assert_area(block_areas, "homogenised compact", 210 * COMPACT_AREA)


def test_block_helium_area(block_areas):
    hand = 210 * GAP_AREA + 102 * COOLANT_AREA + 6 * SMALL_COOLANT_AREA
    assert_area(block_areas, "helium", hand)


def test_block_graphite_area(block_areas):
    hex_area = checks.hexagon_area(p.BLOCK_FLAT_TO_FLAT)
    holes = (210 * math.pi * p.FUEL_HOLE_RADIUS ** 2 + 102 * COOLANT_AREA
             + 6 * SMALL_COOLANT_AREA)
    assert_area(block_areas, "block graphite", hex_area - holes)


def test_block_outline_area(block_areas):
    inside = sum(a for name, (a, _) in block_areas.items() if name)
    side = 2 * p.BLOCK_FLAT_TO_FLAT / math.sqrt(3.0)
    _, sigma = block_areas[None]
    hex_area = checks.hexagon_area(p.BLOCK_FLAT_TO_FLAT)
    assert abs(inside - hex_area) < 4 * sigma
    assert side ** 2 > hex_area


def test_unit_cell_areas():
    model = unit_cell.build_model(homogenised=True)
    half = p.LATTICE_PITCH
    areas = checks.sample_areas(model.geometry, half, n_points=N_POINTS)
    # Hexagon of edge = pitch, with 6 vertex holes each one third inside.
    hex_area = 3 * math.sqrt(3) / 2 * p.LATTICE_PITCH ** 2
    assert_area(areas, "homogenised compact", 2 * COMPACT_AREA)
    assert_area(areas, "helium", COOLANT_AREA + 2 * GAP_AREA)
    holes = COOLANT_AREA + 2 * math.pi * p.FUEL_HOLE_RADIUS ** 2
    assert_area(areas, "block graphite", hex_area - holes)


@pytest.fixture(scope="module")
def core_areas():
    model = core.build_model(homogenised=True)
    return checks.sample_areas(model.geometry, p.CORE_OUTER_RADIUS,
                               n_points=N_POINTS)


def test_core_compact_area(core_areas):
    assert_area(core_areas, "homogenised compact", 18 * 210 * COMPACT_AREA)


def test_core_total_area(core_areas):
    inside = sum(a for name, (a, _) in core_areas.items() if name)
    _, sigma = core_areas[None]
    assert abs(inside - math.pi * p.CORE_OUTER_RADIUS ** 2) < 4 * sigma
