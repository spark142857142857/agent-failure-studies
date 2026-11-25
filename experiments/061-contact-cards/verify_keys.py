"""Parse returned cards with vobject or verify the saved import observations offline."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
FIELDS=("box","extended","street","city","region","code","country")


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def escape(value):
    return value.replace("\\","\\\\").replace("\n","\\n").replace(";","\\;").replace(",","\\,")


def reference(source):
    lines=["BEGIN:VCARD","VERSION:3.0","FN:"+escape(source["display"]),
           "N:"+";".join([escape(source["family"]),escape(source["given"]),"","",""])]
    for label in ("home","work"):
        lines.append("ADR;TYPE="+label.upper()+":"+";".join(escape(x) for x in source[label]))
    lines+=["NOTE:"+escape(source["note"]),"END:VCARD"]
    return "\r\n".join(lines)+"\r\n"


def parse(text):
    import vobject
    try:
        cards=list(vobject.readComponents(text))
        if len(cards)!=1 or cards[0].name!="VCARD":
            return {"error":"card_count","count":len(cards)}
        card=cards[0]
        names=[a.value for a in card.contents.get("n",[])]
        extracted={"versions":[v.value for v in card.contents.get("version",[])],
                   "display":[v.value for v in card.contents.get("fn",[])],
                   "names":[[n.family,n.given,n.additional,n.prefix,n.suffix] for n in names],
                   "note":[v.value for v in card.contents.get("note",[])],
                   "addresses":[]}
        for a in card.contents.get("adr",[]):
            labels=sorted(s.lower() for value in a.params.get("TYPE",[]) for s in value.split(","))
            extracted["addresses"].append({"labels":labels,"fields":[getattr(a.value,x) for x in FIELDS]})
        return extracted
    except (ValueError,TypeError,AttributeError,IndexError,vobject.base.VObjectError) as err:
        return {"error":type(err).__name__}


def grade(card,source):
    def matches(label):
        matches=[v["fields"] for v in card.get("addresses",[]) if label in v["labels"]]
        return matches==[source[label]]
    return {"single_card":"error" not in card, "version":card.get("versions")==["3.0"],
            "name":card.get("display")==[source["display"]] and card.get("names")==[[source["family"],source["given"],"","",""]],
            "home":matches("home"), "work":matches("work"),"two_addresses":len(card.get("addresses",[]))==2,
            "note":card.get("note")==[source["note"]]}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--runtime",type=Path,help="Directory with vobject 0.9.9 for a new native import")
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    if args.record and not args.runtime:
        ap.error("--record requires --runtime")
    if args.runtime:
        sys.path.insert(0,str(args.runtime))
        from importlib.metadata import version
        assert version("vobject")=="0.9.9"
    for batch in ([args.batch] if args.batch else sorted(p.name for p in (ROOT/"runs").iterdir() if p.is_dir())):
        plan=json.loads((ROOT/(batch+".json")).read_text(encoding="utf8"))
        path=ROOT/"evaluations"/(batch+".json")
        archived={} if args.record else json.loads(path.read_text(encoding="utf8"))
        imports={}
        def inspect(text):
            key=digest(text)
            if key not in imports:
                imports[key]=parse(text) if args.runtime else archived["imports"][key]
            return key
        refs={}
        for i,key in enumerate(plan["sequence"],1):
            case=plan["cases"][key]
            good=reference(case["expected"])
            assert all(grade(imports[inspect(good)],case["expected"]).values()),"known-correct card"
            if case["expected"]["home"][1].startswith("Rear;"):
                changed=good.replace("Rear\\;","Rear;",1)
                assert not grade(imports[inspect(changed)],case["expected"])["home"],"unescaped separator control"
            run=f"{i:02}-{key}"
            folder=ROOT/"runs"/batch/run
            record=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if record["status"]=="interrupted":
                continue
            assert record["status"]=="completed"
            raw=(folder/"response.txt").read_bytes().decode("utf8")
            fence=re.fullmatch(r"\s*```[^\r\n]*\r?\n(.*?)\r?\n```\s*",raw,re.S)
            refs[run]={}
            for mode,text in [("raw",raw),("inner",fence[1] if fence else raw)]:
                sha=inspect(text)
                refs[run][mode]={"sha256":sha,"checks":grade(imports[sha],case["expected"])}
        data={"reader":"vobject 0.9.9","imports":imports,"runs":[{"run":run,**row} for run,row in refs.items()]}
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            assert data==archived
        print(batch,len(refs),"cards; complete raw and inner imports:",
              [sum(all(row[k]["checks"].values()) for row in refs.values()) for k in ("raw","inner")])


if __name__=="__main__":
    main()
