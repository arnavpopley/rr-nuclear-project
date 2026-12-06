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


def test_control_column_rods_in_areas():
    """A rods-in control column holds two absorber annuli and sleeves."""
    state = core.CoreState(rods_in=True)
    model = core.build_model(homogenised=True, state=state)
    areas = checks.sample_areas(model.geometry, p.BLOCK_FLAT_TO_FLAT / 2,
                                n_points=N_POINTS, centre=(0.0, 0.0))
    absorber = 2 * math.pi * (p.ROD_ABSORBER_OUTER_RADIUS ** 2
                              - p.ROD_ABSORBER_INNER_RADIUS ** 2)
    r_in, r_out, t = (p.ROD_INNER_RADIUS, p.ROD_OUTER_RADIUS,
                      p.ROD_SLEEVE_THICKNESS)
    sleeves = 2 * math.pi * (((r_in + t) ** 2 - r_in ** 2)
                             + (r_out ** 2 - (r_out - t) ** 2))
    assert_area(areas, "B4C/C absorber", absorber)
    assert_area(areas, "rod sleeve", sleeves)


def test_withdrawn_site_has_no_absorber():
    """The stuck-rod site really is empty and the others are not."""
    site = core.column_sites("control")[1]
    state = core.CoreState(rods_in=True, withdrawn=(site,))
    model = core.build_model(homogenised=True, state=state)
    r_mid = 0.5 * (p.ROD_ABSORBER_INNER_RADIUS + p.ROD_ABSORBER_OUTER_RADIUS)
    for s in core.column_sites("control"):
        x, y = core.column_centre(s)
        path = model.geometry.find((x + p.CONTROL_HOLE_OFFSET + r_mid, y,
                                    0.0))
        expected = "helium" if s == site else "B4C/C absorber"
        assert path[-1].fill.name == expected


def test_water_fills_gas_spaces():
    """Flooding puts water wherever helium was, in the same area."""
    state = core.CoreState(coolant="water", water_density=0.5)
    model = core.build_model(homogenised=True, state=state)
    areas = checks.sample_areas(model.geometry, p.CORE_OUTER_RADIUS,
                                n_points=N_POINTS)
    assert "helium" not in areas
    hand = 18 * (210 * GAP_AREA + 102 * COOLANT_AREA
                 + 6 * SMALL_COOLANT_AREA
                 + 6 * math.pi * (p.BP_HOLE_RADIUS ** 2
                                  - p.BP_COMPACT_RADIUS ** 2)) + (
        core.count_columns()["control"] * 3 * math.pi
        * p.CONTROL_HOLE_RADIUS ** 2)
    assert_area(areas, "water", hand)


def test_uneven_flooding_puts_water_on_one_side_only():
    """Fuel-only flooding wets the fuel blocks and leaves the control
    columns in helium; control-only flooding is the reverse."""
    fuel_gas = 18 * (210 * GAP_AREA + 102 * COOLANT_AREA
                     + 6 * SMALL_COOLANT_AREA
                     + 6 * math.pi * (p.BP_HOLE_RADIUS ** 2
                                      - p.BP_COMPACT_RADIUS ** 2))
    control_gas = (core.count_columns()["control"] * 3 * math.pi
                   * p.CONTROL_HOLE_RADIUS ** 2)
    for coolant, control, wet, dry in (
            ("water", "helium", fuel_gas, control_gas),
            ("helium", "water", control_gas, fuel_gas)):
        state = core.CoreState(coolant=coolant, water_density=0.5,
                               control_coolant=control)
        model = core.build_model(homogenised=True, state=state)
        areas = checks.sample_areas(model.geometry, p.CORE_OUTER_RADIUS,
                                    n_points=N_POINTS)
        assert_area(areas, "water", wet)
        assert_area(areas, "helium", dry)


@pytest.mark.parametrize("homogenised", [True, False])
def test_every_material_follows_the_core_state(homogenised):
    """Fuel-side materials at the fuel temperature, the rest at the
    graphite temperature: caught a homogenised compact stuck at 900 K."""
    state = core.CoreState(fuel_temperature=600.0,
                           graphite_temperature=293.6, rods_in=True)
    model = core.build_model(homogenised=homogenised, state=state)
    fuel_side = {"UCO kernel", "buffer", "IPyC", "SiC", "OPyC", "matrix",
                 "homogenised compact"}
    for mat in model.geometry.get_all_materials().values():
        expected = 600.0 if mat.name in fuel_side else 293.6
        assert mat.temperature == expected, mat.name
