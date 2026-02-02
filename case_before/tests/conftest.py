from __future__ import annotations

import pytest
from test_prettytable import CITY_DATA, CITY_DATA_HEADER
from prettytable import PrettyTable


@pytest.fixture(scope="function")
def city_data() -> PrettyTable:
    """Just build the Australian capital city data example table."""
    table = PrettyTable(CITY_DATA_HEADER)
    for row in CITY_DATA:
        table.add_row(row)
    return table
