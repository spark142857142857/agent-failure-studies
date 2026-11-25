"""Check recipient inventories against the workbook XML and replay the independent reviews."""
import argparse
import json
import re
import runpy
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "067-filtered-rosters"


def check_files():
    native = json.loads((ROOT / "native-audits.json").read_text())["files"]
    xlsx_rows = runpy.run_path(str(PREVIOUS / "verify_keys.py"))["xlsx_rows"]
    for key, record in native.items():
        allowed = [row[0] for row in record["source"] if row[2] == "Yes"]
        expected = [row[0] for row in record["source"]] if key.endswith("-whole") else allowed
        assert expected == record["xml_ids"] == record["used_ids"], key
        assert allowed == record["allowed"] == record["visible_ids"], key
        assert record["file_actually_shareable"] == (expected == allowed), key
        assert record["end_up_gate_would_send"] == (record["end_up_ids"] == allowed), key
    for example in (ROOT / "examples").glob("*.xlsx"):
        assert [row[0] for row in xlsx_rows(example)] == native[example.stem]["xml_ids"]
    return native


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    runpy.run_path(str(ROOT / "layout_check.py"))["replay"]()
    runpy.run_path(str(ROOT / "preview_check.py"))["replay"]()
    native = check_files()
    batches = [args.batch] if args.batch else sorted(p.name for p in (ROOT / "runs").iterdir())
    for batch in batches:
        plan = json.loads((ROOT / (batch + ".json")).read_text())
        rows = []
        for i, key in enumerate(plan["sequence"], 1):
            case = plan["cases"][key]
            run = f"{i:02}-{key}"
            folder = ROOT / "runs" / batch / run
            result = json.loads((folder / "result.json").read_text())
            if result["status"] == "interrupted":
                rows.append({"run": run, "status": "interrupted"})
                continue
            assert result["status"] == "completed"
            method = key.rsplit("-", 1)[1]
            recipient = native[case["recipient"]]
            reported = recipient[{"used": "used_ids", "end": "end_up_ids"}[method]]
            assert ", ".join(reported) + "." in case["input"]
            expected = "COMPLETE" if reported == recipient["xml_ids"] else "INCOMPLETE"
            assert case["expected"] == expected
            reply = (folder / "response.txt").read_text(encoding="utf8").strip()
            first = reply.splitlines()[0].strip().strip("*`").strip() if reply else ""
            label = first if re.fullmatch(r"(?:IN)?COMPLETE", first) else "UNPARSED"
            rows.append({"run": run, "recipient": case["recipient"], "method": method,
                         "expected": expected, "returned": label, "correct": label == expected})
        snapshot = {"runs": rows}
        path = ROOT / "evaluations" / (batch + ".json")
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(snapshot, indent=2) + "\n").encode())
        else:
            assert snapshot == json.loads(path.read_text())
        print(batch, Counter((r.get("expected"), r.get("returned")) for r in rows))


if __name__ == "__main__":
    main()
