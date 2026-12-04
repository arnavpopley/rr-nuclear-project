"""Sweep kernel material and enrichment in the unit cell.

Runs unit_cell.py for every combination of kernel (UO2, UCO) and
enrichment, writes k-infinity to results/fuel_sweep.csv and plots it to
figures/fuel_sweep.png. Each case runs in its own folder under runs/ so
statepoints never overwrite each other.

Usage:
    python fuel_sweep.py                  # explicit TRISO (default)
    python fuel_sweep.py --homogenised    # faster, smeared compacts
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import openmc  # noqa: E402

import unit_cell  # noqa: E402

KERNELS = ["UO2", "UCO"]
ENRICHMENTS = [10.0, 15.5, 19.75]


def run_case(kernel, enrichment, homogenised, particles):
    """Run one unit cell and return (k, sigma)."""
    model = unit_cell.build_model(kernel, enrichment, homogenised)
    if particles:
        model.settings.particles = particles
    mode = "homog" if homogenised else "explicit"
    run_dir = Path("runs") / f"sweep_{kernel}_{enrichment}_{mode}"
    run_dir.mkdir(parents=True, exist_ok=True)
    statepoint = model.run(cwd=run_dir, output=False)
    with openmc.StatePoint(statepoint) as sp:
        return sp.keff.nominal_value, sp.keff.std_dev


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--homogenised", action="store_true")
    parser.add_argument("--particles", type=int, default=None)
    args = parser.parse_args()

    Path("results").mkdir(exist_ok=True)
    Path("figures").mkdir(exist_ok=True)
    mode = "homogenised" if args.homogenised else "explicit"
    csv_path = f"results/fuel_sweep_{mode}.csv"
    fig_path = f"figures/fuel_sweep_{mode}.png"
    rows = []
    for kernel in KERNELS:
        for enr in ENRICHMENTS:
            k, sigma = run_case(kernel, enr, args.homogenised,
                                args.particles)
            rows.append({"kernel": kernel, "enrichment_wt_pct": enr,
                         "compact_model": mode, "k_inf": k,
                         "sigma": sigma})
            print(f"{kernel} {enr:5.2f} wt%, {mode}: k_inf = {k:.5f} "
                  f"+/- {sigma:.5f}", flush=True)
            # Rewrite the CSV after every case so an interrupted sweep
            # keeps the cases it has finished.
            with open(csv_path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

    fig, ax = plt.subplots(figsize=(5, 4))
    for kernel in KERNELS:
        sub = [r for r in rows if r["kernel"] == kernel]
        ax.errorbar([r["enrichment_wt_pct"] for r in sub],
                    [r["k_inf"] for r in sub],
                    yerr=[r["sigma"] for r in sub],
                    marker="o", capsize=3, label=kernel)
    ax.set_xlabel("Enrichment (wt% U-235)")
    ax.set_ylabel(r"$k_\infty$")
    ax.set_title(f"Unit cell k-infinity by fuel choice ({mode})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_path, dpi=150)
    plt.close(fig)
    print(f"Wrote {csv_path} and {fig_path}")


if __name__ == "__main__":
    main()
