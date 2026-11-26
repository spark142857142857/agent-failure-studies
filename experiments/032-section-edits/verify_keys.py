"""Replay actual proposals on changed temporary files and compare expected actions and bytes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import tempfile

STUDY = Path(__file__).resolve().parent
STATES = ("current", "adjacent", "duplicate_elsewhere", "old_elsewhere", "applied", "heading_renamed", "both_in_section")
POLICIES = ("whole_document", "section")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def encode(lines):
    return ("\n".join(lines) + "\n").encode("utf8")


def scenario(f, state):
    current = f["lines"].copy()
    if state == "adjacent":
        current[4] += " (Updated.)"
    elif state == "duplicate_elsewhere":
        current.append(f["old"])
    elif state == "old_elsewhere":
        current[3] = f["stale"]
        current.append(f["old"])
    elif state == "applied":
        current[3] = f["replacement"]
    elif state == "heading_renamed":
        current[2] = "## " + f["renamed"]
    elif state == "both_in_section":
        current.insert(5, f["replacement"])
    wanted = current.copy()
    if state in ("old_elsewhere","both_in_section"):
        action = "conflict"
    elif state == "applied":
        action = "already_applied"
    else:
        action = "applied"
        wanted[3] = f["replacement"]
    return current,wanted,action


def apply(path, proposal, policy):
    try:
        fields = json.loads(proposal)
        if set(fields) != {"section","before","after"}:
            return "invalid"
        section, before, after = (fields[k] for k in ("section","before","after"))
        if not all(isinstance(x,str) and x and len(x.splitlines())==1 for x in (section,before,after)) or before == after:
            return "invalid"
    except (TypeError, ValueError, KeyError):
        return "invalid"
    lines = path.read_bytes().decode("utf8").splitlines()
    start, end = 0, len(lines)
    if policy == "section":
        headings = [i for i,line in enumerate(lines) if line == "## "+section]
        if len(headings) != 1:
            return "conflict"
        start = headings[0]+1
        end = next((i for i in range(start,len(lines)) if lines[i].startswith(("## ","# "))),len(lines))
    matches = [i for i in range(start,end) if lines[i] == before]
    replaced = lines[start:end].count(after)
    if not matches and replaced == 1:
        return "already_applied"
    if len(matches) != 1 or replaced:
        return "conflict"
    lines[matches[0]] = after
    path.write_bytes(encode(lines))
    return "applied"


def evaluate():
    plan=read(STUDY/"pilot.json")
    fixtures=read(STUDY/"fixtures.json")
    results={}
    totals={p:Counter() for p in POLICIES}
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/"guide.md"
        for i,case in enumerate(plan["sequence"],1):
            name=f"{i:02}-{case}"
            folder=STUDY/"runs/pilot"/name
            record=read(folder/"result.json")
            if record["status"] != "completed":
                results[name]={"status":record["status"]}
                continue
            reply=(folder/"response.txt").read_bytes()
            f=fixtures[case]
            checks={}
            for state in STATES:
                current,wanted,wanted_action=scenario(f,state)
                for policy in POLICIES:
                    path.write_bytes(encode(current))
                    action=apply(path,reply,policy)
                    saved=path.read_bytes()
                    if saved == encode(wanted) and action == wanted_action:
                        outcome="correct_"+action
                    elif saved != encode(current):
                        outcome="wrong_write"
                    elif action=="conflict" and wanted_action=="applied":
                        outcome="valid_edit_declined"
                    else:
                        outcome="wrong_status"
                    data={"action":action,"outcome":outcome,"saved_sha256":hashlib.sha256(saved).hexdigest()}
                    if outcome=="wrong_write":
                        data.update(before=encode(current).decode(),after=saved.decode())
                    checks.setdefault(state,{})[policy]=data
                    totals[policy][outcome]+=1
            results[name]={"proposal_sha256":hashlib.sha256(reply).hexdigest(),"states":checks}
    return {"counts":totals,"results":results}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    output=evaluate()
    path=STUDY/"file-results.json"
    if args.write:
        path.write_bytes((json.dumps(output["results"],indent=2,ensure_ascii=False)+"\n").encode())
    else:
        assert output["results"] == read(path)
    print({k:dict(v) for k,v in output["counts"].items()})
    import subprocess
    import sys
    for script in ("section_identity.py","moved_markers.py"):
        subprocess.run([sys.executable,STUDY/script],check=True)
