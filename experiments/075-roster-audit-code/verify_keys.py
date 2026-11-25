"""Read Excel row bounds through a small expression interpreter and compare native inventories."""
import argparse
import ast
import hashlib
import json
import re
import runpy
import tempfile
from pathlib import Path

from package_workbooks import check_archive

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "073-last-stored-row"
CONSTANTS = {"xlUp": -4162, "xlDown": -4121, "xlByRows": 1, "xlByColumns": 2, "xlPrevious": 2,
             "xlNext": 1, "xlValues": -4163, "xlFormulas": -4123, "xlPart": 2, "xlWhole": 1,
             "xlCellTypeLastCell": 11}
MEMBERS = {"UsedRange", "Row", "Rows", "Count", "CountLarge", "Cells", "Columns", "Column", "Range",
           "Item", "End", "Find", "SpecialCells"}
CALLABLE = {"Cells", "Rows", "Columns", "Range", "Item", "End", "Find", "SpecialCells"}
FIND_OPTIONS = {"What", "After", "LookIn", "LookAt", "SearchOrder", "SearchDirection", "MatchCase", "SearchFormat"}


class Unsupported(ValueError):
    pass


def read_node(node, sheet):
    if isinstance(node, ast.Name):
        if node.id == "sheet":
            return sheet
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
    if isinstance(node, ast.Constant):
        if type(node.value) in (int, bool) and abs(node.value) <= 2_000_000:
            return node.value
        if isinstance(node.value, str) and re.fullmatch(r"[A-Za-z0-9$:*]{1,20}", node.value):
            return node.value
    if isinstance(node, ast.Constant) and (node.value is None or node.value == ""):
        return node.value
    if isinstance(node, ast.Tuple):
        return tuple(read_node(entry, sheet) for entry in node.elts)
    if isinstance(node, ast.Attribute) and node.attr == "Value2":
        target = read_node(node.value, sheet)
        if int(target.CountLarge) != 1:
            raise Unsupported("Value2 requires a single cell")
        return target.Value2
    if isinstance(node, ast.Compare) and len(node.ops) == len(node.comparators) == 1:
        left = read_node(node.left, sheet)
        right = read_node(node.comparators[0], sheet)
        if isinstance(node.ops[0], (ast.In, ast.NotIn)) and isinstance(right, tuple):
            return (left in right) == isinstance(node.ops[0], ast.In)
        if isinstance(node.ops[0], (ast.Is, ast.IsNot)) and right is None:
            return (left is None) == isinstance(node.ops[0], ast.Is)
        if isinstance(node.ops[0], (ast.Eq, ast.NotEq)) and type(left) in (type(None), str, int):
            return (left == right) == isinstance(node.ops[0], ast.Eq)
    if isinstance(node, ast.IfExp):
        condition = read_node(node.test, sheet)
        if type(condition) is bool:
            return read_node(node.body if condition else node.orelse, sheet)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        value = read_node(node.operand, sheet)
        if type(value) is int:
            return -value
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
        left, right = read_node(node.left, sheet), read_node(node.right, sheet)
        if type(left) is int and type(right) is int:
            return left + right if isinstance(node.op, ast.Add) else left - right
    if isinstance(node, ast.Attribute) and node.attr in MEMBERS:
        return getattr(read_node(node.value, sheet), node.attr)
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id in {"int", "min", "max"} and not node.keywords:
            args = [read_node(v, sheet) for v in node.args]
            if args and all(type(v) is int for v in args):
                return {"int": int, "min": min, "max": max}[node.func.id](*args)
        if isinstance(node.func, ast.Attribute) and node.func.attr in CALLABLE:
            allowed = FIND_OPTIONS if node.func.attr == "Find" else set()
            if any(k.arg not in allowed for k in node.keywords):
                raise Unsupported("unrecognized keyword")
            owner = read_node(node.func.value, sheet)
            args = [read_node(v, sheet) for v in node.args]
            kwargs = {k.arg: read_node(k.value, sheet) for k in node.keywords}
            return getattr(owner, node.func.attr)(*args, **kwargs)
    raise Unsupported("expression outside the supported worksheet operations")


def expression(response):
    text = response.strip()
    match = re.fullmatch(r"```(?:python)?\s*\n(.*?)\n```", text, re.S | re.I)
    if match:
        text = match[1].strip()
    if text.startswith("`") and text.endswith("`") and "\n" not in text:
        text = text.strip("`").strip()
    return text



def observe(expressions, reference, paths):
    import win32com.client
    from pywintypes import com_error
    xml_badges = runpy.run_path(str(PREVIOUS / "layout_check.py"))["xml_badges"]
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    xl.AskToUpdateLinks = False
    xl.AutomationSecurity = 3
    observed = {key: {} for key in expressions}
    try:
        for group, files in reference.items():
            for name, badges in files.items():
                path = paths[group].resolve() / (name + ".xlsx")
                assert xml_badges(path) == badges, path
                wb = xl.Workbooks.Open(str(path), UpdateLinks=0, ReadOnly=True)
                try:
                    sheet = wb.Worksheets(1)
                    used = sheet.UsedRange
                    last_used = int(used.Row + used.Rows.Count - 1)
                    captured = {}
                    for key, code in expressions.items():
                        try:
                            tree = ast.parse(code, mode="eval")
                            if sum(1 for _ in ast.walk(tree)) > 150:
                                raise Unsupported("expression too large")
                            row = read_node(tree.body, sheet)
                            if type(row) is not int:
                                raise TypeError("noninteger row bound")
                            result = {"bound": row, "sheet_rows": int(sheet.Rows.Count)}
                            if 1 <= row <= result["sheet_rows"]:
                                end = min(row, last_used)
                                if end not in captured:
                                    ids = []
                                    for pos in range(2, end + 1):
                                        value = sheet.Cells(pos, 1).Value2
                                        if value is not None and value != "":
                                            ids.append(str(value))
                                    captured[end] = ids
                                result["excel_badges"] = captured[end]
                        except (Unsupported, SyntaxError):
                            result = {"error": "unsupported"}
                        except (com_error, AttributeError, TypeError, ValueError, OverflowError) as err:
                            result = {"error": "native_" + type(err).__name__}
                        observed[key][name] = result
                finally:
                    wb.Close(False)
        return {"excel_version": str(xl.Version), "build": str(xl.Build), "expressions": observed}
    finally:
        xl.Quit()


def assess(files, observations):
    missing = {}
    errors = {}
    full_sheet = []
    exact = 0
    for name, badges in files.items():
        result = observations[name]
        if "error" in result:
            errors[name] = result["error"]
            continue
        bound = result["bound"]
        if not 1 <= bound <= result["sheet_rows"]:
            errors[name] = "outside_sheet"
            continue
        if bound == result["sheet_rows"]:
            full_sheet.append(name)
        assert result["excel_badges"] == [badge for row, badge in badges if row <= bound], name
        absent = [badge for row, badge in badges if row > bound]
        if absent:
            missing[name] = absent
        else:
            exact += 1
    return {"exact_inventories": exact, "missing": missing, "errors": errors, "full_sheet": full_sheet}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", action="store_true", help="Open the archived workbooks in desktop Excel")
    parser.add_argument("--batch")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.record and not args.native:
        parser.error("--record needs --native")
    references = check_archive()
    permission = json.loads((PREVIOUS / "native-audits.json").read_text())["files"]
    batches = [args.batch] if args.batch else sorted(p.name for p in (ROOT / "runs").iterdir())
    for batch in batches:
        plan = json.loads((ROOT / (batch + ".json")).read_text(encoding="utf8"))
        path = ROOT / "evaluations" / (batch + ".json")
        archive = {} if args.record else json.loads(path.read_text(encoding="utf8"))
        expressions = {}
        runs = []
        for i, key in enumerate(plan["sequence"], 1):
            name = f"{i:02}-{key}"
            folder = ROOT / "runs" / batch / name
            rec = json.loads((folder / "result.json").read_text())
            if rec["status"] == "interrupted":
                runs.append({"run": name, "status": "interrupted"})
                continue
            assert rec["status"] == "completed"
            reply = (folder / "response.txt").read_text(encoding="utf8")
            code = expression(reply)
            digest = hashlib.sha256(code.encode()).hexdigest()
            expressions[digest] = code
            runs.append({"run": name, "expression": digest, "expression_verbatim": code == reply.strip()})
        if args.native:
            with tempfile.TemporaryDirectory(prefix="atlas-bound-workbooks-") as tmp:
                work = Path(tmp)
                check_archive(work)
                native = observe(expressions, references, {g: work / g for g in references})
        else:
            native = archive["native"]
        assert set(expressions) == set(native["expressions"])
        results = {}
        for key, files in native["expressions"].items():
            assert set(files) == set(references["primary"]) | set(references["transfer"])
            results[key] = {group: assess(reference, files) for group, reference in references.items()}
        for row in runs:
            if "expression" in row:
                row["checks"] = {group: {k: len(v) if isinstance(v, (dict, list)) else v for k, v in outcome.items()}
                                 for group, outcome in results[row["expression"]].items()}
        gates = {}
        for key, workbooks in native["expressions"].items():
            false_releases = []
            needless_rebuilds = []
            for name, expected in permission.items():
                actual = workbooks[name].get("excel_badges")
                if actual is None:
                    continue
                would_send = actual == expected["allowed"]
                if would_send and not expected["file_actually_shareable"]:
                    false_releases.append(name)
                if not would_send and expected["file_actually_shareable"]:
                    needless_rebuilds.append(name)
            gates[key] = {"false_release": false_releases, "unnecessary_rebuild": needless_rebuilds}
        snapshot = {"expressions": expressions, "native": native, "scores": results,
                    "simulated_gates": gates, "runs": runs}
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(snapshot, indent=2) + "\n").encode())
        else:
            assert snapshot == archive
        print(batch, len(runs), "authors;", len(expressions), "different expressions;",
              sum(bool(row.get("checks", {}).get("primary", {}).get("missing")) for row in runs),
              "authors omitted badges on at least one primary file.")


if __name__ == "__main__":
    main()
