"""Thermal expansion keeps every mass and restores params."""

import math

import pytest

import feedback
import inventory
import params as p


def graphite_mass_per_block():
    hex_area = math.sqrt(3) / 2 * p.BLOCK_FLAT_TO_FLAT ** 2
    return ((hex_area - inventory.block_hole_area()) * p.BLOCK_HEIGHT
            * p.GRAPHITE_DENSITY)


def fuel_slices_per_block():
    return p.BLOCK_HEIGHT / (p.UNIT_CELL_HEIGHT * p.AXIAL_SLICE_STRETCH)


def matrix_mass_per_slice():
    # Matrix fills (1 - pf) of the packed slice plus the stretch layer.
    v = math.pi * p.COMPACT_RADIUS ** 2 * p.UNIT_CELL_HEIGHT
    stretch = p.AXIAL_SLICE_STRETCH
    return v * (stretch - p.PACKING_FRACTION) * p.MATRIX_DENSITY


def test_expansion_factor():
    assert feedback.expansion_factor(p.AS_BUILT_TEMPERATURE) == 1.0
    s = feedback.expansion_factor(1500.0)
    assert s == pytest.approx(1 + 3.75e-6 * (1500.0 - 293.6))


def test_expansion_keeps_masses_and_restores_params():
    before = (graphite_mass_per_block(), fuel_slices_per_block(),
              matrix_mass_per_slice(), p.BLOCK_FLAT_TO_FLAT)
    with feedback.expanded_graphite(1500.0) as s:
        assert s > 1.004
        assert p.BLOCK_FLAT_TO_FLAT == pytest.approx(36.0 * s)
        assert p.COMPACT_RADIUS == 0.6225
        # Holes grow with the block, so graphite mass is kept exactly
        # only if the hole area scales as s^2 too: it does.
        assert graphite_mass_per_block() == pytest.approx(before[0])
        assert fuel_slices_per_block() == pytest.approx(before[1])
        assert matrix_mass_per_slice() == pytest.approx(before[2])
    assert p.BLOCK_FLAT_TO_FLAT == before[3]
    assert p.AXIAL_SLICE_STRETCH == 1.0


def test_series_points_skip_shared_runs():
    assert 900.0 not in feedback.series_points("fuel")
    assert 293.6 not in feedback.series_points("expanded")
    assert feedback.series_points("packing") == [900.0]
