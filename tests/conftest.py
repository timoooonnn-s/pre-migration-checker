from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
FE_LAB2 = FIXTURES / "fe-lab2"
FE_LAB6 = FIXTURES / "fe-lab6"
# Work captures, trusted (user, 2026-11-23). Read in place, never copied here (R8).
SWITCH_MIGRATOR_ERS = Path(__file__).parents[2] / "switch-migrator" / "tests" / "fixtures" / "ers"

# switch-migrator tests/test_migration_sheets.py `ERS_MACS`, verbatim: real BOSS
# `show mac-address-table`, cut to three rows (so the address count does not match).
BOSS_MAC_SAMPLE = """\
Mac Address Table Aging Time: 300
Number of addresses: 1655

   MAC Address    Vid   Type       Source
----------------- ---- ------- --------------
0011.2200.0011       735 Dynamic Port:7
0011.2200.0012       735 Dynamic Port:8
0011.2200.0013       174 Dynamic Trunk:1
"""


@pytest.fixture
def switch_migrator_ers() -> Path:
    if not SWITCH_MIGRATOR_ERS.is_dir():
        pytest.skip("switch-migrator checkout not next to this one")
    return SWITCH_MIGRATOR_ERS
