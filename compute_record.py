"""Tally the compute behind the results: runs, histories and time.

Reads results/run_checks.csv (one row per transport run, written by
checks.py since the explicit core reference) and
results/depletion_timings.csv (wall time of the block burn-up runs,
which run_checks.csv does not hold). Writes results/compute_record.csv
and prints a Markdown table for the README.

Runs before run_checks.csv existed (unit cell, block and fuel sweep,
2-4 Dec) are not counted.

Usage:
    python compute_record.py
"""

import csv
from collections import defaultdict
from pathlib import Path

STUDIES = (  # (run-folder prefix, study name), first match wins
    ("depletion_core", "Burnt-fuel full core (k over life)"),
    ("accident", "Shutdown and flooding cases"),
    ("feedback", "Temperature coefficients"),
    ("power", "Power distribution"),
    ("core", "Core reference runs"),
)


def study_of(statepoint):
    """Return the study a statepoint belongs to, from its run folder."""
    parts = Path(statepoint).parts
    folder = parts[parts.index("runs") + 1] if "runs" in parts else ""
    for prefix, name in STUDIES:
        if folder.startswith(prefix):
            return name
    return "Other"


def tally():
    """Return rows of {study, runs, histories, hours}."""
    totals = defaultdict(lambda: {"runs": 0, "histories": 0, "hours": 0.0})
    with open("results/run_checks.csv") as f:
        for r in csv.DictReader(f):
            t = totals[study_of(r["statepoint"])]
            t["runs"] += 1
            t["histories"] += int(r["particles"]) * int(r["batches"])
            t["hours"] += float(r["runtime_s"]) / 3600.0
    with open("results/depletion_timings.csv") as f:
        for r in csv.DictReader(f):
            t = totals["Fuel block burn-up (depletion)"]
            solves = int(r["transport_solves"])
            t["runs"] += solves
            t["histories"] += (solves * int(r["particles_per_solve"])
                               * int(r["batches_per_solve"]))
            t["hours"] += float(r["wall_min"]) / 60.0
    rows = [{"study": k, **v} for k, v in totals.items()]
    return sorted(rows, key=lambda r: -r["hours"])


def main():
    rows = tally()
    with open("results/compute_record.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        for r in rows:
            writer.writerow({**r, "hours": round(r["hours"], 1)})
    print("| Study | Transport solves | Neutron histories | Hours |")
    print("|---|---|---|---|")
    for r in rows:
        print(f"| {r['study']} | {r['runs']} | {r['histories'] / 1e6:,.0f}"
              f" million | {r['hours']:.1f} |")
    runs = sum(r["runs"] for r in rows)
    hist = sum(r["histories"] for r in rows) / 1e6
    hours = sum(r["hours"] for r in rows)
    print(f"| **Total** | **{runs}** | **{hist:,.0f} million** | "
          f"**{hours:.1f}** |")


if __name__ == "__main__":
    main()
