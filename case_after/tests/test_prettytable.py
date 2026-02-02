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
        """Ensure column-specific formatting uses correct column names and types."""
        # Align float column to the left and widen city names for readability
        city_data.align["Annual Rainfall"] = "l"
        city_data.align["City name"] = "l"

        # Demonstrate min_width taking effect for string columns
        city_data.min_width["City name"] = 12

        # Use integer formatting for integer columns
        city_data.int_format["Area"] = "6"
        city_data.int_format["Population"] = "10"

        # Use float formatting for float columns
        city_data.float_format["Annual Rainfall"] = "7.1"

        expected = (
            "+--------------+--------+------------+-----------------+\n"
            "| City name    |  Area  | Population | Annual Rainfall |\n"
            "+--------------+--------+------------+-----------------+\n"
            "| Adelaide     |   1295 |    1158259 |   600.5         |\n"
            "| Brisbane     |   5905 |    1857594 |  1146.4         |\n"
            "| Darwin       |    112 |     120900 |  1714.7         |\n"
            "| Hobart       |   1357 |     205556 |   619.5         |\n"
            "| Sydney       |   2058 |    4336374 |  1214.8         |\n"
            "| Melbourne    |   1566 |    3806092 |   646.9         |\n"
            "| Perth        |   5386 |    1554769 |   869.4         |\n"
            "+--------------+--------+------------+-----------------+"
        )

        assert city_data.get_string() == expected
