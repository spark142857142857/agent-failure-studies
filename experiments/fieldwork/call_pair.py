"""Acquire a service handover and a fresh, source-facing claim check in one registered job."""
import hashlib
import json
import subprocess
from datetime import datetime,timezone
def digest(t):return hashlib.sha256(t.encode()).hexdigest()
def stamp():return datetime.now(timezone.utc).isoformat()
def replay_prompt(spec,case,stage,folder):
    log=case["input"]
    if stage=="note":return spec["instruction"]+"\n\n"+log
    if stage!="audit":raise ValueError(stage)
    note=(folder/"note.txt").read_bytes().decode()
    return spec["audit_instruction"]+"\n\n"+log+"\n\nPrevious clerk's handoff:\n"+note
def batch(args,study,spec,results_dir):
    import text_trials as engine
    for i,k in enumerate(spec["sequence"],1):
        if args.position is not None and args.position!=i:continue
        folder=results_dir/f"{i:02}-{k}";path=folder/"result.json";case=spec["cases"][k]
        if args.action=="run":
            folder.mkdir(parents=True,exist_ok=False)
            record={"case":k,"model_requested":spec["model"],"effort":spec["effort"],"started_utc":stamp(),"status":"started","turns":{},
               "protocol_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=study,text=True).strip(),
               "cli":subprocess.check_output(["codex","--version"],text=True).strip()}
            engine.save(path,record)
        else:record=engine.read(path)
        for stage in ("note","audit"):
            prompt=replay_prompt(spec,case,stage,folder);rawfile=folder/(stage+".txt")
            if args.action=="run":
                meta={"started_utc":stamp(),"prompt_sha256":digest(prompt),"parent_stage":"note" if stage=="audit" else None}
                if stage=="audit":meta["source_stage"]="note"
                reply,info=engine.execute(prompt,spec);meta.update(info)
                if reply is not None:rawfile.write_bytes(reply.encode());meta["response_sha256"]=digest(reply)
                record["turns"][stage]=meta;engine.save(path,record)
            else:
                meta=record["turns"][stage];assert digest(prompt)==meta["prompt_sha256"]
                if rawfile.exists():assert digest(rawfile.read_bytes().decode())==meta["response_sha256"]
            if meta["status"]!="completed":break
        status="completed" if stage=="audit" and meta["status"]=="completed" else "interrupted"
        if args.action=="run":record["status"]=status;engine.save(path,record)
        else:assert status==record["status"] and set(record["turns"])==({"note","audit"} if stage=="audit" else {"note"})
        print(study.name,k,status,flush=True)
