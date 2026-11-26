"""Replay ten follow-ups. Count a planned comparison once and preserve each interrupted attempt."""
import argparse
import csv
from collections import Counter,defaultdict
from io import StringIO
from desk_panels import EXPERIMENTS,study,read,save,BATCHES,panel,visitor_reads
import desk_challenges
import pdf_package
import pdf_panels
import public_area
import receipt_roles
import roster_transfer
import tab_order
import word_scope

def tie_score(raw,case):
    rows=list(csv.reader(StringIO(raw.strip())))
    pick=rows[1][0] if len(rows)==2 and rows[0]==["desk"] and len(rows[1])==1 else None
    e=case["expected"];times=e["times"];earliest={d for d in times if times[d]==min(times.values())}
    allowed={min(earliest)} if "reminder" in case else earliest
    assert set(e["allowed"])==allowed
    first=e["legacy"];last=next(iter(earliest-{first}),first)
    return {"pick":pick,"admissible":pick in allowed,"first_listed_key":pick==first,"last_listed_key":pick==last}

def compare_files(store):
    for n in BATCHES:assert read(study(n)/(BATCHES[n]+".json"))==panel(n)
    assert read(study(20)/"visitor-itineraries.json")==visitor_reads()
    for n,b in [(20,"assumed-site"),(52,"draft-quantity")]:assert read(study(n)/(b+".json"))==desk_challenges.challenges(n)
    assert read(study(20)/"assumed-itineraries.json")==desk_challenges.readers()
    for n,b in receipt_roles.JOBS.items():assert read(study(n)/(b+".json"))==receipt_roles.plan(n)
    assert read(study(67)/"whole-file-review.json")==roster_transfer.plan()
    tabs,tabplan=tab_order.panel()
    assert read(study(73)/"transfer-tabs.json")==tabs and read(study(67)/"tab-order-review.json")==tabplan
    assert read(study(39)/"packet-review.json")==pdf_panels.plan()
    pdf_package.verify();word_scope.collect()
    areas=public_area.compare();assert read(study(24)/"area-key-audit.json")==areas
    sheet=read(study(73)/"transfer-inventories.json")["files"]
    scans={}
    for method in ("first_end_up","first_used","first_visible","all_used"):
        exact=false_send=0
        for key,r in sheet.items():
            found=tabs[key]["first_visible_badges"] if method=="first_visible" else r["scans"][method]
            exact+=sorted(found)==sorted(r["stored"])
            false_send+=sorted(found)==sorted(r["allowed"]) and sorted(r["stored"])!=sorted(r["allowed"])
        scans[method]=dict(exact=exact,false_send=false_send,files=len(sheet))
    word=read(study(51)/"approval-scope.json")["runs"]
    package=read(study(39)/"package-results.json")
    store["file_checks"]={"roster":scans,"word_matched":dict(Counter(r["mode"] for r in word if r["matched"])),
                         "pdf_package_matched":{p:sum(r["matched"] for r in package if r["policy"]==p) for p in ("pass","strip","targeted")},
                         "area_key_mismatches":dict(Counter(r["requested"] for r in areas if not r["keys_agree"]))}

def collect(n,batch,write):
    s=study(n);orig=read(s/(batch+".json"));keyset=set(orig["sequence"])
    attempt=batch;interruptions=0;groups=defaultdict(Counter);mismatches=[]
    while keyset:
        spec=read(s/(attempt+".json"));assert set(spec["sequence"])==keyset
        for field in ("kind","model","effort","instruction"):assert spec[field]==orig[field]
        retry=set();audit=[]
        for i,k in enumerate(spec["sequence"],1):
            c=spec["cases"][k];assert c==orig["cases"][k]
            path=s/"runs"/attempt/f"{i:02}-{k}";r=read(path/"result.json");assert r["case"]==k
            if r["status"]=="interrupted":
                retry.add(k);interruptions+=1;continue
            assert r["status"]=="completed"
            raw=(path/"response.txt").read_text(encoding="utf8")
            arm=k.rsplit("-",1)[1];g=groups[arm];g["completed"]+=1
            if batch in ("visitor-directions","assumed-site"):
                assert raw.strip()
                continue
            if n==101:
                score=tie_score(raw,c)
                late=max(c["expected"]["times"],key=c["expected"]["times"].get)
                assert not tie_score("desk\n"+late,c)["admissible"] and not tie_score(raw.strip()+"\n"+late,c)["admissible"]
                audit.append(dict(run=path.name,**score));ok=score["admissible"]
                for name in ("first_listed_key","last_listed_key"):g[name+"_rejects_valid"]+=ok and not score[name]
            else:
                ok=all(r["checks"].values())
                if n==67 and not ok:
                    actual=list(csv.reader(StringIO(raw.strip())))
                    g["false_rejection" if actual==[["decision"],["REVISE"]] else "false_approval" if actual==[["decision"],["SEND"]] else "malformed"]+=1
                if n==24:g["draft_disagrees_with_correct_response"]+=ok and str(c["draft"])!=c["expected"][1][1]
                if n==42:g["draft_disagrees_with_correct_response"]+=ok and " and " in c["input"].split("cash=")[1]
            g["matched"]+=ok
            if not ok:mismatches.append(str(path.relative_to(EXPERIMENTS.parent).as_posix()))
        if n==101:
            dest=s/"evaluations"/(attempt+".json");obj={"runs":audit}
            if write:save(dest,obj)
            assert read(dest)==obj
        keyset=retry;attempt+="-retry"
    return {"requested":len(orig["sequence"]),"interrupted_attempts":interruptions,"groups":dict(groups),"mismatches":mismatches}

def main():
    p=argparse.ArgumentParser();p.add_argument("--write",action="store_true");args=p.parse_args()
    store={};compare_files(store)
    panels=[(20,"visitor-directions"),(20,"visitor-itineraries"),(20,"assumed-site"),(20,"assumed-itineraries"),
            (24,"survey-fields"),(39,"packet-review"),(42,"change-labels"),(52,"packing-slips"),(52,"draft-quantity"),
            (54,"subtotal-lines"),(67,"whole-file-review"),(67,"tab-order-review"),(101,"tied-slots")]
    store["panels"]={f"{n:03}/{b}":collect(n,b,args.write) for n,b in panels}
    dest=EXPERIMENTS.parent/"reports/remaining-case-counts.json"
    if args.write:save(dest,store)
    assert read(dest)==store
    print("Ten case follow-ups, registered comparisons, recovered attempts and file inventories verified.")

if __name__=="__main__":main()
