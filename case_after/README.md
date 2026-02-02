# PrettyTable Issue #426 - Test Case (After Fix)

This is a minimal reproducible case showing the fixed version of `test_set_for_one_column` with correct column names and proper assertions.

## The Fix

The test in `tests/test_prettytable.py` has been corrected:
1. Uses "Annual Rainfall" instead of "Rainfall"
2. Uses "City name" instead of "Name"
3. Applies `int_format` to "Area" (which is an integer) instead of `float_format`
4. Applies `float_format` to "Annual Rainfall" (which is a float)
5. Added proper assertion to verify the formatting actually works

## Setup

```bash
# Install dependencies
pip install -e .[tests]

# Run the test
pytest tests/test_prettytable.py::TestColumnOptions::test_set_for_one_column -v
```

## Expected Behavior

The test should pass, verifying that:
- Column names are correctly referenced
- Formatting options are applied to the correct columns
- The output matches the expected formatted table
