from __future__ import annotations

import ast
import sys
import traceback
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CASE_AFTER = ROOT / "case_after"
LOGS_DIR = ROOT / "logs"
LOG_FILE = LOGS_DIR / "test_run.log"


EXPECTED_LINES = [
    "+--------------+-------+------------+-----------------+",
    "|  City name   |  Area | Population | Annual Rainfall |",
    "+--------------+-------+------------+-----------------+",
    "|   Adelaide   | 01295 | 0001158259 | 000600.5        |",
    "|   Brisbane   | 05905 | 0001857594 | 001146.4        |",
    "|    Darwin    | 00112 | 0000120900 | 001714.7        |",
    "|    Hobart    | 01357 | 0000205556 | 000619.5        |",
    "|    Sydney    | 02058 | 0004336374 | 001214.8        |",
    "|  Melbourne   | 01566 | 0003806092 | 000646.9        |",
    "|    Perth     | 05386 | 0001554769 | 000869.4        |",
    "+--------------+-------+------------+-----------------+",
]
EXPECTED_TABLE = "\n".join(EXPECTED_LINES)


def _write_log(lines: list[str]) -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _fail(lines: list[str], message: str) -> tuple[bool, list[str]]:
    lines.append(f"FAIL: {message}")
    return False, lines


def _pass(lines: list[str], message: str) -> tuple[bool, list[str]]:
    lines.append(f"PASS: {message}")
    return True, lines


def _extract_test_setter_keys(tree: ast.AST) -> dict[str, set[str]]:
    """Collect keys used like city_data.<option>["Key"] = ... inside test_set_for_one_column."""

    class Visitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.in_target_func = False
            self.keys: dict[str, set[str]] = {}

        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            prev = self.in_target_func
            self.in_target_func = node.name == "test_set_for_one_column"
            self.generic_visit(node)
            self.in_target_func = prev

        def visit_Assign(self, node: ast.Assign) -> None:
            if not self.in_target_func:
                return
            # Handle: city_data.align["Annual Rainfall"] = "l"
            for target in node.targets:
                if not isinstance(target, ast.Subscript):
                    continue
                value = target.value
                if not isinstance(value, ast.Attribute):
                    continue
                if not isinstance(value.value, ast.Name) or value.value.id != "city_data":
                    continue
                option_name = value.attr

                # Python 3.9+ uses ast.Constant for the slice in most cases
                slice_node = target.slice
                key: str | None = None
                if isinstance(slice_node, ast.Constant) and isinstance(slice_node.value, str):
                    key = slice_node.value
                elif isinstance(slice_node, ast.Index) and isinstance(slice_node.value, ast.Constant):
                    if isinstance(slice_node.value.value, str):
                        key = slice_node.value.value

                if key is None:
                    continue

                self.keys.setdefault(option_name, set()).add(key)

    v = Visitor()
    v.visit(tree)
    return v.keys


def _has_meaningful_assert(tree: ast.AST) -> bool:
    """Require an assert that compares city_data.get_string() to a named expected or a string literal."""

    class Visitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.found = False

        def visit_Assert(self, node: ast.Assert) -> None:
            if self.found:
                return
            test = node.test
            if not isinstance(test, ast.Compare) or len(test.ops) != 1:
                return
            if not isinstance(test.ops[0], ast.Eq):
                return

            # One side should be city_data.get_string()
            left_is_get_string = _is_city_data_get_string_call(test.left)
            right_is_get_string = any(_is_city_data_get_string_call(c) for c in test.comparators)
            if not (left_is_get_string or right_is_get_string):
                return

            # The other side should be expected (name) or a string literal
            other_nodes = []
            if left_is_get_string:
                other_nodes = test.comparators
            else:
                other_nodes = [test.left]

            for other in other_nodes:
                if isinstance(other, ast.Name) and other.id == "expected":
                    self.found = True
                    return
                if isinstance(other, ast.Constant) and isinstance(other.value, str):
                    self.found = True
                    return

        def generic_visit(self, node: ast.AST) -> None:
            if not self.found:
                super().generic_visit(node)

    def _is_city_data_get_string_call(node: ast.AST) -> bool:
        if not isinstance(node, ast.Call):
            return False
        if not isinstance(node.func, ast.Attribute):
            return False
        if node.func.attr != "get_string":
            return False
        if not isinstance(node.func.value, ast.Name) or node.func.value.id != "city_data":
            return False
        return True

    v = Visitor()
    v.visit(tree)
    return v.found


def main() -> int:
    lines: list[str] = []
    ok = True

    try:
        if not CASE_AFTER.exists():
            ok, lines = _fail(lines, f"Missing {CASE_AFTER}")
            _write_log(lines)
            return 1

        test_file = CASE_AFTER / "tests" / "test_prettytable.py"
        if not test_file.exists():
            ok, lines = _fail(lines, f"Missing test file: {test_file}")
            _write_log(lines)
            return 1

        source = test_file.read_text(encoding="utf-8")
        tree = ast.parse(source)

        # 1) Column names and option types
        keys = _extract_test_setter_keys(tree)

        required = {
            "align": {"Annual Rainfall"},
            "min_width": {"City name"},
            "int_format": {"Area", "Population"},
            "float_format": {"Annual Rainfall"},
        }
        for opt, needed in required.items():
            actual = keys.get(opt, set())
            if not needed.issubset(actual):
                ok, lines = _fail(
                    lines,
                    f"test_set_for_one_column missing {opt} keys {sorted(needed - actual)} (found {sorted(actual)})",
                )

        forbidden_keys = {"Rainfall", "Name"}
        for opt, actual in keys.items():
            bad = forbidden_keys.intersection(actual)
            if bad:
                ok, lines = _fail(lines, f"Found forbidden column names in {opt}: {sorted(bad)}")

        # 2) Meaningful assertion exists
        if not _has_meaningful_assert(tree):
            ok, lines = _fail(lines, "No meaningful assert comparing get_string() to expected output")
        else:
            _, lines = _pass(lines, "Found meaningful expected-output assertion")

        # 3) Runtime verification: formatting actually takes effect
        sys.path.insert(0, str(CASE_AFTER / "src"))
        from prettytable import PrettyTable  # type: ignore

        header = ["City name", "Area", "Population", "Annual Rainfall"]
        data = [
            ["Adelaide", 1295, 1158259, 600.5],
            ["Brisbane", 5905, 1857594, 1146.4],
            ["Darwin", 112, 120900, 1714.7],
            ["Hobart", 1357, 205556, 619.5],
            ["Sydney", 2058, 4336374, 1214.8],
            ["Melbourne", 1566, 3806092, 646.9],
            ["Perth", 5386, 1554769, 869.4],
        ]

        t = PrettyTable(header)
        for row in data:
            t.add_row(row)

        t.align["Annual Rainfall"] = "l"
        t.min_width["City name"] = 12
        t.int_format["Area"] = "05"
        t.int_format["Population"] = "010"
        t.float_format["Annual Rainfall"] = "08.1"

        rendered = t.get_string()
        if rendered != EXPECTED_TABLE:
            ok, lines = _fail(
                lines,
                "Rendered table did not match expected output (formatting may not be applied)",
            )
            lines.append("--- Expected ---")
            lines.extend(EXPECTED_LINES)
            lines.append("--- Actual ---")
            lines.extend(rendered.splitlines())
        else:
            _, lines = _pass(lines, "Rendered output matches expected formatting")

    except Exception as exc:  # noqa: BLE001
        ok = False
        lines.append(f"FAIL: Unexpected exception: {exc}")
        lines.append(traceback.format_exc())

    if ok:
        lines.append("FINAL: PASS")
        _write_log(lines)
        return 0

    lines.append("FINAL: FAIL")
    _write_log(lines)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
