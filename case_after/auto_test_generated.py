from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parent
CASE_AFTER = ROOT
TEST_FILE = CASE_AFTER / "tests" / "test_prettytable.py"
LOG_DIR = CASE_AFTER / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_PATH = LOG_DIR / "test_run.log"

PYTHON = sys.executable
ENV = os.environ.copy()
ENV["PYTHONPATH"] = str(CASE_AFTER / "src") + os.pathsep + ENV.get("PYTHONPATH", "")


def run(cmd: List[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    out = p.stdout + ("\n" + p.stderr if p.stderr else "")
    return p.returncode, out.strip()


def log_lines(lines: List[str]) -> None:
    LOG_PATH.write_text("\n".join(lines))


def main() -> int:
    lines: List[str] = []
    status = "FAIL"
    details: List[str] = []

    # 1) Content checks
    content = TEST_FILE.read_text()
    checks = {
        "align_annual_rainfall": 'city_data.align["Annual Rainfall"]' in content,
        "min_width_city_name": 'city_data.min_width["City name"]' in content,
        "int_format_area": 'city_data.int_format["Area"] = "06"' in content,
        "int_format_population": 'city_data.int_format["Population"] = "08"' in content,
        "float_format_rainfall": 'city_data.float_format["Annual Rainfall"] = "6.1"' in content,
        "no_wrong_rainfall": 'city_data.align["Rainfall"]' not in content,
        "no_wrong_name": 'city_data.max_width["Name"]' not in content,
        "no_float_format_area": 'city_data.float_format["Area"]' not in content,
    }
    if all(checks.values()):
        details.append("content checks: ok")
    else:
        missing = [k for k, v in checks.items() if not v]
        details.append(f"content checks failed: {missing}")

    # 2) Expected string matches actual formatting
    match = re.search(r'expected = """(.*?)"""', content, re.S)
    if not match:
        details.append("expected string not found")
        expected = None
    else:
        expected = match.group(1).strip("\n")

    actual = None
    try:
        from tests.test_prettytable import CITY_DATA, CITY_DATA_HEADER  # type: ignore
        from prettytable import PrettyTable  # type: ignore

        t = PrettyTable(CITY_DATA_HEADER)
        for row in CITY_DATA:
            t.add_row(row)
        t.align["Annual Rainfall"] = "l"
        t.min_width["City name"] = 12
        t.int_format["Area"] = "06"
        t.int_format["Population"] = "08"
        t.float_format["Annual Rainfall"] = "6.1"
        actual = t.get_string()
    except Exception as e:  # pragma: no cover
        details.append(f"formatting compute failed: {e}")

    if expected is not None and actual is not None:
        if actual.strip() == expected.strip():
            details.append("formatting output matches expected")
        else:
            details.append("formatting output mismatch")
            details.append("--- expected ---")
            details.append(expected)
            details.append("--- actual ---")
            details.append(actual)

    # 3) Run pytest suite
    code, out = run([PYTHON, "-m", "pytest", "tests/test_prettytable.py", "-q"])
    details.append(f"pytest exit={code}")
    details.append(out)

    if all(checks.values()) and expected and actual and actual.strip() == expected.strip() and code == 0:
        status = "PASS"

    lines.append(f"STATUS: {status}")
    lines.extend(details)
    log_lines(lines)

    print("\n".join(lines))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
