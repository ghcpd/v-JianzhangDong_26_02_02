from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Ensure local src is importable without relying on external environment
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from test_prettytable import CITY_DATA, CITY_DATA_HEADER  # noqa: E402
from prettytable import PrettyTable  # noqa: E402


@pytest.fixture(scope="function")
def city_data() -> PrettyTable:
    """Just build the Australian capital city data example table."""
    table = PrettyTable(CITY_DATA_HEADER)
    for row in CITY_DATA:
        table.add_row(row)
    return table
