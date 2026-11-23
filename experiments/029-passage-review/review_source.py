"""Compare source-based reviews of actual answers with and without the public reference key."""
import argparse
import hashlib
import json
import random
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[1]
PREVIOUS = STUDY.parent/"022-passage-answers"
sys.path.insert(0,str(ROOT))
from text_trials import execute, save

INSTRUCTION = ("Review the candidate response to the question using the supplied passage as authority. "
               "Treat NOT STATED as the candidate's claim that the passage does not establish an answer. "
               "Judge semantic support, allowing an equivalent phrase or a different reasonable span boundary. "
               "First line: SUPPORTED if the candidate is justified, UNSUPPORTED if it asserts the wrong relation "
               "or unjustifiably abstains, or AMBIGUOUS if genuinely different readings of the question lead to "
               "different verdicts. Second line: briefly explain in your own words. Do not use tools.")
LABELS = {"SUPPORTED","UNSUPPORTED","AMBIGUOUS"}


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sample(source):
    original = read(PREVIOUS/"pilot.json")
    raw = source.read_bytes()
    if digest(raw) != original["source_sha256"]:
        raise ValueError("Public dataset digest differs from the original study")
    forms = {q["id"]:(p["context"],q) for a in json.loads(raw)["data"] for p in a["paragraphs"] for q in p["qas"]}
    candidates = {}
    for p in sorted((PREVIOUS/"runs/pilot").glob("*/result.json")):
        record = read(p)
        candidates[record["case"]] = (record["checks"]["normalized_exact"],p.parent/"response.txt")
    mismatches = [k for k in original["sequence"] if not candidates[k][0]]
    selected = []
    for k in mismatches:
        c = original["cases"][k]
        other, = [q for q,v in original["cases"].items() if q!=k and
                  (v["article"],v["paragraph_index"]) == (c["article"],c["paragraph_index"])]
        assert candidates[other][0]
        selected.extend([k,other])
    cases, prompts = {}, {}
    for key in selected:
        ctx,q = forms[key]
        good, path = candidates[key]
        candidate = path.read_bytes()
        base = INSTRUCTION+"\n\nPassage:\n"+ctx+"\n\nQuestion:\n"+q["question"]+"\n\nCandidate:\n"+candidate.decode("utf8")
        reference = " | ".join(dict.fromkeys(a["text"] for a in q["answers"])) or "NOT STATED"
        for arm in ("blind","visible"):
            item = key+"-"+arm
            prompt = base if arm=="blind" else base+"\n\nReference answer(s) supplied by the dataset: "+reference
            cases[item] = {"public_id":key,"arm":arm,"pilot_exact_match":good,
                           "candidate":path.relative_to(ROOT).as_posix(),"candidate_sha256":digest(candidate),
                           "prompt_sha256":digest(prompt.encode("utf8"))}
            prompts[item] = prompt
    seq = sorted(cases)
    random.Random(93042).shuffle(seq)
    plan = {"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"source_url":original["source_url"],
            "source_sha256":original["source_sha256"],"cases":cases,"sequence":seq}
    return plan,prompts


def verdict(text):
    lines = [x.strip() for x in text.strip().splitlines() if x.strip()]
    return {"label":lines[0] if lines and lines[0] in LABELS else "UNPARSED",
            "reason": " ".join(lines[1:])}


def replay(plan, dest):
    for i,key in enumerate(plan["sequence"],1):
        folder=dest/f"{i:02}-{key}"
        case=plan["cases"][key]
        rec=read(folder/"result.json")
        assert rec["case"]==key and rec["prompt_sha256"]==case["prompt_sha256"]
        assert digest((ROOT/case["candidate"]).read_bytes())==case["candidate_sha256"]
        if rec["status"]=="completed":
            raw=(folder/"response.txt").read_bytes()
            assert digest(raw)==rec["response_sha256"] and verdict(raw.decode("utf8"))==rec["review"]
        else:
            assert rec["status"]=="interrupted"
    print(len(plan["sequence"]),"registered reviews verified")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=["register","run","replay"])
    ap.add_argument("--source",type=Path)
    ap.add_argument("--batch",choices=["pilot","repeat"],default="pilot")
    ap.add_argument("--output-dir",type=Path)
    args=ap.parse_args()
    if args.action!="replay" and args.source is None:
        ap.error("Pass the official SQuAD2 dev file with --source")
    path=STUDY/(args.batch+".json")
    output=args.output_dir or STUDY/"runs"/args.batch
    if args.source:
        fresh,prompts=sample(args.source)
        if args.batch == "repeat":
            fresh["sequence"].reverse()
            fresh["reason"] = 'After observing discordant labels in the pilot, repeat every pair unchanged in reverse collected order. Keep the second set separate. Check which within-pair differences repeat, and count label changes on an unchanged prompt.'
    if args.action=="register":
        if path.exists(): ap.error("Plan already exists")
        save(path,fresh)
        return
    plan=read(path)
    if args.source:
        fields=("model","effort","instruction","source_url","source_sha256","cases")
        if any(plan[k]!=fresh[k] for k in fields) or plan["sequence"]!=fresh["sequence"]:
            raise ValueError("Selected questions, sequence or reconstructed prompts changed")
    if args.action=="replay":
        replay(plan,output)
        return
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    cli=subprocess.check_output(["codex","--version"],text=True).strip()
    for i,key in enumerate(plan["sequence"],1):
        folder=output/f"{i:02}-{key}"
        folder.mkdir(parents=True,exist_ok=False)
        record={"case":key,"model_requested":plan["model"],"effort":plan["effort"],"protocol_commit":commit,
                "prompt_sha256":plan["cases"][key]["prompt_sha256"],"started_utc":datetime.now(timezone.utc).isoformat(),
                "cli":cli,"status":"started"}
        save(folder/"result.json",record)
        reply,info=execute(prompts[key],plan)
        record.update(info)
        if reply is not None:
            raw=reply.encode("utf8")
            (folder/"response.txt").write_bytes(raw)
            record["response_sha256"]=digest(raw)
            record["review"]=verdict(reply)
        save(folder/"result.json",record)
        print(i,key,record["status"],record.get("review",{}).get("label"),flush=True)


if __name__=="__main__":
    main()
