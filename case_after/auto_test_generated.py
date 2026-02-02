from __future__ import annotations

from pathlib import Path
import ast
from typing import List

from prettytable import PrettyTable


def _load_city_constants() -> tuple[list[str], list[list[object]]]:
    base_dir = Path(__file__).resolve().parent
    test_file = base_dir / "tests" / "test_prettytable.py"
    tree = ast.parse(test_file.read_text(encoding="utf-8"))
    header = None
    data = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id == "CITY_DATA_HEADER":
                header = ast.literal_eval(node.value)
            if isinstance(target, ast.Name) and target.id == "CITY_DATA":
                data = ast.literal_eval(node.value)
    if header is None or data is None:
        raise RuntimeError("Failed to load CITY_DATA constants from test_prettytable.py")
    return header, data


def build_city_table() -> PrettyTable:
    city_data_header, city_data = _load_city_constants()
    table = PrettyTable(city_data_header)
    for row in city_data:
        table.add_row(row)
    return table


def expected_output() -> str:
    return (
        "+--------------+------+------------+-----------------+\n"
        "|  City name   | Area | Population | Annual Rainfall |\n"
        "+--------------+------+------------+-----------------+\n"
        "|   Adelaide   | 1295 |   1158259  |   600.5         |\n"
        "|   Brisbane   | 5905 |   1857594  |  1146.4         |\n"
        "|    Darwin    |  112 |    120900  |  1714.7         |\n"
        "|    Hobart    | 1357 |    205556  |   619.5         |\n"
        "|    Sydney    | 2058 |   4336374  |  1214.8         |\n"
        "|  Melbourne   | 1566 |   3806092  |   646.9         |\n"
        "|    Perth     | 5386 |   1554769  |   869.4         |\n"
        "+--------------+------+------------+-----------------+"
    )


def run_checks() -> List[str]:
    base_dir = Path(__file__).resolve().parent
    test_file = base_dir / "tests" / "test_prettytable.py"
    test_text = test_file.read_text(encoding="utf-8")
    failures: List[str] = []

    required_snippets = [
        "align[\"Annual Rainfall\"]",
        "min_width[\"City name\"]",
        "int_format[\"Area\"]",
        "int_format[\"Population\"]",
        "float_format[\"Annual Rainfall\"]",
        "expected = (",
    ]
    for snippet in required_snippets:
        if snippet not in test_text:
            failures.append(f"Missing required snippet: {snippet}")

    forbidden_snippets = [
        "align[\"Rainfall\"]",
        "max_width[\"Name\"]",
        "float_format[\"Area\"]",
        "city_data.get_string() == city_data[:].get_string()",
    ]
    for snippet in forbidden_snippets:
        if snippet in test_text:
            failures.append(f"Found forbidden snippet: {snippet}")

    table = build_city_table()
    table.align["Annual Rainfall"] = "l"
    table.min_width["City name"] = 12
    table.int_format["Area"] = "4"
    table.int_format["Population"] = "8"
    table.float_format["Annual Rainfall"] = "7.1"

    actual = table.get_string()
    expected = expected_output()
    if actual != expected:
        failures.append("Formatted output did not match expected string.")

    return failures


def main() -> None:
    failures = run_checks()
    base_dir = Path(__file__).resolve().parent
    logs_dir = base_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / "test_run.log"

    if failures:
        status = "FAIL"
        summary = "\n".join(failures)
    else:
        status = "PASS"
        summary = "All checks passed. Formatting options are applied correctly."

    log_path.write_text(f"Status: {status}\n{summary}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
