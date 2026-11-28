"""Register independent reading tasks for original chart pixels and the underlying rows."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from sources import HERE,STUDY

BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form",
      "search_mode":"disabled","only_supplied_material":True}


def plans():
    panels=json.loads((HERE/"source-rows.json").read_bytes())
    for task in ("end-years","shared-year"):
        for arm in ("chart","rows"):
            cases={}
            for key,panel in panels.items():
                rows=panel["rows"]
                names=[next(r[0] for r in rows if r[1]==code) for code in panel["codes"]]
                dates={name:sorted({int(r[2]) for r in rows if r[0]==name}) for name in names}
                packet="Series on the desk: "+", ".join(names)
                path="fixtures/"+key+".png"
                assert hashlib.sha256((STUDY/path).read_bytes()).hexdigest()==panel["image_sha256"]
                if arm=="rows":
                    f=io.StringIO(newline="")
                    csv.writer(f,lineterminator="\n").writerows([panel["header"],*rows])
                    packet+="\n\n"+f.getvalue()
                expected={name:max(dates[name]) for name in names}
                if task=="shared-year":
                    pairs=[(names[0],names[1]),(names[0],names[2]),(names[1],names[2])]
                    expected={a+" / "+b:max(set(dates[a])&set(dates[b]),default=None) for a,b in pairs}
                    packet+="\nRequested pairs (copy these labels):\n"+"\n".join(expected)
                cases[key]={"input":packet,"expected":{"role":"research editor","years":expected}}
                if arm=="chart":
                    cases[key]["images"]={path:panel["image_sha256"]}
            instruction=("For our annual chart register, record the last year actually observed for each named country in the displayed window. "
                        "Supply years.csv with columns series,year. The year belongs to the observation, even if a country label is printed farther to the right." if task=="end-years" else
                        "For a like-for-like comparison, find the most recent year where both countries in each requested pair have an actual observation within the displayed window. "
                        "Use the plotted data points or data rows. Supply years.csv with columns series,year, copying each pair label. Leave the year blank for a pair with no shared observation.")
            yield task+"-"+arm,BASE|{"instruction":instruction,"cases":cases,"sequence":list(cases)*2}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    for batch,spec in plans():
        path=STUDY/(batch+".json")
        if args.write:
            path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==spec
