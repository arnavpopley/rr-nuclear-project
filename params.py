"""Design parameters for the prismatic HTGR core model.

Every number lives here, with its source, so the model and the
assumptions log never drift apart. Lengths are in cm, densities in
g/cm^3 and temperatures in K. Values marked PLACEHOLDER are reference
values to be replaced by the team's own design choices.
"""

# --- Power (PLACEHOLDER until the power cycle is fixed) ---------------
ELECTRIC_POWER_MWE = 20.0  # Brief, Table 1
CYCLE_EFFICIENCY = 0.40  # PLACEHOLDER: typical helium Brayton cycle
THERMAL_POWER_MWT = ELECTRIC_POWER_MWE / CYCLE_EFFICIENCY

# --- Fuel kernel (PLACEHOLDER: fuel choice comes from the sweep) ------
KERNEL_MATERIAL = "UCO"  # "UCO" or "UO2"
ENRICHMENT_WT_PCT = 15.5  # wt% U-235, must stay below 20 (HALEU)
KERNEL_DENSITY = {"UCO": 10.5, "UO2": 10.4}  # typical TRISO kernels

# --- TRISO particle geometry (AGR-style UCO particle) -----------------
# Radii are cumulative outer radii of each layer.
KERNEL_RADIUS = 0.02125  # 425 um diameter kernel
BUFFER_RADIUS = KERNEL_RADIUS + 0.0100  # 100 um porous carbon buffer
IPYC_RADIUS = BUFFER_RADIUS + 0.0040  # 40 um inner pyrolytic carbon
SIC_RADIUS = IPYC_RADIUS + 0.0035  # 35 um silicon carbide
OPYC_RADIUS = SIC_RADIUS + 0.0040  # 40 um outer pyrolytic carbon
TRISO_OUTER_RADIUS = OPYC_RADIUS

BUFFER_DENSITY = 1.05
PYC_DENSITY = 1.90
SIC_DENSITY = 3.20

# --- Fuel compact -----------------------------------------------------
PACKING_FRACTION = 0.35  # PLACEHOLDER: TRISO volume fraction in compact
COMPACT_RADIUS = 0.6225  # 12.45 mm diameter compact
MATRIX_DENSITY = 1.74  # graphite matrix around the particles

# --- Prismatic block lattice (GT-MHR style standard fuel block) -------
LATTICE_PITCH = 1.8796  # centre-to-centre hole spacing
FUEL_HOLE_RADIUS = 0.6350  # 12.7 mm fuel hole
COOLANT_HOLE_RADIUS = 0.79375  # 15.875 mm coolant hole
GRAPHITE_DENSITY = 1.74  # H-451 class block graphite

# --- Fuel block (GT-MHR style standard block) --------------------------
BLOCK_FLAT_TO_FLAT = 36.0  # across flats
BLOCK_HEIGHT = 79.3  # full block height, used for core sizing
BLOCK_RINGS = 10  # hole-lattice rings around the block centre
SMALL_COOLANT_HOLE_RADIUS = 0.635  # 12.7 mm, the six holes in ring 2
# Hole map: centre and ring 1 are solid graphite (the handling hole
# sits above them at the top of the block only); the six corner sites
# are reserved for burnable poison and are graphite for now.

# --- Core layout (PLACEHOLDER baseline, tuned by core.py results) ------
# Columns sit on a hexagonal lattice with pitch BLOCK_FLAT_TO_FLAT.
# Ring 0: control column. Rings 1-2: fuel. Ring 3: control columns at
# the six corners, reflector elsewhere. Ring 4: reflector.
CORE_FUEL_RINGS = (1, 2)  # column rings that hold fuel
CORE_COLUMN_RINGS = 4  # outermost ring of replaceable blocks
FUEL_BLOCKS_PER_COLUMN = 5  # active height = 5 x BLOCK_HEIGHT
AXIAL_REFLECTOR_HEIGHT = 79.3  # top and bottom, one block each
CORE_OUTER_RADIUS = 170.0  # outer edge of the permanent side reflector
REFLECTOR_TEMPERATURE = 900.0  # PLACEHOLDER: same as the core for now

# Control column: a graphite block with three large holes (HTTR-style;
# hole size and position from memory, to be checked against the HTTR
# benchmark before the control rod study).
CONTROL_HOLE_RADIUS = 6.15
CONTROL_HOLE_OFFSET = 10.8  # hole centre to block centre
CONTROL_HOLES_PER_BLOCK = 3

# --- Core Monte Carlo settings ---------------------------------------
CORE_PARTICLES = 10000
CORE_BATCHES = 250
CORE_INACTIVE_BATCHES = 100

# --- Coolant ----------------------------------------------------------
HELIUM_PRESSURE_PA = 7.0e6  # PLACEHOLDER: typical prismatic HTGR
# Ideal-gas density at the reference temperature, in g/cm^3.
# rho = p * M / (R * T), with M = 4.0026e-3 kg/mol, R = 8.314 J/(mol K)

# --- Temperatures (PLACEHOLDER until thermal-hydraulics is coupled) ---
FUEL_TEMPERATURE = 900.0
GRAPHITE_TEMPERATURE = 900.0
COOLANT_TEMPERATURE = 900.0


def helium_density(pressure_pa=HELIUM_PRESSURE_PA, temperature_k=900.0):
    """Return ideal-gas helium density in g/cm^3."""
    molar_mass = 4.0026e-3  # kg/mol
    gas_constant = 8.314  # J/(mol K)
    rho_kg_m3 = pressure_pa * molar_mass / (gas_constant * temperature_k)
    return rho_kg_m3 * 1.0e-3


# --- Unit cell model --------------------------------------------------
UNIT_CELL_HEIGHT = 2.0  # axial height, reflective top and bottom
PACKING_SEED = 1  # fixed seed so the particle packing is reproducible

# --- Checks (checks.py) ----------------------------------------------
CHECK_SEED = 12345  # seed for random-point geometry sampling
ENTROPY_WINDOW = 25  # batches per window in the entropy level test

# --- Monte Carlo settings ---------------------------------------------
PARTICLES = 10000
BATCHES = 150
INACTIVE_BATCHES = 50
