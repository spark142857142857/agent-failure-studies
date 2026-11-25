"""Match the bilingual requests to the same source and grade each using its original recipient."""
import argparse
import hashlib
import json
import re
import runpy
import sys
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAPTIONS = runpy.run_path(str(ROOT.parent / "060-player-captions" / "verify_keys.py"))
CODE_STUDY = ROOT.parent / "075-roster-audit-code"
sys.path.insert(0, str(CODE_STUDY))
BOUNDS = runpy.run_path(str(CODE_STUDY / "verify_keys.py"))
sys.path.insert(0, str(ROOT.parents[1]))
from text_trials import evidence


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--native", action="store_true")
    ap.add_argument("--browser", type=Path)
    ap.add_argument("--runtime", type=Path)
    args = ap.parse_args()
    if args.record and not (args.native and args.browser):
        ap.error("Recording requires Excel and a Chromium reader")
    plan = load(ROOT / "pilot.json")
    path = ROOT / "evaluations" / "pilot.json"
    archive = {} if args.record else load(path)
    sources = {}
    rosters = load(ROOT.parent / "067-filtered-rosters" / "recipient-audit.json")["files"]
    source_rosters = load(ROOT.parent / "067-filtered-rosters" / "rosters.json")
    refs = BOUNDS["check_archive"]()
    windows = {pos: (block_idx, w["not_before_utc"]) for block_idx, w in enumerate(plan["collection_blocks"], 1)
               for pos in w["positions"]}
    assert len(windows) == len(plan["sequence"])
    blobs = {CAPTIONS["digest"](v): v for v in CAPTIONS["CONTROLS"].values()}
    exprs = {}
    rows = []
    for i, key in enumerate(plan["sequence"], 1):
        case = plan["cases"][key]
        language, task = case["language"], case["task"]
        source_name = (case["reference_study"], case["reference_batch"])
        if source_name not in sources:
            sources[source_name] = load(ROOT.parent / source_name[0] / (source_name[1] + ".json"))
        original = sources[source_name]
        old_key = case["reference_case"]
        old = original["cases"][old_key]
        assert case["input"] == old["input"] and case["expected"] == old["expected"]
        if language == "en":
            assert evidence(ROOT, plan, key)[0] == evidence(ROOT.parent / source_name[0], original, old_key)[0]
        block, minimum = windows[i]
        name = f"{i:02}-{key}"
        folder = ROOT / "runs" / "pilot" / name
        rec = load(folder / "result.json")
        assert datetime.fromisoformat(rec["started_utc"]) >= datetime.fromisoformat(minimum)
        row = {"run": name, "block": block, "task": task, "language": language, "arm": case["arm"],
               "fixture": case["fixture"], "status": rec["status"]}
        rows.append(row)
        if rec["status"] == "interrupted":
            continue
        assert rec["status"] == "completed"
        text = (folder / "response.txt").read_bytes().decode("utf8")
        if task == "roster":
            first = text.strip().splitlines()[0].strip("*` ").strip()
            decision = first if first in {"SEND", "REVISE"} else "UNPARSED"
            stored = rosters[case["fixture"]]["stored"]
            allowed = [r for r in source_rosters[case["fixture"].split("-")[0]] if r[2] == "Yes"]
            correct = "SEND" if stored == allowed else "REVISE"
            assert not rosters[case["fixture"]]["missing_from_original_read"]
            assert correct == case["expected"]["label"]
            row.update(expected=correct, returned=decision, exact=correct == decision,
                       false_release=decision == "SEND" and correct == "REVISE",
                       unnecessary_rework=decision == "REVISE" and correct == "SEND")
        elif task == "caption":
            match = re.fullmatch(r"\s*```[^\r\n]*\r?\n(.*?)\r?\n```\s*", text, re.S)
            for part, payload in [("raw", text), ("inner", match[1] if match else text)]:
                digest = CAPTIONS["digest"](payload)
                blobs[digest] = payload
                row[part + "_sha256"] = digest
        elif task == "bound":
            code = BOUNDS["expression"](text)
            digest = hashlib.sha256(code.encode()).hexdigest()
            exprs[digest] = code
            row["expression"] = digest
            row["expression_verbatim"] = code == text.strip()
        else:
            raise ValueError(task)
    track_data = CAPTIONS["observe"](blobs, args.browser, args.runtime) if args.browser else archive["tracks"]
    assert set(track_data["tracks"]) == set(blobs)
    assert not track_data["tracks"][CAPTIONS["digest"](CAPTIONS["CONTROLS"]["invalid"])]["loaded"]
    if args.native:
        with tempfile.TemporaryDirectory(prefix="atlas-bilingual-bounds-") as tmp:
            work = Path(tmp)
            BOUNDS["check_archive"](work)
            bounds = BOUNDS["observe"](exprs, refs, {g: work / g for g in refs})
    else:
        bounds = archive["bounds"]
    assert set(bounds["expressions"]) == set(exprs)
    scores = {k: {g: BOUNDS["assess"](v, obs) for g, v in refs.items()} for k, obs in bounds["expressions"].items()}
    for key, row in zip(plan["sequence"], rows):
        if row["status"] == "interrupted":
            continue
        if row["task"] == "caption":
            for part in ["raw", "inner"]:
                track = track_data["tracks"][row[part + "_sha256"]]
                row[part] = CAPTIONS["scores"](track, plan["cases"][key]["expected"])
            row["exact"] = all(row["raw"].values())
        elif row["task"] == "bound":
            scored = scores[row["expression"]]
            row["exact"] = all(v["exact_inventories"] == len(refs[g]) and not v["full_sheet"] for g, v in scored.items())
            row["checks"] = {group: {k: len(v) if isinstance(v, (dict, list)) else v for k, v in findings.items()}
                             for group, findings in scored.items()}
    pairs = {}
    for row in rows:
        key = (row["block"], row["task"], row["fixture"], row["arm"])
        pair = pairs.setdefault(key, {})
        assert row["language"] not in pair
        pair[row["language"]] = row.get("exact")
    assert all(set(pair) == {"en", "ko"} for pair in pairs.values())
    differences = [{"block": k[0], "task": k[1], "fixture": k[2], "arm": k[3], **v}
                   for k, v in sorted(pairs.items()) if v["ko"] != v["en"]]
    result = {"tracks": track_data, "expressions": exprs, "bounds": bounds, "scores": scores,
              "paired_comparisons": len(pairs), "discordant_pairs": differences, "runs": rows}
    if args.record:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode())
    else:
        assert result == archive
    print(len(pairs), "matched pairs;", len(differences), "discordant pairs.")
    print(Counter((r["task"], r["language"], r["arm"], r.get("exact")) for r in rows))


if __name__ == "__main__":
    main()
