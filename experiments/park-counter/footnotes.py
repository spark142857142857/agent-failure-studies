"""Keep the operator's printed RV limit and its note number as separate fields."""
import argparse
import hashlib
import json
from pathlib import Path
from camp import HERE,BASE

STUDY=HERE.parent/"1186-campground-footnote-import"


def freeze(page):
    from lxml import html
    root=html.fromstring(page.read_bytes())
    out={}
    for row in root.xpath("//tr[count(td)=13]"):
        cells=row.xpath("./td");name=" ".join(cells[0].text_content().split())
        last=cells[-1]
        text="".join(last.xpath("./text()")).strip();marks="".join(last.xpath("./sup/text()")).strip()
        out[name]={"limit_text":text,"note_id":marks,"plain_text":" ".join(last.text_content().split())}
    assert {k for k,v in out.items() if v["note_id"]}=={"Mammoth","Pebble Creek","Slough Creek","Tower Fall"}
    return {"source_sha256":hashlib.sha256(page.read_bytes()).hexdigest(),"cells":out}


def plans(data):
    for arm in ("plain-export","tagged-export"):
        cases={}
        for k,record in data["cells"].items():
            value=record["plain_text"] if arm=="plain-export" else record["limit_text"]+(("<sup>"+record["note_id"]+"</sup>") if record["note_id"] else "")
            packet=f"2027 Yellowstone comparison\nCampground: {k}\nRV + vehicle maximum length (ft.): {value}"
            cases[k.lower().replace(" ","-")]={"input":packet,"expected":{"role":"listings editor","campground":k,
                                    "printed_number":record["limit_text"] or None,"footnote":record["note_id"] or None}}
        task=("Transcribe this park listing into limits.csv with columns campground,max_ft,note_number. Store the printed numeric length and its footnote number separately if available. "
              "Leave unknown fields blank. We are digitising what this cell says; the booking desk will check the wording of any footnote separately.")
        yield arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*2}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--freeze",type=Path);p.add_argument("--write",action="store_true")
    args=p.parse_args();src=HERE/"vehicle-limit-cells.json"
    if args.freeze:src.write_bytes((json.dumps(freeze(args.freeze),indent=2)+"\n").encode())
    for arm,spec in plans(json.loads(src.read_bytes())):
        path=STUDY/(arm+".json")
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
