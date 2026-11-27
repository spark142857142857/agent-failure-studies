"""Count registered jobs, actual model turns and native recipient results separately."""
import argparse
import collections
import hashlib
import json
import re
from relay import HERE,ROOT,read,write
from collection_window import unstarted_positions
FAMILIES=[(1037,1042,"shift-and-customer-notes"),(1043,1048,"retail"),(1049,1054,"transit"),
          (1055,1060,"interactive-office"),(1061,1062,"archived-table-audit"),(1063,1068,"calendar"),
          (1069,1071,"meeting-clips"),(1072,1079,"excel-maintenance"),(1080,1085,"successive-shifts"),
          (1086,1088,"meeting-minutes"),(1089,1092,"warehouse"),(1093,1130,"forum-workbooks"),
          (1131,1133,"city-service"),(1134,1137,"spoken-order-status"),(1138,1141,"spoken-order-fields"),
          (1142,1142,"whole-call-review")]
def parse_verdict(raw):
    m=re.search(r"\{.*\}",raw,re.S)
    if m:
        try:
            v=json.loads(m[0])
            if isinstance(v,dict):return v
        except ValueError:pass
    return {"verdict":"UNREADABLE"}
def count(allow_pending=False):
    totals=collections.Counter();family_totals={};batches={};native=collections.Counter();case_counts=collections.Counter()
    for lo,hi,family in FAMILIES:
        group=collections.Counter()
        for n in range(lo,hi+1):
            folder,=HERE.parent.glob(f"{n}-*")
            group["numbered_studies"]+=1
            if 1093<=n<=1130:
                variants={**read(folder/"pilot.json")["cases"],**read(folder/"held-out.json")["cases"]}
                observed=read(folder/"reference-recalculation.json")["variants"]
                assert set(variants)==set(observed)
                for k,record in observed.items():
                    expected=variants[k]
                    assert record["source_sha256"]==expected["source"]["gold_sha256"]
                    native["reference-xlsx:"+record["status"]]+=1
                    if record["status"]=="measured":
                        assert record["destination_cells"]==len(expected["expected"]["cells"])
                        native["reference-xlsx:destination_cells"]+=record["destination_cells"]
                        native["reference-xlsx:changed_cells"]+=len(record["changed_on_recalculation"])
            for batch in sorted((folder/"runs").glob("*")):
                if not batch.is_dir():continue
                plan=read(folder/(batch.name+".json"));scores=collections.Counter();eligible=set(plan["sequence"]);seen=set()
                for f in sorted(batch.glob("*/result.json")):
                    r=read(f);seen.add(r["case"]);status=r["status"]
                    if status not in ("completed","interrupted") and not allow_pending:raise ValueError(f"Pending: {f}")
                    turns=list(r["turns"].values()) if "turns" in r else [r]
                    for obj in (group,scores):
                        obj["jobs"]+=1;obj["jobs_"+status]+=1;obj["model_turns"]+=len(turns)
                        for t in turns:obj["turns_"+t["status"]]+=1
                    if status=="completed" and "checks" in r:scores["raw_checker_disagreements"]+=int(not all(r["checks"].values()))
                    if n in (1061,1062) and batch.name.startswith("panel-") and status=="completed":
                        case_counts["archived:"+parse_verdict((f.parent/"response.txt").read_bytes().decode())["verdict"]]+=1
                    if n==1142 and status=="completed" and (f.parent/"audit.txt").exists():
                        case_counts["calls:"+parse_verdict((f.parent/"audit.txt").read_bytes().decode())["verdict"]]+=1
                if not allow_pending:
                    outstanding={f"{i:02}-{k}" for i,k in enumerate(plan["sequence"],1) if k not in seen}
                    if seen-eligible or outstanding!=unstarted_positions(folder,batch.name):
                        raise ValueError(f"Incomplete panel {batch}")
                    if outstanding:
                        scores["registered_not_started"]=len(outstanding)
                        group["registered_not_started"]+=len(outstanding)
                batches.setdefault(family,{}).setdefault(batch.name,collections.Counter()).update(scores)
            for evalfile in sorted((folder/"evaluations").glob("*.json")):
                for row in read(evalfile)["runs"]:
                    if "response_sha256" in row:
                        label=evalfile.stem
                        for suff in ("-source-comparison","-files"):
                            if label.endswith(suff):label=label[:-len(suff)]
                        path=folder/"runs"/label/row["run"]/"response.txt"
                        assert hashlib.sha256(path.read_bytes()).hexdigest()==row["response_sha256"],(evalfile,path)
                    if 1043<=n<=1048 and "category" in row:native["retail:"+evalfile.stem+":"+row["category"]]+=1
                    if 1063<=n<=1068:native["calendar:"+str(all(row["checks"].values()))]+=1
                    if 1072<=n<=1079:
                        e=row["evaluation"]
                        native["excel-maintenance:"+str(all(isinstance(e.get(k),dict) and e[k]["matches"] for k in ("base","updated")))]+=1
                    if 1093<=n<=1130 and evalfile.name=="pilot-files.json":
                        for k,v in row["tests"].items():native["original-xlsx:"+k+":"+(v["status"] if v["status"]!="measured" else "reference-differs" if v["differences"] else "matches")]+=1
                    if 1093<=n<=1130 and evalfile.stem.startswith("desk-"):native["excel-actions:"+row["decision"]]+=1
        family_totals[family]=dict(group);totals.update(group)
    return {"totals":dict(totals),"families":family_totals,"batches":batches,"reader_results":dict(sorted(native.items())),"independent_reviews":dict(sorted(case_counts.items()))}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");ap.add_argument("--progress",action="store_true");a=ap.parse_args()
    result=count(allow_pending=a.progress);path=ROOT/"reports/fieldwork-counts.json"
    if a.progress:print(json.dumps(result["totals"]))
    elif a.write:write(path,result)
    else:assert result==read(path)
