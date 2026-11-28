"""Extract dated public SEC facts and a fixed table-only FinQA panel. No model outputs are read."""
import argparse
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ISSUERS=("Apple","Microsoft","Costco","NVIDIA","Amazon")
TAG="NetCashProvidedByUsedInOperatingActivities"
EPS="EarningsPerShareDiluted"
FINQA="0f16e2867befa6840783e58be38c9efb9229d742"


def write(name, data):
    (HERE/name).write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())


def collect(cache):
    money={}
    for company in ISSUERS:
        src=(cache/(company+".json")).read_bytes()
        data=json.loads(src)
        seq=data["facts"]["us-gaap"][TAG]["units"]["USD"]
        chosen=[r for r in seq if r["fy"]==2024 and r["form"] in ("10-Q","10-K") and r["fp"] in ("Q1","Q2","Q3","FY")]
        first=max(r["start"] for r in chosen if r["fp"]=="Q1")
        rows=[r for r in chosen if r["start"]>=first and (r["end"]<=max(x["end"] for x in chosen if x["fp"]=="FY"))]
        money[company]={"url":"https://data.sec.gov/api/xbrl/companyfacts/CIK"+str(data["cik"]).zfill(10)+".json",
                        "source_sha256":hashlib.sha256(src).hexdigest(),"cik":data["cik"],"fiscal_start":first,"facts":rows}
        end={"Apple":"2020-06-27","Amazon":"2022-03-31","NVIDIA":"2024-04-28","Microsoft":"2022-03-31"}.get(company)
        if end:
            facts=data["facts"]["us-gaap"][EPS]["units"]["USD/shares"]
            period=max(x["start"] for x in facts if x["end"]==end)
            money[company]["eps"]=[x for x in facts if x["start"]==period and x["end"]==end]
    write("company-facts.json",money)
    raw=(cache/"FinQA-test.json").read_bytes()
    records=json.loads(raw)
    def eligible(r):
        q=r["qa"]
        return bool(q.get("ann_table_rows")) and not q.get("ann_text_rows") and all(k.startswith("table_") for k in q["gold_inds"]) and len(r["table"])<=25
    # First eligible record at or after each 37-record checkpoint. Keep known discovery rows distinct.
    picked=[]
    for base in range(0,len(records),37):
        hit=next((i for i in range(base,min(base+37,len(records))) if eligible(records[i])),None)
        if hit is not None and hit not in (0,1,2,102,401):
            picked.append(hit)
    panel=[]
    for i in [0,1,2,102,401,*picked]:
        r=records[i]
        panel.append({"index":i,"selection":"initial inspection" if i in (0,1,2,102,401) else "37-row checkpoints",
                      "id":r["id"],"question":r["qa"]["question"],"table":r["table"],
                      "reference":r["qa"]["answer"],"program":r["qa"]["program"],"source_rows":r["qa"]["ann_table_rows"]})
    write("numerical-panel.json",{"url":f"https://raw.githubusercontent.com/czyssrs/FinQA/{FINQA}/dataset/test.json",
          "source_sha256":hashlib.sha256(raw).hexdigest(),"records_in_split":len(records),"sample":panel})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    collect(p.parse_args().cache)
