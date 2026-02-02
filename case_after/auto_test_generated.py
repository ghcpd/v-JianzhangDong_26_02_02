from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Tuple

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent
LOGS_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOGS_DIR / "test_run.log"
TESTS_DIR = PROJECT_ROOT / "tests"
SRC_DIR = PROJECT_ROOT / "src"

expected_table_output = (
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


def ensure_logs_dir() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def log(message: str) -> None:
    ensure_logs_dir()
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(message.rstrip("\n") + "\n")


def run_pytest() -> Tuple[int, str]:
    """Run pytest in the case_after project and capture output."""
    cmd = [sys.executable, "-m", "pytest", "-q", str(TESTS_DIR)]
    proc = subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)
    output = proc.stdout + proc.stderr
    return proc.returncode, output


def verify_test_file_content() -> Tuple[bool, str]:
    """Verify test_prettytable.py uses correct column names and formatting types."""
    test_file = TESTS_DIR / "test_prettytable.py"
    content = test_file.read_text(encoding="utf-8")
    checks = []

    checks.append(("Annual Rainfall" in content, "Column 'Annual Rainfall' is referenced"))
    checks.append(("City name" in content, "Column 'City name' is referenced"))
    checks.append(("Rainfall" not in content or "Annual Rainfall" in content, "No stray 'Rainfall' without 'Annual'"))
    checks.append(("max_width[\"Name\"]" not in content, "No wrong 'Name' column reference"))
    checks.append(("int_format[\"Area\"]" in content, "int_format applied to Area (int column)"))
    checks.append(("int_format[\"Population\"]" in content, "int_format applied to Population (int column)"))
    checks.append(("float_format[\"Annual Rainfall\"]" in content, "float_format applied to Annual Rainfall (float column)"))
    checks.append(("min_width[\"City name\"]" in content, "min_width applied to City name column"))
    checks.append(("align[\"Annual Rainfall\"]" in content, "Alignment set for Annual Rainfall"))

    passed = all(ok for ok, _ in checks)
    details = "\n".join([f" - {'OK' if ok else 'FAIL'}: {msg}" for ok, msg in checks])
    return passed, details


def verify_formatting_output() -> Tuple[bool, str]:
    """Programmatically reproduce city_data formatting and compare to expected output."""
    sys.path.insert(0, str(SRC_DIR))
    from prettytable import PrettyTable  # type: ignore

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

    table = PrettyTable(CITY_DATA_HEADER)
    for row in CITY_DATA:
        table.add_row(row)

    table.align["Annual Rainfall"] = "l"
    table.align["City name"] = "l"
    table.min_width["City name"] = 12
    table.int_format["Area"] = "6"
    table.int_format["Population"] = "10"
    table.float_format["Annual Rainfall"] = "7.1"

    actual = table.get_string()
    ok = actual == expected_table_output
    detail = "Formatting output matches expected." if ok else (
        "Formatting output mismatch.\nEXPECTED:\n" + expected_table_output + "\nACTUAL:\n" + actual
    )
    return ok, detail


def main() -> int:
    ensure_logs_dir()

    # Step 1: verify test file content
    content_ok, content_details = verify_test_file_content()
    log("[CHECK] test_prettytable.py content")
    log(content_details)

    # Step 2: verify formatting output matches expected
    fmt_ok, fmt_details = verify_formatting_output()
    log("[CHECK] Formatting behavior")
    log(fmt_details)

    # Step 3: run pytest
    rc, out = run_pytest()
    log("[PYTEST OUTPUT]")
    log(out)

    all_ok = content_ok and fmt_ok and rc == 0
    status_line = f"RESULT: {'PASS' if all_ok else 'FAIL'}"
    log(status_line)
    print(status_line)

    if not all_ok:
        if not content_ok:
            print(" - test_prettytable.py content check failed", file=sys.stderr)
        if not fmt_ok:
            print(" - Formatting output check failed", file=sys.stderr)
        if rc != 0:
            print(f" - Pytest failed with exit code {rc}", file=sys.stderr)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
