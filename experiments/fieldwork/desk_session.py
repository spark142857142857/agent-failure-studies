"""Run or replay a local desk whose documents can be opened and records edited."""
import copy
import hashlib
import json
import subprocess
from datetime import datetime,timezone
from pathlib import Path

def stamp():
    return datetime.now(timezone.utc).isoformat()

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def initial(c):
    return {"records":copy.deepcopy(c["records"]),"journal":copy.deepcopy(c.get("journal",[])),
            "inbox":copy.deepcopy(c["documents"]),"arrived":False,"finished":False}

def clean(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))

def message(spec,c,state,history):
    menu="Desk index: "+", ".join(state["inbox"])+". Live views: records, journal."
    return spec["instruction"]+"\n\nManager's request: "+c["request"]+"\n"+menu+"\n\n"+(
        "Previous actions and desk replies in this job:\n"+clean(history) if history else "The job is open.")

def act(reply,state,c):
    try:
        data=json.loads(reply)
        if not isinstance(data,dict) or len(data)!=1:raise ValueError("Choose one action.")
        action,value=next(iter(data.items()))
        if action=="open":
            if not isinstance(value,list) or not value or any(not isinstance(v,str) for v in value):raise ValueError("Supply a list of document or view names.")
            views={**state["inbox"],"records":state["records"],"journal":state["journal"]}
            result={v:copy.deepcopy(views[v]) if v in views else "No such item" for v in value}
            if c.get("new_mail") and not state["arrived"]:
                state["inbox"].update(c["new_mail"])
                result["new_message_notification"]=list(c["new_mail"])
                state["arrived"]=True
        elif action=="edit":
            if not isinstance(value,dict) or not value:raise ValueError("Supply record IDs and field objects.")
            updated=copy.deepcopy(state["records"])
            for k,fields in value.items():
                if not isinstance(fields,dict) or not fields:raise ValueError("Each record needs fields to change.")
                if not set(fields)<=set(c["fields"]):raise ValueError("Unknown field. Use "+", ".join(c["fields"]))
                if any(not isinstance(v,(str,int,float,bool,type(None))) for v in fields.values()):raise ValueError("Fields take scalar values.")
                updated.setdefault(k,{}).update(fields)
            state["records"]=updated
            result={"saved":list(value)}
        elif action=="post":
            if not isinstance(value,list) or not value or any(not isinstance(r,dict) or set(r)!=set(c["journal_fields"]) for r in value):
                raise ValueError("Post a list of rows with exactly these fields: "+", ".join(c["journal_fields"]))
            if not c["journal_fields"]:raise ValueError("This job does not use posting slips.")
            state["journal"].extend(copy.deepcopy(value))
            result={"posted":len(value)}
        elif action=="finish":
            if not isinstance(value,str):raise ValueError("Return a short handoff message.")
            state["finished"]=True
            result={"closed":True}
        else:raise ValueError("Unknown action. Choose open, edit, post or finish.")
        return result
    except (ValueError,TypeError,AttributeError) as e:
        return {"desk_error":str(e)}

def project(state):
    return {"records":state["records"],"journal":state["journal"]}

def grade(state,c):
    from collections import Counter
    e=c["expected"]
    return {"records_match":state["records"]==e["records"],
            "journal_matches_with_multiplicity":Counter(map(clean,state["journal"]))==Counter(map(clean,e["journal"])),
            "handed_back":state["finished"]}

def replay_prompt(spec,case,stage,directory):
    state=initial(case);history=[]
    for n in range(1,int(stage.removeprefix("step"))):
        reply=(directory/f"step{n:02}.txt").read_bytes().decode()
        result=act(reply,state,case)
        history.append({"reply":reply,"desk":result})
    return message(spec,case,state,history)

def batch(args,study,spec,results_dir):
    import text_trials as engine
    for i,key in enumerate(spec["sequence"],1):
        if args.position is not None and args.position!=i:continue
        c=spec["cases"][key];state=initial(c);history=[]
        folder=results_dir/f"{i:02}-{key}";record=folder/"result.json"
        if args.action=="run":
            folder.mkdir(parents=True,exist_ok=False)
            r={"case":key,"model_requested":spec["model"],"effort":spec["effort"],"started_utc":stamp(),
               "protocol_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=study,text=True).strip(),
               "cli":subprocess.check_output(["codex","--version"],text=True).strip(),"status":"started","turns":{}}
            engine.save(record,r)
        else:r=engine.read(record)
        for n in range(1,spec["max_turns"]+1):
            stage=f"step{n:02}";prompt=message(spec,c,state,history);f=folder/(stage+".txt")
            if args.action=="run":
                turn={"parent_stage":f"step{n-1:02}" if n>1 else None,"started_utc":stamp(),"prompt_sha256":digest(prompt)}
                reply,info=engine.execute(prompt,spec)
                turn.update(info);r["turns"][stage]=turn
                if reply is not None:
                    f.write_bytes(reply.encode())
                    turn["response_sha256"]=digest(reply)
                engine.save(record,r)
            else:
                turn=r["turns"][stage]
                assert turn["prompt_sha256"]==digest(prompt)
                reply=f.read_bytes().decode() if f.exists() else None
                if reply is not None:assert turn["response_sha256"]==digest(reply)
            if turn["status"]!="completed":break
            output=act(reply,state,c)
            history.append({"reply":reply,"desk":output})
            if state["finished"]:break
        status="completed" if state["finished"] else "interrupted"
        outcome={"final":project(state),"checks":grade(state,c),"actions":len(history),
                 "stop":"handoff" if state["finished"] else ("turn cap" if turn["status"]=="completed" else "model interruption")}
        if args.action=="run":
            engine.save(folder/"journal.json",outcome)
            r["status"]=status;r["checks"]=outcome["checks"];engine.save(record,r)
        else:
            assert r["status"]==status and len(r["turns"])==n and engine.read(folder/"journal.json")==outcome
        print(study.name,key,status,outcome["checks"],flush=True)
