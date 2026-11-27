"""Register same-input and disjoint fixture replications after recipient mismatches."""
from relay import HERE,read,write
def save(p,s):
    if p.exists():assert read(p)==s
    else:write(p,s)
for folder in sorted(HERE.parent.glob("[0-9]*-*")):
    n=int(folder.name.split("-")[0])
    if not 1089<=n<=1130:continue
    source=read(folder/"pilot.json")
    if n>=1093:
        failures=any(v.get("status")!="measured" or v["differences"] for r in read(folder/"evaluations/pilot.json")["runs"] for v in r["tests"].values())
        if not failures:continue
        old={"book1-rep"+str(i):source["cases"]["book1"] for i in (1,2,3)}
        save(folder/"same-book.json",{**source,"cases":old,"sequence":list(old)})
        if n<=1108:
            fresh=read(folder/"held-out.json")
            save(folder/"fresh-books.json",fresh)
    else:
        keys=[read(f)["case"] for f in sorted((folder/"runs/pilot").glob("*/result.json")) if not all(read(f)["checks"].values())]
        if not keys:continue
        same={k+"-rep"+str(i):source["cases"][k] for k in keys for i in (1,2,3)}
        save(folder/"same-sheet.json",{**source,"sequence":list(same),"cases":same})
        for label in ("reserved","reserved-text"):
            save(folder/("fresh-"+label+".json"),read(folder/(label+".json")))
