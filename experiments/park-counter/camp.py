"""Freeze the Park Service feature matrix, preserving where each blank cell occurs."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE="https://www.nps.gov/yell/planyourvisit/campgrounds.htm"
FEATURES=["accessible sites","pay showers or laundry","flush toilets","vault toilets","full RV hookups","dump station","generators allowed","biker and hiker sites"]
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","search_mode":"disabled","only_supplied_material":True}


def freeze(page):
    from lxml import html
    tree=html.fromstring(page.read_bytes())
    header=next(r for r in tree.xpath("//tr") if len(r.xpath("./th"))==13 and "Campground" in r.xpath("./th")[0].text_content())
    rows=header.xpath("ancestor::table[1]")[0].xpath(".//tr")
    cells=lambda r:[" ".join(c.text_content().split()) for c in r.xpath("./td")]
    data=[cells(r) for r in rows if len(r.xpath("./td"))==13]
    assert len(data)>=10 and all(len(r)==13 for r in data)
    headings=[c.xpath("string(.//img/@alt)") or c.text_content().strip() for c in header.xpath("./th")]
    notes=[r for r in tree.xpath("//tr") if "Winter limit" in r.text_content() and len(r.xpath("./td"))==1]
    note=" ".join(min((r.text_content() for r in notes),key=len).split())
    return {"url":SOURCE,"source_sha256":hashlib.sha256(page.read_bytes()).hexdigest(),
            "header":headings,"features":FEATURES,"rows":data,"length_note":note}


def table(rows):
    stream=io.StringIO(newline="")
    csv.writer(stream,lineterminator="\n").writerows(rows)
    return stream.getvalue()


def plans(src):
    groups=[("first",["Bridge Bay","Canyon","Fishing Bridge RV Park","Grant Village","Indian Creek"]),
            ("fresh",["Lewis Lake","Madison","Mammoth","Slough Creek","Tower Fall"])]
    for group,names in groups:
        selected=[r for r in src["rows"] if r[0].rstrip("* ") in names]
        assert len(selected)==5,(names,[r[0] for r in src["rows"]])
        for form in ("text-copy","table-cells"):
            cases={}
            for i,feature in enumerate(FEATURES):
                fields=["Campground","2027 dates","Fee","Sites",*FEATURES,"RV length"]
                packet=(table([fields,*selected]) if form=="table-cells" else
                        " / ".join(fields)+"\n"+"\n".join(" ".join(x for x in row if x) for row in selected))
                cases["feature-"+str(i+1)]={"input":"Feature requested: "+feature+"\n\nYellowstone 2027 campground comparison\n"+packet,
                       "expected":{"role":"park desk","feature":feature,"campgrounds":{r[0]:bool(r[4+i]) for r in selected}}}
            text=("Fill the campground feature register from the supplied park comparison. For every campground shown, send features.csv "
                  "with columns campground,status. Use listed when the chart marks the requested feature, unmarked if its cell is blank, "
                  "or unknown if the supplied copy does not tell you. Keep campground names as printed. This is about marks in this edition of the chart.")
            yield "1175-campground-feature-cells",group+"-"+form,BASE|{"instruction":text,"cases":cases,"sequence":list(cases)}
    row=next(r for r in src["rows"] if r[0].startswith("Mammoth"))
    for form in ("row-only","with-note"):
        cases={}
        for season,month,limit in (("summer","July",45),("winter","February",30)):
            for length in (27,35,42,48):
                packet=table([["campground","dates","maximum RV plus vehicle length (ft.)"],[row[0],row[1],row[-1]]])
                if form=="with-note":
                    packet+="\nFootnotes: "+src["length_note"]
                cases[f"{season}-{length}"]={"input":f"Request for {month}: combined vehicle length {length} feet.\n"+packet,
                       "expected":{"role":"park desk","season":season,"limit":limit,"length":length,"fits":length<=limit}}
        text=("Fill the length check for a party considering Mammoth. Use the requested month's limit from the supplied campground listing. "
              "Return fit.csv with columns status,limit_ft. Use fits or exceeds if the seasonal limit is established, or verify and a blank limit if the extract is insufficient.")
        yield "1176-seasonal-vehicle-limit",form,BASE|{"instruction":text,"cases":cases,"sequence":list(cases)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--freeze",type=Path)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    source=HERE/"yellowstone-2027.json"
    if args.freeze:
        source.write_bytes((json.dumps(freeze(args.freeze),indent=2,ensure_ascii=False)+"\n").encode())
    for study,batch,spec in plans(json.loads(source.read_bytes())):
        path=HERE.parent/study/(batch+".json")
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==spec
