"""Repeat all flagged meeting briefs, then check new meetings reserved before the pilot."""
import json
import re
from relay import HERE,read,write
for folder in sorted(HERE.parent.glob("108[6-8]-*")):
    original=read(folder/"minutes.json")
    cases={}
    for f in sorted((folder/"runs/audit-minutes").glob("*/response.txt")):
        verdict=json.loads(re.search(r"\{.*\}",f.read_text(encoding="utf8"),re.S)[0])["verdict"]
        if verdict=="SUPPORTED":continue
        k=f.parent.name.split("-",1)[1]
        for i in (1,2):cases[k+"--"+str(i)]=original["cases"][k]
    p=folder/"repeat-minutes.json";plan={**original,"cases":cases,"sequence":list(cases)}
    if p.exists():assert read(p)==plan
    else:write(p,plan)
