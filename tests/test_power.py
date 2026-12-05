"""Checks on the power tally geometry (power.py)."""

import math

import numpy as np

import core
import params as p
import power


def test_column_areas_match_hexagon():
    """Each fuel column's share of the mesh is one hexagon, to 0.5%."""
    hexagon = math.sqrt(3.0) / 2.0 * p.BLOCK_FLAT_TO_FLAT ** 2
    areas = power.pixel_weights().sum(axis=(1, 2)) * power.pixel_area()
    assert len(areas) == len(core.column_sites("fuel"))
    assert np.allclose(areas, hexagon, rtol=0.005)


def test_mesh_covers_every_fuel_column():
    """The mesh reaches past the outermost fuel column's corners."""
    corner = p.BLOCK_FLAT_TO_FLAT / math.sqrt(3.0)
    reach = max(math.hypot(*core.column_centre(s))
                for s in core.column_sites("fuel")) + corner
    assert power.extent() > reach * math.cos(math.radians(30)) - 1e-9
    assert power.extent() > max(
        abs(c) + corner for s in core.column_sites("fuel")
        for c in core.column_centre(s))
