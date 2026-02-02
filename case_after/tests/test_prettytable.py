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
        """Set column options using existing columns and verify formatting output."""
        city_data.align["Annual Rainfall"] = "l"
        city_data.min_width["City name"] = 12
        city_data.int_format["Area"] = "06"
        city_data.int_format["Population"] = "08"
        city_data.float_format["Annual Rainfall"] = "6.1"

        expected = """+--------------+--------+------------+-----------------+
|  City name   |  Area  | Population | Annual Rainfall |
+--------------+--------+------------+-----------------+
|   Adelaide   | 001295 |  01158259  |  600.5          |
|   Brisbane   | 005905 |  01857594  | 1146.4          |
|    Darwin    | 000112 |  00120900  | 1714.7          |
|    Hobart    | 001357 |  00205556  |  619.5          |
|    Sydney    | 002058 |  04336374  | 1214.8          |
|  Melbourne   | 001566 |  03806092  |  646.9          |
|    Perth     | 005386 |  01554769  |  869.4          |
+--------------+--------+------------+-----------------+"""

        assert city_data.get_string() == expected
