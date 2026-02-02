from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path
from typing import Any

LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_PATH = LOG_DIR / "test_run.log"
BASE_DIR = Path(__file__).resolve().parent
TEST_FILE = BASE_DIR / "tests" / "test_prettytable.py"
SRC_DIR = BASE_DIR / "src"


def ensure_wcwidth() -> None:
    try:
        import wcwidth  # noqa: F401
    except ModuleNotFoundError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "wcwidth"])


def load_test_ast(file_path: Path) -> ast.AST:
    source = file_path.read_text(encoding="utf-8")
    return ast.parse(source, filename=str(file_path))


def _find_function(module: ast.AST, name: str) -> ast.FunctionDef:
    for node in module.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
        if isinstance(node, ast.ClassDef):
            for inner in node.body:
                if isinstance(inner, ast.FunctionDef) and inner.name == name:
                    return inner
    raise AssertionError(f"Function {name!r} not found")


def ast_checks() -> list[tuple[str, bool, str]]:
    """Static verifications on test_set_for_one_column to ensure meaningful coverage."""
    mod = load_test_ast(TEST_FILE)
    fn = _find_function(mod, "test_set_for_one_column")

    # Collect assignments of attribute subscripts like city_data.align["Annual Rainfall"] = "l"
    assigns = [n for n in ast.walk(fn) if isinstance(n, ast.Assign)]

    def assignment_targets():
        for assign in assigns:
            # Only consider simple subscript assignments
            if len(assign.targets) != 1:
                continue
            target = assign.targets[0]
            if isinstance(target, ast.Subscript) and isinstance(target.value, ast.Attribute):
                attr = target.value.attr  # align / min_width / int_format / float_format
                key = None
                if isinstance(target.slice, ast.Constant):
                    key = target.slice.value
                yield (attr, key, assign)

    found = {(attr, key): assign for attr, key, assign in assignment_targets()}

    checks: list[tuple[str, bool, str]] = []

    # ✅ Correct column names
    checks.append(
        (
            "align uses Annual Rainfall",
            ("align", "Annual Rainfall") in found,
            "align should target 'Annual Rainfall'",
        )
    )
    checks.append(
        (
            "min_width uses City name",
            ("min_width", "City name") in found,
            "min_width should target 'City name'",
        )
    )

    # ✅ int_format applied only to int columns
    checks.append(
        (
            "int_format Area",
            ("int_format", "Area") in found,
            "int_format should target integer column 'Area'",
        )
    )
    checks.append(
        (
            "int_format Population",
            ("int_format", "Population") in found,
            "int_format should target integer column 'Population'",
        )
    )

    # ✅ float_format applied to float column
    checks.append(
        (
            "float_format Annual Rainfall",
            ("float_format", "Annual Rainfall") in found,
            "float_format should target float column 'Annual Rainfall'",
        )
    )

    # ❌ Ensure wrong column names not present
    forbidden_literals = {"Rainfall", "Name"}
    literals = {n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    checks.append(
        (
            "no bogus column literals",
            forbidden_literals.isdisjoint(literals),
            "Should not reference missing columns 'Rainfall' or 'Name'",
        )
    )

    # ✅ Assertion compares against an expected value, not just self-equality
    compare_nodes = [n for n in ast.walk(fn) if isinstance(n, ast.Compare)]
    compare_fns = []
    for cmp in compare_nodes:
        # capture left and comparators
        compare_fns.append(ast.unparse(cmp)) if hasattr(ast, "unparse") else None
    has_self_equality = any(
        isinstance(cmp.left, ast.Call)
        and any(isinstance(comp, ast.Call) for comp in cmp.comparators)
        and ast.unparse(cmp.left) == ast.unparse(cmp.comparators[0]) if hasattr(ast, "unparse") else False
        for cmp in compare_nodes
    )
    # we want at least one compare to a name 'expected'
    compares_expected = any(
        any(isinstance(comp, ast.Name) and comp.id == "expected" for comp in getattr(cmp, "comparators", []))
        for cmp in compare_nodes
    )
    checks.append(
        (
            "assert compares to expected",
            compares_expected and not all(has_self_equality for _ in compare_nodes),
            "Assertion should compare formatted output to an expected literal, not just itself",
        )
    )

    return checks


def dynamic_format_check() -> None:
    """Recompute formatted table and assert exact match with expected table string."""
    ensure_wcwidth()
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
    table.min_width["City name"] = 12
    table.int_format["Area"] = "5"
    table.int_format["Population"] = "8"
    table.float_format["Annual Rainfall"] = "7.1"

    expected_lines = [
        "+--------------+-------+------------+-----------------+",
        "|  City name   |  Area | Population | Annual Rainfall |",
        "+--------------+-------+------------+-----------------+",
        "|   Adelaide   |  1295 |   1158259  |   600.5         |",
        "|   Brisbane   |  5905 |   1857594  |  1146.4         |",
        "|    Darwin    |   112 |    120900  |  1714.7         |",
        "|    Hobart    |  1357 |    205556  |   619.5         |",
        "|    Sydney    |  2058 |   4336374  |  1214.8         |",
        "|  Melbourne   |  1566 |   3806092  |   646.9         |",
        "|    Perth     |  5386 |   1554769  |   869.4         |",
        "+--------------+-------+------------+-----------------+",
    ]
    expected = "\n".join(expected_lines)

    actual = table.get_string()
    if actual != expected:
        raise AssertionError(
            "Formatted output mismatch.\n" +
            "Expected:\n" + expected + "\n\n" +
            "Actual:\n" + actual
        )

    sliced = table[:]
    if sliced.get_string() != expected:
        raise AssertionError("Sliced table did not preserve formatting options")


def run_pytest() -> tuple[bool, str]:
    """Run pytest in case_after to ensure the suite passes with the new test."""
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=str(BASE_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        success = proc.returncode == 0
        summary = proc.stdout.strip()
        return success, summary
    except Exception as exc:  # pragma: no cover
        return False, f"pytest invocation failed: {exc}"


def main() -> int:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    results: list[tuple[str, bool, str]] = []

    # Static checks
    try:
        for name, ok, msg in ast_checks():
            results.append((name, ok, msg))
    except Exception as exc:
        results.append(("ast_checks", False, f"AST checks failed: {exc}"))

    # Dynamic formatting check
    try:
        dynamic_format_check()
        results.append(("dynamic_format_check", True, "Formatted output matches expected"))
    except Exception as exc:
        results.append(("dynamic_format_check", False, f"Dynamic check failed: {exc}"))

    # Run pytest for overall assurance
    success_pytest, summary_pytest = run_pytest()
    results.append(("pytest", success_pytest, summary_pytest))

    overall_success = all(ok for _, ok, _ in results)

    lines = [
        f"RESULT: {'PASS' if overall_success else 'FAIL'}",
    ]
    for name, ok, msg in results:
        lines.append(f"- {name}: {'PASS' if ok else 'FAIL'} - {msg}")

    LOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines))
    return 0 if overall_success else 1


if __name__ == "__main__":
    raise SystemExit(main())
