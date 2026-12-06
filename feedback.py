"""Script 6: temperature coefficients of reactivity.

All runs are the full core, rods out, fresh fuel, explicit TRISO.
Series, each changing one thing from the 900 K reference:

    fuel      fuel (kernel, coatings, compact matrix) at each temperature;
              graphite and helium at 900 K
    graphite  block and reflector graphite and helium at each
              temperature; fuel at 900 K; as-built dimensions
    expanded  as graphite, with the graphite also expanded to that
              temperature: every graphite length times
              s = 1 + GRAPHITE_CTE (T - AS_BUILT_TEMPERATURE), graphite
              density divided by s^3, fuel mass kept
    packing   the 900 K reference with a second particle packing seed

The coefficient over each interval is the reactivity difference
between neighbouring temperatures divided by the interval, with its
1-sigma uncertainty. It is "resolved" when the difference exceeds 3
sigma. The fuel coefficient plus the expanded-graphite coefficient is
the total, which S7 requires to be negative throughout.

Usage:
    python feedback.py --series fuel graphite expanded packing
    python feedback.py --summary
"""

import argparse
import csv
import os
from contextlib import contextmanager
from pathlib import Path

import openmc

import checks
import core
import params as p

RESULTS = Path("results/feedback.csv")


# Suffix for check runs with other params overrides (for example more
# inactive batches), set by main() so they never mix with the series.
VARIANT = ""


def suffix():
    """Return "" for fresh fuel, or "_step<N>" with burnt fuel, plus the
    check-run variant if any."""
    step = "" if p.BURNT_STEP is None else f"_step{p.BURNT_STEP}"
    return step + VARIANT


def results_path():
    """Return the results file for the current fuel state."""
    return RESULTS.with_name(f"feedback{suffix()}.csv")
FIELDS = ["series", "temperature", "fuel_t", "graphite_t", "expansion",
          "packing_seed", "k_eff", "sigma", "checks_pass",
          "model_revision", "run_dir", "runtime_s"]
REFERENCE_T = p.FUEL_TEMPERATURE
GRAPHITE_LENGTHS = ("LATTICE_PITCH", "FUEL_HOLE_RADIUS",
                    "COOLANT_HOLE_RADIUS", "SMALL_COOLANT_HOLE_RADIUS",
                    "BLOCK_FLAT_TO_FLAT", "BLOCK_HEIGHT",
                    "AXIAL_REFLECTOR_HEIGHT", "CORE_OUTER_RADIUS",
                    "CONTROL_HOLE_RADIUS", "CONTROL_HOLE_OFFSET",
                    "BP_HOLE_RADIUS")


def expansion_factor(temperature):
    """Return the linear expansion of graphite from as-built to T."""
    return 1.0 + p.GRAPHITE_CTE * (temperature - p.AS_BUILT_TEMPERATURE)


@contextmanager
def expanded_graphite(temperature):
    """Expand every graphite length to temperature, keeping all masses.

    Graphite lengths scale by s and graphite density by 1/s^3. The fuel
    compacts keep their radius; the packed slices are spaced s apart
    (see unit_cell.stack_slices) and the matrix density is cut so the
    compact matrix mass is unchanged. params is restored on exit.
    """
    s = expansion_factor(temperature)
    names = GRAPHITE_LENGTHS + ("GRAPHITE_DENSITY", "MATRIX_DENSITY",
                                "BP_MATRIX_C_DENSITY",
                                "AXIAL_SLICE_STRETCH")
    saved = {name: getattr(p, name) for name in names}
    try:
        for name in GRAPHITE_LENGTHS:
            setattr(p, name, saved[name] * s)
        p.GRAPHITE_DENSITY = saved["GRAPHITE_DENSITY"] / s ** 3
        pf = p.PACKING_FRACTION
        p.MATRIX_DENSITY = saved["MATRIX_DENSITY"] * (1 - pf) / (s - pf)
        bpf = p.BP_PACKING_FRACTION
        p.BP_MATRIX_C_DENSITY = (saved["BP_MATRIX_C_DENSITY"] * (1 - bpf)
                                 / (s - bpf))
        p.AXIAL_SLICE_STRETCH = s
        yield s
    finally:
        for name, value in saved.items():
            setattr(p, name, value)


def run_point(series, temperature, homogenised=False):
    """Run one point of a series and append it to the results file."""
    fuel_t, graphite_t = REFERENCE_T, REFERENCE_T
    if series == "fuel":
        fuel_t = temperature
    elif series in ("graphite", "expanded"):
        graphite_t = temperature
    state = core.CoreState(fuel_temperature=fuel_t,
                           graphite_temperature=graphite_t)
    seed = p.ALT_PACKING_SEED if series == "packing" else p.PACKING_SEED
    saved_seed = p.PACKING_SEED
    p.PACKING_SEED = seed
    try:
        if series == "expanded":
            if homogenised:
                raise ValueError("Expansion keeps fuel mass only with "
                                 "explicit particles.")
            with expanded_graphite(temperature) as s:
                model = core.build_model(homogenised=False, state=state)
        else:
            s = 1.0
            model = core.build_model(homogenised=homogenised, state=state)
    finally:
        p.PACKING_SEED = saved_seed

    mode = "homogenised" if homogenised else "explicit"
    run_dir = (Path("runs") / f"feedback_{series}_{temperature:g}_{mode}_"
               f"{p.MODEL_REVISION}{suffix()}")
    os.makedirs(run_dir, exist_ok=True)
    statepoint = model.run(cwd=run_dir, output=False)
    check = checks.check_statepoint(statepoint)
    with openmc.StatePoint(statepoint) as sp:
        k, sigma = sp.keff.nominal_value, sp.keff.std_dev
    row = {"series": series, "temperature": temperature, "fuel_t": fuel_t,
           "graphite_t": graphite_t, "expansion": round(s, 6),
           "packing_seed": seed, "k_eff": round(k, 5),
           "sigma": round(sigma, 5), "checks_pass": check["pass"],
           "model_revision": p.MODEL_REVISION, "run_dir": str(run_dir),
           "runtime_s": check["runtime_s"]}
    RESULTS.parent.mkdir(exist_ok=True)
    new_file = not results_path().exists()
    with open(results_path(), "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow(row)
    with open("results/run_checks.csv", "a", newline="") as f:
        csv.DictWriter(f, fieldnames=check.keys()).writerow(check)
    print(f"{series:<9} T = {temperature:6.1f} K  s = {s:.6f}  "
          f"k = {k:.5f} +/- {sigma:.5f}  checks {check['pass']}",
          flush=True)
    return row


def series_points(series):
    """Return the temperatures a series needs, skipping shared points.

    The 900 K fuel and graphite points are the reference run, and the
    as-built expanded point is the graphite point at the same
    temperature, so none of these is run twice.
    """
    if series == "packing":
        return [REFERENCE_T]
    temps = list(p.FEEDBACK_TEMPERATURES)
    if series in ("fuel", "graphite"):
        temps.remove(REFERENCE_T)
    if series == "expanded":
        temps.remove(p.AS_BUILT_TEMPERATURE)
    return temps


def reference_point():
    """Return (k, sigma) of the 900 K reference, rods out, explicit.

    It is the "rods out hot" case of accidents.py: the same model and
    seed, so it is not run twice. With burnt fuel it is the full-core
    run of the same step from `depletion.py --core-series --poison`.
    """
    if p.BURNT_STEP is not None:
        import depletion

        days, burnup, k, s = depletion.load_series(True)
        with open(depletion.series_path(True)) as f:
            steps = [int(r["step"]) for r in csv.DictReader(f)]
        i = sorted(set(steps)).index(p.BURNT_STEP)
        return float(k[i]), float(s[i])
    with open("results/accidents.csv") as f:
        rows = [r for r in csv.DictReader(f)
                if r["case"] == "rods out hot"
                and r["compact_model"] == "explicit"
                and r["model_revision"] == p.MODEL_REVISION]
    return float(rows[-1]["k_eff"]), float(rows[-1]["sigma"])


def load_series():
    """Return {series: {temperature: (k, sigma)}}, shared points filled."""
    data = {s: {} for s in ("fuel", "graphite", "expanded", "packing")}
    with open(results_path()) as f:
        for r in csv.DictReader(f):
            if r["model_revision"] == p.MODEL_REVISION:
                data[r["series"]][float(r["temperature"])] = (
                    float(r["k_eff"]), float(r["sigma"]))
    ref = reference_point()
    data["fuel"][REFERENCE_T] = ref
    data["graphite"][REFERENCE_T] = ref
    if p.AS_BUILT_TEMPERATURE in data["graphite"]:
        data["expanded"][p.AS_BUILT_TEMPERATURE] = (
            data["graphite"][p.AS_BUILT_TEMPERATURE])
    data["reference"] = {REFERENCE_T: ref}
    return data


def coefficients(points):
    """Return per-interval coefficients from {T: (k, sigma)}.

    Each row: (T1, T2, pcm/K, sigma pcm/K, delta rho pcm, sigma pcm).
    """
    temps = sorted(points)
    rows = []
    for t1, t2 in zip(temps, temps[1:]):
        (k1, s1), (k2, s2) = points[t1], points[t2]
        drho, sig = checks.reactivity_difference(k1, s1, k2, s2)
        rows.append((t1, t2, drho / (t2 - t1), sig / (t2 - t1), drho, sig))
    return rows


def summarise():
    """Write the coefficient table and figure; print the S7 verdict."""
    import math

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data = load_series()
    out_rows = []
    by_series = {}
    for series in ("fuel", "graphite", "expanded"):
        by_series[series] = coefficients(data[series])
        for t1, t2, a, sa, drho, sig in by_series[series]:
            out_rows.append({"series": series, "t1": t1, "t2": t2,
                             "pcm_per_k": round(a, 3),
                             "sigma": round(sa, 3),
                             "delta_rho_pcm": round(drho),
                             "delta_sigma_pcm": round(sig),
                             "resolved_3sigma": abs(drho) > 3 * sig})
    # Total = fuel + expanded graphite (the graphite series with the
    # expansion), interval by interval. Intervals are matched by their
    # end temperatures; a missing one stops the summary rather than
    # pairing the wrong intervals.
    expanded = {(r[0], r[1]): r for r in by_series["expanded"]}
    for t1, t2, a_f, s_f, _, _ in by_series["fuel"]:
        if (t1, t2) not in expanded:
            raise ValueError(
                f"No expanded-graphite interval {t1}-{t2} K. The "
                f"{p.AS_BUILT_TEMPERATURE} K point is the graphite "
                "series run; run it first.")
        _, _, a_e, s_e, _, _ = expanded[(t1, t2)]
        a, s = a_f + a_e, math.hypot(s_f, s_e)
        out_rows.append({"series": "total (fuel + expanded graphite)",
                         "t1": t1, "t2": t2, "pcm_per_k": round(a, 3),
                         "sigma": round(s, 3),
                         "delta_rho_pcm": round(a * (t2 - t1)),
                         "delta_sigma_pcm": round(s * (t2 - t1)),
                         "resolved_3sigma": abs(a) > 3 * s})
    with open(f"results/feedback_coefficients{suffix()}.csv", "w",
              newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out_rows[0].keys())
        writer.writeheader()
        writer.writerows(out_rows)
    for r in out_rows:
        print(f"{r['series']:<34} {r['t1']:6.1f}-{r['t2']:6.1f} K  "
              f"{r['pcm_per_k']:+7.2f} +/- {r['sigma']:.2f} pcm/K  "
              f"resolved {r['resolved_3sigma']}")
    if data["packing"]:
        (k2, s2), = data["packing"].values()
        k1, s1 = data["reference"][REFERENCE_T]
        d, s = checks.reactivity_difference(k1, s1, k2, s2)
        print(f"Second packing seed minus reference: {d:+.0f} +/- {s:.0f} "
              f"pcm")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for series, marker in (("fuel", "o"), ("graphite", "s"),
                           ("expanded", "^")):
        pts = data[series]
        temps = sorted(pts)
        rho = [checks.reactivity_pcm(pts[t][0]) for t in temps]
        err = [3 * pts[t][1] / pts[t][0] ** 2 * 1e5 for t in temps]
        axes[0].errorbar(temps, rho, yerr=err, marker=marker, capsize=3,
                         label=series)
    axes[0].set_xlabel("Temperature of the varied component (K)")
    axes[0].set_ylabel("Reactivity (pcm), error bar 3 sigma")
    axes[0].legend()
    for i, series in enumerate(("fuel", "expanded",
                                "total (fuel + expanded graphite)")):
        rows = [r for r in out_rows if r["series"] == series]
        mids = [0.5 * (r["t1"] + r["t2"]) + (i - 1) * 25 for r in rows]
        axes[1].errorbar(mids, [r["pcm_per_k"] for r in rows],
                         yerr=[3 * r["sigma"] for r in rows], fmt="o",
                         capsize=3, label=series)
    axes[1].axhline(0.0, color="k", lw=1)
    axes[1].set_xlabel("Interval mid-point (K)")
    axes[1].set_ylabel("Coefficient (pcm/K), error bar 3 sigma")
    axes[1].legend(fontsize=7)
    fig.tight_layout()
    Path("figures").mkdir(exist_ok=True)
    fig.savefig(f"figures/feedback_{p.MODEL_REVISION}{suffix()}.png",
                dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--series", nargs="*",
                        default=["fuel", "graphite", "expanded",
                                 "packing"])
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--set", nargs="*", default=[],
                        metavar="NAME=VALUE",
                        help="override params values, e.g. BURNT_STEP")
    parser.add_argument("--temperatures", nargs="*", type=float,
                        default=None,
                        help="run only these points of each series")
    args = parser.parse_args()
    global VARIANT
    core.apply_overrides(args.set)
    other = [x for x in args.set if not x.startswith("BURNT_STEP=")]
    VARIANT = ("_" + "".join(ch if ch.isalnum() else "_"
                             for ch in "_".join(other))) if other else ""
    if args.summary:
        summarise()
        return
    for series in args.series:
        for temperature in series_points(series):
            if args.temperatures is None or temperature in args.temperatures:
                run_point(series, temperature)


if __name__ == "__main__":
    main()
