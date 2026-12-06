"""Checks that every result goes through before it is logged.

Geometry: sample the material at random points (pure Python, no
nuclear data) and compare areas with hand values. Random points have no
grid, so they cannot alias small features such as the 0.125 mm helium
gap round each compact; the price is a statistical error, which is
returned with every area.

Statistics: source entropy level before the active batches, agreement
of the three k estimators, and reactivity differences in pcm with a
combined uncertainty.

Usage:
    python checks.py runs/<case>/statepoint.250.h5 [...]
"""

import argparse
import csv
import math
from pathlib import Path

import numpy as np
import openmc

import params as p

ESTIMATORS = ("k-collision", "k-absorption", "k-tracklength")


def run_logged(model, folder):
    """Run OpenMC in folder, saving its batch-by-batch output there.

    The output goes to openmc_output.txt in the run folder as it runs,
    so a long run can be watched (tail -f) without filling the terminal
    of a queued job. Returns the statepoint path.
    """
    import contextlib

    log = Path(folder) / "openmc_output.txt"
    with open(log, "w", buffering=1) as f, contextlib.redirect_stdout(f):
        return model.run(cwd=folder, output=True)


# --- Geometry -----------------------------------------------------------

def sample_areas(geometry, half_width, z=0.0, n_points=200_000,
                 seed=p.CHECK_SEED, centre=(0.0, 0.0)):
    """Return {material name: (area, sigma)} in a square at height z.

    Points are uniform in a square of side 2 * half_width about centre.
    Points that land outside the geometry are counted under None.
    """
    rng = np.random.default_rng(seed)
    xy = rng.uniform(-half_width, half_width, size=(n_points, 2))
    xy += np.asarray(centre)
    counts = {}
    for x, y in xy:
        path = geometry.find((x, y, z))
        name = None
        if path:
            fill = path[-1].fill
            if isinstance(fill, openmc.Material):
                name = fill.name
        counts[name] = counts.get(name, 0) + 1
    box = (2.0 * half_width) ** 2
    areas = {}
    for name, n in counts.items():
        frac = n / n_points
        sigma = math.sqrt(frac * (1.0 - frac) / n_points)
        areas[name] = (frac * box, sigma * box)
    return areas


def hexagon_area(flat_to_flat):
    """Return the area of a regular hexagon from its width across flats."""
    return math.sqrt(3.0) / 2.0 * flat_to_flat ** 2


# --- Statistics ---------------------------------------------------------

def reactivity_pcm(k):
    """Return reactivity (k - 1) / k in pcm."""
    return (k - 1.0) / k * 1.0e5


def reactivity_difference(k1, s1, k2, s2):
    """Return rho(k2) - rho(k1) in pcm and its 1-sigma uncertainty.

    The two runs are treated as independent, which is conservative for
    runs that share a seed (shared seeds correlate them positively).
    """
    drho = (1.0 / k1 - 1.0 / k2) * 1.0e5
    sigma = math.hypot(s1 / k1 ** 2, s2 / k2 ** 2) * 1.0e5
    return drho, sigma


def estimator_agreement(statepoint):
    """Return the three k estimators and their largest pairwise z-score.

    The z-score treats the estimators as independent, which overstates
    the spread allowed for (they are positively correlated); a value
    below 3 is a pass.
    """
    tallies = {row[0].decode(): (row[3], row[4])
               for row in statepoint.global_tallies}
    values = [tallies[name] for name in ESTIMATORS]
    worst = 0.0
    for i in range(3):
        for j in range(i + 1, 3):
            (a, sa), (b, sb) = values[i], values[j]
            worst = max(worst, abs(a - b) / math.hypot(sa, sb))
    leakage = tallies.get("leakage", (float("nan"), float("nan")))
    return {"estimators": dict(zip(ESTIMATORS, values)),
            "max_z": worst, "leakage": leakage}


def entropy_level(statepoint, window=p.ENTROPY_WINDOW):
    """Return a test that the source entropy is level before tallying.

    The batches are cut into windows of `window` batches. The spread of
    the active window means gives the noise on one window mean. The
    test passes when the last inactive window sits within 3 of those
    standard deviations of the active mean, and the k by generation
    passes the same test.
    """
    n_inactive = statepoint.n_inactive
    out = {}
    for name, series in (("entropy", np.asarray(statepoint.entropy)),
                         ("k_generation",
                          np.asarray(statepoint.k_generation))):
        active = series[n_inactive:]
        n_win = len(active) // window
        means = active[:n_win * window].reshape(n_win, window).mean(axis=1)
        noise = means.std(ddof=1)
        last = series[n_inactive - window:n_inactive].mean()
        first = series[:window].mean()
        z_last = abs(last - active.mean()) / noise
        out[name] = {"first_window": first, "last_inactive": last,
                     "active_mean": active.mean(), "window_sd": noise,
                     "z_last": z_last, "level": z_last < 3.0}
    return out


def check_statepoint(path):
    """Return a flat dict of every statistical check for one run."""
    with openmc.StatePoint(path) as sp:
        est = estimator_agreement(sp)
        ent = entropy_level(sp)
        k = sp.keff
        row = {
            "statepoint": str(path),
            "particles": sp.n_particles,
            "batches": sp.n_batches,
            "inactive": sp.n_inactive,
            "seed": sp.seed,
            "runtime_s": round(sp.runtime["total"], 1),
            "k_eff": round(k.nominal_value, 5),
            "sigma": round(k.std_dev, 5),
            "max_estimator_z": round(est["max_z"], 2),
            "leakage": round(est["leakage"][0], 5),
            "entropy_first": round(ent["entropy"]["first_window"], 4),
            "entropy_last_inactive": round(
                ent["entropy"]["last_inactive"], 4),
            "entropy_active": round(ent["entropy"]["active_mean"], 4),
            "entropy_z": round(ent["entropy"]["z_last"], 2),
            "kgen_z": round(ent["k_generation"]["z_last"], 2),
        }
        row["pass"] = (est["max_z"] < 3.0 and ent["entropy"]["level"]
                       and ent["k_generation"]["level"])
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("statepoints", nargs="+")
    parser.add_argument("--log", default="results/run_checks.csv")
    args = parser.parse_args()

    rows = [check_statepoint(path) for path in args.statepoints]
    log = Path(args.log)
    log.parent.mkdir(exist_ok=True)
    new_file = not log.exists()
    with open(log, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        if new_file:
            writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
