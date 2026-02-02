# PrettyTable Issue #426 - Test Case (Before Fix)

This is a minimal reproducible case for the issue where `test_set_for_one_column` uses incorrect column names that don't exist in the table.

## The Issue

The test in `tests/test_prettytable.py` has these problems:
1. Uses "Rainfall" instead of "Annual Rainfall"
2. Uses "Name" instead of "City name"
3. Applies `float_format` to "Area" which is an integer column

## Setup

```bash
# Install dependencies
pip install -e .[tests]

# Run the test
pytest tests/test_prettytable.py::TestColumnOptions::test_set_for_one_column -v
```

## Expected Behavior

The test should fail or pass with warnings because the column names don't exist, and the formatting options have no effect.
