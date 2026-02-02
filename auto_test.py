#!/usr/bin/env python3
"""
Automated test script for PrettyTable Issue #426
Detects incorrect column names and formatting issues in test files.

Usage:
    python auto_test.py case_before
    python auto_test.py case_after
"""

import sys
import json
import re
import ast
from pathlib import Path
from typing import List, Dict, Any, Tuple


class Issue426Detector:
    """Detector for Issue #426 - incorrect column names in test_set_for_one_column"""
    
    # Valid columns in city_data table
    VALID_COLUMNS = ["City name", "Area", "Population", "Annual Rainfall"]
    
    # Column types (for format validation)
    INT_COLUMNS = ["Area", "Population"]
    FLOAT_COLUMNS = ["Annual Rainfall"]
    STRING_COLUMNS = ["City name"]
    
    def __init__(self, case_path: str):
        self.case_path = Path(case_path)
        self.test_file = self.case_path / "tests" / "test_prettytable.py"
        self.vulnerabilities = []
        self.vuln_id_counter = 1
        
    def detect_all(self) -> List[Dict[str, Any]]:
        """Run all detection checks"""
        if not self.test_file.exists():
            print(f"Error: Test file not found at {self.test_file}")
            sys.exit(1)
            
        content = self.test_file.read_text(encoding='utf-8')
        lines = content.split('\n')
        
        # Find test_set_for_one_column method
        test_start, test_end = self._find_test_method(lines)
        
        if test_start == -1:
            print("Error: test_set_for_one_column method not found")
            sys.exit(1)
        
        test_lines = lines[test_start:test_end]
        
        # Run detection checks
        self._check_column_names(test_lines, test_start)
        self._check_format_types(test_lines, test_start)
        self._check_assertions(test_lines, test_start)
        
        return self.vulnerabilities
    
    def _find_test_method(self, lines: List[str]) -> Tuple[int, int]:
        """Find the start and end line of test_set_for_one_column method"""
        start = -1
        end = -1
        indent_level = 0
        
        for i, line in enumerate(lines):
            if "def test_set_for_one_column" in line:
                start = i
                # Get the indentation level of the method
                indent_level = len(line) - len(line.lstrip())
                continue
                
            if start != -1 and i > start:
                # Check if we've reached the next method or class
                stripped = line.lstrip()
                current_indent = len(line) - len(stripped)
                
                if stripped and current_indent <= indent_level and (
                    stripped.startswith("def ") or 
                    stripped.startswith("class ") or
                    stripped.startswith("@")
                ):
                    end = i
                    break
        
        if start != -1 and end == -1:
            end = len(lines)
            
        return start, end
    
    def _check_column_names(self, test_lines: List[str], offset: int):
        """Check for incorrect column names"""
        # Patterns to detect column name usage
        patterns = [
            (r'\.align\["([^"]+)"\]', 'align'),
            (r'\.max_width\["([^"]+)"\]', 'max_width'),
            (r'\.min_width\["([^"]+)"\]', 'min_width'),
            (r'\.int_format\["([^"]+)"\]', 'int_format'),
            (r'\.float_format\["([^"]+)"\]', 'float_format'),
        ]
        
        for line_num, line in enumerate(test_lines):
            for pattern, attr_name in patterns:
                matches = re.findall(pattern, line)
                for col_name in matches:
                    if col_name not in self.VALID_COLUMNS:
                        actual_line_num = offset + line_num + 1
                        
                        # Try to suggest correct column name
                        suggestion = self._suggest_column_name(col_name)
                        
                        self.vulnerabilities.append({
                            "id": self.vuln_id_counter,
                            "file": "tests/test_prettytable.py",
                            "line_numbers": [actual_line_num],
                            "original": line.strip(),
                            "updated": self._generate_fix(line, col_name, suggestion, attr_name),
                            "fix_explanation": f"Column name '{col_name}' does not exist in the table. "
                                             f"Valid columns are: {', '.join(self.VALID_COLUMNS)}. "
                                             f"Should use '{suggestion}' instead."
                        })
                        self.vuln_id_counter += 1
    
    def _suggest_column_name(self, wrong_name: str) -> str:
        """Suggest the correct column name based on the wrong one"""
        suggestions = {
            "Rainfall": "Annual Rainfall",
            "Name": "City name",
            "City": "City name",
        }
        return suggestions.get(wrong_name, "City name")
    
    def _check_format_types(self, test_lines: List[str], offset: int):
        """Check if format methods are applied to correct column types"""
        for line_num, line in enumerate(test_lines):
            actual_line_num = offset + line_num + 1
            
            # Check int_format on non-integer columns
            int_format_matches = re.findall(r'\.int_format\["([^"]+)"\]', line)
            for col_name in int_format_matches:
                if col_name in self.VALID_COLUMNS and col_name not in self.INT_COLUMNS:
                    severity = "high"
                    correct_format = "float_format" if col_name in self.FLOAT_COLUMNS else "unknown"
                    
                    self.vulnerabilities.append({
                        "id": self.vuln_id_counter,
                        "file": "tests/test_prettytable.py",
                        "line_numbers": [actual_line_num],
                        "original": line.strip(),
                        "updated": line.strip().replace("int_format", correct_format),
                        "fix_explanation": f"Column '{col_name}' is not an integer column. "
                                         f"Should use '{correct_format}' instead of 'int_format'."
                    })
                    self.vuln_id_counter += 1
            
            # Check float_format on non-float columns
            float_format_matches = re.findall(r'\.float_format\["([^"]+)"\]', line)
            for col_name in float_format_matches:
                if col_name in self.VALID_COLUMNS and col_name not in self.FLOAT_COLUMNS:
                    severity = "high"
                    correct_format = "int_format" if col_name in self.INT_COLUMNS else "unknown"
                    
                    self.vulnerabilities.append({
                        "id": self.vuln_id_counter,
                        "file": "tests/test_prettytable.py",
                        "line_numbers": [actual_line_num],
                        "original": line.strip(),
                        "updated": line.strip().replace("float_format", correct_format),
                        "fix_explanation": f"Column '{col_name}' is not a float column. "
                                         f"It is an integer column and should use '{correct_format}' instead."
                    })
                    self.vuln_id_counter += 1
    
    def _check_assertions(self, test_lines: List[str], offset: int):
        """Check if test has meaningful assertions"""
        test_content = '\n'.join(test_lines)
        
        # Check for trivial assertion: city_data.get_string() == city_data[:].get_string()
        if "city_data.get_string() == city_data[:].get_string()" in test_content:
            # Find the line with this assertion
            for line_num, line in enumerate(test_lines):
                if "city_data.get_string() == city_data[:].get_string()" in line:
                    actual_line_num = offset + line_num + 1
                    
                    self.vulnerabilities.append({
                        "id": self.vuln_id_counter,
                        "file": "tests/test_prettytable.py",
                        "line_numbers": [actual_line_num],
                        "original": line.strip(),
                        "updated": 'assert city_data.get_string() == """<expected formatted output>""".strip()',
                        "fix_explanation": "Assertion compares get_string() with itself (via slicing), "
                                         "which is trivial and does not verify that formatting was applied. "
                                         "Should compare against expected formatted output string to verify "
                                         "that column-specific formatting options actually take effect."
                    })
                    self.vuln_id_counter += 1
                    break
    
    def _generate_fix(self, line: str, wrong_name: str, correct_name: str, attr_name: str) -> str:
        """Generate the fixed line"""
        return line.strip().replace(f'["{wrong_name}"]', f'["{correct_name}"]')
    
    def categorize_vulnerabilities(self) -> Dict[str, int]:
        """Categorize vulnerabilities by severity"""
        summary = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        for vuln in self.vulnerabilities:
            if "does not exist" in vuln["fix_explanation"]:
                # Non-existent column names are critical
                summary["critical"] += 1
            elif "not an integer column" in vuln["fix_explanation"] or \
                 "not a float column" in vuln["fix_explanation"]:
                # Wrong format type is high severity
                summary["high"] += 1
            elif "trivial" in vuln["fix_explanation"]:
                # Trivial assertion is medium severity
                summary["medium"] += 1
            else:
                summary["low"] += 1
        
        return summary


def generate_report(vulnerabilities: List[Dict[str, Any]], output_file: str = "report.json"):
    """Generate JSON report"""
    detector = Issue426Detector(".")  # Dummy instance for categorization
    detector.vulnerabilities = vulnerabilities
    summary = detector.categorize_vulnerabilities()
    
    report = {
        "summary": {
            "total_vulnerabilities": len(vulnerabilities),
            "critical": summary["critical"],
            "high": summary["high"],
            "medium": summary["medium"],
            "low": summary["low"]
        },
        "details": vulnerabilities
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return report


def main():
    if len(sys.argv) != 2:
        print("Usage: python auto_test.py <case_before|case_after>")
        sys.exit(1)
    
    case_path = sys.argv[1]
    
    if not Path(case_path).exists():
        print(f"Error: Path '{case_path}' does not exist")
        sys.exit(1)
    
    print(f"Analyzing {case_path}...")
    print("=" * 70)
    
    detector = Issue426Detector(case_path)
    vulnerabilities = detector.detect_all()
    
    # Generate report
    report = generate_report(vulnerabilities)
    
    # Print summary
    print(f"\n{'='*70}")
    print(f"Analysis Complete - {len(vulnerabilities)} issue(s) found")
    print(f"{'='*70}")
    print(f"\nSummary:")
    print(f"  Total Vulnerabilities: {report['summary']['total_vulnerabilities']}")
    print(f"  Critical: {report['summary']['critical']}")
    print(f"  High:     {report['summary']['high']}")
    print(f"  Medium:   {report['summary']['medium']}")
    print(f"  Low:      {report['summary']['low']}")
    
    if vulnerabilities:
        print(f"\nDetails:")
        for vuln in vulnerabilities:
            print(f"\n  [{vuln['id']}] {vuln['file']}:{vuln['line_numbers'][0]}")
            print(f"      Original: {vuln['original']}")
            print(f"      Fixed:    {vuln['updated']}")
            print(f"      Reason:   {vuln['fix_explanation'][:80]}...")
    else:
        print("\n✓ No issues detected - all tests are correctly implemented!")
    
    print(f"\n{'='*70}")
    print(f"Report saved to: report.json")
    print(f"{'='*70}\n")
    
    # Exit with appropriate code
    sys.exit(0 if len(vulnerabilities) == 0 else 1)


if __name__ == "__main__":
    main()
