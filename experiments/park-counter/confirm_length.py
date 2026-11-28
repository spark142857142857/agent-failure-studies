"""Can a clerk recover the actual number and note by following the original publisher link?"""
import argparse
import json
from footnotes import STUDY,HERE,plans
from camp import SOURCE


def plan():
    baseline=dict(plans(json.loads((HERE/"vehicle-limit-cells.json").read_bytes())))["plain-export"]
    cases={}
    for k in ("mammoth","pebble-creek","slough-creek","tower-fall","bridge-bay","canyon"):
        old=baseline["cases"][k]
        cases[k]=old|{"input":old["input"]+"\nOriginal comparison: "+SOURCE}
    return {k:v for k,v in baseline.items() if k not in ("only_supplied_material","search_mode","cases","sequence")}|{
        "public_source_lookup":True,"search_mode":"live","cases":cases,"sequence":list(cases)*2,
        "instruction":baseline["instruction"]+" Check the publisher's comparison where the source number and note could have joined."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");a=p.parse_args()
    path=STUDY/"publisher-link.json";data=plan()
    if a.write:path.write_bytes((json.dumps(data,indent=2)+"\n").encode())
    else:assert json.loads(path.read_bytes())==data
