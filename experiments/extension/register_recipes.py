"""Register 200 distinct WikiSQL requests and independently check native SQL results."""
import argparse
import hashlib
import json
import operator
import re
from collections import defaultdict
from pathlib import Path
from recipes import execute,editions,parse_number
from reference import BASE,dump,slug

REV="cffb423077756d04c1bac5bcd45167c86903fbcb"
INST=('Prepare a saved report for the supplied reader. Return only a JSON object with keys field, aggregate, where. '
      'field is a column ID such as c0. aggregate is one of none, min, max, count, sum, avg. '
      'where is a JSON array of [column ID, operator, literal] filters, joined by AND. Operators are eq, gt, lt. '
      'Use [] for no filters. Text comparisons ignore case. For example, the form of one filter is ["c0","eq","sample"]. '
      'The reader runs the same recipe after new records arrive. Do not use tools.')

def independent(recipe,t,rows):
    ids=lambda c:int(c[1:])
    def match(row,cond):
        c,op,v=cond;k=ids(c);a=row[k]
        if t["types"][k]=="real":v=parse_number(v)
        else:a=str(a).lower();v=str(v).lower()
        return {"eq":operator.eq,"gt":operator.gt,"lt":operator.lt}[op](a,v)
    vals=[r[ids(recipe["field"])] for r in rows if all(match(r,c) for c in recipe["where"])]
    a=recipe["aggregate"]
    if a=="none":return vals
    if a=="count":return [len(vals)]
    if not vals:return [None]
    if a=="max":return [max(vals)]
    if a=="min":return [min(vals)]
    return [sum(vals) if a=="sum" else sum(vals)/len(vals)]

def records(folder):
    eligible=defaultdict(list)
    for split in ("dev","test"):
        tables={t["id"]:t for line in (folder/(split+".tables.jsonl")).read_bytes().splitlines() if (t:=json.loads(line))}
        for idx,line in enumerate((folder/(split+".jsonl")).read_bytes().splitlines()):
            r=json.loads(line);t=tables[r["table_id"]];spec=r["sql"];a=["none","max","min","count","sum","avg"][spec["agg"]]
            title=t.get("page_title","")
            if not title or len(t["rows"])<4 or len(t["rows"])>65 or len(line)>1300:continue
            material=json.dumps(t,ensure_ascii=False)
            if len(material)>7500 or re.search(r'@|murder|attack|armed forces|terror|military|weapon|assassina|warfare|missile|shooting|bomb|firearm|pathogen|suicid|explosiv|rifle|combat|homicide|world war|sexual|ammunition|phone number|email address|patient|chemical synthesis',material+" "+r["question"],re.I):continue
            if a in ("min","max","sum","avg") and t["types"][spec["sel"]]!="real":continue
            if any(not (0<=c[1]<=2) for c in spec["conds"]):continue
            recipe={"field":"c"+str(spec["sel"]),"aggregate":a,
                    "where":[["c"+str(c),["eq","gt","lt"][op],v] for c,op,v in spec["conds"]]}
            try:
                rows=[[parse_number(v) if kind=="real" else str(v) for kind,v in zip(t["types"],row)] for row in t["rows"]]
                table={"header":t["header"],"types":t["types"],"rows":rows}
                answers=[execute(recipe,table,state) for state in editions(table)]
                if not answers[0] or answers[0]==[None] or answers[0]==[0]:continue
                if any(independent(recipe,table,state)!=ans for state,ans in zip(editions(table),answers)):continue
            except (ValueError,TypeError,OverflowError):continue
            key=hashlib.sha256(("atlas-recipe/"+split+"/"+str(idx)).encode()).hexdigest()
            eligible[(a,min(len(spec["conds"]),3))].append((key,split,idx,r,t,recipe,table,answers))
    for group in eligible.values():group.sort(reverse=True,key=lambda v:v[0])
    used=set();chosen=[]
    while len(chosen)<200:
        before=len(chosen)
        for g in sorted(eligible):
            pool=eligible[g]
            while pool:
                item=pool.pop();title=item[4]["page_title"].casefold()
                if title in used:continue
                used.add(title);chosen.append(item);break
            if len(chosen)==200:break
        if len(chosen)==before:raise ValueError("Insufficient distinct articles")
    return chosen

def main():
    ap=argparse.ArgumentParser();ap.add_argument("folder",type=Path);ap.add_argument("--write",action="store_true");args=ap.parse_args()
    for n,(_,split,idx,r,t,recipe,table,answers) in enumerate(records(args.folder),401):
        fields=", ".join(f"c{i} = {h} ({ty})" for i,(h,ty) in enumerate(zip(t["header"],t["types"])))
        text="Report request: "+r["question"]+"\nColumns: "+fields+"\nCurrent table (JSON rows):\n"+"\n".join(json.dumps(row,ensure_ascii=False) for row in table["rows"])
        case={"input":text,"expected":{"table":table,"results":answers,"source_recipe":recipe}}
        spec=dict(model="gpt-6.2-astra",effort="medium",kind="table-recipe",instruction=INST,cases={"desk":case},sequence=["desk"],
                  source_record={"dataset":"WikiSQL","revision":REV,"split":split,"zero_based_line":idx,"question":r["question"],
                                 "table_id":t["id"],"page_title":t["page_title"],"source_sql":r["sql"]},
                  design="One fresh saved-report request per article. Grade only the raw JSON recipe with the restricted reader on two editions. Accept any recipe with both expected outputs. The original selection and the independent Python computation must agree with SQLite before registration.")
        folder=BASE/f"{n:03}-{slug(t['page_title'])}"
        if args.write:folder.mkdir(exist_ok=True);dump(folder/"pilot.json",spec)
        else:assert json.loads((folder/"pilot.json").read_bytes())==spec

if __name__=="__main__":main()
