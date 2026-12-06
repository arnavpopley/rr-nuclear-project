"""Infinite-lattice unit cell of a prismatic HTGR fuel block.

The cell is the hexagon around one coolant channel. In the standard
block each coolant hole is surrounded by six fuel holes, and each fuel
hole is shared by three coolant cells, so the cell holds one coolant
channel and the equivalent of two fuel compacts. The fuel holes sit on
the hexagon's vertices and reflective boundaries make the cell exact
for an infinite lattice, so the result is k-infinity.

Usage:
    python unit_cell.py                  # explicit TRISO particles
    python unit_cell.py --homogenised    # TRISO smeared into compact
    python unit_cell.py --plot-only      # geometry plot, no transport
"""

import argparse
import functools
import math
import os

import openmc
import openmc.model

import params as p


def make_materials(kernel=None, enrichment=None,
                   fuel_temperature=p.FUEL_TEMPERATURE,
                   graphite_temperature=p.GRAPHITE_TEMPERATURE,
                   coolant_temperature=p.COOLANT_TEMPERATURE):
    """Return a dict of every material in the unit cell.

    The "coolant" entry fills every gas space: coolant holes, the gap
    round each compact and, in the core, empty control rod holes. A
    caller may swap it for water or None (void) before building.
    """
    # Defaults are read at call time so params overrides take effect.
    kernel = kernel or p.KERNEL_MATERIAL
    enrichment = enrichment or p.ENRICHMENT_WT_PCT
    if not 0.0 < enrichment < 20.0:
        raise ValueError("Enrichment must be between 0 and 20 wt%.")

    fuel = openmc.Material(name=f"{kernel} kernel")
    fuel.add_element("U", 1.0, enrichment=enrichment)
    if kernel == "UCO":
        fuel.add_element("C", 0.5)
        fuel.add_element("O", 1.5)
    elif kernel == "UO2":
        fuel.add_element("O", 2.0)
    else:
        raise ValueError(f"Unknown kernel material: {kernel}")
    fuel.set_density("g/cm3", p.KERNEL_DENSITY[kernel])
    fuel.temperature = fuel_temperature

    def carbon(name, density, temperature):
        mat = openmc.Material(name=name)
        mat.add_element("C", 1.0)
        mat.set_density("g/cm3", density)
        mat.add_s_alpha_beta("c_Graphite")
        mat.temperature = temperature
        return mat

    buffer = carbon("buffer", p.BUFFER_DENSITY, fuel_temperature)
    ipyc = carbon("IPyC", p.PYC_DENSITY, fuel_temperature)
    opyc = carbon("OPyC", p.PYC_DENSITY, fuel_temperature)
    matrix = carbon("matrix", p.MATRIX_DENSITY, fuel_temperature)
    graphite = carbon("block graphite", p.GRAPHITE_DENSITY,
                      graphite_temperature)

    sic = openmc.Material(name="SiC")
    sic.add_element("Si", 1.0)
    sic.add_element("C", 1.0)
    sic.set_density("g/cm3", p.SIC_DENSITY)
    sic.temperature = fuel_temperature

    helium = openmc.Material(name="helium")
    helium.add_element("He", 1.0)
    helium.set_density("g/cm3", p.helium_density(
        temperature_k=coolant_temperature))
    helium.temperature = coolant_temperature

    return {"fuel": fuel, "buffer": buffer, "ipyc": ipyc, "sic": sic,
            "opyc": opyc, "matrix": matrix, "graphite": graphite,
            "coolant": helium}


def make_triso_universe(mats):
    """Return the universe of one TRISO particle's concentric layers."""
    radii = [p.KERNEL_RADIUS, p.BUFFER_RADIUS, p.IPYC_RADIUS,
             p.SIC_RADIUS]
    spheres = [openmc.Sphere(r=r) for r in radii]
    layers = [mats["fuel"], mats["buffer"], mats["ipyc"], mats["sic"],
              mats["opyc"]]

    cells = [openmc.Cell(fill=layers[0], region=-spheres[0])]
    for i in range(1, len(spheres)):
        cells.append(openmc.Cell(fill=layers[i],
                                 region=+spheres[i - 1] & -spheres[i]))
    cells.append(openmc.Cell(fill=layers[-1], region=+spheres[-1]))
    return openmc.Universe(cells=cells)


def make_homogenised_compact(mats):
    """Return the compact as one volume-weighted material."""
    radii = [0.0, p.KERNEL_RADIUS, p.BUFFER_RADIUS, p.IPYC_RADIUS,
             p.SIC_RADIUS, p.OPYC_RADIUS]
    outer_cubed = p.TRISO_OUTER_RADIUS ** 3
    layer_keys = ["fuel", "buffer", "ipyc", "sic", "opyc"]

    fractions = []
    for i in range(len(layer_keys)):
        shell = (radii[i + 1] ** 3 - radii[i] ** 3) / outer_cubed
        fractions.append(shell * p.PACKING_FRACTION)
    fractions.append(1.0 - p.PACKING_FRACTION)

    # OpenMC cannot mix materials that carry S(alpha, beta) tables, so
    # mix copies without them and give the mixture graphite scattering.
    # This applies graphite binding to all carbon, SiC carbon included.
    components = []
    for k in layer_keys + ["matrix"]:
        bare = mats[k].clone()
        bare._sab = []
        components.append(bare)
    homog = openmc.Material.mix_materials(components, fractions, "vo")
    homog.add_s_alpha_beta("c_Graphite")
    homog.name = "homogenised compact"
    homog.temperature = mats["fuel"].temperature
    return homog


@functools.lru_cache(maxsize=None)
def packed_centres(compact_radius, height, particle_radius, pf, seed):
    """Return particle centres packed in one compact slice (cached).

    The slice is a cylinder of compact_radius, height tall, centred on
    the origin. The arguments are the cache key, so a changed parameter
    repacks.
    """
    cyl = openmc.ZCylinder(r=compact_radius)
    region = (-cyl & +openmc.ZPlane(z0=-height / 2.0)
              & -openmc.ZPlane(z0=height / 2.0))
    return openmc.model.pack_spheres(radius=particle_radius, region=region,
                                     pf=pf, seed=seed)


def particles_per_slice():
    """Return how many fuel particles one packed compact slice holds."""
    return len(packed_centres(p.COMPACT_RADIUS, p.UNIT_CELL_HEIGHT,
                              p.TRISO_OUTER_RADIUS, p.PACKING_FRACTION,
                              p.PACKING_SEED))


def make_compact_universe(mats, homogenised, stack_height=None):
    """Return a fuel hole centred on the origin: compact plus He gap.

    Explicit TRISO particles are packed in one slice UNIT_CELL_HEIGHT
    tall. For a 3D model, pass stack_height to repeat that slice along
    z over that height (centred on z = 0).
    """
    compact_cyl = openmc.ZCylinder(r=p.COMPACT_RADIUS)
    half_height = p.UNIT_CELL_HEIGHT / 2.0

    if homogenised:
        fill = make_homogenised_compact(mats)
    else:
        centres = packed_centres(p.COMPACT_RADIUS, p.UNIT_CELL_HEIGHT,
                                 p.TRISO_OUTER_RADIUS, p.PACKING_FRACTION,
                                 p.PACKING_SEED)
        triso_univ = make_triso_universe(mats)
        trisos = [openmc.model.TRISO(p.TRISO_OUTER_RADIUS, triso_univ, c)
                  for c in centres]

        # Lattice box padded by one particle radius so no particle
        # pokes outside it.
        shape = (4, 4, 2)
        pad = p.TRISO_OUTER_RADIUS
        lower_left = (-p.COMPACT_RADIUS - pad, -p.COMPACT_RADIUS - pad,
                      -half_height - pad)
        pitch = (2 * (p.COMPACT_RADIUS + pad) / shape[0],
                 2 * (p.COMPACT_RADIUS + pad) / shape[1],
                 2 * (half_height + pad) / shape[2])
        fill = openmc.model.create_triso_lattice(
            trisos, lower_left, pitch, shape, mats["matrix"])
        fill.outer = openmc.Universe(
            cells=[openmc.Cell(fill=mats["matrix"])])
        print(f"Packed {len(centres)} TRISO particles per compact.")

    compact = openmc.Cell(name="compact", fill=fill, region=-compact_cyl)
    gap = openmc.Cell(name="gap", fill=mats["coolant"], region=+compact_cyl)
    universe = openmc.Universe(cells=[compact, gap])
    if homogenised or stack_height is None:
        return universe
    return stack_slices(universe, stack_height)


def stack_slices(slice_universe, stack_height):
    """Return slice_universe repeated along z to cover stack_height.

    The slices sit AXIAL_SLICE_STRETCH x UNIT_CELL_HEIGHT apart. A
    stretch above 1 (axial thermal expansion, feedback.py) leaves a thin
    layer of matrix between slices, so the particle count per unit core
    height falls in step with the expansion and the fuel mass is kept.
    """
    pitch = p.UNIT_CELL_HEIGHT * p.AXIAL_SLICE_STRETCH
    n_slices = math.ceil(stack_height / pitch) + 2
    side = 2.0 * (p.FUEL_HOLE_RADIUS + 0.1)
    lattice = openmc.RectLattice()
    lattice.lower_left = (-side / 2.0, -side / 2.0,
                          -n_slices * pitch / 2.0)
    lattice.pitch = (side, side, pitch)
    lattice.universes = [[[slice_universe]] for _ in range(n_slices)]
    lattice.outer = slice_universe
    return openmc.Universe(cells=[openmc.Cell(fill=lattice)])


def make_settings(extent, half_height):
    """Return eigenvalue settings with a fuel-only source in a box.

    The source box spans +/- extent in x and y and +/- half_height in z.
    """
    settings = openmc.Settings()
    settings.particles = p.PARTICLES
    settings.batches = p.BATCHES
    settings.inactive = p.INACTIVE_BATCHES
    settings.temperature = {"method": "interpolation"}
    settings.seed = p.RANDOM_SEED
    settings.source = openmc.IndependentSource(
        space=openmc.stats.Box((-extent, -extent, -half_height),
                               (extent, extent, half_height)),
        constraints={"fissionable": True})
    # Kernels fill only ~0.4% of the source box, below OpenMC's default
    # 5% acceptance floor, so allow a lower acceptance fraction.
    settings.source_rejection_fraction = 0.001
    return settings


def build_model(kernel=None, enrichment=None,
                homogenised=False):
    """Return the full OpenMC model of the unit cell."""
    mats = make_materials(kernel, enrichment)
    half_height = p.UNIT_CELL_HEIGHT / 2.0

    # Hexagon around the coolant channel, with fuel holes on its
    # vertices. The 'x' orientation puts vertices at 0, 60, ... deg.
    hexagon = openmc.model.HexagonalPrism(
        edge_length=p.LATTICE_PITCH, orientation="x",
        boundary_type="reflective")
    bottom = openmc.ZPlane(z0=-half_height, boundary_type="reflective")
    top = openmc.ZPlane(z0=half_height, boundary_type="reflective")
    bounds = -hexagon & +bottom & -top

    coolant_cyl = openmc.ZCylinder(r=p.COOLANT_HOLE_RADIUS)
    cells = [openmc.Cell(name="coolant", fill=mats["coolant"],
                         region=-coolant_cyl & bounds)]

    compact_univ = make_compact_universe(mats, homogenised)
    graphite_region = +coolant_cyl & bounds
    for i in range(6):
        angle = math.radians(60.0 * i)
        x0 = p.LATTICE_PITCH * math.cos(angle)
        y0 = p.LATTICE_PITCH * math.sin(angle)
        hole = openmc.ZCylinder(x0=x0, y0=y0, r=p.FUEL_HOLE_RADIUS)
        hole_cell = openmc.Cell(name=f"fuel hole {i}", fill=compact_univ,
                                region=-hole & bounds)
        hole_cell.translation = (x0, y0, 0.0)
        cells.append(hole_cell)
        graphite_region &= +hole

    cells.append(openmc.Cell(name="block graphite", fill=mats["graphite"],
                             region=graphite_region))
    geometry = openmc.Geometry(openmc.Universe(cells=cells))

    extent = p.LATTICE_PITCH + p.FUEL_HOLE_RADIUS
    settings = make_settings(extent, half_height)

    return openmc.Model(geometry=geometry, settings=settings)


def plot_geometry(model, filename="unit_cell.png", pixels=260, half=None):
    """Save a top-down material map at z = 0 to check the layout.

    Pure Python: it asks the geometry which material sits at each
    point, so it needs no nuclear data and no OpenMC run.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    if half is None:
        half = p.LATTICE_PITCH + p.FUEL_HOLE_RADIUS + 0.1
    coords = np.linspace(-half, half, pixels)
    image = np.full((pixels, pixels), np.nan)
    names = {}
    for j, y in enumerate(coords[::-1]):
        for i, x in enumerate(coords):
            path = model.geometry.find((x, y, 0.0))
            if not path:  # outside the hexagon
                continue
            fill = path[-1].fill
            if isinstance(fill, openmc.Material):
                index = names.setdefault(fill.name, len(names))
                image[j, i] = index

    cmap = plt.get_cmap("tab10", max(len(names), 1))
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(image, extent=(-half, half, -half, half), cmap=cmap,
              vmin=-0.5, vmax=len(names) - 0.5, interpolation="nearest")
    for name, index in names.items():
        ax.plot([], [], "s", color=cmap(index), label=name)
    ax.legend(loc="upper right", fontsize=7)
    ax.set_xlabel("x (cm)")
    ax.set_ylabel("y (cm)")
    fig.savefig(filename, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved geometry plot to {filename}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kernel", default=p.KERNEL_MATERIAL,
                        choices=["UCO", "UO2"])
    parser.add_argument("--enrichment", type=float,
                        default=p.ENRICHMENT_WT_PCT)
    parser.add_argument("--homogenised", action="store_true")
    parser.add_argument("--plot-only", action="store_true")
    args = parser.parse_args()

    model = build_model(args.kernel, args.enrichment, args.homogenised)
    plot_geometry(model)
    if args.plot_only:
        return

    mode = "homog" if args.homogenised else "explicit"
    run_dir = f"runs/unit_cell_{args.kernel}_{args.enrichment}_{mode}"
    os.makedirs(run_dir, exist_ok=True)
    statepoint = model.run(cwd=run_dir)
    with openmc.StatePoint(statepoint) as sp:
        k = sp.keff
    mode = "homogenised" if args.homogenised else "explicit TRISO"
    print(f"{args.kernel} {args.enrichment} wt%, {mode}: "
          f"k_inf = {k.nominal_value:.5f} +/- {k.std_dev:.5f}")


if __name__ == "__main__":
    main()
