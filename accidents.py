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
    flooded fuel only   as flooded, with the control columns left in
                        helium (the worst arrangement found)
    flooded control only  water in the control columns only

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
    # "Rods in" means the whole shutdown mechanism of the design: the
    # control rods, plus the reserve shutdown pellets if the design
    # counts them (SHUTDOWN_USES_RSS).
    shut = {"rods_in": True, "rss_in": p.SHUTDOWN_USES_RSS}
    stuck = tuple(p.STUCK_ROD_SITE)
    return {
        "rods out hot": core.CoreState(**hot),
        "rods out cold": core.CoreState(**cold),
        "rods in hot": core.CoreState(**shut, **hot),
        "rods in cold": core.CoreState(**shut, **cold),
        "flooded": core.CoreState(coolant="water",
                                  water_density=p.FLOOD_WATER_DENSITY,
                                  **shut, **cold),
        "helium removed": core.CoreState(coolant="void", **shut, **cold),
        "stuck rod": core.CoreState(withdrawn=(stuck,), **shut, **cold),
        # Hot versions, to test that cold bounds the flooded and
        # stuck-rod cases (independent review, 6 Dec).
        "flooded hot": core.CoreState(coolant="water",
                                      water_density=p.FLOOD_WATER_DENSITY,
                                      **shut, **hot),
        "stuck rod hot": core.CoreState(withdrawn=(stuck,), **shut, **hot),
        # Uneven flooding: water in the fuel blocks only, or in the
        # control columns only, to test whether the even flooding of
        # the "flooded" case is the worst arrangement.
        "flooded fuel only": core.CoreState(
            coolant="water", water_density=p.FLOOD_WATER_DENSITY,
            control_coolant="helium", **shut, **cold),
        "flooded control only": core.CoreState(
            coolant="helium", water_density=p.FLOOD_WATER_DENSITY,
            control_coolant="water", **shut, **cold),
    }


def run_case(name, state, homogenised, tag=""):
    """Run one case, append it to the results file and return the row."""
    mode = "homogenised" if homogenised else "explicit"
    model = core.build_model(homogenised=homogenised, state=state)
    slug = "".join(ch if ch.isalnum() or ch in "-_" else "_"
                   for ch in (name + tag).replace(".", "p"))
    wet = "water" in (state.coolant, state.control_coolant)
    if wet and "sweep" not in name:
        # The density is not in the case name (it has its own column),
        # so it goes in the folder name or runs at other densities
        # would overwrite this one's statepoint.
        slug += f"_water{state.water_density:g}".replace(".", "p")
    run_dir = Path("runs") / f"accident_{slug}_{mode}_{p.MODEL_REVISION}"
    os.makedirs(run_dir, exist_ok=True)
    statepoint = checks.run_logged(model, run_dir)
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
        "water_density": state.water_density if wet else "",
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


def water_sweep(homogenised, tag=""):
    """Run the rods-in cold core flooded at each sweep density."""
    for density in p.WATER_SWEEP_DENSITIES:
        state = core.CoreState(fuel_temperature=COLD,
                               graphite_temperature=COLD, rods_in=True,
                               rss_in=p.SHUTDOWN_USES_RSS,
                               coolant="water", water_density=density)
        run_case("water sweep", state, homogenised,
                 tag=f" {density:g}{tag}")


def stuck_rod_scan(homogenised, tag=""):
    """Withdraw one rod pair at a time, one site of each kind.

    Control sites at the same ring and offset along a side are
    equivalent by the core's six-fold symmetry, so one of each stands
    for the rest.
    """
    kinds = {}
    for ring, k in core.column_sites("control"):
        kinds.setdefault((ring, k % max(ring, 1)), (ring, k))
    for site in kinds.values():
        state = core.CoreState(fuel_temperature=COLD,
                               graphite_temperature=COLD, rods_in=True,
                               rss_in=p.SHUTDOWN_USES_RSS,
                               withdrawn=(site,))
        run_case("stuck rod scan", state, homogenised,
                 tag=f" {site[0]}-{site[1]}{tag}")


def latest(rows, case, mode):
    """Return the row to report for a case and model, or None.

    The last run of the case, except for flooded cases, which are run
    at several water densities: there the highest k (the worst density
    sampled) is reported.
    """
    found = [r for r in rows if r["case"] == case
             and r["compact_model"] == mode
             and r["model_revision"] == p.MODEL_REVISION]
    if not found:
        return None
    if case.startswith("flooded"):
        return max(found, key=lambda r: float(r["k_eff"]))
    return found[-1]


def reference_row(mode):
    """Return the rods-out hot core from core.py as a results row.

    It is the same model and seed as the "rods out hot" case, so it is
    not run twice.
    """
    with open("results/core_keff.csv") as f:
        ref = [r for r in csv.DictReader(f)
               if r["case"] == "rods out" and r["compact_model"] == mode
               and r["model_revision"] == p.MODEL_REVISION][-1]
    k, s = float(ref["k_eff"]), float(ref["sigma"])
    return {"case": "rods out hot", "compact_model": mode,
            "model_revision": p.MODEL_REVISION, "rods_in": "False",
            "k_eff": k, "sigma": s, "margin_pcm": round(
                -checks.reactivity_pcm(k)),
            "margin_sigma": round(s / k ** 2 * 1e5), "passes": ""}


def summarise(mode="explicit"):
    """Print the case table and rod worths; plot k for each case."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with open(RESULTS) as f:
        rows = list(csv.DictReader(f))
    names = list(make_cases())
    if latest(rows, "rods out hot", mode) is None:
        rows.append(reference_row(mode))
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
    parser.add_argument("--set", nargs="*", default=[],
                        metavar="NAME=VALUE",
                        help="override params values (design scoping)")
    args = parser.parse_args()
    override = core.apply_overrides(args.set)
    # The flood density is a case input, kept in its own results column,
    # so setting it does not rename the cases.
    tagged = [x for x in args.set
              if not x.startswith("FLOOD_WATER_DENSITY=")]
    tag = f" [{', '.join(tagged)}]" if tagged else ""
    del override

    if args.summary:
        summarise("homogenised" if args.homogenised else "explicit")
        return
    if args.water_sweep:
        water_sweep(args.homogenised, tag)
        return
    if args.stuck_rod_scan:
        stuck_rod_scan(args.homogenised, tag)
        return
    cases = make_cases()
    for name in args.cases or cases:
        run_case(name, cases[name], args.homogenised, tag)


if __name__ == "__main__":
    main()
