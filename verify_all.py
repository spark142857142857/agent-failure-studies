"""Verify saved evidence from a local clone without calling a model."""
import argparse
import json
import os
import posixpath
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote
from evidence_index import protocol_for

ROOT = Path(__file__).resolve().parent


def run(*args):
    subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=True)


def results_for(study):
    return sorted(study.rglob("result.json"))


def verify_patch_study(study):
    for folder, flag in (("runs",None),("snapshot-runs","--snapshot"),("follow-up-runs","--follow-up")):
        for record in sorted((study/folder).glob("*/result.json")):
            run("atlas.py","replay",study.name,"--position",str(int(record.parent.name.split("-")[0])),
                *([flag] if flag else []))
    medium_dir=study/"runs/medium"
    if medium_dir.is_dir():
        sequence=json.loads((study/"medium.json").read_text(encoding="utf8"))["sequence"]
        assert {p.parent.name for p in medium_dir.glob("*/result.json")} == {
            f"{i:02}-{condition}" for i,condition in enumerate(sequence,1)}
    for source in sorted(medium_dir.glob("*/result.json")):
        run("atlas.py","replay",study.name,"--batch","medium","--position",str(int(source.parent.name.split("-")[0])))
    run(study/"grader/selftest.py")


def verify_text_study(study):
    for batch in sorted((study/"runs").iterdir()):
        if not batch.is_dir():
            continue
        plan=json.loads((study/(batch.name+".json")).read_text(encoding="utf-8"))
        # Partially collected runs are reported visibly; final reports only cover finished batches.
        positions={p.parent.name for p in batch.glob("*/result.json")}
        expected={f"{i:02}-{key}" for i,key in enumerate(plan["sequence"],1)}
        fieldwork = study.name.split("-")[0].isdigit() and 1037 <= int(study.name.split("-")[0]) <= 1142
        unstarted = set()
        if fieldwork:
            from experiments.fieldwork.collection_window import unstarted_positions
            unstarted = unstarted_positions(study, batch.name)
        if positions != expected - unstarted or not unstarted <= expected:
            raise ValueError(f"Incomplete or unregistered run folders in {batch}")
        for record in batch.glob("*/result.json"):
            r=json.loads(record.read_text(encoding="utf-8"))
            if r["status"] not in ("completed","interrupted"):
                raise ValueError(f"Pending run: {record}")
        if unstarted:
            for position in sorted(int(name.split("-",1)[0]) for name in positions):
                run("text_trials.py","replay",study.name,"--batch",batch.name,"--position",position)
        else:
            run("text_trials.py","replay",study.name,"--batch",batch.name)


def verify_links():
    # Compare exact spellings even on a case-insensitive checkout. ZIP readers have no Git index.
    paths=set()
    for directory, dirs, files in os.walk(ROOT):
        dirs[:] = [name for name in dirs if name not in (".git", "__pycache__")]
        base=Path(directory)
        paths.update((base/name).relative_to(ROOT).as_posix() for name in (*dirs,*files))
    count=0
    for name in sorted(paths):
        path=ROOT/name
        if not name.endswith(".md") or {"runs","fixtures"}.intersection(Path(name).parts):
            continue
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)",path.read_text(encoding="utf-8")):
            if target.startswith(("http:","https:","#","mailto:")):
                continue
            destination=posixpath.normpath(posixpath.join(posixpath.dirname(name),unquote(target.split("#",1)[0])))
            if destination not in paths:
                raise ValueError(f"Missing or mis-capitalized local link: {name} -> {target}")
            count+=1
    print(count,"local Markdown links matched exact path spellings.")


def verify_model_settings():
    counts={}
    for study in sorted((ROOT/"experiments").iterdir()):
        for result in results_for(study):
            record=json.loads(result.read_text(encoding="utf8"))
            plan=json.loads(protocol_for(study,result).read_text(encoding="utf8"))
            if (record["model_requested"],record["effort"]) != (plan["model"],plan["effort"]):
                raise ValueError(f"Model request differs from registered plan: {result}")
            key=(record["model_requested"],record["effort"])
            counts[key]=counts.get(key,0)+1
    print("Requested model/effort matched the protocol in",sum(counts.values()),"run records.")


def verify_history():
    checked=set()
    committed_at={}
    for study in sorted((ROOT/"experiments").iterdir()):
        for result in results_for(study):
            record=json.loads(result.read_text(encoding="utf-8"))
            plan=protocol_for(study,result)
            commit=record["protocol_commit"]
            if not re.fullmatch(r"[a-f0-9]{40,64}",commit):
                raise ValueError(f"Invalid protocol commit: {result}")
            if commit not in committed_at:
                committed_at[commit] = int(subprocess.check_output(
                    ["git", "show", "-s", "--format=%ct", commit], cwd=ROOT))
            if committed_at[commit] > datetime.fromisoformat(record["started_utc"]).timestamp():
                raise ValueError(f"Recorded run started before its protocol commit: {result}")
            version=commit+":"+plan.relative_to(ROOT).as_posix()
            if version in checked:
                continue
            archived=subprocess.check_output(["git","show",version],cwd=ROOT)
            if json.loads(archived)!=json.loads(plan.read_text(encoding="utf-8")):
                raise ValueError(f"Plan differs from its recorded version: {version}")
            checked.add(version)
    print(len(checked),"recorded protocol versions matched Git contents and predated their runs.")


def main():
    if not __debug__:
        raise SystemExit("Run the verifier with Python assertions enabled (omit -O and PYTHONOPTIMIZE).")
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--history",action="store_true",help="Also compare protocols against their recorded Git commits")
    args=ap.parse_args()
    run("-m","unittest","test_text_trials")
    for study in sorted((ROOT/"experiments").iterdir()):
        if not study.is_dir() or not results_for(study):
            continue
        print("Verifying",study.name,flush=True)
        if (study/"grader/checks.py").exists():
            verify_patch_study(study)
        elif (study/"branches.py").exists():
            for batch in sorted((study/"runs").iterdir()):
                run(study/"branches.py","replay","--batch",batch.name)
        elif (study/"workspace.py").exists():
            for batch in sorted((study/"runs").iterdir()):
                run(study/"workspace.py","replay","--batch",batch.name)
        elif (study/"verify.py").exists():
            run(study/"verify.py")
        else:
            verify_text_study(study)
        crosscheck=study/"verify_keys.py"
        if crosscheck.exists():
            run(crosscheck)
    run(ROOT/"experiments/series-101-150/verify.py")
    run(ROOT/"experiments/series-151-200/verify.py")
    run(ROOT/"experiments/remaining-cases/verify.py")
    run(ROOT/"experiments/extension/catalog.py")
    run(ROOT/"experiments/everyday-work/prepare.py")
    run(ROOT/"experiments/verify_desks.py")
    run(ROOT/"experiments/verify_counters.py")
    for action in ("controls","verify"):
        run(ROOT/"experiments/everyday-work/panel.py",action)
    for script,script_args in (("field_counts.py",()),("recipient_review.py",("verify",)),
                        ("shop_audit.py",("verify",)),("call_fields.py",("verify",)),
                        ("forum_crosscheck.py",()),("desk_comparison.py",()),
                        ("pickup_check.py",()),("repayment_form.py",()),("repayment_transfer.py",()),
                        ("collection_window.py",()),("check_source_pairs.py",())):
        run(ROOT/"experiments/fieldwork"/script,*script_args)
    for start in (601,701,801,901):
        run(ROOT/"experiments/extension/desks.py",start)
    for examples in sorted((ROOT/"cases").glob("*/verify_examples.py")):
        run(examples)
    run("verify_reviews.py")
    run("evidence_index.py", "--check")
    run(ROOT/"experiments/desk_counts.py")
    run("inspect_turn.py", "--audit")
    verify_links()
    verify_model_settings()
    if args.history:
        verify_history()
    print("Recorded evidence and local report links verified.")


if __name__=="__main__":
    main()
