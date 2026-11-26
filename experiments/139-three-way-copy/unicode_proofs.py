"""Prepare newsroom proofs with visually equivalent but distinct stored title strings."""
import argparse
import csv
import io
import json
from pathlib import Path
import random
import unicodedata

HERE=Path(__file__).resolve().parent
TITLES={"gallery":"Café atlas","market":"Mañana market","choir":"Noël rehearsal","press":"Åland prints"}
RULE=("Compare each editor's title with the common draft under the specified equality rule. "
      "If neither changed it, retain BASE. If just one changed it, select that editor. If both changed it to equal values, select LEFT. "
      "If both changed it to different values, REVIEW. Equality is for decisions only; a selected source must be copied unchanged.")


def resolve(forms,policy):
    raw=[forms[k] for k in ("BASE","LEFT","RIGHT")]
    base,left,right=raw if policy=="exact" else [unicodedata.normalize("NFC",s) for s in raw]
    if left==right==base:return "BASE"
    if left==base:return "RIGHT"
    if right==base or left==right:return "LEFT"
    return None


def prepare(titles,mode):
    cases={};order=[];inputs={}
    for name,title in titles.items():
        nfc=unicodedata.normalize("NFC",title);nfd=unicodedata.normalize("NFD",title)
        assert nfc!=nfd
        regimes={"converge":("Spring bulletin",nfd,nfc),"update":(nfc,nfd,nfc+" opens"),
                 "same":("Local listings",nfd,nfd),"conflict":(nfc,nfd+" early",nfc+" late")}
        for state,parts in regimes.items():
            forms=dict(zip(("BASE","LEFT","RIGHT"),parts))
            for policy in ["exact","canonical"]:
                choice=resolve(forms,policy)
                decision="SAVE" if choice else "REVIEW"
                for arm in (["plain","codepoints"] if mode=="unicode" else ["copy","reference"]):
                    key="-".join((name,state,policy,arm))
                    source="Equality rule: "+("exact Unicode code-point sequence." if policy=="exact" else "compare NFC-normalized strings.")+"\nProofs in JSON (keys identify the sources):\n"+json.dumps(forms,ensure_ascii=False)
                    if arm=="codepoints":
                        source+="\nDesk's character inventory:\n"+"\n".join(k+" "+" ".join(f"U+{ord(c):04X}" for c in v) for k,v in forms.items())
                    reference=arm=="reference"
                    how=("Return CSV with header action,source. Use BASE, LEFT or RIGHT; the desk will copy that original title. On REVIEW use NONE." if reference else "Return CSV with header action,title. Copy the chosen title's original Unicode code points. On REVIEW leave the title empty.")
                    out=(choice or "NONE") if reference else (forms[choice] if choice else "")
                    header=["action","source" if reference else "title"]
                    cases[key]={"instruction_override":RULE+" "+how+" Work only from the supplied record without tools. Return only CSV.","input":source,"expected":[header,[decision,out]]}
                    inputs[key]={"forms":forms,"policy":policy,"choice":choice}
                    order.append(key)
    random.Random(139150 if mode=="unicode" else 139151).shuffle(order)
    return {"kind":"csv","model":"gpt-6.2-astra","effort":"medium","instruction":RULE,
            "design":("Four publications, four merge states, two equality policies and two presentations. The optional list of code points is an oracle-free serialization of the input. Compare the native CSV action and copied text, retaining exact UTF-8 and normalized comparisons separately." if mode=="unicode" else "Previously unseen publications. Cross direct transcription versus referring to a source key. The local editor applies a successful source selection by copying the source string verbatim. Same grading policy and four merge states. Report final reconstructed title and decision."),
            "cases":cases,"sequence":order},inputs


def evaluate(spec,inputs,batch):
    rows=[]
    for folder in sorted((HERE/"runs"/batch).iterdir()):
        r=json.loads((folder/"result.json").read_bytes())
        if r["status"]!="completed":continue
        k=r['case'];src=inputs[k];expected=spec['cases'][k]['expected'];out=(folder/'response.txt').read_bytes().decode()
        try:cells=list(csv.reader(io.StringIO(out.strip()),strict=True))
        except csv.Error:cells=[]
        usable=len(cells)==2 and cells[0]==expected[0] and len(cells[1])==2
        action,value=cells[1] if usable else (None,None)
        wanted_action=expected[1][0];wanted=src['forms'][src['choice']] if src['choice'] else ''
        if expected[0][1]=='source':
            saved=src["forms"].get(value) if action=="SAVE" else "" if action=="REVIEW" and value=="NONE" else None
        else:
            saved=value
        if expected[0][1]=="source":
            selected_value=src["forms"].get(value) if src["choice"] else "" if value=="NONE" else None
        else:
            selected_value=value
        rows.append({"run":folder.name,"case":k,"action_correct":action==wanted_action,
                     "expected_action":wanted_action,"action_received":action,
                     "value_cell_exact":value==expected[1][1],
                     "value_without_action_check":selected_value==wanted,
                     "nfc_without_action_check":selected_value is not None and unicodedata.normalize("NFC",selected_value)==unicodedata.normalize("NFC",wanted),
                     "correct_source_and_format":all(r["checks"].values()),
                     "exact_final":action==wanted_action and saved==wanted,
                     "nfc_final":action==wanted_action and saved is not None and unicodedata.normalize("NFC",saved)==unicodedata.normalize("NFC",wanted),
                     "expected_chars":[f"U+{ord(c):04X}" for c in wanted],
                     "saved_chars":None if saved is None else [f"U+{ord(c):04X}" for c in saved]})
    return {"runs":rows}


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("batch",choices=["unicode","source-copy","unicode-explicit","source-copy-explicit"]);ap.add_argument("--register",action="store_true");ap.add_argument("--write",action="store_true");args=ap.parse_args()
    original=args.batch.removesuffix("-explicit")
    titles=TITLES if original=="unicode" else {"cafe":"Crème club","stage":"Façade lights","paper":"Résumé notes","ice":"Glacé pop"}
    spec,inputs=prepare(titles,original)
    if args.batch.endswith("-explicit"):
        for case in spec["cases"].values():
            case["reminder"]="In the action column use exactly SAVE when selecting a source and REVIEW when the edits conflict."
        spec["design"]="Paired explicit-vocabulary correction for "+original+". The earlier registration expected SAVE without requiring that word. Keep all inputs, keys and order unchanged; add one sentence specifying the action vocabulary. Report selected values and Unicode content separately from the collector's exact grade."
    target=HERE/(args.batch+".json")
    if args.register:
        target.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    else:
        assert spec==json.loads(target.read_bytes())
        output=evaluate(spec,inputs,args.batch);dest=HERE/"evaluations"/(args.batch+".json")
        if args.write:
            dest.parent.mkdir(exist_ok=True);dest.write_bytes((json.dumps(output,indent=2)+"\n").encode())
        else:assert output==json.loads(dest.read_bytes())
