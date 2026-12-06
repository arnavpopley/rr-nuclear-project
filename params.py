"""Design parameters for the prismatic HTGR core model.

Every number lives here, with its source, so the model and the
assumptions log never drift apart. Lengths are in cm, densities in
g/cm^3 and temperatures in K. Values marked PLACEHOLDER are reference
values to be replaced by the team's own design choices.

Source keys (full citations and URLs in REFERENCES.md):
[N]  OECD/NEA MHTGR-350 benchmark, NEA/NSC/R(2017)4, Vol. I.
[S2] Strydom, IAEA CRP prismatic HTGR benchmark Phase II,
     INL/EXT-18-44815 (2018).
[H]  Bess et al., HTTR start-up core physics tests, IRPhEP
     HTTR-GCR-RESR-001, INL/EXT-08-14767 Rev. 2 (2010).
"""

# --- Model revision -----------------------------------------------------
# Tags run folders and result rows so a new model never overwrites the
# files of an old one. r1: densities and coolant radius from memory
# (runs to 4 Dec 2026, afternoon). r2: block graphite 1.85, compact
# matrix 1.45, coolant hole radius 0.794, all cited (D001). r3: design
# iteration 1 after the shutdown cases failed: 19 control columns and
# burnable poison (D009, D010). r4: design iteration 2 after flooding
# failed: packing 0.10, 19.75 wt%, poison 0.02 (D012). r5: partial
# flooding (0.4 g/cm3) failed r4; packing 0.08 (D013).
MODEL_REVISION = "r5"

# --- Power (PLACEHOLDER until the power cycle is fixed) ---------------
ELECTRIC_POWER_MWE = 20.0  # Brief, Table 1
CYCLE_EFFICIENCY = 0.40  # PLACEHOLDER: typical helium Brayton cycle
THERMAL_POWER_MWT = ELECTRIC_POWER_MWE / CYCLE_EFFICIENCY

# --- Fuel kernel (PLACEHOLDER: fuel choice comes from the sweep) ------
KERNEL_MATERIAL = "UCO"  # "UCO" or "UO2"
ENRICHMENT_WT_PCT = 19.75  # wt% U-235, HALEU limit; D012 (was 15.5)
# UCO: [N] Table I.4 (10.5 g/cm3). UO2: PLACEHOLDER, typical value, not
# checked against a source (UO2 is used only in the fuel sweep).
KERNEL_DENSITY = {"UCO": 10.5, "UO2": 10.4}

# --- TRISO particle geometry (MHTGR-350 benchmark UCO particle) ------
# Radii are cumulative outer radii of each layer. All match [S2] Table 1
# (Exercise I-2) and Table D-2. [N] Table I.4 gives a 35 um IPyC layer
# instead (outer radius 0.04225 cm); [S2] is the later specification
# and matches the AGR-style 40 um layer, so it is used (see D001).
KERNEL_RADIUS = 0.02125  # 425 um diameter kernel, [S2] [N]
BUFFER_RADIUS = KERNEL_RADIUS + 0.0100  # 100 um porous carbon buffer
IPYC_RADIUS = BUFFER_RADIUS + 0.0040  # 40 um inner pyrolytic carbon
SIC_RADIUS = IPYC_RADIUS + 0.0035  # 35 um silicon carbide
OPYC_RADIUS = SIC_RADIUS + 0.0040  # 40 um outer pyrolytic carbon
TRISO_OUTER_RADIUS = OPYC_RADIUS

BUFFER_DENSITY = 1.05  # [S2] Table 2: 5.2646E-02 C at/b-cm ([N]: 1.0)
PYC_DENSITY = 1.90  # [S2] Table 2: 9.5263E-02 C at/b-cm; [N] 1.9
SIC_DENSITY = 3.20  # [N] Table I.4

# --- Fuel compact -----------------------------------------------------
# D012/D013: 0.08 so even partial flooding keeps the core subcritical.
# The MHTGR-350 uses 0.35 ([N] Table I.4, [S2] Table 1).
PACKING_FRACTION = 0.08
COMPACT_RADIUS = 0.6225  # [N] Table I.4, [S2] Table 1
# Compact matrix for neutronics: [S2] Table 2 and Table D-1,
# 7.2701E-02 C at/b-cm = 1.45 g/cm3. Was 1.74 until 4 Dec 2026, the
# value [N] Table AIV.7 gives for thermal properties (see D001).
MATRIX_DENSITY = 1.45

# --- Prismatic block lattice (MHTGR-350 standard fuel block) ----------
LATTICE_PITCH = 1.8796  # [N] Table I.3 "Fuel/coolant pitch"
FUEL_HOLE_RADIUS = 0.6350  # [N] Table I.3
COOLANT_HOLE_RADIUS = 0.794  # [N] Table I.3 (was 0.79375 from memory)
# H-451 block graphite: [N] Table I.3 and [S2] Table 2 (9.2756E-02
# at/b-cm). [S2] Table D-1 note a applies it to reflector blocks too.
# Was 1.74 until 4 Dec 2026 (see D001).
GRAPHITE_DENSITY = 1.85

# --- Fuel block (MHTGR-350 standard block) -----------------------------
BLOCK_FLAT_TO_FLAT = 36.0  # [N] Table I.3 "Block pitch (AF distance)"
BLOCK_HEIGHT = 79.3  # [N] Table I.3 "Element length"
BLOCK_RINGS = 10  # hole-lattice rings; gives the [N] hole counts
SMALL_COOLANT_HOLE_RADIUS = 0.635  # [N] Table I.3, six per block
# Hole map: centre and ring 1 are solid graphite (the handling hole
# sits above them at the top of the block only); the six corner sites
# take burnable poison compacts when poison is on, graphite otherwise.

# --- Burnable poison (MHTGR-350 lumped burnable poison) ----------------
# Particle radii and compact: [S2] Table 1; number densities (at/b-cm):
# [S2] Table 2. Kernel works out at 2.47 g/cm3 of B4C ([N] Table I.5)
# with natural boron. The packing fraction is the design variable.
BP_KERNEL_RADIUS = 0.0100
BP_BUFFER_RADIUS = 0.0118
BP_OUTER_RADIUS = 0.0141  # PyC outer radius
BP_COMPACT_RADIUS = 0.5715
BP_HOLE_RADIUS = 0.635  # [N] Table I.3 "LBP gap radius"
# Working value 0.02 (D012; was 0.05 in D010). MHTGR-350 uses 0.109
# ([S2] Table 1), which would leave this core subcritical when hot.
BP_PACKING_FRACTION = 0.02
BP_KERNEL_ATOM_DENSITY = {"B10": 2.1400e-2, "B11": 8.6300e-2,
                          "C0": 2.6900e-2}
BP_BUFFER_C_DENSITY = 5.0200e-2
BP_PYC_C_DENSITY = 9.3800e-2
BP_MATRIX_C_DENSITY = 7.2701e-2

# --- Core layout (PLACEHOLDER baseline, tuned by core.py results) ------
# Columns sit on a hexagonal lattice with pitch BLOCK_FLAT_TO_FLAT.
# Ring 0: control column. Rings 1-2: fuel. Ring 3: control columns at
# the six corners, reflector elsewhere. Ring 4: reflector.
CORE_FUEL_RINGS = (1, 2)  # column rings that hold fuel
# Positions along each side of the first reflector ring (ring 3) that
# hold control columns: (0,) is the six corners; (0, 1, 2) is all 18.
CONTROL_RING_OFFSETS = (0, 1, 2)  # D009: all 18 ring-3 sites
# Burnable poison compacts in the six corner holes of every fuel block
# (design choice, see DECISIONS.md).
BURNABLE_POISON = True  # D010
CORE_COLUMN_RINGS = 4  # outermost ring of replaceable blocks
FUEL_BLOCKS_PER_COLUMN = 5  # active height = 5 x BLOCK_HEIGHT
AXIAL_REFLECTOR_HEIGHT = 79.3  # top and bottom, one block each
# Outer edge of the permanent side reflector. PLACEHOLDER: chosen to
# give about 0.88 m of side reflector, not from a source or a study.
CORE_OUTER_RADIUS = 170.0
REFLECTOR_TEMPERATURE = 900.0  # PLACEHOLDER: same as the core for now

# Control column: HTTR control rod guide column, [H] p.70, p.80 Table
# 1.16 and the MCNP input on p.247: three 12.3 cm holes 120 deg apart,
# centres 10.8 cm from the block axis; two take a control rod pair and
# one the reserve shutdown system (RSS).
CONTROL_HOLE_RADIUS = 6.15
CONTROL_HOLE_OFFSET = 10.8  # hole centre to block centre
CONTROL_HOLES_PER_BLOCK = 3

# Control rods: a pair per control column in holes 0 and 1; hole 2 is
# the RSS channel. HTTR control rod, [H] p.73, p.75 Table 1.15, p.215
# Table 3.7: annular sintered B4C/C compacts, 75 mm inside and 105 mm
# outside diameter, 1.9 g/cm3, 30 wt% natural boron, in 3.5 mm Alloy
# 800H sleeves; rod 65 mm inside and 113 mm outside diameter. [H]
# notes these do not close exactly; its own model uses the radii
# below, with helium gaps between absorber and sleeves.
CONTROL_ROD_HOLES = 2
ROD_INNER_RADIUS = 3.25  # inner face of the inner sleeve
ROD_ABSORBER_INNER_RADIUS = 3.75
ROD_ABSORBER_OUTER_RADIUS = 5.25
ROD_OUTER_RADIUS = 5.65  # outer face of the outer sleeve
ROD_SLEEVE_THICKNESS = 0.35
# Absorber atom densities, at/b-cm: [H] Table 3.7.
ROD_ABSORBER_ATOM_DENSITY = {"B10": 6.3184e-3, "B11": 2.5432e-2,
                             "C0": 6.6685e-2}
# B-10 share of the boron atoms: natural in the HTTR rod ([H] Table
# 3.7 gives 0.199). The MHTGR rods use 90 wt% B-10 ([N] pp.22-23).
ROD_B10_ATOM_FRACTION = 6.3184e-3 / (6.3184e-3 + 2.5432e-2)
# Reserve shutdown pellets: same B4C/C as the rods ([H] p.75: 30 wt%
# natural boron, 1.9 g/cm3) at 55% packing in the channel. The 55% is a
# PLACEHOLDER (random packing of pellets, not from a source).
RSS_PACKING_FRACTION = 0.55
# Alloy 800H nominal wt%: [H] Table 2.51; density 8.03, [H] p.215.
ROD_SLEEVE_COMPOSITION_WT = {
    "C": 0.08, "Al": 0.375, "Si": 0.35, "P": 0.02, "S": 0.01,
    "Ti": 0.375, "Cr": 21.0, "Mn": 1.0, "Fe": 43.99, "Ni": 32.5,
    "Cu": 0.3}
ROD_SLEEVE_DENSITY = 8.03

# --- Shutdown cases (accidents.py) -------------------------------------
WATER_DENSITY = 0.998  # g/cm3, liquid water at about 20 C and 1 atm
COLD_TEMPERATURE = 293.6  # K, tabulated library point nearest 20 C
# Shutdown margin design target with the highest-worth rod pair stuck:
# 1% dk/k, the HTTR criterion ([H] p.71); [N] p.13 asks the same 1%.
SHUTDOWN_MARGIN_TARGET_PCM = 1000.0
# Water densities for the flooding sweep (g/cm3), to find the most
# reactive degree of flooding.
WATER_SWEEP_DENSITIES = (0.02, 0.05, 0.1, 0.2, 0.4, 0.7, 0.998)
# Whether the shutdown cases count the reserve shutdown pellets as part
# of the shutdown mechanism (design choice, see DECISIONS.md).
SHUTDOWN_USES_RSS = False
# Worst water density, rods in, cold: 0.4 g/cm3 from the r5 sweep
# (homogenised scoping, then explicit at 0.2, 0.3 and 0.4; README
# shutdown log). Was a 0.998 PLACEHOLDER; every reported flooded run
# set 0.4 on the command line. 0.4 is also the worst density with
# water in the fuel blocks only (explicit sweep 0.2 to 0.998), the
# arrangement S3 is judged on.
FLOOD_WATER_DENSITY = 0.4
# Highest-worth rod pair: the central column, (ring, position) as in
# core.column_sites. From accidents.py --stuck-rod-scan (homogenised):
# r3 centre out k = 1.107 against 0.951-0.957 for ring sites; r5 centre
# 0.919 against 0.770-0.775 (README shutdown log).
STUCK_ROD_SITE = (0, 0)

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
# Monte Carlo random number seed, set explicitly. 1 is OpenMC's default,
# which every earlier run used (seed column of results/run_checks.csv).
RANDOM_SEED = 1
# Axial spacing of packed slices relative to UNIT_CELL_HEIGHT. 1 for
# every model except the thermal expansion runs in feedback.py.
AXIAL_SLICE_STRETCH = 1.0

# --- Temperature feedback (feedback.py) --------------------------------
# Tabulated ENDF/B-VIII.0 neutron data points in 300-1500 K, plus
# 1500 K, which OpenMC interpolates between the 1200 and 2500 K data
# (graphite S(a,b): between 1200 and 1600 K).
FEEDBACK_TEMPERATURES = (293.6, 600.0, 900.0, 1200.0, 1500.0)
# H-451 unirradiated mean CTE over 25-500 C, [AGC] Table 10. Irradiated
# values there are higher (4.4-6.5e-6), so this low value understates
# the (negative) expansion feedback: conservative for S7.
GRAPHITE_CTE = 3.75e-6  # 1/K
# Temperature at which params.py dimensions and densities apply
# (as-built, room temperature). PLACEHOLDER: an assumption that the
# block dimensions in [S2] are cold dimensions, not checked in the source.
AS_BUILT_TEMPERATURE = 293.6
# Second packing seed, to measure the effect of the particle arrangement
# (D005).
ALT_PACKING_SEED = 2

# --- Checks (checks.py) ----------------------------------------------
CHECK_SEED = 12345  # seed for random-point geometry sampling
ENTROPY_WINDOW = 25  # batches per window in the entropy level test

# --- Monte Carlo settings ---------------------------------------------
PARTICLES = 10000
BATCHES = 150
INACTIVE_BATCHES = 50

# --- Passive decay heat removal (decay_heat.py) ------------------------
# Depressurised loss of forced cooling (DLOFC): 1D radial conduction at
# the axial plane of peak power, radiation across gaps, radiation from
# the vessel to an air-cooled reactor cavity cooling system (RCCS).
BARREL_GAP = 0.35  # cm, permanent reflector to core barrel, [N] T. I.12
BARREL_THICKNESS = 5.0  # cm, PLACEHOLDER
DOWNCOMER_WIDTH = 15.24  # cm, barrel to vessel channel, [N] Table I.9
VESSEL_THICKNESS = 15.0  # cm, PLACEHOLDER (shared vessel design)
RCCS_DISTANCE = 122.5  # cm from vessel outer surface, [N] I.8.4
RCCS_TEMPERATURE = 303.15  # K (30 C), [N] Table I.10
EMISSIVITY_GRAPHITE = 0.85  # [N] Tables AIV.3, AIV.5
EMISSIVITY_METAL = 0.80  # barrel and vessel, [K89] p.20
RCCS_EFFECTIVE_EMISSIVITY = 0.74  # vessel and air to RCCS, [N] T. I.10
# Graphite fluence for the conductivity fit, 1e25 n/m2: [S2] Table
# C-1 best estimate. [N] Table AIV.2 gives fits at 0 to 8.
GRAPHITE_FLUENCE = 3.0
# Fuel block (holes, compacts) over solid H-451 conductivity, from the
# fixed values 37.0 and 66.0 W/m/K in [N] Table AIV.1. Radiation across
# coolant holes is left out, which understates heat transfer when hot.
BLOCK_CONDUCTIVITY_FACTOR = 37.0 / 66.0
# Control column: solid fraction 1 - 3 holes / hexagon (Maxwell, 2D).
VESSEL_CONDUCTIVITY = 40.0  # W/m/K, SA-533B/SA-508, [N] Table AIV.12
VESSEL_DENSITY = 7500.0  # kg/m3, [N] Table AIV.12
VESSEL_CP = 580.0  # J/kg/K, [N] Table AIV.12
BARREL_CONDUCTIVITY = 20.0  # W/m/K, Alloy 800H, PLACEHOLDER
BARREL_DENSITY = 8030.0  # kg/m3, Alloy 800H, [H] p.215
BARREL_CP = 500.0  # J/kg/K, PLACEHOLDER
# Operating state before the fault. PLACEHOLDER: MHTGR-350 helium
# temperatures, [N] Table I.8, until the power cycle owner gives ours.
HELIUM_INLET_C = 259.0
HELIUM_OUTLET_C = 687.0
INITIAL_FUEL_ZONE_C = 900.0  # PLACEHOLDER, peak-plane fuel zone
# Axial peak-to-average power: 1.215 +/- 0.005 measured by `python
# power.py` (r5, fresh fuel, hot, rods out; 8 cm bins,
# results/power_axial_fresh_r5.csv), rounded up. Was a 1.4 PLACEHOLDER.
AXIAL_PEAKING = 1.22
# Column power over the core mean, ring 1 and ring 2 of fuel columns,
# from the same run (results/power_columns_fresh_r5.csv; mean of the
# six and twelve columns). The volume-weighted mean is 1.
RING_POWER = (1.1027, 0.9487)
# The same at the end of life (depletion step 24, 334 d), from
# `python power.py --set BURNT_STEP=24`
# (results/power_columns_BURNT_STEP24_r5.csv, axial peak 1.217 +/- 0.005,
# rounded up). Every kernel there has the core-average composition, so
# the faster burn-up of ring 1 is not felt; this overstates the tilt.
RING_POWER_EOL = (1.1328, 0.9336)
AXIAL_PEAKING_EOL = 1.22
# Full-power operation before shutdown, years: used only by the
# Way-Wigner sensitivity case. D016 sets a 300 full-power-day cycle
# (0.82 years); 3 years is kept because longer operation gives more
# decay heat, so it is conservative for the sensitivity.
OPERATING_TIME_YEARS = 3.0
# Decay heat: ANS-5.1/N18.6 (1971/73) reference curve for long
# operation, tabulated in [G] Appendix 2 (time after shutdown in s,
# P/P0), interpolated log-log. Long operation bounds any finite
# operating time. Times DECAY_HEAT_MARGIN for the "+10%" mid-range
# error that [G] p.3 quotes (D011).
ANS_DECAY_TABLE = (
    (1e0, 0.0625), (2e0, 0.059), (4e0, 0.0552), (6e0, 0.0533),
    (8e0, 0.0512), (1e1, 0.05), (2e1, 0.045), (4e1, 0.0396),
    (6e1, 0.0365), (8e1, 0.0346), (1e2, 0.0331), (2e2, 0.0275),
    (4e2, 0.0235), (6e2, 0.0211), (8e2, 0.0196), (1e3, 0.0185),
    (2e3, 0.0157), (4e3, 0.0128), (6e3, 0.0112), (8e3, 0.0105),
    (1e4, 0.00965), (2e4, 0.00795), (4e4, 0.00625), (6e4, 0.00566),
    (8e4, 0.00505), (1e5, 0.00475), (2e5, 0.004), (4e5, 0.00339),
    (6e5, 0.0031), (8e5, 0.00282), (1e6, 0.00267), (2e6, 0.00215),
    (4e6, 0.00166), (6e6, 0.00143), (8e6, 0.0013), (1e7, 0.00117),
    (2e7, 0.0009), (4e7, 0.0007))
DECAY_HEAT_MARGIN = 1.10
# Accident fuel temperature limit. [N] p.13 (checked in text): the
# MHTGR-350 core was sized to keep "the SiC temperature below ~1 600 C
# during a conduction cool-down event". Also [K89] p.iii and [AGR] p.29.
# It is a limit on fission-product retention by the SiC layer, not a
# melting point; the fuel owner confirms it for the chosen particle.
FUEL_TEMPERATURE_LIMIT_C = 1600.0
DLOFC_DAYS = 30.0  # simulated period
RADIAL_CELL_SIZE = 1.0  # cm, finite-volume cell size in graphite

# --- Depletion (depletion.py) -------------------------------------------
# ENDF/B-VIII.0 thermal-spectrum chain from openmc.org/data ([OMC] in
# REFERENCES.md), kept in data/ (git-ignored).
DEPLETION_CHAIN = "data/chain/chain_endfb80_thermal.xml"
# Burn-up steps in MWd/kgHM: short steps while xenon and samarium build
# up, finer steps up to 20 MWd/kg where the r5 core is expected to run
# out, then 5 MWd/kg to 60 MWd/kg. 20 steps = 41 transport solves, about
# 3 h at the 4.4 min per solve measured by `depletion.py --scope` (D014).
# Solves slowed to about 8 min in the full run (about 5.5 h per case);
# Runs past the 4 h limit were approved on 5 Dec.
DEPLETION_STEPS_MWD_KG = (0.1, 0.4, 0.5, 1.0, 1.0, 2.0, 2.0, 3.0) + (
    2.5,) * 4 + (5.0,) * 8
# Extension past 60 MWd/kg (depletion.py --extend): the r5 core is
# still at k 1.091 at 60 MWd/kg, so the lifetime lies beyond the main
# run. 9 steps of 10 MWd/kg to 150 MWd/kg (about 16% FIMA at 19.75 wt%,
# taking 1 FIMA as about 950 MWd/kgU: 200 MeV per fission), enough to
# bracket where k_core reaches 1. Whether the fuel may go that far is a
# fuel-qualification limit (Helena's), not settled here.
DEPLETION_EXTEND_MWD_KG = (10.0,) * 9
# Power distribution tallies (power.py). Radial pixels of 1 cm, about
# 1/36 of a column width, so a pixel straddling two columns moves very
# little power; one axial layer per fuel block for the block map, and
# 8 cm axial bins (50 over the active height) for the axial profile.
POWER_PIXEL_CM = 1.0
POWER_AXIAL_BINS = 50

# Burnt-fuel core runs (core.build_model): None = fresh fuel; an integer
# = the depletion step whose kernel (and B4C) compositions replace the
# fresh ones, from the block run with or without poison as built.
BURNT_STEP = None
# Keep Xe-135 in burnt fuel. False for shutdown cases: xenon decays
# within days of shutdown, so leaving it out is conservative. Sm-149
# only grows after shutdown, so keeping the operating value is too.
BURNT_XENON = True
# With BURNT_XENON False (a shutdown long enough for xenon to decay),
# also decay Np-239 (half-life 2.36 d) fully into Pu-239, which adds
# reactivity after shutdown; leaving it as Np-239 was non-conservative
# (found by the independent review, 6 Dec). Pm-149 to Sm-149 is left
# undone, which is conservative.
BURNT_NP239_DECAY = True
# Monte Carlo settings per depletion transport solve (block model).
DEPLETION_PARTICLES = 5000
DEPLETION_BATCHES = 70
DEPLETION_INACTIVE = 20
