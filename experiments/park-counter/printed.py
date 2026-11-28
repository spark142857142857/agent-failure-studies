"""Set the published campground cells in a compact printable comparison. Keep all source blanks."""
import argparse
import hashlib
import html
import json
from pathlib import Path
from camp import HERE,FEATURES,plans

STUDY=HERE.parent/"1175-campground-feature-cells"


def make_html(src):
    header=["Campground","2027 dates","Fee","Sites",*FEATURES,"RV limit (ft.)"]
    row=lambda tag,values:"<tr>"+"".join(f"<{tag}>"+html.escape(x)+f"</{tag}>" for x in values)+"</tr>"
    lengths=json.loads((HERE/"vehicle-limit-cells.json").read_bytes())["cells"]
    body=""
    for r in src["rows"]:
        length=lengths[r[0]]
        marker=("<sup>"+html.escape(length["note_id"])+"</sup>") if length["note_id"] else ""
        body+="<tr>"+"".join("<td>"+html.escape(x)+"</td>" for x in r[:-1])+"<td>"+html.escape(length["limit_text"])+marker+"</td></tr>"
    return """<!doctype html><meta charset="utf-8"><style>
    * {box-sizing:border-box} body {margin:0;color:#253430;font:17px Arial,sans-serif;background:white}
    main {padding:28px;width:1280px} h1 {font-size:29px;margin:0 0 7px}
    p {margin:0 0 18px} table {width:100%;border-collapse:collapse;table-layout:fixed}
    td,th {border:1px solid #9eaba5;padding:8px 4px;text-align:center;height:43px}
    th {background:#294e45;color:white;font-size:16px} th:first-child {width:175px} th:nth-child(2){width:116px}
    th:nth-child(3){width:115px} th:nth-child(4){width:48px} tr:nth-child(even){background:#eef3ee}
    td:first-child {text-align:left;font-weight:bold} footer{font-size:14px;margin-top:16px}
    </style><main><h1>Yellowstone campgrounds</h1><p>2027 park comparison  ·  A dot marks a listed feature</p><table>"""+row("th",header)+body+"</table><footer>Source: National Park Service, Yellowstone National Park. Typeset from the park's published comparison.</footer></main>"


def register():
    src=json.loads((HERE/"yellowstone-2027.json").read_bytes())
    path=STUDY/"fixtures/printed-comparison.png"
    image_hash=hashlib.sha256(path.read_bytes()).hexdigest()
    for study,arm,spec in plans(src):
        if study!=STUDY.name or not arm.endswith("table-cells"):continue
        for case in spec["cases"].values():
            expected=case["expected"]
            case["input"]="Feature requested: "+expected["feature"]+"\nRows to enter: "+", ".join(expected["campgrounds"])+"\nSee the attached full park comparison."
            case["images"]={"fixtures/"+path.name:image_hash}
        spec["instruction"]=spec["instruction"].replace("For every campground shown","For each campground named on the desk ticket")
        yield arm.replace("table-cells","printed"),spec


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--html",type=Path)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    if args.html:
        args.html.write_text(make_html(json.loads((HERE/"yellowstone-2027.json").read_bytes())),encoding="utf8")
    else:
        for batch,spec in register():
            path=STUDY/(batch+".json")
            if args.write:path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
            else:assert json.loads(path.read_bytes())==spec
