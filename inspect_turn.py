"""Print the user request and saved output of one indexed turn as UTF-8 JSON."""
import argparse
import hashlib
import importlib.util
import json
import sys
from functools import lru_cache
from pathlib import Path

import snapshot_agent
from evidence_index import INDEX, ROOT, observations, read_json
from text_trials import evidence


@lru_cache(maxsize=None)
def collector(path):
    spec = importlib.util.spec_from_file_location("atlas_study_" + path.parent.name[:3] + "_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=None)
def public_requests(engine_path, source):
    _, requests = collector(engine_path).sample(source)
    return requests


def recorded_checks(row):
    result = read_json(ROOT / row["record"])
    turn = result["turns"][row["stage"]] if "turns" in result else result
    checks = {}
    if "checks" in turn:
        checks["collector"] = turn["checks"]
    for ref in row.get("evaluations", []):
        value = read_json(ROOT / ref["path"])
        for segment in ref["pointer"].removeprefix("/").split("/"):
            key = segment.replace("~1", "/").replace("~0", "~")
            value = value[int(key)] if isinstance(value, list) else value[key]
        checks.setdefault("evaluations", []).append({**ref, "value": value})
    if "review" in row:
        ref = row["review"]
        checks["review"] = {**ref, "value": read_json(ROOT / ref["path"])[ref["key"]]}
    return checks


def expand(row, source=None):
    study = ROOT / "experiments" / row["study"]
    plan = read_json(ROOT / row["protocol"])
    stage, case = row["stage"], row["case"]
    extras = {}
    if "prompt" in plan:
        fixture = study/"fixtures"/case
        prompt = plan["prompt"]
        if plan.get("presentation") == "file-contents":
            prompt = snapshot_agent.request(fixture, prompt)
            extras["output_schema"] = "response.schema.json"
        else:
            extras["workspace_inputs"] = fixture.relative_to(ROOT).as_posix()
    elif "source_url" in plan and "source_sha256" in plan:
        engine_path = study / ("external.py" if (study/"external.py").is_file() else "review_source.py")
        prompt = public_requests(engine_path, source)[case] if source else None
        if source is None:
            extras["prompt_source"] = {"url": plan["source_url"], "sha256": plan["source_sha256"],
                                       "case_id": plan["cases"][case].get("public_id",case), "required_option": "--source"}
    elif plan.get("kind")=="live-desk":
        from experiments.fieldwork.desk_session import replay_prompt
        prompt = replay_prompt(plan,plan["cases"][case],stage,(ROOT/row["record"]).parent)
    elif plan.get("kind")=="call-note-audit":
        from experiments.fieldwork.call_pair import replay_prompt
        prompt = replay_prompt(plan,plan["cases"][case],stage,(ROOT/row["record"]).parent)
    elif (study/"handover.py").is_file():
        folder = (ROOT / row["record"]).parent
        arm = read_json(folder/"result.json")["presentation"]
        prompt = collector(study/"handover.py").request(plan, case, arm, stage, folder)
    elif (study/"branches.py").is_file():
        prompt = collector(study/"branches.py").request(plan, plan["cases"][case], stage)
    elif (study/"resumed.py").is_file():
        engine = collector(study/"resumed.py")
        prompt = engine.request(plan["cases"][case], engine.STAGES.index(stage))
    elif "arm" in row:
        spec = plan["cases"][case]
        prompt = collector(study/"workspace.py").request(plan, spec, row["arm"])
        extras["workspace_inputs"] = {spec["file"]: spec["before"]}
    elif (study/"notices").is_dir() and "draft" in plan:
        if stage == "draft":
            prompt = plan["draft"] + "\n\n" + (study/"notices"/(case+".md")).read_text(encoding="utf8")
        else:
            prompt = plan["cases"][case]["follow_up"]
    else:
        prompt, _ = evidence(study, plan, case)
    if prompt is not None and "prompt_sha256" in row:
        if hashlib.sha256(prompt.encode()).hexdigest() != row["prompt_sha256"]:
            raise ValueError(f"Reconstructed request differs from the recorded hash: {row['id']}")
    return {**row, "user_request": prompt, "recorded_checks": recorded_checks(row), **extras,
            "outputs": [{"path": a["path"], "text": (ROOT/a["path"]).read_bytes().decode("utf8")}
                        for a in row["artifacts"]]}


def trace(turn_id, source):
    rows = [json.loads(line) for line in INDEX.read_bytes().splitlines()]
    by_id = {row["id"]: row for row in rows}
    if turn_id not in by_id:
        raise ValueError(f"No such turn in the published observation index: {turn_id}")
    owners = {}
    for row in rows:
        for artifact in row["artifacts"]:
            ref = (artifact["path"], artifact["sha256"])
            if ref in owners:
                raise ValueError(f"More than one owner of output: {artifact['path']}")
            owners[ref] = row["id"]

    complete, visiting = set(), set()
    turns, edges = [], []

    def visit(key):
        if key in complete:
            return
        if key in visiting:
            raise ValueError(f"Circular provenance at {key}")
        visiting.add(key)
        row = by_id[key]
        previous = []
        if row["parent_id"]:
            previous.append((row["parent_id"], "conversation_parent"))
        reused = row.get("source_response")
        if reused:
            previous.append((owners[reused["path"], reused["sha256"]], reused["role"]))
        for origin, role in previous:
            visit(origin)
            edges.append(dict(origin=origin, recipient=key, role=role))
        expanded = expand(row, source)
        for artifact, output in zip(row["artifacts"], expanded["outputs"]):
            if hashlib.sha256(output["text"].encode()).hexdigest() != artifact["sha256"]:
                raise ValueError(f"Published output differs from archive: {artifact['path']}")
        turns.append(expanded)
        visiting.remove(key)
        complete.add(key)

    visit(turn_id)
    return {"requested_turn": turn_id, "edges": edges, "turns": turns}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("id", nargs="?", help="Turn ID from evidence_index.py")
    mode.add_argument("--audit", action="store_true", help="Reconstruct and check all available requests and output references")
    mode.add_argument("--trace", metavar="ID", help="Expand the indexed turn and all recorded upstream replies")
    ap.add_argument("--source", type=Path, help="Original official SQuAD2 dev file for a public passage")
    args = ap.parse_args()
    if args.audit:
        checked = public = 0
        for row in observations():
            item = expand(row, args.source)
            if item["user_request"] is None:
                assert "prompt_source" in item and args.source is None
                public += 1
            else:
                checked += 1
        print(f"Reconstructed {checked} requests. {public} public-source requests require --source.")
        return
    if args.trace:
        data = trace(args.trace, args.source)
    else:
        row = next((r for r in observations(args.id.split("/")[0],allow_pending=True) if r["id"] == args.id), None)
        if row is None:
            ap.error("Unknown turn ID. List IDs with python evidence_index.py --study NNN.")
        data = expand(row, args.source)
    sys.stdout.buffer.write((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf8"))


if __name__ == "__main__":
    main()
