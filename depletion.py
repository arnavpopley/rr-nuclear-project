"""Script 7: fuel burn-up and core lifetime.

Burns one fuel block (block.py, explicit TRISO, infinite lattice, 900 K)
at the core-average specific power with openmc.deplete and the
ENDF/B-VIII.0 thermal-spectrum chain. Every kernel in the block shares
one fuel material, so the composition is the block average.

The core's k-effective over life is estimated from the block's
k-infinity by keeping the beginning-of-life ratio
    k_core(t) = k_block(t) * k_core(0) / k_block(0),
which assumes the leakage and the reflector's effect do not change with
burn-up. The lifetime is the time at which k_core reaches 1 (hot, all
rods out, equilibrium xenon). `--check-core` tests the ratio by running
the full core with the burnt fuel composition.

Usage:
    python depletion.py --scope           # time one step, then stop
    python depletion.py                   # full burn-up, no poison
    python depletion.py --summary         # tables, lifetime, figure
    python depletion.py --check-core STEP # full core at a burnt step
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


def build_block_model(poison=False):
    """Return the explicit block model set up for depletion.

    Sets the volume of the shared fuel material (and the poison, if any)
    so reaction rates can be normalised.
    """
    model = block.build_model(homogenised=False, poison=poison)
    model.settings.particles = p.DEPLETION_PARTICLES
    model.settings.batches = p.DEPLETION_BATCHES
    model.settings.inactive = p.DEPLETION_INACTIVE
    volumes = block.depletable_volumes(poison)
    for mat in model.geometry.get_all_materials().values():
        if mat.name in volumes:
            mat.depletable = True
            mat.volume = volumes[mat.name]
    return model


def run_dir(poison):
    """Return the working folder of a depletion run."""
    tag = "poison" if poison else "nopoison"
    return RUN_ROOT / f"depletion_{tag}_{p.MODEL_REVISION}"


def run(poison=False, scope=False):
    """Run the depletion (or one scoping step) and return elapsed s."""
    model = build_block_model(poison)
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


def load(poison=False):
    """Return time (d), burn-up (MWd/kg), k and sigma for a run."""
    results = openmc.deplete.Results(run_dir(poison)
                                     / "depletion_results.h5")
    days, keff = results.get_keff(time_units="d")
    burnup = days * specific_power() / 1e3  # W/g x d = kWd/kg -> MWd/kg
    return days, burnup, keff[:, 0], keff[:, 1]


def core_reference():
    """Return (k, sigma) of the explicit rods-out core, this revision."""
    with open("results/core_keff.csv") as f:
        rows = [r for r in csv.DictReader(f)
                if r["case"] == "rods out" and r["compact_model"] == "explicit"
                and r["model_revision"] == p.MODEL_REVISION]
    return float(rows[-1]["k_eff"]), float(rows[-1]["sigma"])


def lifetime(days, k_core):
    """Return the first time (d) at which k_core falls to 1, or None."""
    for i in range(1, len(days)):
        if k_core[i - 1] >= 1.0 > k_core[i]:
            w = (k_core[i - 1] - 1.0) / (k_core[i - 1] - k_core[i])
            return days[i - 1] + w * (days[i] - days[i - 1])
    return None


def summarise(cases=(False, True)):
    """Write the burn-up table and figure; print lifetimes."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    k_core0, s_core0 = core_reference()
    fig, ax = plt.subplots(figsize=(7, 4))
    for poison in cases:
        if not (run_dir(poison) / "depletion_results.h5").exists():
            continue
        days, burnup, k, s = load(poison)
        ratio = k_core0 / k[0]
        k_core = k * ratio
        s_core = k_core * np.hypot(s / k, s_core0 / k_core0)
        tag = "with poison" if poison else "no poison"
        path = Path(f"results/depletion_{tag.replace(' ', '_')}_"
                    f"{p.MODEL_REVISION}.csv")
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["days", "burnup_mwd_kg", "k_block", "sigma",
                             "k_core_est", "sigma_core"])
            for row in zip(days, burnup, k, s, k_core, s_core):
                writer.writerow([f"{row[0]:.2f}", f"{row[1]:.3f}",
                                 f"{row[2]:.5f}", f"{row[3]:.5f}",
                                 f"{row[4]:.5f}", f"{row[5]:.5f}"])
        end = lifetime(days, k_core)
        if end is None:
            print(f"{tag}: k_core stays above 1 to {days[-1]:.0f} d")
        else:
            print(f"{tag}: k_core reaches 1 at {end:.0f} full-power days "
                  f"({end / 365.25:.2f} years, "
                  f"{end * specific_power() / 1e3:.1f} MWd/kg)")
        ax.errorbar(burnup, k_core, yerr=3 * s_core, capsize=2, ms=3,
                    marker="o", label=f"core estimate, {tag}")
        ax.plot(burnup, k, "--", lw=1, label=f"block k-inf, {tag}")
    ax.axhline(1.0, color="k", lw=1)
    ax.set_xlabel("Burn-up (MWd/kgU)")
    ax.set_ylabel("k")
    sec = ax.secondary_xaxis(
        "top", functions=(lambda b: b / specific_power() * 1e3 / 365.25,
                          lambda y: y * 365.25 * specific_power() / 1e3))
    sec.set_xlabel("Full-power years")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"figures/depletion_{p.MODEL_REVISION}.png", dpi=150)
    plt.close(fig)


def check_core(step, poison=False):
    """Run the full explicit core with the burnt fuel of one step."""
    results = openmc.deplete.Results(run_dir(poison)
                                     / "depletion_results.h5")
    mats = results.export_to_materials(step)
    fuel = next(m for m in mats if m.name == "UCO kernel")
    model = core.build_model(homogenised=False, fuel=fuel)
    folder = RUN_ROOT / f"depletion_core_check_step{step}_{p.MODEL_REVISION}"
    os.makedirs(folder, exist_ok=True)
    sp_path = model.run(cwd=folder, output=False)
    row = checks.check_statepoint(sp_path)
    days, burnup, k, s = load(poison)
    k_core0, s_core0 = core_reference()
    est = k[step] * k_core0 / k[0]
    est_s = est * math.hypot(s[step] / k[step], s_core0 / k_core0)
    d, ds = checks.reactivity_difference(est, est_s, row["k_eff"],
                                         row["sigma"])
    print(f"Step {step} ({burnup[step]:.1f} MWd/kg): core run "
          f"{row['k_eff']:.5f} +/- {row['sigma']:.5f}, ratio estimate "
          f"{est:.5f} +/- {est_s:.5f}, difference {d:+.0f} +/- {ds:.0f} "
          f"pcm")
    with open("results/run_checks.csv", "a", newline="") as f:
        csv.DictWriter(f, fieldnames=row.keys()).writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scope", action="store_true")
    parser.add_argument("--poison", action="store_true")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--check-core", type=int, default=None)
    args = parser.parse_args()
    if args.summary:
        summarise()
    elif args.check_core is not None:
        check_core(args.check_core, args.poison)
    else:
        elapsed = run(args.poison, args.scope)
        print(f"Elapsed {elapsed / 60:.1f} min")


if __name__ == "__main__":
    main()
