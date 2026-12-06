"""Full 3D core of the prismatic HTGR.

Fuel columns stand on a hexagonal lattice around a central control
column, with replaceable reflector columns, a permanent side reflector
and top and bottom reflectors, all graphite. The outer surfaces are
vacuum, so the result is k-effective with leakage.

The core state (temperatures, what fills the gas spaces, and which
control rods are in) is set by a CoreState. The default is the hot
operating state with every rod withdrawn.

Usage:
    python core.py                   # homogenised compacts (scoping)
    python core.py --explicit        # explicit TRISO (reference), slow
    python core.py --plot-only       # geometry plot, no transport
"""

import argparse
import ast
import csv
import math
import os
from dataclasses import dataclass
from pathlib import Path

import openmc
import openmc.deplete

import block
import params as p
import unit_cell


def active_height():
    """Return the height of the fuelled part of the core in cm."""
    return p.FUEL_BLOCKS_PER_COLUMN * p.BLOCK_HEIGHT


@dataclass(frozen=True)
class CoreState:
    """Temperatures, gas-space fill and control rod positions.

    coolant is "helium", "water" or "void" and fills every gas space:
    coolant holes, compact gaps and empty control rod holes. withdrawn
    lists the column sites, as (ring, position), whose rods stay out
    when rods_in is True. control_coolant, if set, fills the gas spaces
    of the control columns with something else than the fuel blocks
    (uneven flooding sensitivity); empty means the same as coolant.
    """

    fuel_temperature: float = p.FUEL_TEMPERATURE
    graphite_temperature: float = p.GRAPHITE_TEMPERATURE
    coolant: str = "helium"
    water_density: float = p.WATER_DENSITY
    rods_in: bool = False
    withdrawn: tuple = ()
    rss_in: bool = False
    control_coolant: str = ""


def classify_column(ring, offset):
    """Return what stands at a column site: fuel, control or reflector.

    ring is the hexagonal ring of columns (0 at the centre) and offset
    is the position along a side of that ring, counted from a corner.
    """
    if ring == 0:
        return "control"
    if ring in p.CORE_FUEL_RINGS:
        return "fuel"
    if (ring == max(p.CORE_FUEL_RINGS) + 1
            and offset in p.CONTROL_RING_OFFSETS):
        return "control"
    return "reflector"


def column_sites(kind):
    """Return every (ring, position) site that holds a column of kind."""
    sites = [(0, 0)] if classify_column(0, 0) == kind else []
    for ring in range(1, p.CORE_COLUMN_RINGS + 1):
        sites += [(ring, k) for k in range(6 * ring)
                  if classify_column(ring, k % ring) == kind]
    return sites


def count_columns():
    """Return how many columns of each kind the core holds."""
    counts = {}
    for kind in ("control", "fuel", "reflector"):
        n = len(column_sites(kind))
        if n:
            counts[kind] = n
    return counts


def core_summary():
    """Return fuel block count, fuel volume (cm3) and power density."""
    n_blocks = count_columns()["fuel"] * p.FUEL_BLOCKS_PER_COLUMN
    block_area = math.sqrt(3.0) / 2.0 * p.BLOCK_FLAT_TO_FLAT ** 2
    volume = n_blocks * block_area * p.BLOCK_HEIGHT
    power_density = p.THERMAL_POWER_MWT * 1.0e6 / volume
    return n_blocks, volume, power_density


def make_reflector_material(temperature=p.GRAPHITE_TEMPERATURE):
    """Return the graphite used for every reflector region."""
    graphite = openmc.Material(name="reflector graphite")
    graphite.add_element("C", 1.0)
    graphite.set_density("g/cm3", p.GRAPHITE_DENSITY)
    graphite.add_s_alpha_beta("c_Graphite")
    graphite.temperature = temperature
    return graphite


def make_water(density, temperature):
    """Return light water for the flooding cases."""
    water = openmc.Material(name="water")
    water.add_element("H", 2.0)
    water.add_element("O", 1.0)
    water.set_density("g/cm3", density)
    water.add_s_alpha_beta("c_H_in_H2O")
    water.temperature = temperature
    return water


def make_rod_materials(temperature):
    """Return the control rod absorber and sleeve materials."""
    absorber = make_absorber("B4C/C absorber", 1.0, temperature)

    sleeve = openmc.Material(name="rod sleeve")
    for element, wt in p.ROD_SLEEVE_COMPOSITION_WT.items():
        sleeve.add_element(element, wt, percent_type="wo")
    sleeve.set_density("g/cm3", p.ROD_SLEEVE_DENSITY)
    sleeve.temperature = temperature
    return absorber, sleeve


def make_absorber(name, fraction, temperature):
    """Return the B4C/C absorber at a fraction of its [H] density.

    The boron keeps its total atom density; ROD_B10_ATOM_FRACTION sets
    the share that is B-10 (natural boron in the reference rod).
    """
    dens = p.ROD_ABSORBER_ATOM_DENSITY
    boron = dens["B10"] + dens["B11"]
    mat = openmc.Material(name=name)
    mat.add_nuclide("B10", fraction * boron * p.ROD_B10_ATOM_FRACTION)
    mat.add_nuclide("B11", fraction * boron
                    * (1.0 - p.ROD_B10_ATOM_FRACTION))
    mat.add_element("C", fraction * dens["C0"])
    mat.set_density("sum")
    mat.temperature = temperature
    return mat


def make_rod_universe(coolant, absorber, sleeve):
    """Return one inserted control rod, centred on the origin.

    From the axis out: gas, inner sleeve, gas gap, absorber annulus,
    gas gap, outer sleeve, then gas out to the wall of the hole.
    """
    radii = [p.ROD_INNER_RADIUS,
             p.ROD_INNER_RADIUS + p.ROD_SLEEVE_THICKNESS,
             p.ROD_ABSORBER_INNER_RADIUS,
             p.ROD_ABSORBER_OUTER_RADIUS,
             p.ROD_OUTER_RADIUS - p.ROD_SLEEVE_THICKNESS,
             p.ROD_OUTER_RADIUS]
    cyls = [openmc.ZCylinder(r=r) for r in radii]
    fills = [coolant, sleeve, coolant, absorber, coolant, sleeve, coolant]
    cells = [openmc.Cell(fill=fills[0], region=-cyls[0])]
    for i in range(1, len(cyls)):
        cells.append(openmc.Cell(fill=fills[i],
                                 region=+cyls[i - 1] & -cyls[i]))
    cells.append(openmc.Cell(fill=fills[-1], region=+cyls[-1]))
    return openmc.Universe(cells=cells)


def make_control_universe(mats, reflector, rod=None, rss=None):
    """Return a control column: graphite with three holes.

    The first CONTROL_ROD_HOLES holes take the control rods; the last
    is the reserve shutdown (RSS) channel. With rod=None the rods are
    withdrawn; with rss=None the RSS channel is empty; empty holes
    hold gas. rss is the material of the fallen pellet bed.
    """
    cells = []
    graphite_region = None
    for i in range(p.CONTROL_HOLES_PER_BLOCK):
        angle = 2.0 * math.pi * i / p.CONTROL_HOLES_PER_BLOCK
        x0 = p.CONTROL_HOLE_OFFSET * math.cos(angle)
        y0 = p.CONTROL_HOLE_OFFSET * math.sin(angle)
        hole = openmc.ZCylinder(x0=x0, y0=y0, r=p.CONTROL_HOLE_RADIUS)
        if rod is not None and i < p.CONTROL_ROD_HOLES:
            cell = openmc.Cell(name=f"rod {i}", fill=rod, region=-hole)
            cell.translation = (x0, y0, 0.0)
        elif rss is not None and i >= p.CONTROL_ROD_HOLES:
            cell = openmc.Cell(name=f"RSS {i}", fill=rss, region=-hole)
        else:
            cell = openmc.Cell(name=f"rod hole {i}", fill=mats["coolant"],
                               region=-hole)
        cells.append(cell)
        graphite_region = (+hole if graphite_region is None
                           else graphite_region & +hole)
    cells.append(openmc.Cell(name="control block graphite", fill=reflector,
                             region=graphite_region))
    return openmc.Universe(cells=cells)


def make_column_lattice(columns, overrides=None):
    """Return the lattice of columns, outermost ring first.

    overrides maps a (ring, position) site to a key of columns, to put
    a different column at that one site.
    """
    overrides = overrides or {}

    def pick(ring, k):
        key = overrides.get((ring, k), classify_column(ring, k % max(ring,
                                                                     1)))
        return columns[key]

    rings = []
    for ring in range(p.CORE_COLUMN_RINGS, 0, -1):
        rings.append([pick(ring, k) for k in range(6 * ring)])
    rings.append([pick(0, 0)])

    lattice = openmc.HexLattice()
    lattice.center = (0.0, 0.0)
    lattice.pitch = (p.BLOCK_FLAT_TO_FLAT,)
    # Blocks meet across their flats. The block's holes use the "x"
    # orientation, so the columns use "y".
    lattice.orientation = "y"
    lattice.universes = rings
    lattice.outer = columns["reflector"]
    return lattice


def build_model(kernel=None, enrichment=None,
                homogenised=True, state=CoreState(), fuel=None,
                poison=None):
    """Return the OpenMC model of the whole core in the given state.

    fuel, if given, replaces the fresh kernel material (for example a
    burnt composition from depletion.py); poison puts burnable poison
    compacts in the six corner sites of every fuel block (default: the
    design choice p.BURNABLE_POISON).
    """
    if poison is None:
        poison = p.BURNABLE_POISON
    mats = unit_cell.make_materials(
        kernel, enrichment, fuel_temperature=state.fuel_temperature,
        graphite_temperature=state.graphite_temperature,
        coolant_temperature=state.graphite_temperature)
    if fuel is not None:
        fuel.temperature = state.fuel_temperature
        mats["fuel"] = fuel
    helium = mats["coolant"]

    def gas(kind):
        if kind == "water":
            return make_water(state.water_density,
                              state.graphite_temperature)
        if kind == "void":
            return None
        if kind == "helium":
            return helium
        raise ValueError(f"Unknown coolant state: {kind}")

    mats["coolant"] = gas(state.coolant)
    # Gas spaces of the control columns: the same fill unless the state
    # asks for uneven flooding.
    ctrl = mats
    if state.control_coolant:
        ctrl = dict(mats, coolant=gas(state.control_coolant))
    reflector = make_reflector_material(state.graphite_temperature)
    height = active_height()
    half_active = height / 2.0

    columns = {
        "fuel": block.make_block_universe(mats, homogenised, height,
                                          poison),
        "control": make_control_universe(ctrl, reflector),
        "reflector": openmc.Universe(cells=[openmc.Cell(fill=reflector)]),
    }
    overrides = {}
    rss = None
    if state.rss_in:
        # Fallen pellet bed: B4C/C pellets at RSS_PACKING_FRACTION,
        # smeared over the channel (scoping; see assumptions log).
        rss = make_absorber("RSS pellet bed", p.RSS_PACKING_FRACTION,
                            state.graphite_temperature)
        columns["control"] = make_control_universe(ctrl, reflector,
                                                   rss=rss)
    if state.rods_in:
        absorber, sleeve = make_rod_materials(state.graphite_temperature)
        rod = make_rod_universe(ctrl["coolant"], absorber, sleeve)
        columns["control rods in"] = make_control_universe(
            ctrl, reflector, rod, rss)
        for site in column_sites("control"):
            if site not in state.withdrawn:
                overrides[site] = "control rods in"

    side = openmc.ZCylinder(r=p.CORE_OUTER_RADIUS, boundary_type="vacuum")
    z_bottom = openmc.ZPlane(z0=-half_active - p.AXIAL_REFLECTOR_HEIGHT,
                             boundary_type="vacuum")
    z_active_bottom = openmc.ZPlane(z0=-half_active)
    z_active_top = openmc.ZPlane(z0=half_active)
    z_top = openmc.ZPlane(z0=half_active + p.AXIAL_REFLECTOR_HEIGHT,
                          boundary_type="vacuum")

    active = openmc.Cell(name="active core and side reflector",
                         fill=make_column_lattice(columns, overrides),
                         region=-side & +z_active_bottom & -z_active_top)
    bottom = openmc.Cell(name="bottom reflector", fill=reflector,
                         region=-side & +z_bottom & -z_active_bottom)
    top = openmc.Cell(name="top reflector", fill=reflector,
                      region=-side & +z_active_top & -z_top)
    geometry = openmc.Geometry(openmc.Universe(cells=[active, bottom, top]))

    # Source box around the fuel rings; fuel-only sampling trims it.
    extent = (max(p.CORE_FUEL_RINGS) + 0.6) * p.BLOCK_FLAT_TO_FLAT
    settings = unit_cell.make_settings(extent, half_active)
    settings.particles = p.CORE_PARTICLES
    settings.batches = p.CORE_BATCHES
    settings.inactive = p.CORE_INACTIVE_BATCHES
    # Shannon entropy of the fission source, printed per batch, shows
    # whether the source has settled before the active batches start.
    mesh = openmc.RegularMesh()
    mesh.lower_left = (-extent, -extent, -half_active)
    mesh.upper_right = (extent, extent, half_active)
    mesh.dimension = (8, 8, 10)
    settings.entropy_mesh = mesh
    model = openmc.Model(geometry=geometry, settings=settings)
    if p.BURNT_STEP is not None:
        if homogenised:
            raise ValueError("Burnt fuel needs explicit particles: the "
                             "depleted material is the kernel.")
        apply_burnt(model, p.BURNT_STEP, poison, p.BURNT_XENON)
    return model


def burnt_materials(step, poison):
    """Return {name: Material} of the depleted kernels at one step.

    The compositions come from the block depletion run of depletion.py,
    with or without poison as the core is built.
    """
    import block as block_module
    import depletion  # imported here: depletion imports this module

    folder = depletion.run_dir(poison)
    results = openmc.deplete.Results(
        depletion.results_file(poison, step))
    mats = results.export_to_materials(
        step, path=str(folder / "materials.xml"))
    names = block_module.depletable_volumes(poison)
    return {m.name: m for m in mats if m.name in names}


def apply_burnt(model, step, poison, xenon=True):
    """Replace every kernel composition in model with the burnt one."""
    burnt = burnt_materials(step, poison)
    replaced = set()
    for mat in model.geometry.get_all_materials().values():
        source = burnt.get(mat.name)
        if source is None:
            continue
        for nuclide in list(mat.nuclides):
            mat.remove_nuclide(nuclide.name)
        shutdown = not xenon
        amounts = {}
        for nuclide in source.nuclides:
            if nuclide.name == "Xe135" and shutdown:
                continue
            name = nuclide.name
            if name == "Np239" and shutdown and p.BURNT_NP239_DECAY:
                name = "Pu239"
            amounts[name] = amounts.get(name, 0.0) + nuclide.percent
            kind = nuclide.percent_type
        for name, amount in amounts.items():
            mat.add_nuclide(name, amount, kind)
        mat.set_density("sum")
        replaced.add(mat.name)
    missing = set(burnt) - replaced
    if missing:
        raise ValueError(f"Burnt materials not found in the core: {missing}")


def column_centre(site):
    """Return the (x, y) centre of the column at a (ring, position) site.

    Positions run round the ring in the same order as the lattice
    universes: OpenMC's "y"-orientation hexagonal lattice starts each
    ring at the top (+y) and goes clockwise.
    """
    ring, k = site
    if ring == 0:
        return 0.0, 0.0
    pitch = p.BLOCK_FLAT_TO_FLAT
    corners = [(math.cos(math.radians(a)), math.sin(math.radians(a)))
               for a in (90, 30, -30, -90, -150, 150)]
    side, step = divmod(k, ring)
    c0, c1 = corners[side], corners[(side + 1) % 6]
    x = ring * c0[0] + step * (c1[0] - c0[0])
    y = ring * c0[1] + step * (c1[1] - c0[1])
    return x * pitch, y * pitch


def apply_overrides(pairs):
    """Set params values from NAME=VALUE strings; return a label.

    For one-change-at-a-time sensitivity runs only: the command line,
    which is logged with the result, then records the change.
    """
    labels = []
    for pair in pairs:
        name, text = pair.split("=", 1)
        if not hasattr(p, name):
            raise ValueError(f"params has no {name}")
        try:
            value = ast.literal_eval(text)
        except (ValueError, SyntaxError):
            value = text
        setattr(p, name, value)
        labels.append(f"{name}={text}")
    return ", ".join(labels)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kernel", default=p.KERNEL_MATERIAL,
                        choices=["UCO", "UO2"])
    parser.add_argument("--enrichment", type=float,
                        default=p.ENRICHMENT_WT_PCT)
    parser.add_argument("--explicit", action="store_true")
    parser.add_argument("--plot-only", action="store_true")
    parser.add_argument("--set", nargs="*", default=[],
                        metavar="NAME=VALUE",
                        help="override params values (sensitivity runs)")
    args = parser.parse_args()
    override = apply_overrides(args.set)

    n_blocks, volume, power_density = core_summary()
    print("Columns:", count_columns())
    print(f"Fuel blocks: {n_blocks}, fuel region {volume / 1.0e6:.2f} m3, "
          f"{power_density:.2f} W/cm3 at {p.THERMAL_POWER_MWT:.0f} MWt")

    model = build_model(args.kernel, args.enrichment, not args.explicit)
    unit_cell.plot_geometry(model, "core.png", pixels=500,
                            half=p.CORE_OUTER_RADIUS + 5.0)
    if args.plot_only:
        return

    mode = "explicit" if args.explicit else "homogenised"
    run_dir = (f"runs/core_{args.kernel}_{args.enrichment}_{mode}_"
               f"{p.MODEL_REVISION}")
    if override:
        run_dir += "_" + override.replace("=", "").replace(", ", "_")
    os.makedirs(run_dir, exist_ok=True)
    statepoint = model.run(cwd=run_dir)
    with openmc.StatePoint(statepoint) as sp:
        k = sp.keff

    Path("results").mkdir(exist_ok=True)
    csv_path = Path("results/core_keff.csv")
    new_file = not csv_path.exists()
    with open(csv_path, "a", newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["case", "kernel", "enrichment_wt_pct",
                             "compact_model", "fuel_blocks", "k_eff",
                             "sigma", "model_revision"])
        case = "rods out" + (f" ({override})" if override else "")
        writer.writerow([case, args.kernel, args.enrichment, mode,
                         n_blocks, k.nominal_value, k.std_dev,
                         p.MODEL_REVISION])
    print(f"Core, rods out, {args.kernel} {args.enrichment} wt%, {mode}: "
          f"k_eff = {k.nominal_value:.5f} +/- {k.std_dev:.5f}")


if __name__ == "__main__":
    main()
