"""Check source-only readers against note readers; repeat the actual disputed notes."""
import argparse
from relay import HERE,parse_packets,read,write
from rolling import BASE,READER
def save(path,data):
    if path.exists():assert read(path)==data
    else:write(path,data)
for folder,title,job in parse_packets(HERE/"packets/rolling.txt"):
    for cohort in ("primary","reserve"):
        full=folder/(cohort+"-with-thread.json")
        if not full.exists():continue
        spec=read(full);cases={}
        for k,c in spec["cases"].items():
            src=job["scenes"][k]
            msg="조회한 원래 대화 (먼저 온 순서)\n"+"\n\n".join(src[t] for t in "ABC")+"\n\n"+job["ASK"]
            cases[k]={"input":msg,"expected":c["expected"]}
        save(folder/(cohort+"-source-only.json"),{**spec,"cases":cases,"sequence":list(cases)})
    spec=read(folder/"primary-note-only.json");misses=[]
    for f in sorted((folder/"runs/primary-note-only").glob("*/result.json")):
        r=read(f)
        if not all(r["checks"].values()):misses.append(r["case"])
    if misses:
        copies={k+"-repeat"+str(i):spec["cases"][k] for k in misses for i in (1,2,3)}
        save(folder/"repeated-note.json",{**spec,"sequence":list(copies),"cases":copies})
