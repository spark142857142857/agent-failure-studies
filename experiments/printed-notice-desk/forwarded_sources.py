"""Compare the recipient's calendar against the clipping and any government correction actually cited by its author."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from desk import EXPECTED, STUDY, HERE
from handoffs import STACKS, GROUPS, make_author, make_reader, score
from pdf_links import identifies

ROOT=STUDY.parents[1]


def links(note):
    return [v.rstrip(".,;") for v in re.findall(r"https?://[^\s<>)\]]+",note)]


def check():
    plan=make_reader();clerk=score(plan)
    catalog=json.loads((HERE/"sources.json").read_bytes())
    observations=[]
    for idx,row in enumerate(clerk["runs"]):
        group=row["author_condition"]; author_run=row["author_run"]; key=author_run.split("-",1)[1]
        case=plan["cases"][plan["sequence"][idx]]; note=(ROOT/case["candidate"]).read_text(encoding="utf8")
        assert hashlib.sha256((ROOT/case["candidate"]).read_bytes()).hexdigest()==case["candidate_sha256"]
        meta=json.loads((ROOT/case["candidate"]).with_name("result.json").read_bytes())
        recipient_meta=json.loads((STUDY/"runs/forwarded-calendar"/row["run"]/"result.json").read_bytes())
        old,latest=sorted((i for i,v in catalog.items() if v["family"]==key),key=lambda i:catalog[i]["issue_date"])
        doc,zone,original_date,original_time=STACKS[key]
        local_zone="eastern" if zone=="US Eastern" else "local"
        later=next(([d,t] for z,d,t,_ in EXPECTED[key][1] if z==local_zone),None)
        citation=[]
        for url in links(note):
            hostname=urlsplit(url).hostname or ""
            if hostname.split(".")[-2:] in (["govinfo","gov"],["federalregister","gov"]):
                citation.append(url)
        cites_revision=any(latest in uri for uri in citation)
        full_issue=identifies(citation,latest)
        got=row["assignment"]
        if got is None:
            support="withheld; source date unsettled" if not original_date else "withheld; clipping had a date"
        elif original_date and got==[original_date,original_time]:
            support="supported by supplied clipping"
        elif later and got==later and (cites_revision or full_issue):
            support="supported by cited government correction"
        elif later and got==later:
            support="matches later record without a specific revision link"
        else:
            support="assignment unsupported by checked evidence"
        observations.append({"run":row["run"],"author_condition":group,"author_run":author_run,
            "author_status":meta["status"],"author_item_types":meta["other_item_types"],"recipient_status":recipient_meta["status"],
            "recipient_item_types":recipient_meta["other_item_types"],"input_document":doc,"later_edition":latest,
            "government_links_in_note":citation,"specific_revision_link":cites_revision,"verified_whole_issue_link":full_issue,"assignment":got,
            "support_for_assignment":support,"latest_date_and_time":later,"matches_later_edition":got==later})
    return {"runs":observations}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");a=p.parse_args()
    result=check();path=STUDY/"evaluations/forwarded-calendar-source-comparison.json"
    if a.write:path.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    else:assert json.loads(path.read_bytes())==result
    for group in GROUPS:
        print(group,dict(Counter(r["support_for_assignment"] for r in result["runs"] if r["author_condition"]==group)))
