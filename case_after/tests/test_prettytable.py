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
        city_data.align["Annual Rainfall"] = "l"
        city_data.min_width["City name"] = 12
        city_data.int_format["Area"] = "05"
        city_data.int_format["Population"] = "010"
        city_data.float_format["Annual Rainfall"] = "08.1"

        expected = "\n".join(
            [
                "+--------------+-------+------------+-----------------+",
                "|  City name   |  Area | Population | Annual Rainfall |",
                "+--------------+-------+------------+-----------------+",
                "|   Adelaide   | 01295 | 0001158259 | 000600.5        |",
                "|   Brisbane   | 05905 | 0001857594 | 001146.4        |",
                "|    Darwin    | 00112 | 0000120900 | 001714.7        |",
                "|    Hobart    | 01357 | 0000205556 | 000619.5        |",
                "|    Sydney    | 02058 | 0004336374 | 001214.8        |",
                "|  Melbourne   | 01566 | 0003806092 | 000646.9        |",
                "|    Perth     | 05386 | 0001554769 | 000869.4        |",
                "+--------------+-------+------------+-----------------+",
            ]
        )
        assert city_data.get_string() == expected
        assert city_data.get_string() == city_data[:].get_string()
