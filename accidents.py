"""Script 5: shutdown margin with the control rods inserted.

Every case is the full 3D core (core.py) in a given CoreState. Cases are
run at the cold, xenon-free, fresh-fuel state unless named "hot": with
negative temperature feedback that is the most reactive state the
shut-down core can reach (checked by the rods-in hot/cold pair here and
by feedback.py).

Cases:
    rods out hot        reference, for total rod worth
    rods out cold       cold excess reactivity, cold rod worth
    rods in hot         nominal shutdown at operating temperature
    rods in cold        nominal shutdown, cold
    flooded             rods in, cold, every gas space full of water at
                        FLOOD_WATER_DENSITY (the most reactive density
                        found by --water-sweep)
    helium removed      rods in, cold, every gas space void (loss of
                        coolant)
    stuck rod           rods in, cold, the rod pair at STUCK_ROD_SITE
                        (the highest-worth pair, from --stuck-rod-scan)
                        left fully withdrawn

Pass: k + 3 sigma < 1. Design target: margin of at least
SHUTDOWN_MARGIN_TARGET_PCM, the HTTR stuck-rod criterion (D008).

Usage:
    python accidents.py                      # all cases, explicit TRISO
    python accidents.py --cases "rods in cold" flooded
    python accidents.py --homogenised        # scoping only
    python accidents.py --water-sweep --homogenised
    python accidents.py --stuck-rod-scan --homogenised
    python accidents.py --summary            # table, worths, figure
"""

import argparse
import csv
import os
from pathlib import Path

import openmc

import checks
import core
import params as p

RESULTS = Path("results/accidents.csv")
FIELDS = ["case", "compact_model", "fuel_t", "graphite_t", "coolant",
          "water_density", "rods_in", "withdrawn", "k_eff", "sigma",
          "margin_pcm", "margin_sigma", "passes", "meets_target",
          "checks_pass", "model_revision", "run_dir", "runtime_s"]
COLD = p.COLD_TEMPERATURE
HOT = p.FUEL_TEMPERATURE


def make_cases():
    """Return {case name: CoreState} for the accident cases."""
    cold = {"fuel_temperature": COLD, "graphite_temperature": COLD}
    hot = {"fuel_temperature": HOT, "graphite_temperature": HOT}
    stuck = tuple(p.STUCK_ROD_SITE)
    return {
        "rods out hot": core.CoreState(**hot),
        "rods out cold": core.CoreState(**cold),
        "rods in hot": core.CoreState(rods_in=True, **hot),
        "rods in cold": core.CoreState(rods_in=True, **cold),
        "flooded": core.CoreState(rods_in=True, coolant="water",
                                  water_density=p.FLOOD_WATER_DENSITY,
                                  **cold),
        "helium removed": core.CoreState(rods_in=True, coolant="void",
                                         **cold),
        "stuck rod": core.CoreState(rods_in=True, withdrawn=(stuck,),
                                    **cold),
    }


def run_case(name, state, homogenised, tag=""):
    """Run one case, append it to the results file and return the row."""
    mode = "homogenised" if homogenised else "explicit"
    model = core.build_model(homogenised=homogenised, state=state)
    slug = (name + tag).replace(" ", "_").replace(".", "p")
    run_dir = Path("runs") / f"accident_{slug}_{mode}_{p.MODEL_REVISION}"
    os.makedirs(run_dir, exist_ok=True)
    statepoint = model.run(cwd=run_dir, output=False)
    check = checks.check_statepoint(statepoint)
    with openmc.StatePoint(statepoint) as sp:
        k, sigma = sp.keff.nominal_value, sp.keff.std_dev
    margin = -checks.reactivity_pcm(k)
    margin_sigma = sigma / k ** 2 * 1.0e5
    row = {
        "case": name + tag, "compact_model": mode,
        "fuel_t": state.fuel_temperature,
        "graphite_t": state.graphite_temperature,
        "coolant": state.coolant,
        "water_density": (state.water_density if state.coolant == "water"
                          else ""),
        "rods_in": state.rods_in,
        "withdrawn": ";".join(f"{r}-{k_}" for r, k_ in state.withdrawn),
        "k_eff": round(k, 5), "sigma": round(sigma, 5),
        "margin_pcm": round(margin), "margin_sigma": round(margin_sigma),
        "passes": (k + 3.0 * sigma < 1.0) if state.rods_in else "",
        "meets_target": ((margin - 3.0 * margin_sigma
                          >= p.SHUTDOWN_MARGIN_TARGET_PCM)
                         if state.rods_in else ""),
        "checks_pass": check["pass"], "model_revision": p.MODEL_REVISION,
        "run_dir": str(run_dir), "runtime_s": check["runtime_s"],
    }
    append_rows([row])
    with open("results/run_checks.csv", "a", newline="") as f:
        csv.DictWriter(f, fieldnames=check.keys()).writerow(check)
    print(f"{row['case']:<28} {mode:<12} k = {k:.5f} +/- {sigma:.5f}  "
          f"margin {margin:7.0f} +/- {margin_sigma:3.0f} pcm  "
          f"checks {check['pass']}", flush=True)
    return row


def append_rows(rows):
    """Append rows to the accident results file."""
    RESULTS.parent.mkdir(exist_ok=True)
    new_file = not RESULTS.exists()
    with open(RESULTS, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerows(rows)


def water_sweep(homogenised):
    """Run the rods-in cold core flooded at each sweep density."""
    for density in p.WATER_SWEEP_DENSITIES:
        state = core.CoreState(fuel_temperature=COLD,
                               graphite_temperature=COLD, rods_in=True,
                               coolant="water", water_density=density)
        run_case("water sweep", state, homogenised, tag=f" {density:g}")


def stuck_rod_scan(homogenised):
    """Withdraw one rod pair at a time: the centre, then one ring site.

    The six ring control columns are equivalent by symmetry, so one of
    them stands for all six.
    """
    sites = core.column_sites("control")
    for site in (sites[0], sites[1]):
        state = core.CoreState(fuel_temperature=COLD,
                               graphite_temperature=COLD, rods_in=True,
                               withdrawn=(site,))
        run_case("stuck rod scan", state, homogenised,
                 tag=f" {site[0]}-{site[1]}")


def latest(rows, case, mode):
    """Return the last row for a case and model, or None."""
    found = [r for r in rows if r["case"] == case
             and r["compact_model"] == mode
             and r["model_revision"] == p.MODEL_REVISION]
    return found[-1] if found else None


def summarise(mode="explicit"):
    """Print the case table and rod worths; plot k for each case."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with open(RESULTS) as f:
        rows = list(csv.DictReader(f))
    names = list(make_cases())
    table = [latest(rows, n, mode) for n in names]
    table = [r for r in table if r]
    for r in table:
        print(f"{r['case']:<16} k = {float(r['k_eff']):.5f} +/- "
              f"{float(r['sigma']):.5f}  margin {r['margin_pcm']:>7} +/- "
              f"{r['margin_sigma']} pcm  passes={r['passes']}")
    for temp in ("hot", "cold"):
        out, rin = (latest(rows, f"rods {s} {temp}", mode)
                    for s in ("out", "in"))
        if out and rin:
            worth, sig = checks.reactivity_difference(
                float(rin["k_eff"]), float(rin["sigma"]),
                float(out["k_eff"]), float(out["sigma"]))
            print(f"Total rod worth, {temp}: {worth:.0f} +/- {sig:.0f} pcm")

    fig, ax = plt.subplots(figsize=(7, 4))
    ks = [float(r["k_eff"]) for r in table]
    errs = [3 * float(r["sigma"]) for r in table]
    ax.bar(range(len(table)), ks, yerr=errs, capsize=3,
           color=["#888888" if r["rods_in"] == "False" else "#3b6ea5"
                  for r in table])
    ax.axhline(1.0, color="k", lw=1)
    ax.set_xticks(range(len(table)))
    ax.set_xticklabels([r["case"] for r in table], rotation=30,
                       ha="right")
    ax.set_ylabel("k-effective (error bar 3 sigma)")
    ax.set_ylim(min(ks) - 0.05, max(ks) + 0.05)
    ax.set_title(f"Shutdown cases, {mode}, model {p.MODEL_REVISION}")
    fig.tight_layout()
    Path("figures").mkdir(exist_ok=True)
    out_path = f"figures/accidents_{mode}_{p.MODEL_REVISION}.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print(f"Saved {out_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--homogenised", action="store_true")
    parser.add_argument("--cases", nargs="*", default=None)
    parser.add_argument("--water-sweep", action="store_true")
    parser.add_argument("--stuck-rod-scan", action="store_true")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()

    if args.summary:
        summarise("homogenised" if args.homogenised else "explicit")
        return
    if args.water_sweep:
        water_sweep(args.homogenised)
        return
    if args.stuck_rod_scan:
        stuck_rod_scan(args.homogenised)
        return
    cases = make_cases()
    for name in args.cases or cases:
        run_case(name, cases[name], args.homogenised)


if __name__ == "__main__":
    main()
