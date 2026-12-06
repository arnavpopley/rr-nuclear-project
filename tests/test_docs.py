"""The team-facing numbers in README.md and BASELINE.md match the model.

Each number below is worked out from params.py through inventory.py and
must appear, as printed, in both documents. A design change then fails
this test until the two documents are updated together.
"""

from pathlib import Path

import pytest

import core
import inventory
import params as p

ROOT = Path(__file__).resolve().parent.parent
DOCS = ("README.md", "BASELINE.md")


def team_numbers():
    """Return the inventory numbers as the documents print them."""
    uranium, u235 = inventory.heavy_metal_per_block()
    n_blocks = inventory.core_fuel_blocks()
    n_columns = core.count_columns()["fuel"]
    flow = inventory.coolant_flow_area_per_block()
    _, _, power_density = core.core_summary()
    power = p.THERMAL_POWER_MWT * 1.0e6
    return [
        f"{flow:.1f} cm2 per block",
        f"{n_columns * flow / 1.0e4:.3f} m2",
        f"{n_columns * 108:,} in total",
        f"{uranium / 1e3:.2f} kg per block",
        f"{uranium * n_blocks / 1e3:.0f} kg in the core",
        f"{u235 * n_blocks / 1e3:.0f} kg is U-235",
        f"{inventory.block_mass() / 1e3:.0f} kg",
        f"{power_density:.2f} W/cm3",
        f"{power / n_blocks / 1e3:.0f} kW",
        f"{power / (uranium * n_blocks):.0f} kW per kg of uranium",
        f"{inventory.power_per_particle() * 1e3:.0f} mW",
    ]


@pytest.mark.parametrize("doc", DOCS)
def test_team_numbers_are_in_the_documents(doc):
    text = (ROOT / doc).read_text()
    missing = [n for n in team_numbers() if n not in text]
    assert not missing, f"{doc} does not show: {missing}"
