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
        """Apply column-specific formatting using real column names and verify output."""
        # ✅ Use correct column names from the fixture
        city_data.align["Annual Rainfall"] = "l"
        # ✅ Demonstrate min_width padding on a string column
        city_data.min_width["City name"] = 12
        # ✅ Apply integer formatting to integer columns
        city_data.int_format["Area"] = "5"
        city_data.int_format["Population"] = "8"
        # ✅ Apply float formatting only to float columns
        city_data.float_format["Annual Rainfall"] = "7.1"

        expected_lines = [
            "+--------------+-------+------------+-----------------+",
            "|  City name   |  Area | Population | Annual Rainfall |",
            "+--------------+-------+------------+-----------------+",
            "|   Adelaide   |  1295 |   1158259  |   600.5         |",
            "|   Brisbane   |  5905 |   1857594  |  1146.4         |",
            "|    Darwin    |   112 |    120900  |  1714.7         |",
            "|    Hobart    |  1357 |    205556  |   619.5         |",
            "|    Sydney    |  2058 |   4336374  |  1214.8         |",
            "|  Melbourne   |  1566 |   3806092  |   646.9         |",
            "|    Perth     |  5386 |   1554769  |   869.4         |",
            "+--------------+-------+------------+-----------------+",
        ]
        expected = "\n".join(expected_lines)

        # 🎯 Verify formatting is applied (align, min_width, int_format, float_format)
        assert city_data.get_string() == expected
        # 🎯 Sliced tables should preserve formatting options
        assert city_data[:].get_string() == expected
