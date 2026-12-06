"""Script 7: fuel burn-up and core lifetime.

Burns one fuel block (block.py, explicit TRISO, infinite lattice, 900 K)
at the core-average specific power with openmc.deplete and the
ENDF/B-VIII.0 thermal-spectrum chain. Every kernel in the block shares
one fuel material, so the composition is the block average.

The core's k-effective over life is found two ways:
- directly (`--core-series`): the full explicit core, hot, all rods out,
  with every kernel (and B4C particle) given the block's burnt
  composition at each step. This is the reported value. It keeps the
  block-average composition everywhere, so it ignores the spatial
  spread of burn-up across the core.
- by the ratio estimate k_core(t) = k_block(t) * k_core(0) / k_block(0),
  which assumes leakage does not change with burn-up. The direct series
  tests it.
The lifetime is the time at which k_core reaches 1 (hot, all rods out,
equilibrium xenon).

Usage:
    python depletion.py --scope           # time one step, then stop
    python depletion.py                   # full burn-up, no poison
    python depletion.py --poison          # full burn-up, with poison
    python depletion.py --extend --poison # continue past 60 MWd/kg
    python depletion.py --core-series --poison   # full core each step
    python depletion.py --summary         # tables, lifetime, figure
"""

import argparse
import csv
import math
import os
import time
from pathlib import Path

import numpy as np
import openmc
import openmc.deplete

import block
import checks
import core
import inventory
import params as p

RUN_ROOT = Path("runs")


def specific_power():
    """Return the core-average specific power in W/gHM."""
    uranium, _ = inventory.heavy_metal_per_block()
    n_blocks = inventory.core_fuel_blocks()
    return p.THERMAL_POWER_MWT * 1e6 / (uranium * n_blocks)


def build_block_model(poison=False, homogenised=False):
    """Return the block model set up for depletion.

    Sets the volume of the shared fuel material (and the poison, if any)
    so reaction rates can be normalised. Homogenised fuel (poison still
    explicit) is for scoping poison designs only.
    """
    model = block.build_model(homogenised=homogenised, poison=poison)
    model.settings.particles = p.DEPLETION_PARTICLES
    model.settings.batches = p.DEPLETION_BATCHES
    model.settings.inactive = p.DEPLETION_INACTIVE
    volumes = block.depletable_volumes(poison)
    if homogenised:
        del volumes[f"{p.KERNEL_MATERIAL} kernel"]
        volumes["homogenised compact"] = (
            block.count_sites(poison)["fuel"] * math.pi
            * p.COMPACT_RADIUS ** 2 * p.UNIT_CELL_HEIGHT)
    for mat in model.geometry.get_all_materials().values():
        if mat.name in volumes:
            mat.depletable = True
            mat.volume = volumes[mat.name]
    return model


# Suffix for scoping variants (homogenised fuel, params overrides),
# set by main(); empty for the reference runs.
VARIANT = ""


def run_dir(poison):
    """Return the working folder of a depletion run."""
    tag = "poison" if poison else "nopoison"
    return RUN_ROOT / f"depletion_{tag}_{p.MODEL_REVISION}{VARIANT}"


def results_file(poison, step=None):
    """Return the results file that holds a step (default: the last).

    An extension run (`--extend`) restarts from the end of the main run.
    Its file repeats the main run's last step and holds the new steps
    after it; the earlier slots are empty placeholders, so steps up to
    the end of the main run come from the main file.
    """
    main = run_dir(poison) / "depletion_results.h5"
    extended = run_dir(poison) / "extend" / "depletion_results.h5"
    if not extended.exists():
        return main
    if step is not None and step < len(openmc.deplete.Results(main)):
        return main
    return extended


def bol(poison=False, homogenised=False):
    """Run the fresh depletion block once; return (k, sigma)."""
    model = build_block_model(poison, homogenised)
    folder = run_dir(poison) / "bol"
    os.makedirs(folder, exist_ok=True)
    statepoint = model.run(cwd=folder, output=False)
    with openmc.StatePoint(statepoint) as sp:
        return sp.keff.nominal_value, sp.keff.std_dev


def run(poison=False, scope=False, homogenised=False):
    """Run the depletion (or one scoping step) and return elapsed s."""
    model = build_block_model(poison, homogenised)
    folder = run_dir(poison) / ("scope" if scope else "")
    os.makedirs(folder, exist_ok=True)
    start = time.time()
    cwd = os.getcwd()
    chain = os.path.abspath(p.DEPLETION_CHAIN)
    os.chdir(folder)
    try:
        operator = openmc.deplete.CoupledOperator(model, chain)
        steps = (p.DEPLETION_STEPS_MWD_KG[:1] if scope
                 else p.DEPLETION_STEPS_MWD_KG)
        integrator = openmc.deplete.CECMIntegrator(
            operator, steps, power_density=specific_power(),
            timestep_units="MWd/kg")
        integrator.integrate()
    finally:
        os.chdir(cwd)
    return time.time() - start


def extend(poison=True):
    """Continue a finished depletion run by DEPLETION_EXTEND_MWD_KG.

    Restarts from the last step of the main run (same model, chain,
    power and settings) and returns elapsed s.
    """
    model = build_block_model(poison)
    previous = openmc.deplete.Results(run_dir(poison)
                                      / "depletion_results.h5")
    folder = run_dir(poison) / "extend"
    os.makedirs(folder, exist_ok=True)
    start = time.time()
    cwd = os.getcwd()
    chain = os.path.abspath(p.DEPLETION_CHAIN)
    os.chdir(folder)
    try:
        operator = openmc.deplete.CoupledOperator(
            model, chain, prev_results=previous)
        integrator = openmc.deplete.CECMIntegrator(
            operator, p.DEPLETION_EXTEND_MWD_KG,
            power_density=specific_power(), timestep_units="MWd/kg")
        integrator.integrate()
    finally:
        os.chdir(cwd)
    return time.time() - start


def load(poison=False):
    """Return time (d), burn-up (MWd/kg), k and sigma for a run.

    Joins the main run and its extension, if there is one.
    """
    main = run_dir(poison) / "depletion_results.h5"
    days, keff = openmc.deplete.Results(main).get_keff(time_units="d")
    last = results_file(poison)
    if last != main:
        more_days, more_keff = openmc.deplete.Results(last).get_keff(
            time_units="d")
        days = np.concatenate([days, more_days[len(days):]])
        keff = np.concatenate([keff, more_keff[len(keff):]])
    burnup = days * specific_power() / 1e3  # W/g x d = kWd/kg -> MWd/kg
    return days, burnup, keff[:, 0], keff[:, 1]


def core_reference(poison=True):
    """Return (k, sigma) of the fresh explicit core, hot, rods out.

    With poison (the design) it is the "rods out hot" case of
    accidents.py; without, the `core.py --explicit --set
    BURNABLE_POISON=False` run. None if that run is not in the results.
    """
    import feedback

    if poison == p.BURNABLE_POISON:
        return feedback.reference_point()
    with open("results/core_keff.csv") as f:
        rows = [r for r in csv.DictReader(f)
                if r["case"] == "rods out (BURNABLE_POISON=False)"
                and r["compact_model"] == "explicit"
                and r["model_revision"] == p.MODEL_REVISION]
    if not rows:
        return None
    return float(rows[-1]["k_eff"]), float(rows[-1]["sigma"])


def series_path(poison):
    """Return the results file of the direct core series."""
    tag = "with_poison" if poison else "no_poison"
    return Path(f"results/depletion_core_{tag}_{p.MODEL_REVISION}.csv")


def load_series(poison):
    """Return arrays (days, burnup, k, sigma) of the direct core series,
    the latest row of each step, or None if there is none."""
    path = series_path(poison)
    if not path.exists():
        return None
    rows = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            rows[int(row["step"])] = row
    steps = sorted(rows)
    return tuple(np.array([float(rows[i][key]) for i in steps])
                 for key in ("days", "burnup_mwd_kg", "k_eff", "sigma"))


def summarise(cases=(False, True)):
    """Write the burn-up tables and figure; print lifetimes."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4))
    for poison in cases:
        if not (run_dir(poison) / "depletion_results.h5").exists():
            continue
        tag = "with poison" if poison else "no poison"
        days, burnup, k, s = load(poison)
        reference = core_reference(poison)
        k_core = s_core = np.full_like(k, np.nan)
        if reference is not None:
            k_core0, s_core0 = reference
            k_core = k * k_core0 / k[0]
            s_core = k_core * np.hypot(s / k, s_core0 / k_core0)
        path = Path(f"results/depletion_{tag.replace(' ', '_')}_"
                    f"{p.MODEL_REVISION}{VARIANT}.csv")
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["days", "burnup_mwd_kg", "k_block", "sigma",
                             "k_core_ratio_est", "sigma_core"])
            for row in zip(days, burnup, k, s, k_core, s_core):
                writer.writerow([f"{row[0]:.2f}", f"{row[1]:.3f}",
                                 f"{row[2]:.5f}", f"{row[3]:.5f}",
                                 f"{row[4]:.5f}", f"{row[5]:.5f}"])
        ax.plot(burnup, k, "--", lw=1, label=f"block k-inf, {tag}")
        if reference is not None:
            report(f"{tag}, ratio estimate", days, k_core)
            ax.plot(burnup, k_core, ":", lw=1,
                    label=f"core, ratio estimate, {tag}")
        direct = load_series(poison)
        if direct is not None:
            d_days, d_burnup, d_k, d_s = direct
            report(f"{tag}, full core", d_days, d_k, d_s)
            ax.errorbar(d_burnup, d_k, yerr=3 * d_s, capsize=2, ms=3,
                        marker="o", label=f"full core (3 sigma), {tag}")
    ax.axhline(1.0, color="k", lw=1)
    ax.set_xlabel("Burn-up (MWd/kgU)")
    ax.set_ylabel("k")
    sec = ax.secondary_xaxis(
        "top", functions=(lambda b: b / specific_power() * 1e3,
                          lambda d: d * specific_power() / 1e3))
    sec.set_xlabel("Full-power days")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"figures/depletion_{p.MODEL_REVISION}{VARIANT}.png",
                dpi=150)
    plt.close(fig)


def lifetime(days, k_core):
    """Return the first time (d) at which k_core falls to 1, or None."""
    for i in range(1, len(days)):
        if k_core[i - 1] >= 1.0 > k_core[i]:
            w = (k_core[i - 1] - 1.0) / (k_core[i - 1] - k_core[i])
            return days[i - 1] + w * (days[i] - days[i - 1])
    return None


def report(label, days, k_core, sigma=None):
    """Print when k_core reaches 1, with a 3-sigma range if given."""
    end = lifetime(days, k_core)
    if end is None:
        print(f"{label}: k_core stays above 1 to {days[-1]:.0f} d")
        return
    text = (f"{label}: k_core reaches 1 at {end:.1f} full-power days "
            f"({end * specific_power() / 1e3:.2f} MWd/kg)")
    if sigma is not None:
        low = lifetime(days, k_core - 3 * sigma)
        high = lifetime(days, k_core + 3 * sigma)
        text += f", 3-sigma range {low:.1f} to {high:.1f} d" if (
            low is not None and high is not None) else ""
    print(text)


def core_series(poison=True, steps=None):
    """Run the full explicit core with the burnt fuel of each step.

    Hot, all rods out, equilibrium xenon. Appends to series_path(poison)
    and to results/run_checks.csv.
    """
    days, burnup, k_block, _ = load(poison)
    steps = range(len(days)) if steps is None else steps
    path = series_path(poison)
    new_file = not path.exists()
    for step in steps:
        p.BURNT_STEP = step
        try:
            model = core.build_model(homogenised=False, poison=poison)
        finally:
            p.BURNT_STEP = None
        tag = "poison" if poison else "nopoison"
        folder = RUN_ROOT / (f"depletion_core_{tag}_step{step}_"
                             f"{p.MODEL_REVISION}")
        os.makedirs(folder, exist_ok=True)
        sp_path = model.run(cwd=folder, output=False)
        row = checks.check_statepoint(sp_path)
        with open("results/run_checks.csv", "a", newline="") as f:
            csv.DictWriter(f, fieldnames=row.keys()).writerow(row)
        with open(path, "a", newline="") as f:
            writer = csv.writer(f)
            if new_file:
                writer.writerow(["step", "days", "burnup_mwd_kg", "k_block",
                                 "k_eff", "sigma", "checks_pass",
                                 "run_dir"])
                new_file = False
            writer.writerow([step, f"{days[step]:.2f}",
                             f"{burnup[step]:.3f}", f"{k_block[step]:.5f}",
                             f"{row['k_eff']:.5f}", f"{row['sigma']:.5f}",
                             row["pass"], str(folder)])
        print(f"Step {step} ({burnup[step]:.1f} MWd/kg, {days[step]:.1f} "
              f"d): core k = {row['k_eff']:.5f} +/- {row['sigma']:.5f}  "
              f"checks {row['pass']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scope", action="store_true")
    parser.add_argument("--poison", action="store_true")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--extend", action="store_true",
                        help="continue a finished run to higher burn-up")
    parser.add_argument("--core-series", action="store_true")
    parser.add_argument("--steps", nargs="*", type=int, default=None)
    parser.add_argument("--bol", action="store_true",
                        help="one transport run of the fresh block")
    parser.add_argument("--homogenised", action="store_true",
                        help="homogenised fuel, for poison scoping")
    parser.add_argument("--set", nargs="*", default=[],
                        metavar="NAME=VALUE",
                        help="override params values (poison scoping)")
    args = parser.parse_args()
    global VARIANT
    label = core.apply_overrides(args.set)
    VARIANT = ("_homog" if args.homogenised else "") + (
        "_" + "".join(ch if ch.isalnum() else "_" for ch in label)
        if label else "")
    if args.summary:
        summarise()
    elif args.core_series:
        core_series(args.poison, args.steps)
    elif args.extend:
        elapsed = extend(args.poison)
        print(f"Elapsed {elapsed / 60:.1f} min")
    elif args.bol:
        k, s = bol(args.poison, args.homogenised)
        print(f"Fresh block{VARIANT}: k_inf = {k:.5f} +/- {s:.5f}")
    else:
        elapsed = run(args.poison, args.scope, args.homogenised)
        print(f"Elapsed {elapsed / 60:.1f} min")


if __name__ == "__main__":
    main()
