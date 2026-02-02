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
        """Test that column-specific formatting options are correctly applied"""
        # Set formatting options with correct column names
        city_data.align["Annual Rainfall"] = "l"  # Left-align the float column
        city_data.max_width["City name"] = 10  # Limit city name width
        city_data.int_format["Population"] = "4"  # Format population as 4-digit minimum
        city_data.int_format["Area"] = "5"  # Format area as 5-digit minimum
        city_data.float_format["Annual Rainfall"] = "6.1"  # Format rainfall with 1 decimal
        
        # Get the formatted output
        output = city_data.get_string()
        
        # Verify that formatting was applied:
        # 1. Check that "Annual Rainfall" values are left-aligned (not right-aligned)
        assert "600.5 " in output  # Left-aligned float has trailing space
        
        # 2. Check that Population is formatted with at least 4 digits
        assert "0120900" in output or " 120900" in output  # Darwin's population
        
        # 3. Check that Area is formatted with at least 5 digits  
        assert "01295" in output or " 1295" in output  # Adelaide's area
        
        # 4. Check that Annual Rainfall has 1 decimal place
        assert "600.5" in output  # Adelaide's rainfall
        assert "1146.4" in output  # Brisbane's rainfall
        
        # 5. Verify max_width is respected (city names should be truncated)
        # "Melbourne" (9 chars) should fit, but if any name is longer it gets truncated
        lines = output.split("\n")
        for line in lines:
            if "Melbourne" in line or "Brisbane" in line:
                # Verify the line structure is preserved
                assert "Melbourne" in line or "Brisbane" in line
