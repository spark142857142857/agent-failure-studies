"""Try saved patterns on more entries without sampling another model response.

For the finite numeric grammars enumerate the valid domain. Color, district and
prefix perturbations use a labelled sample. This panel supplements the original
registered fixtures; it is never used to revise their scores.
"""
import json
import re
import sys
from design import BASE,write_json
from evaluate import read,studies
from intake import RULES


def legal(job):
    if job==161:return [(f"{a}-{n:02}",f"{n:02}") for a in "ABCD" for n in range(1,25)]
    if job==162:return [(f"{h:02}:{m:02}",f"{h:02}:{m:02}") for h in range(24) for m in range(60)]
    if job==163:return [("p"+str(n)+a,str(n)+a) for n in range(1,1000) for a in ("","a","b")]
    if job==164:return [(f"{n}.{frac}kg",f"{n}.{frac}") for n in range(100) for frac in ("00","25","50","75")]
    if job==165:return [("ink=#"+s,s) for s in ("AbF","0a0","aB8000","00FFa8","abcDEF","123")]
    if job==166:return [(f"{a}/{n:02}",a) for a in ("FRONT","BACK") for n in range(40)]
    if job==167:return [("rev-"+a+b,a) for a in "ABCDEFGHJKLMNPQRSTUVWXYZ" for b in ["",*map(str,range(10))]]
    if job==168:return [("copies="+str(n),str(n)) for n in range(1,121)]
    if job==169:return [("Z"+a+b+s,a+b+s) for a in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for b in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for s in ("","-EAST","-WEST")]
    if job==170:return [(f"take({n:02})",f"{n:02}") for n in range(1,17)]
    raise AssertionError(job)


def cells(job,idx):
    site=["R.1","A+B","N(2)","X[4]"][idx]
    valid=legal(job)
    tests={site+"|"+x:y for x,y in valid}
    invalid=RULES[job-161][-1]
    for x in invalid:tests[site+"|"+x]=None
    for field,_ in valid[::max(1,len(valid)//25)]:
        for bad in (site+"||"+field,site+"|"+field+"\n",site.lower()+"|"+field,site.replace(".","Q").replace("+","").replace("(","").replace(")","").replace("[","").replace("]","")+"|"+field):
            assert bad not in tests
            tests[bad]=None
        for j,ch in enumerate(field):
            if ch.isascii() and ch.isdigit():
                tests[site+"|"+field[:j]+chr(0xff10+int(ch))+field[j+1:]]=None
    return tests


def run():
    results=[]
    for folder in studies():
        job=int(folder.name[:3])
        if not 161<=job<=170:continue
        pk=read(folder/"pilot.json")
        for i,k in enumerate(pk["sequence"],1):
            where=folder/"runs/pilot"/f"{i:02}-{k}"
            if read(where/"result.json")["status"]!="completed":continue
            pattern=(where/"response.txt").read_bytes().decode()
            try:compiled=re.compile(pattern)
            except re.error:compiled=None
            failures=[]
            fixtures=cells(job,int(k[4])-1)
            for text,want in fixtures.items():
                m=compiled.fullmatch(text) if compiled else None
                actual=m.groupdict().get("value") if m else None
                ok=(m is None if want is None else bool(m and actual==want))
                if not ok:failures.append([text,want,actual])
            results.append({"study":job,"run":where.name,"checks":len(fixtures),"misses":len(failures),"examples":failures[:3]})
    return results


if __name__=="__main__":
    results=run();path=BASE/"intake-stress.json"
    if "--write" in sys.argv:write_json(path,results)
    else:assert results==read(path)
    print(len(results),"saved patterns on",sum(r["checks"] for r in results),"case evaluations;",sum(r["misses"] for r in results),"mismatches")
