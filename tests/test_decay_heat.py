"""Decay heat model: analytic checks and energy balance."""

import math

import numpy as np
import pytest

import decay_heat as dh

YEAR = dh.YEAR


def test_way_wigner_hand_value():
    t, t_op = 3600.0, 3 * YEAR
    hand = 0.066 * (3600.0 ** -0.2 - (t_op + 3600.0) ** -0.2)
    assert dh.way_wigner(t, t_op) == pytest.approx(hand)
    assert hand == pytest.approx(0.011156, rel=1e-4)


def test_ans_table_interpolation():
    # Table points are returned exactly; midpoints lie between.
    assert dh.ans_table(1.0e4) == pytest.approx(0.00965)
    assert dh.ans_table(1.0e5) == pytest.approx(0.00475)
    mid = dh.ans_table(1.5e4)
    assert 0.00795 < mid < 0.00965


def test_ans_fit_within_stated_accuracy_near_the_peak():
    # [G] says the fit is within about 6% of the curve; measured here
    # 4-8% low between 1e3 and 1e5 s, which is why the table is used.
    for t in (1.0e3, 1.0e4, 1.0e5):
        assert dh.ans_fit(t, 1.0e12) == pytest.approx(dh.ans_table(t),
                                                      rel=0.08)


def test_graphite_property_hand_values():
    # [S2] Table C-1 fit at 1000 K and fluence 3e25 n/m2.
    assert dh.h451_conductivity(1000.0, 3.0) == pytest.approx(
        4.19346e-6 * 1e6 - 2.13523e-2 * 1e3 + 54.1993)
    # Grade 2020 fits meet at 1000 K.
    below = dh.grade2020_conductivity(999.999)
    above = dh.grade2020_conductivity(1000.001)
    # The two published fits differ by 2% where they meet.
    assert below == pytest.approx(above, rel=0.03)
    # Graphite cp near room temperature is about 710 J/kg/K.
    assert dh.graphite_cp(300.0) == pytest.approx(712.6, rel=2e-3)


def test_cylinder_cooling_matches_bessel_series():
    """Uniform cylinder, no source, outer surface held at 0."""
    k, rho_cp, radius, t0 = 10.0, 1.0e6, 0.5, 100.0
    zone = dh.Zone("rod", 0.0, radius, lambda t: k, lambda t: rho_cp,
                   heated=True, initial_k=t0)
    alpha = k / rho_cp
    fourier = 0.2
    seconds = fourier * radius ** 2 / alpha
    case = dh.Case("bessel", [zone], {}, 1.0, power_w=0.0,
                   days=seconds / 86400, max_dt=5.0)
    out = dh.solve(case, fixed_rccs_surface=0.0)
    # Centre temperature from the first three terms of the series.
    roots = [2.404826, 5.520078, 8.653728]
    j1 = [0.519147, -0.340265, 0.271452]
    series = sum(2 / (lam * j) * math.exp(-lam ** 2 * fourier)
                 for lam, j in zip(roots, j1))
    centre = out["final_k"][0]
    assert centre / t0 == pytest.approx(series, rel=0.01)


def test_reference_energy_balance():
    case = dh.our_core()
    case.days = 2.0
    out = dh.solve(case)
    assert abs(out["energy_error"]) < 1e-6
    assert np.all(np.diff(out["t_h"]) > 0)


def test_ring_power_mean_is_one():
    """Measured ring powers average to 1 over the fuel volume, so the
    split fuel zone keeps the total decay power."""
    import core
    import params as p

    sites = core.column_sites("fuel")
    n1 = sum(1 for ring, _ in sites if ring == 1)
    n2 = len(sites) - n1
    mean = (n1 * p.RING_POWER[0] + n2 * p.RING_POWER[1]) / (n1 + n2)
    assert abs(mean - 1.0) < 1e-3


def test_radiation_gaps_sit_at_the_barrel_and_the_vessel():
    """The two radiation gaps are the physical gaps: permanent reflector
    to barrel and barrel to vessel, in both models. Guards against a
    gap moving when zones are added (lessons log, 6 Dec)."""
    import params as p

    for case in (dh.our_core(), dh.mhtgr_core(1.0)):
        names = [z.name for z in case.zones]
        assert set(case.gaps) <= set(names)
        gapped = []
        for inner, outer in zip(case.zones, case.zones[1:]):
            if inner.name in case.gaps:
                gapped.append((inner.name, outer.name))
                # A radiation gap spans a real distance.
                assert outer.r_in > inner.r_out
            else:
                # Zones in contact share a radius.
                assert outer.r_in == pytest.approx(inner.r_out)
        assert gapped == [("permanent reflector", "core barrel"),
                          ("core barrel", "vessel")]
        barrel = case.zones[names.index("core barrel")]
        vessel = case.zones[names.index("vessel")]
        assert vessel.r_in - barrel.r_out == pytest.approx(
            p.DOWNCOMER_WIDTH / 100)


def test_control_ring_has_holes():
    """The ring of control columns conducts and stores less heat than
    solid graphite, like the central control column."""
    case = dh.our_core()
    zones = {z.name: z for z in case.zones}
    ring, solid = zones["control ring"], zones["replaceable reflector"]
    centre = zones["control column"]
    t = 1000.0
    assert ring.conductivity(t) < solid.conductivity(t)
    assert ring.rho_cp(t) < solid.rho_cp(t)
    # All 18 sites are control columns (D009), so it matches the centre.
    assert ring.conductivity(t) == pytest.approx(centre.conductivity(t))
    assert ring.rho_cp(t) == pytest.approx(centre.rho_cp(t))
