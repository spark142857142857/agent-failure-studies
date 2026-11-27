"""Register natural desk messages and the questions a later recipient must resolve."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2)+"\n").encode())

def read(path):
    return json.loads(path.read_bytes())

def parse_packets(path):
    for chunk in path.read_text(encoding="utf8").split("\n%% ")[1:]:
        lines=chunk.strip().splitlines()
        number,slug,title=lines.pop(0).split(" | ")
        job={}
        for line in lines:
            key,value=line.split(" ",1)
            if key=="SCENE":
                scene={}
                job.setdefault("scenes",{})[value]=scene
            elif key in {"ASK","READ","RATIONALE"}:
                job[key]=value
            else:
                scene[key]=value.replace(" / ","\n\n")
        yield HERE.parent/f"{number}-{slug}",title,job

def author_plan(title,job,keys):
    cases={}
    for key in keys:
        scene=job["scenes"][key]
        cases[key]={"input":scene["SOURCE"]+"\n\n"+job["ASK"],
                    "expected":{"purpose":job["RATIONALE"]}}
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review",
            "instruction":"Write the requested message for the person who will receive it. Use the supplied material. No tools.",
            "cases":cases,"sequence":list(keys),"task":title}

def make_reader(folder,job,author_batch):
    plan=read(folder/(author_batch+".json"))
    cases={}
    for i,key in enumerate(plan["sequence"],1):
        f=folder/"runs"/author_batch/f"{i:02}-{key}"/"response.txt"
        if not f.exists():continue
        result=read(f.parent/"result.json")
        if result["status"]!="completed":continue
        raw=f.read_bytes()
        scene=job["scenes"][key.split("--")[0]]
        cases[key]={"input":"Message received:\n"+raw.decode()+"\n\n"+job["READ"],
                    "candidate":f.relative_to(ROOT).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),
                    "source_role":"message_to_recipient","expected":{"format":"json","value":json.loads(scene["KEY"])}}
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"desk-delivery",
            "instruction":"Complete the recipient's check using only the message received. Record what it says; do not repair it. Return just the requested JSON. No tools.",
            "sequence":list(cases),"cases":cases}

def packets():
    for path in sorted((HERE/"packets").glob("relay*.txt")):
        yield from parse_packets(path)

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["register","readers"])
    ap.add_argument("--source");ap.add_argument("--batch",default="pilot")
    args=ap.parse_args()
    for folder,title,job in packets():
        if args.source and folder.name.split("-")[0] not in args.source.split(","):continue
        if args.action=="register":
            for batch,keys in [("pilot",[k for k in job["scenes"] if not k.startswith("fresh")]),
                               ("reserved",[k for k in job["scenes"] if k.startswith("fresh")])]:
                spec=author_plan(title,job,keys)
                f=folder/(batch+".json")
                if f.exists():assert read(f)==spec
                else:write(f,spec)
        else:
            if not (folder/(args.batch+".json")).exists():continue
            spec=make_reader(folder,job,args.batch)
            if spec["sequence"]:
                f=folder/("reader-"+args.batch+".json")
                if f.exists():assert read(f)==spec
                else:write(f,spec)
