from __future__ import annotations

import pytest
from prettytable import PrettyTable


# Australian capital city data example table
CITY_DATA_HEADER = ["City name", "Area", "Population", "Annual Rainfall"]
CITY_DATA = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Sydney", 2058, 4336374, 1214.8],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
]


class TestColumnOptions:
    """Test for column-specific options like align, max_width, int_format, float_format"""

    def test_set_for_one_column(self, city_data: PrettyTable) -> None:
        """Fixed test with correct column names and proper assertions"""
        city_data.min_width["City name"] = 15
        city_data.int_format["Area"] = "6"
        city_data.float_format["Annual Rainfall"] = "6.2"
        city_data.int_format["Population"] = "10"
        city_data.align["Annual Rainfall"] = "l"
        assert (
            city_data.get_string()
            == """
+-----------------+--------+------------+-----------------+
|    City name    |  Area  | Population | Annual Rainfall |
+-----------------+--------+------------+-----------------+
|     Adelaide    |   1295 |    1158259 | 600.50          |
|     Brisbane    |   5905 |    1857594 | 1146.40         |
|      Darwin     |    112 |     120900 | 1714.70         |
|      Hobart     |   1357 |     205556 | 619.50          |
|      Sydney     |   2058 |    4336374 | 1214.80         |
|    Melbourne    |   1566 |    3806092 | 646.90          |
|      Perth      |   5386 |    1554769 | 869.40          |
+-----------------+--------+------------+-----------------+""".strip()
        )

    def test_set_for_one_column2(self, city_data: PrettyTable) -> None:
        """Alternative test using dict assignment instead of item assignment"""
        city_data.min_width = {"City name": 15}
        city_data.int_format = {"Area": "6"}
        city_data.float_format = {"Annual Rainfall": "6.2"}
        city_data.int_format = {"Population": "10"}
        city_data.align = {"Annual Rainfall": "l"}
        assert (
            city_data.get_string()
            == """
+-----------------+--------+------------+-----------------+
|    City name    |  Area  | Population | Annual Rainfall |
+-----------------+--------+------------+-----------------+
|     Adelaide    |   1295 |    1158259 | 600.50          |
|     Brisbane    |   5905 |    1857594 | 1146.40         |
|      Darwin     |    112 |     120900 | 1714.70         |
|      Hobart     |   1357 |     205556 | 619.50          |
|      Sydney     |   2058 |    4336374 | 1214.80         |
|    Melbourne    |   1566 |    3806092 | 646.90          |
|      Perth      |   5386 |    1554769 | 869.40          |
+-----------------+--------+------------+-----------------+""".strip()
        )
