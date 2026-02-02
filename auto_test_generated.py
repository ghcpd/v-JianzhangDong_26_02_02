"""
Automated verification script for test_set_for_one_column fix.

This script verifies that all modifications made in case_after correctly satisfy
the issue requirements:
1. Correct column names are used
2. Correct format types are applied to matching column types
3. Meaningful assertions that verify formatting actually works
"""

import os
import re
import sys
from pathlib import Path


def create_logs_directory():
    """Create logs directory if it doesn't exist"""
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    return logs_dir


def read_test_file(case_dir):
    """Read the test_prettytable.py file from the given case directory"""
    test_file = Path(case_dir) / "tests" / "test_prettytable.py"
    if not test_file.exists():
        return None
    with open(test_file, 'r', encoding='utf-8') as f:
        return f.read()


def verify_column_names(content, log_messages):
    """Verify that correct column names are used"""
    issues = []
    
    # Check for wrong column names (should NOT be present)
    if '"Rainfall"' in content or "'Rainfall'" in content:
        if 'Annual Rainfall' not in content.split('"Rainfall"')[0].split("'Rainfall'")[0]:
            issues.append("❌ Found incorrect column name 'Rainfall' instead of 'Annual Rainfall'")
    
    if '"Name"' in content and 'City name' in content:
        # Check if "Name" is used as a column identifier (not in comments or strings about city names)
        test_func_match = re.search(r'def test_set_for_one_column.*?(?=\n    def |\nclass |\Z)', content, re.DOTALL)
        if test_func_match:
            test_content = test_func_match.group(0)
            if re.search(r'(?:max_width|align|int_format|float_format)\["Name"\]', test_content):
                issues.append("❌ Found incorrect column name 'Name' instead of 'City name'")
    
    # Check for correct column names (should BE present)
    test_func_match = re.search(r'def test_set_for_one_column.*?(?=\n    def |\nclass |\Z)', content, re.DOTALL)
    if test_func_match:
        test_content = test_func_match.group(0)
        
        has_annual_rainfall = '"Annual Rainfall"' in test_content or "'Annual Rainfall'" in test_content
        has_city_name = '"City name"' in test_content or "'City name'" in test_content
        
        if not has_annual_rainfall:
            issues.append("❌ Missing correct column name 'Annual Rainfall'")
        else:
            log_messages.append("✓ Uses correct column name 'Annual Rainfall'")
            
        if not has_city_name:
            issues.append("❌ Missing correct column name 'City name'")
        else:
            log_messages.append("✓ Uses correct column name 'City name'")
    
    return issues


def verify_format_types(content, log_messages):
    """Verify that correct format types are applied to matching column types"""
    issues = []
    
    test_func_match = re.search(r'def test_set_for_one_column.*?(?=\n    def |\nclass |\Z)', content, re.DOTALL)
    if not test_func_match:
        issues.append("❌ Could not find test_set_for_one_column function")
        return issues
    
    test_content = test_func_match.group(0)
    
    # Check that float_format is NOT used for Area (Area is an integer)
    if re.search(r'float_format\["Area"\]', test_content) or re.search(r"float_format\['Area'\]", test_content):
        issues.append("❌ Incorrectly uses float_format for 'Area' (should be int_format)")
    else:
        log_messages.append("✓ Does not use float_format for Area column")
    
    # Check that int_format IS used for Area (Area is an integer)
    if re.search(r'int_format\["Area"\]', test_content) or re.search(r"int_format\['Area'\]", test_content):
        log_messages.append("✓ Correctly uses int_format for Area column")
    else:
        issues.append("❌ Missing int_format for 'Area' column")
    
    # Check that int_format IS used for Population
    if re.search(r'int_format\["Population"\]', test_content) or re.search(r"int_format\['Population'\]", test_content):
        log_messages.append("✓ Correctly uses int_format for Population column")
    else:
        issues.append("❌ Missing int_format for 'Population' column")
    
    # Check that float_format IS used for Annual Rainfall (it's a float)
    if re.search(r'float_format\["Annual Rainfall"\]', test_content) or re.search(r"float_format\['Annual Rainfall'\]", test_content):
        log_messages.append("✓ Correctly uses float_format for Annual Rainfall column")
    else:
        issues.append("❌ Missing float_format for 'Annual Rainfall' column")
    
    return issues


def verify_assertions(content, log_messages):
    """Verify that meaningful assertions are present"""
    issues = []
    
    test_func_match = re.search(r'def test_set_for_one_column.*?(?=\n    def |\nclass |\Z)', content, re.DOTALL)
    if not test_func_match:
        issues.append("❌ Could not find test_set_for_one_column function")
        return issues
    
    test_content = test_func_match.group(0)
    
    # Check for the useless assertion (should NOT be present)
    if 'city_data.get_string() == city_data[:].get_string()' in test_content:
        issues.append("❌ Still contains useless assertion comparing table with itself")
    else:
        log_messages.append("✓ Removed useless self-comparison assertion")
    
    # Count meaningful assertions
    assert_count = test_content.count('assert ')
    
    if assert_count == 0:
        issues.append("❌ No assertions found in test")
    elif assert_count == 1 and 'city_data.get_string() == city_data[:].get_string()' in test_content:
        issues.append("❌ Only has the useless assertion")
    else:
        log_messages.append(f"✓ Has {assert_count} assertion(s)")
        
        # Check for assertions that verify formatting
        has_format_checks = False
        
        # Look for assertions checking output content
        if 'assert ' in test_content and 'in output' in test_content.lower():
            has_format_checks = True
            log_messages.append("✓ Has assertions that check formatted output")
        elif 'assert ' in test_content and ('in ' in test_content.lower() or 'get_string' in test_content):
            has_format_checks = True
            log_messages.append("✓ Has assertions that verify output")
        
        if not has_format_checks and assert_count == 1:
            issues.append("⚠ Assertions may not verify formatting (check manually)")
    
    return issues


def run_verification():
    """Main verification function"""
    log_messages = []
    all_issues = []
    
    print("=" * 70)
    print("VERIFICATION: test_set_for_one_column Fix")
    print("=" * 70)
    
    # Read test files
    log_messages.append("\n📁 Reading test files...")
    before_content = read_test_file("case_before")
    after_content = read_test_file("case_after")
    
    if before_content is None:
        all_issues.append("❌ Could not read case_before/tests/test_prettytable.py")
        return all_issues, log_messages
    
    if after_content is None:
        all_issues.append("❌ Could not read case_after/tests/test_prettytable.py")
        return all_issues, log_messages
    
    log_messages.append("✓ Successfully read both test files\n")
    
    # Verify changes were made
    if before_content == after_content:
        all_issues.append("❌ No changes detected between case_before and case_after")
        return all_issues, log_messages
    
    log_messages.append("✓ Changes detected in case_after\n")
    
    # Run verifications on case_after
    log_messages.append("🔍 Verifying Column Names...")
    issues = verify_column_names(after_content, log_messages)
    all_issues.extend(issues)
    
    log_messages.append("\n🔍 Verifying Format Types...")
    issues = verify_format_types(after_content, log_messages)
    all_issues.extend(issues)
    
    log_messages.append("\n🔍 Verifying Assertions...")
    issues = verify_assertions(after_content, log_messages)
    all_issues.extend(issues)
    
    return all_issues, log_messages


def write_log_file(all_issues, log_messages):
    """Write verification results to log file"""
    logs_dir = create_logs_directory()
    log_file = logs_dir / "test_run.log"
    
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("AUTOMATED VERIFICATION REPORT\n")
        f.write("Test: test_set_for_one_column Fix\n")
        f.write("=" * 70 + "\n\n")
        
        # Write all log messages
        for msg in log_messages:
            f.write(msg + "\n")
        
        f.write("\n" + "=" * 70 + "\n")
        f.write("VERIFICATION RESULTS\n")
        f.write("=" * 70 + "\n\n")
        
        if all_issues:
            f.write("❌ FAILED - Issues found:\n\n")
            for issue in all_issues:
                f.write(f"  {issue}\n")
            f.write(f"\nTotal issues: {len(all_issues)}\n")
        else:
            f.write("✅ PASSED - All verifications successful!\n\n")
            f.write("Summary:\n")
            f.write("  ✓ Correct column names are used\n")
            f.write("  ✓ Correct format types are applied\n")
            f.write("  ✓ Meaningful assertions are present\n")
        
        f.write("\n" + "=" * 70 + "\n")
    
    return log_file


def main():
    """Main entry point"""
    try:
        all_issues, log_messages = run_verification()
        
        # Print to console
        for msg in log_messages:
            print(msg)
        
        print("\n" + "=" * 70)
        print("FINAL RESULT")
        print("=" * 70)
        
        if all_issues:
            print("\n❌ VERIFICATION FAILED\n")
            print("Issues found:")
            for issue in all_issues:
                print(f"  {issue}")
            print(f"\nTotal issues: {len(all_issues)}")
            result = 1
        else:
            print("\n✅ VERIFICATION PASSED\n")
            print("All requirements satisfied:")
            print("  ✓ Correct column names are used")
            print("  ✓ Correct format types are applied")
            print("  ✓ Meaningful assertions are present")
            result = 0
        
        # Write to log file
        log_file = write_log_file(all_issues, log_messages)
        print(f"\n📝 Results written to: {log_file}")
        print("=" * 70)
        
        return result
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        
        # Try to write error to log
        try:
            logs_dir = create_logs_directory()
            log_file = logs_dir / "test_run.log"
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write("=" * 70 + "\n")
                f.write("VERIFICATION ERROR\n")
                f.write("=" * 70 + "\n\n")
                f.write(f"Error: {e}\n\n")
                f.write(traceback.format_exc())
        except:
            pass
        
        return 1


if __name__ == "__main__":
    sys.exit(main())
