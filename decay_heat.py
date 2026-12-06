"""Script 8: passive decay heat removal in a depressurised loss of
forced cooling (DLOFC).

No OpenMC. A 1D radial finite-volume conduction model of the core at the
axial plane of peak power: central control column, two fuel rings, the
ring of control columns, the replaceable and permanent graphite
reflector, a radiating gap to the
core barrel, the helium downcomer, the pressure vessel, and radiation
from the vessel to an air-cooled RCCS at a fixed temperature. Graphite
conductivity and specific heat depend on temperature. The helium is
gone and does not circulate, so heat leaves only by conduction and
radiation, with no operator, no power and no moving parts.

Axial conduction is left out, which keeps heat in the peak plane and
overstates the peak temperature. Time steps are implicit (backward
Euler) with properties taken from the last iterate.

Usage:
    python decay_heat.py                # reference case and sensitivities
    python decay_heat.py --mhtgr        # check against the MHTGR-350
"""

import argparse
import csv
import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

import core
import params as p

SIGMA = 5.670374e-8  # Stefan-Boltzmann, W/m2/K4
YEAR = 365.25 * 86400.0
K0 = 273.15


# --- Decay heat ---------------------------------------------------------

def way_wigner(t, t_op):
    """Return P/P0 from the Way-Wigner form, [G] Eq. 5 (t in s)."""
    return 0.066 * (t ** -0.2 - (t_op + t) ** -0.2)


def ans_fit(t, t_op):
    """Return P/P0 from the ANS-curve fit of [G] Eq. 7 (t in s)."""
    if t < 10.0:
        a, b = 12.05, 0.0639
    elif t < 150.0:
        a, b = 15.31, 0.1807
    else:
        a, b = 27.43, 0.2962
    return 5.0e-3 * a * (t ** -b - (t_op + t) ** -b)


def ans_table(t):
    """Return P/P0 from the tabulated ANS curve, long operation."""
    times = np.log([row[0] for row in p.ANS_DECAY_TABLE])
    values = np.log([row[1] for row in p.ANS_DECAY_TABLE])
    t = min(max(t, p.ANS_DECAY_TABLE[0][0]), p.ANS_DECAY_TABLE[-1][0])
    return float(np.exp(np.interp(math.log(t), times, values)))


def decay_fraction(t, t_op, margin=p.DECAY_HEAT_MARGIN, form="ans"):
    """Return the decay power fraction used, times the margin.

    form "ans" is the tabulated ANS curve (long operation, t_op
    unused); "way-wigner" is [G] Eq. 5 with operating time t_op.
    """
    t = max(t, 1.0)
    if form == "way-wigner":
        return margin * way_wigner(t, t_op)
    return margin * ans_table(t)


# --- Material properties ------------------------------------------------

def h451_conductivity(t, fluence=p.GRAPHITE_FLUENCE):
    """Return H-451 conductivity in W/m/K, [N] Table AIV.2 fits.

    Fits at fluences 0, 0.2, 0.5, 1, 3 and 8 x 1e25 n/m2 (irradiation
    at 1200 K); valid 500-1800 K and held constant outside 300-1900 K.
    Between fluence points the conductivity is interpolated linearly.
    """
    t = min(max(t, 300.0), 1900.0)
    fits = {
        0.0: (0.0, 3.28248e-5, -1.24890e-1, 1.692145e2),
        0.2: (2.63319e-9, 1.34998e-5, -8.03309e-2, 1.31991e2),
        0.5: (3.60774e-9, 6.45202e-6, -6.38157e-2, 1.17459e2),
        1.0: (4.47613e-9, -1.86131e-6, -4.14540e-2, 9.55394e1),
        3.0: (0.0, 4.19346e-6, -2.13523e-2, 5.41993e1),
        8.0: (0.0, 3.63529e-6, -1.89383e-2, 5.04684e1),
    }
    points = sorted(fits)
    fluence = min(max(fluence, points[0]), points[-1])

    def k_at(phi):
        c3, c2, c1, c0 = fits[phi]
        return ((c3 * t + c2) * t + c1) * t + c0

    for lo, hi in zip(points, points[1:]):
        if lo <= fluence <= hi:
            w = (fluence - lo) / (hi - lo)
            return (1.0 - w) * k_at(lo) + w * k_at(hi)
    return k_at(points[-1])


def grade2020_conductivity(t):
    """Return grade 2020 (permanent reflector) conductivity, unirradiated,
    [N] Table AIV.4."""
    t = min(max(t, 300.0), 2000.0)
    if t <= 1000.0:
        return ((1.71039e-7 * t - 3.73458e-4) * t + 2.18725e-1) * t + 26.5411
    return 58.800 * math.exp(-3.365e-4 * t)


def graphite_cp(t):
    """Return graphite specific heat in J/kg/K, [N] Table AIV.3."""
    t = min(max(t, 300.0), 2500.0)
    return 4184.0 * (0.54212 - 2.42667e-6 * t - 90.2725 / t
                     - 43449.3 / t ** 2 + 1.59309e7 / t ** 3
                     - 1.43688e9 / t ** 4)


# --- Model --------------------------------------------------------------

@dataclass
class Zone:
    """One radial zone: radii in m, properties as functions of T (K)."""

    name: str
    r_in: float
    r_out: float
    conductivity: object
    rho_cp: object
    heated: float = 0.0  # power density over the fuel mean; 0 = none
    initial_k: float = 600.0


@dataclass
class Case:
    """Everything one DLOFC calculation needs (SI units)."""

    name: str
    zones: list
    gaps: dict
    heated_volume_m3: float
    power_w: float = p.THERMAL_POWER_MWT * 1e6
    axial_peaking: float = p.AXIAL_PEAKING
    operating_time_s: float = p.OPERATING_TIME_YEARS * YEAR
    decay_margin: float = p.DECAY_HEAT_MARGIN
    decay_form: str = "ans"
    days: float = p.DLOFC_DAYS
    max_dt: float = 600.0  # s, largest time step


def hexagon_equivalent_radius(n_columns):
    """Return the radius (m) of a circle with the area of n columns."""
    area = n_columns * math.sqrt(3) / 2 * (p.BLOCK_FLAT_TO_FLAT / 100) ** 2
    return math.sqrt(area / math.pi)


def graphite_zone(name, r_in, r_out, conductivity, density, initial_k,
                  heated=0.0):
    """Return a graphite zone with rho*cp from [N] Table AIV.3."""
    return Zone(name, r_in, r_out, conductivity,
                lambda t: density * graphite_cp(t), heated, initial_k)


def metal_zones(r_perm, inlet):
    """Return the core barrel and vessel zones outside r_perm (m)."""
    r_b_in = r_perm + p.BARREL_GAP / 100
    r_b_out = r_b_in + p.BARREL_THICKNESS / 100
    r_v_in = r_b_out + p.DOWNCOMER_WIDTH / 100
    r_v_out = r_v_in + p.VESSEL_THICKNESS / 100
    return [
        Zone("core barrel", r_b_in, r_b_out,
             lambda t: p.BARREL_CONDUCTIVITY,
             lambda t: p.BARREL_DENSITY * p.BARREL_CP, initial_k=inlet),
        Zone("vessel", r_v_in, r_v_out,
             lambda t: p.VESSEL_CONDUCTIVITY,
             lambda t: p.VESSEL_DENSITY * p.VESSEL_CP, initial_k=inlet),
    ]


# Radiation gaps, keyed by the name of the zone on their inner side:
# permanent reflector to barrel, and barrel to vessel across the
# downcomer. Values are (inner, outer) emissivity. Keyed by name, not
# by position, so adding or splitting a zone cannot move a gap (lessons
# log, 6 Dec).
GAPS = {"permanent reflector": (p.EMISSIVITY_GRAPHITE, p.EMISSIVITY_METAL),
        "core barrel": (p.EMISSIVITY_METAL, p.EMISSIVITY_METAL)}


def our_core(name="reference", fluence=p.GRAPHITE_FLUENCE,
             initial_fuel_c=p.INITIAL_FUEL_ZONE_C, ring_power=None,
             **kwargs):
    """Return the DLOFC case for this design.

    ring_power is (ring 1, ring 2) column power over the core mean;
    default params.RING_POWER (fresh fuel).
    """
    ring_power = p.RING_POWER if ring_power is None else ring_power
    import inventory

    counts = core.count_columns()
    r_centre = hexagon_equivalent_radius(1)
    r_fuel = hexagon_equivalent_radius(1 + counts["fuel"])
    ring1 = sum(1 for ring, _ in core.column_sites("fuel") if ring == 1)
    r_ring1 = hexagon_equivalent_radius(1 + ring1)
    # First ring of columns outside the fuel: control columns at some
    # or all of its sites (all 18 since D009), reflector at the rest.
    outer_ring = max(p.CORE_FUEL_RINGS) + 1
    n_outer = 6 * outer_ring
    control_share = sum(1 for ring, _ in core.column_sites("control")
                        if ring == outer_ring) / n_outer
    r_ctrl = hexagon_equivalent_radius(1 + counts["fuel"] + n_outer)
    r_repl = hexagon_equivalent_radius(sum(counts.values()))
    r_perm = p.CORE_OUTER_RADIUS / 100

    hex_area = math.sqrt(3) / 2 * p.BLOCK_FLAT_TO_FLAT ** 2
    block_volume = hex_area * p.BLOCK_HEIGHT * 1e-6
    fuel_density = inventory.block_mass() / 1e3 / block_volume
    hole_fraction = (p.CONTROL_HOLES_PER_BLOCK * math.pi
                     * p.CONTROL_HOLE_RADIUS ** 2 / hex_area)
    # Maxwell estimate for cylindrical holes in a 2D conductor.
    control_factor = (1 - hole_fraction) / (1 + hole_fraction)
    density = p.GRAPHITE_DENSITY * 1e3
    fuel_k = initial_fuel_c + K0
    inlet = p.HELIUM_INLET_C + K0

    def h451(factor):
        return lambda t: factor * h451_conductivity(t, fluence)

    zones = [
        graphite_zone("control column", 0.0, r_centre, h451(control_factor),
                      density * (1 - hole_fraction), fuel_k),
        # Ring 1 and ring 2 of fuel columns, each at its measured
        # power (power.py); the fuel volume-weighted mean is 1.
        graphite_zone("fuel ring 1", r_centre, r_ring1,
                      h451(p.BLOCK_CONDUCTIVITY_FACTOR), fuel_density,
                      fuel_k, heated=ring_power[0]),
        graphite_zone("fuel ring 2", r_ring1, r_fuel,
                      h451(p.BLOCK_CONDUCTIVITY_FACTOR), fuel_density,
                      fuel_k, heated=ring_power[1]),
        # The ring of control columns: holes cut its conductivity and
        # its heat capacity, in proportion to the share of its sites
        # that are control columns.
        graphite_zone("control ring", r_fuel, r_ctrl,
                      h451(1 - control_share * (1 - control_factor)),
                      density * (1 - control_share * hole_fraction),
                      0.5 * (fuel_k + inlet)),
        graphite_zone("replaceable reflector", r_ctrl, r_repl, h451(1.0),
                      density, 0.5 * (fuel_k + inlet)),
        graphite_zone("permanent reflector", r_repl, r_perm,
                      grade2020_conductivity, density, inlet),
    ] + metal_zones(r_perm, inlet)
    volume = (math.pi * (r_fuel ** 2 - r_centre ** 2)
              * core.active_height() / 100)
    return Case(name, zones, GAPS, volume, **kwargs)


def mhtgr_core(axial_peaking):
    """Return an approximate MHTGR-350 case for the benchmark check.

    From [N] Table I.2: 350 MWt, annular core of effective diameters
    1.65 and 3.5 m, 7.93 m tall; core barrel inner radius 2.793 m
    ([N] p.24). The split between replaceable and permanent outer
    reflector (one block ring, 0.36 m), the barrel and vessel build and
    the initial temperatures are this repo's, as in our_core.
    """
    inlet = p.HELIUM_INLET_C + K0
    fuel_k = p.INITIAL_FUEL_ZONE_C + K0
    density = p.GRAPHITE_DENSITY * 1e3
    r_perm = 2.793 - p.BARREL_GAP / 100

    def h451(factor):
        return lambda t: factor * h451_conductivity(t)

    import inventory

    hex_area = math.sqrt(3) / 2 * p.BLOCK_FLAT_TO_FLAT ** 2
    fuel_density = (inventory.block_mass() / 1e3
                    / (hex_area * p.BLOCK_HEIGHT * 1e-6))
    zones = [
        graphite_zone("inner reflector", 0.0, 0.825, h451(1.0), density,
                      fuel_k),
        graphite_zone("fuel", 0.825, 1.75, h451(p.BLOCK_CONDUCTIVITY_FACTOR),
                      fuel_density, fuel_k, heated=True),
        graphite_zone("replaceable reflector", 1.75, 2.11, h451(1.0),
                      density, 0.5 * (fuel_k + inlet)),
        graphite_zone("permanent reflector", 2.11, r_perm,
                      grade2020_conductivity, density, inlet),
    ] + metal_zones(r_perm, inlet)
    volume = math.pi * (1.75 ** 2 - 0.825 ** 2) * 7.93
    return Case(f"MHTGR-350 check, axial peaking {axial_peaking}", zones,
                GAPS, volume, power_w=350e6, axial_peaking=axial_peaking)


def make_cells(zones):
    """Return cell inner and outer radii and the zone of each cell."""
    r_lo, r_hi, owner = [], [], []
    for iz, z in enumerate(zones):
        n = max(3, math.ceil((z.r_out - z.r_in)
                             / (p.RADIAL_CELL_SIZE / 100)))
        edges = np.linspace(z.r_in, z.r_out, n + 1)
        r_lo.extend(edges[:-1])
        r_hi.extend(edges[1:])
        owner.extend([iz] * n)
    return np.array(r_lo), np.array(r_hi), np.array(owner)


def gap_emissivity(e_in, e_out, r_in, r_out):
    """Return the effective emissivity of two concentric cylinders."""
    return 1.0 / (1.0 / e_in + r_in / r_out * (1.0 / e_out - 1.0))


def thomas(a, b, c, d):
    """Solve a tridiagonal system (a below, b diagonal, c above)."""
    n = len(b)
    cp_, dp_ = np.zeros(n), np.zeros(n)
    cp_[0], dp_[0] = c[0] / b[0], d[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp_[i - 1]
        cp_[i] = c[i] / m
        dp_[i] = (d[i] - a[i] * dp_[i - 1]) / m
    x = np.zeros(n)
    x[-1] = dp_[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp_[i] - cp_[i] * x[i + 1]
    return x


def solve(case, fixed_rccs_surface=None):
    """Run one DLOFC transient and return its time histories.

    Per metre of height at the peak plane. Energy is checked: decay
    heat in = heat stored + heat to the RCCS, to the round-off of the
    implicit scheme. fixed_rccs_surface (K), for tests only, replaces
    the radiation boundary with a fixed outer temperature.
    """
    zones = case.zones
    r_lo, r_hi, owner = make_cells(zones)
    n = len(owner)
    r_c = 0.5 * (r_lo + r_hi)
    vol = math.pi * (r_hi ** 2 - r_lo ** 2)
    factor = np.array([float(zones[i].heated) for i in owner])
    heated = factor > 0
    vessel = owner == len(zones) - 1
    temps = np.array([zones[i].initial_k for i in owner], dtype=float)
    q_peak = case.power_w * case.axial_peaking / case.heated_volume_m3
    q_vol = q_peak * factor

    def conductances(t):
        k = np.array([zones[i].conductivity(t[j])
                      for j, i in enumerate(owner)])
        g = np.zeros(n - 1)
        for j in range(n - 1):
            half_in = math.log(r_hi[j] / r_c[j]) / (2 * math.pi * k[j])
            half_out = (math.log(r_c[j + 1] / r_lo[j + 1])
                        / (2 * math.pi * k[j + 1]))
            inner = zones[owner[j]].name
            if owner[j] != owner[j + 1] and inner in case.gaps:
                eff = gap_emissivity(*case.gaps[inner], r_hi[j],
                                     r_lo[j + 1])
                ta, tb = t[j], t[j + 1]
                h = SIGMA * eff * (ta ** 2 + tb ** 2) * (ta + tb)
                g[j] = 1.0 / (half_in + 1.0 / (h * 2 * math.pi * r_hi[j])
                              + half_out)
            else:
                g[j] = 1.0 / (half_in + half_out)
        half = math.log(r_hi[-1] / r_c[-1]) / (2 * math.pi * k[-1])
        if fixed_rccs_surface is not None:
            return g, 1.0 / half, fixed_rccs_surface
        ts, tr = t[-1], p.RCCS_TEMPERATURE
        h = (SIGMA * p.RCCS_EFFECTIVE_EMISSIVITY * (ts ** 2 + tr ** 2)
             * (ts + tr))
        return g, 1.0 / (1.0 / (h * 2 * math.pi * r_hi[-1]) + half), tr

    def cap_of(t):
        return vol * np.array([zones[i].rho_cp(t[j])
                               for j, i in enumerate(owner)])

    hist = {k: [] for k in ("t_h", "decay", "peak_fuel_c", "vessel_c",
                            "rccs_w_per_m", "decay_w_per_m")}
    time, dt = 0.0, 1.0
    energy = {"in": 0.0, "out": 0.0, "stored": 0.0}
    t_end = case.days * 86400.0
    while time < t_end - 1e-9:
        dt = min(dt * 1.05, case.max_dt, t_end - time)
        frac = decay_fraction(time + 0.5 * dt, case.operating_time_s,
                              case.decay_margin, case.decay_form)
        source = q_vol * frac * vol
        new = temps.copy()
        for _ in range(3):  # Picard iterations on T-dependent properties
            mid = 0.5 * (temps + new)
            g, g_out, t_sink = conductances(mid)
            cap = cap_of(mid)
            diag = cap / dt + np.append(0.0, g) + np.append(g, 0.0)
            diag[-1] += g_out
            rhs = cap / dt * temps + source
            rhs[-1] += g_out * t_sink
            new = thomas(np.append(0.0, -g), diag, np.append(-g, 0.0), rhs)
        q_out = g_out * (new[-1] - t_sink)
        energy["in"] += source.sum() * dt
        energy["out"] += q_out * dt
        energy["stored"] += np.sum(cap * (new - temps))
        temps = new
        time += dt
        hist["t_h"].append(time / 3600.0)
        hist["decay"].append(frac)
        hist["peak_fuel_c"].append(temps[heated].max() - K0)
        hist["vessel_c"].append(temps[vessel].max() - K0)
        hist["rccs_w_per_m"].append(q_out)
        hist["decay_w_per_m"].append(source.sum())
    out = {k: np.array(v) for k, v in hist.items()}
    i_peak = int(np.argmax(out["peak_fuel_c"]))
    out.update({
        "peak_c": out["peak_fuel_c"][i_peak],
        "peak_time_h": out["t_h"][i_peak],
        "vessel_peak_c": out["vessel_c"].max(),
        "energy_error": (energy["in"] - energy["out"] - energy["stored"])
        / max(energy["in"], 1e-30),
        "r_c": r_c, "owner": owner, "final_k": temps,
    })
    return out


def passing_power(case, limit_c=p.FUEL_TEMPERATURE_LIMIT_C):
    """Return the power (W) at which the peak fuel temperature just
    meets the limit, by bisection."""
    lo, hi = 0.1 * case.power_w, 3.0 * case.power_w
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        if solve(replace(case, power_w=mid))["peak_c"] < limit_c:
            lo = mid
        else:
            hi = mid
    return lo


def sensitivity_cases():
    """Return the reference case and one-at-a-time sensitivities."""
    ref = our_core()
    return [
        ref,
        our_core("unirradiated graphite", fluence=0.0),
        our_core("graphite at 8e25 n/m2", fluence=8.0),
        replace(our_core("no decay heat margin"), decay_margin=1.0),
        replace(our_core("Way-Wigner, operating time"),
                decay_form="way-wigner"),
        replace(our_core("axial peaking 1.6"), axial_peaking=1.6),
        our_core("initial fuel zone 1100 C", initial_fuel_c=1100.0),
        replace(our_core("end-of-life power shape",
                         ring_power=p.RING_POWER_EOL),
                axial_peaking=p.AXIAL_PEAKING_EOL),
    ]


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mhtgr", action="store_true",
                        help="only the MHTGR-350 benchmark check")
    args = parser.parse_args()
    Path("results").mkdir(exist_ok=True)
    Path("figures").mkdir(exist_ok=True)

    if args.mhtgr:
        for peaking in (1.0, 1.4):
            res = solve(mhtgr_core(peaking))
            print(f"MHTGR-350, axial peaking {peaking}: peak "
                  f"{res['peak_c']:.0f} C at {res['peak_time_h']:.0f} h, "
                  f"vessel {res['vessel_peak_c']:.0f} C "
                  f"(published: about 1370 C at 55 h, [K89])")
        return

    rows, results = [], {}
    for case in sensitivity_cases():
        res = solve(case)
        results[case.name] = res
        rows.append({
            "case": case.name, "power_mwt": case.power_w / 1e6,
            "axial_peaking": case.axial_peaking,
            "peak_fuel_c": round(res["peak_c"], 1),
            "peak_time_h": round(res["peak_time_h"], 1),
            "vessel_peak_c": round(res["vessel_peak_c"], 1),
            "passes": res["peak_c"] < p.FUEL_TEMPERATURE_LIMIT_C,
            "energy_error": f"{res['energy_error']:.1e}",
        })
        print(f"{case.name:<28} peak {res['peak_c']:6.0f} C at "
              f"{res['peak_time_h']:5.1f} h, vessel "
              f"{res['vessel_peak_c']:4.0f} C, energy error "
              f"{res['energy_error']:.1e}")

    ref_case = sensitivity_cases()[0]
    limit_power = passing_power(ref_case)
    density = limit_power / ref_case.heated_volume_m3 / 1e6
    print(f"Power at which the reference case just reaches "
          f"{p.FUEL_TEMPERATURE_LIMIT_C:.0f} C: {limit_power / 1e6:.1f} "
          f"MWt ({density:.2f} W/cm3 average in the fuel zone)")
    rows.append({"case": "power for 1600 C, reference",
                 "power_mwt": round(limit_power / 1e6, 2),
                 "axial_peaking": ref_case.axial_peaking,
                 "peak_fuel_c": p.FUEL_TEMPERATURE_LIMIT_C,
                 "peak_time_h": "", "vessel_peak_c": "", "passes": "",
                 "energy_error": ""})
    with open("results/decay_heat_summary.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    ref = results["reference"]
    with open("results/decay_heat_reference.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["t_h", "decay_fraction", "peak_fuel_c", "vessel_c",
                         "decay_w_per_m", "rccs_w_per_m"])
        step = max(1, len(ref["t_h"]) // 400)
        for i in range(0, len(ref["t_h"]), step):
            writer.writerow([f"{ref['t_h'][i]:.3f}",
                             f"{ref['decay'][i]:.5f}",
                             f"{ref['peak_fuel_c'][i]:.1f}",
                             f"{ref['vessel_c'][i]:.1f}",
                             f"{ref['decay_w_per_m'][i]:.0f}",
                             f"{ref['rccs_w_per_m'][i]:.0f}"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    for name, res in results.items():
        style = "-" if name == "reference" else "--"
        ax1.plot(res["t_h"], res["peak_fuel_c"], style,
                 lw=2 if name == "reference" else 1, label=name)
    ax1.axhline(p.FUEL_TEMPERATURE_LIMIT_C, color="k", lw=1)
    ax1.set_xscale("log")
    ax1.set_xlim(0.1, p.DLOFC_DAYS * 24)
    ax1.set_xlabel("Time after loss of forced cooling (h)")
    ax1.set_ylabel("Peak fuel temperature (C)")
    ax1.legend(fontsize=6)
    ax2.plot(ref["t_h"], ref["decay_w_per_m"] / 1e3, label="decay heat")
    ax2.plot(ref["t_h"], ref["rccs_w_per_m"] / 1e3, label="to RCCS")
    ax2.set_xscale("log")
    ax2.set_xlim(0.1, p.DLOFC_DAYS * 24)
    ax2.set_xlabel("Time (h)")
    ax2.set_ylabel("kW per metre at the peak plane")
    ax2.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig("figures/decay_heat.png", dpi=150)
    plt.close(fig)
    print("Wrote results/decay_heat_summary.csv, "
          "results/decay_heat_reference.csv and figures/decay_heat.png")


if __name__ == "__main__":
    main()
