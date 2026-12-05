"""Script 9: power distribution in the explicit core.

Fission energy (kappa-fission) is tallied on two meshes in the full
explicit core, hot, all rods out:
- a fine x-y mesh with one layer per fuel block, from which each
  pixel's power goes to the column whose centre is nearest (columns
  are hexagons, so nearest centre is the column the pixel sits in);
- a single column of thin axial bins, for the core axial profile.

Peaking factors are power over the mean of the fuel columns, blocks
or axial bins. The axial peak is the input `decay_heat.py` needs.

Usage:
    python power.py                         # fresh fuel
    python power.py --set BURNT_STEP=10     # burnt fuel of one step
    python power.py --summary               # tables and figure only
"""

import argparse
import csv
import os
from pathlib import Path

import numpy as np
import openmc

import checks
import core
import params as p


def extent():
    """Return the half-width (cm) of the x-y mesh around the fuel."""
    return (max(p.CORE_FUEL_RINGS) + 0.6) * p.BLOCK_FLAT_TO_FLAT


def pixel_count():
    """Return the number of mesh pixels along x and along y."""
    return int(round(2 * extent() / p.POWER_PIXEL_CM))


def pixel_weights(sub=8):
    """Return an array (columns, ny, nx): the share of each pixel's area
    inside each fuel column, from sub x sub sample points per pixel.

    Column i is core.column_sites("fuel")[i]. A point belongs to the
    column whose centre is nearest. Every column site out to the first
    ring beyond the fuel competes, so a pixel in a control column is not
    given to a fuel column. Sampling inside the pixel matters: with one
    point per pixel the column areas came out up to 1.8% wrong.
    """
    n = pixel_count()
    half = extent()
    size = 2 * half / n
    fuel = core.column_sites("fuel")
    rival = [site for ring in range(max(p.CORE_FUEL_RINGS) + 2)
             for site in [(ring, k) for k in range(max(6 * ring, 1))]
             if site not in fuel]
    xy = np.array([core.column_centre(s) for s in fuel + rival])
    weights = np.zeros((len(fuel), n, n))
    corner = np.arange(n) * size - half
    for fx in (np.arange(sub) + 0.5) / sub:
        for fy in (np.arange(sub) + 0.5) / sub:
            x, y = np.meshgrid(corner + fx * size, corner + fy * size)
            dist = ((x[..., None] - xy[:, 0]) ** 2
                    + (y[..., None] - xy[:, 1]) ** 2)
            nearest = np.argmin(dist, axis=-1)
            for i in range(len(fuel)):
                weights[i] += nearest == i
    return weights / sub ** 2


def pixel_area():
    """Return the area (cm2) of one mesh pixel."""
    return (2 * extent() / pixel_count()) ** 2


def add_tallies(model):
    """Add the radial-block and axial power tallies to model."""
    half = extent()
    half_active = core.active_height() / 2.0
    n = pixel_count()
    radial = openmc.RegularMesh(name="radial")
    radial.lower_left = (-half, -half, -half_active)
    radial.upper_right = (half, half, half_active)
    radial.dimension = (n, n, p.FUEL_BLOCKS_PER_COLUMN)
    axial = openmc.RegularMesh(name="axial")
    axial.lower_left = (-half, -half, -half_active)
    axial.upper_right = (half, half, half_active)
    axial.dimension = (1, 1, p.POWER_AXIAL_BINS)
    tallies = openmc.Tallies()
    for name, mesh in (("radial", radial), ("axial", axial)):
        tally = openmc.Tally(name=name)
        tally.filters = [openmc.MeshFilter(mesh)]
        tally.scores = ["kappa-fission"]
        tallies.append(tally)
    model.tallies = tallies


def run_dir(label):
    """Return the working folder of a power run."""
    slug = label.replace("=", "").replace(", ", "_") or "fresh"
    return Path("runs") / f"power_{slug}_{p.MODEL_REVISION}"


def run(label):
    """Run the explicit core with power tallies; return the statepoint."""
    model = core.build_model(homogenised=False)
    add_tallies(model)
    folder = run_dir(label)
    os.makedirs(folder, exist_ok=True)
    statepoint = model.run(cwd=folder, output=False)
    row = checks.check_statepoint(statepoint)
    with open("results/run_checks.csv", "a", newline="") as f:
        csv.DictWriter(f, fieldnames=row.keys()).writerow(row)
    print(f"Core with power tallies ({label or 'fresh'}): "
          f"k = {row['k_eff']:.5f} +/- {row['sigma']:.5f}  "
          f"checks {row['pass']}")
    return statepoint


def tally_arrays(statepoint, name):
    """Return (mean, std_dev) of a mesh tally reshaped to (z, y, x)."""
    with openmc.StatePoint(statepoint) as sp:
        tally = sp.get_tally(name=name)
        mesh = tally.filters[0].mesh
        nx, ny, nz = mesh.dimension
        mean = tally.mean.ravel().reshape(nz, ny, nx)
        std = tally.std_dev.ravel().reshape(nz, ny, nx)
    return mean, std


def block_powers(statepoint):
    """Return (power, sigma) per fuel block, shape (layers, columns),
    normalised so the mean block is 1, plus the share of power that
    falls outside every fuel column (should be about 0)."""
    mean, std = tally_arrays(statepoint, "radial")
    weights = pixel_weights()
    power = np.einsum("zyx,cyx->zc", mean, weights)
    var = np.einsum("zyx,cyx->zc", std ** 2, weights ** 2)
    stray = 1.0 - power.sum() / mean.sum()
    scale = power.mean()
    return power / scale, np.sqrt(var) / scale, stray


def axial_profile(statepoint):
    """Return (z centres cm, power, sigma) normalised to mean 1."""
    mean, std = tally_arrays(statepoint, "axial")
    mean, std = mean[:, 0, 0], std[:, 0, 0]
    height = core.active_height()
    z = (np.arange(len(mean)) + 0.5) * height / len(mean) - height / 2.0
    scale = mean.mean()
    return z, mean / scale, std / scale


def summarise(label):
    """Write the power tables and figure for one run."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    statepoint = next(run_dir(label).glob("statepoint.*.h5"))
    blocks, blocks_s, stray = block_powers(statepoint)
    columns = blocks.mean(axis=0)
    columns_s = np.sqrt((blocks_s ** 2).sum(axis=0)) / blocks.shape[0]
    columns_s /= columns.mean()
    columns /= columns.mean()
    z, axial, axial_s = axial_profile(statepoint)
    sites = core.column_sites("fuel")
    suffix = (f"_{run_dir(label).name.removeprefix('power_')}")

    with open(f"results/power_columns{suffix}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ring", "position", "x_cm", "y_cm",
                         "column_peaking", "sigma"]
                        + [f"block{j + 1}_bottom_up"
                           for j in range(blocks.shape[0])])
        for i, site in enumerate(sites):
            x, y = core.column_centre(site)
            writer.writerow([site[0], site[1], f"{x:.2f}", f"{y:.2f}",
                             f"{columns[i]:.4f}", f"{columns_s[i]:.4f}"]
                            + [f"{b:.4f}" for b in blocks[:, i]])
    with open(f"results/power_axial{suffix}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["z_cm", "relative_power", "sigma"])
        for row in zip(z, axial, axial_s):
            writer.writerow([f"{row[0]:.2f}", f"{row[1]:.4f}",
                             f"{row[2]:.4f}"])

    i_col = int(np.argmax(columns))
    j, i_blk = np.unravel_index(np.argmax(blocks), blocks.shape)
    k_ax = int(np.argmax(axial))
    print(f"Power outside fuel columns: {stray:.2e} of the total")
    print(f"Column peaking {columns[i_col]:.3f} +/- {columns_s[i_col]:.3f}"
          f" at {sites[i_col]}; lowest {columns.min():.3f}")
    print(f"Block peaking {blocks[j, i_blk]:.3f} +/- "
          f"{blocks_s[j, i_blk]:.3f} (layer {j + 1} from the bottom, "
          f"column {sites[i_blk]})")
    print(f"Axial peaking {axial[k_ax]:.3f} +/- {axial_s[k_ax]:.3f} at "
          f"z = {z[k_ax]:+.0f} cm (bin {height_bin(z)} cm)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))
    xy = np.array([core.column_centre(s) for s in sites])
    sc = ax1.scatter(xy[:, 0], xy[:, 1], c=columns, s=900, marker="h",
                     cmap="viridis")
    for (x, y), c in zip(xy, columns):
        ax1.annotate(f"{c:.2f}", (x, y), ha="center", va="center",
                     fontsize=7, color="w")
    for site in core.column_sites("control"):
        x, y = core.column_centre(site)
        ax1.plot(x, y, "kx", ms=5)
    ax1.set_aspect("equal")
    ax1.set_title("Column power / mean (x = control column)")
    ax1.set_xlabel("x (cm)")
    ax1.set_ylabel("y (cm)")
    fig.colorbar(sc, ax=ax1, shrink=0.8)
    ax2.errorbar(axial, z, xerr=3 * axial_s, fmt="o-", ms=2, capsize=1)
    ax2.set_xlabel("Power / core mean (3 sigma bars)")
    ax2.set_ylabel("Height from core mid-plane (cm)")
    ax2.set_title("Axial profile, whole core")
    ax2.axvline(1.0, color="k", lw=0.8)
    fig.tight_layout()
    fig.savefig(f"figures/power{suffix}.png", dpi=150)
    plt.close(fig)


def height_bin(z):
    """Return the axial bin height in cm."""
    return round(float(z[1] - z[0]), 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--set", nargs="*", default=[],
                        metavar="NAME=VALUE",
                        help="override params values, e.g. BURNT_STEP")
    args = parser.parse_args()
    label = core.apply_overrides(args.set)
    if not args.summary:
        run(label)
    summarise(label)


if __name__ == "__main__":
    main()
