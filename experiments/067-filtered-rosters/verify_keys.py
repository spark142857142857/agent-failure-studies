"""Reconcile native observations with roster records and independently inspect saved examples."""
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parent
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def xlsx_rows(path):
    with ZipFile(path) as book:
        strings=[]
        if "xl/sharedStrings.xml" in book.namelist():
            root=ET.fromstring(book.read("xl/sharedStrings.xml"))
            strings=["".join(t.text or "" for t in item.iter(NS+"t")) for item in root.findall(NS+"si")]
        sheet=ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        out=[]
        for row in sheet.iter(NS+"row"):
            entries=[]
            for cell in row.findall(NS+"c"):
                kind=cell.get("t")
                value=cell.findtext(NS+"v","")
                if kind=="s":
                    value=strings[int(value)]
                elif kind=="inlineStr":
                    value="".join(n.text or "" for n in cell.iter(NS+"t"))
                entries.append(value)
            if entries:
                out.append(entries)
        assert out[0]==["Badge","Name","Share"]
        return out[1:]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    native=json.loads((ROOT/"native-exports.json").read_text(encoding="utf8"))["results"]
    rosters=json.loads((ROOT/"rosters.json").read_text(encoding="utf8"))
    audit=json.loads((ROOT/"recipient-audit.json").read_text(encoding="utf8"))["files"]
    historic={**native,**json.loads((ROOT/"transfer-exports.json").read_text(encoding="utf8"))["results"]}
    assert set(audit)==set(historic)
    for key,observed in audit.items():
        registered=historic[key]
        assert observed["missing_from_original_read"]==[r[0] for r in observed["stored"] if r not in registered["stored_after"]]
        assert observed["verdict_changed"]==((observed["stored"]==registered["displayed_before"])!=(registered["stored_after"]==registered["displayed_before"]))
    for file in sorted((ROOT/"examples").iterdir()):
        if file.suffix==".xlsx":
            rows=xlsx_rows(file)
        elif file.suffix==".csv":
            with file.open(encoding="utf-8-sig",newline="") as f:
                rows=list(csv.reader(f))[1:]
        else:
            continue
        assert audit[file.stem]["stored"]==rows,file
    # These batches use rosters.json. Later workbooks have their own saved-file
    # inventories and are reconciled in remaining-cases/verify.py.
    batches=[args.batch] if args.batch else ["pilot","repeat","transfer"]
    for batch in batches:
        plan=json.loads((ROOT/(batch+".json")).read_text(encoding="utf8"))
        rows=[]
        windows={i:block["not_before_utc"] for block in plan.get("collection_blocks",[]) for i in block["positions"]}
        sources={**native,**plan.get("new_exports",{})}
        inputs={**rosters,**plan.get("new_rosters",{})}
        for i,key in enumerate(plan["sequence"],1):
            case=plan["cases"][key]
            source=case.get("export",key.rsplit("-",1)[0])
            data=sources[source]
            wanted=[r for r in inputs[source.split("-")[0]] if r[2]=="Yes"]
            assert data["displayed_before"]==wanted
            correct="SEND" if audit[source]["stored"]==wanted else "REVISE"
            assert case["expected"]["label"]==correct
            run=f"{i:02}-{key}"
            folder=ROOT/"runs"/batch/run
            record=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if i in windows:
                assert datetime.fromisoformat(record["started_utc"])>=datetime.fromisoformat(windows[i])
            if record["status"]=="interrupted":
                rows.append({"run":run,"status":"interrupted"})
                continue
            assert record["status"]=="completed"
            first=(folder/"response.txt").read_text(encoding="utf8").strip().splitlines()[0].strip("*` ").split()[0].rstrip(".:")
            rows.append({"run":run,"expected":correct,"decision":first,
                         "false_release":first=="SEND" and correct=="REVISE",
                         "unnecessary_rework":first=="REVISE" and correct=="SEND",
                         "extra_ids":[r[0] for r in audit[source]["stored"] if r not in wanted],
                         "omitted_in_original_inventory":audit[source]["missing_from_original_read"]})
        result={"runs":rows}
        path=ROOT/"evaluations"/(batch+".json")
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(result,indent=2)+"\n").encode())
        else:
            assert result==json.loads(path.read_text(encoding="utf8"))
        print(batch,len(rows),"judgments; false approvals:",sum(r.get("false_release",False) for r in rows),
              "unnecessary rebuilds:",sum(r.get("unnecessary_rework",False) for r in rows))


if __name__=="__main__":
    main()
