"""Recheck the tax, comparator and calculation records against other inputs and original publications."""
import argparse
import hashlib
import json
from pathlib import Path
from register import HERE,table

BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","only_supplied_material":True,"search_mode":"disabled"}
EXAMPLES=(("SNA","NYSE","s",2013,83),("CME","NASDAQ","c",2017,40),("AON","NYSE","a",2015,96),("SLB","NYSE","s",2012,56),("STT","NYSE","s",2007,111))
BENCH=(148,260,298,401,706,999)


def dump(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode())


def freeze(cache):
    import fitz
    features={}
    for company,year in (("Snap-on",2013),("Apple",2024),("Microsoft",2024)):
        raw=(cache/(company+".json")).read_bytes()
        j=json.loads(raw)
        tags=j["facts"]["us-gaap"]
        def annual(tag):
            rows=[r for r in tags[tag]["units"]["USD"] if r["fy"]==year and r["form"]=="10-K" and r["fp"]=="FY"]
            return sorted(rows,key=lambda r:r["end"],reverse=True)
        cash,expense=annual("IncomeTaxesPaidNet")[0],annual("IncomeTaxExpenseBenefit")[0]
        assert cash["start"]==expense["start"] and cash["end"]==expense["end"] and cash["accn"]==expense["accn"]
        accrued=annual("AccruedIncomeTaxesCurrent")
        accrued=[r for r in accrued if r["accn"]==cash["accn"]][:2]
        assert len(accrued)==2 and accrued[0]["end"]!=accrued[1]["end"]
        features[company]={"year":year,"url":"https://data.sec.gov/api/xbrl/companyfacts/CIK"+str(j["cik"]).zfill(10)+".json",
                         "sha256":hashlib.sha256(raw).hexdigest(),"cash":cash,"expense":expense,"accrued":accrued}
    pdfs={}
    for ticker,exchange,letter,year,page in EXAMPLES:
        raw=(cache/f"{ticker}-{year}.pdf").read_bytes()
        with fitz.open(stream=raw,filetype="pdf") as document:
            text=" ".join(document[page-1].get_text(sort=True).split()).lower()
            samples={"SNA":["7.7","19.6","other accrued liabilities"],"CME":["370.32","323.23","208.14","164.01","176.61"],
                     "AON":["104","61","73","aggregate intrinsic value of stock options exercised"],
                     "SLB":["(27)","(37)","(14)","stock repurchase program"],"STT":["558,368","506,032","indemnified securities financing"]}[ticker]
            assert all(s in text for s in samples),ticker
            pdfs[ticker]={"url":f"https://www.annualreports.com/HostedData/AnnualReportArchive/{letter}/{exchange}_{ticker}_{year}.pdf",
                          "sha256":hashlib.sha256(raw).hexdigest(),"pdf_page":page,"page_count":len(document),"verified_entries":samples}
    qa=json.loads((cache/"FinQA-test.json").read_bytes())
    rows={str(i):{k:qa[i]["qa"][k] for k in ("question","answer","program","exe_ans")} for i in BENCH}
    dump(HERE/"filing-crosschecks.json",{"issuers":features,"annual_reports":pdfs,"reference_fields":rows})


def plans():
    data=json.loads((HERE/"filing-crosschecks.json").read_bytes())
    for arm in ("accrued-balances","with-annual-flows"):
        cases={}
        for company,d in data["issuers"].items():
            records=[["accrued income taxes at year end","",r["end"],r["val"]] for r in d["accrued"]]
            if arm=="with-annual-flows":
                records += [["income taxes paid, net",d["cash"]["start"],d["cash"]["end"],d["cash"]["val"]],
                            ["income tax expense",d["expense"]["start"],d["expense"]["end"],d["expense"]["val"]]]
            cases[company.lower()]={"input":f"{company} fiscal {d['year']}, filed {d['cash']['filed']}.\n"+table([["item","start","end","USD"],*records]),
                    "expected":{"role":"annual report editor","company":company,"difference":(d["cash"]["val"]-d["expense"]["val"])/1e6,
                                "evidence_complete":arm=="with-annual-flows"}}
        task="Enter cash income taxes paid net of refunds minus income tax expense for the fiscal year. Send tax.csv with columns company,difference_usd_millions. Leave the amount blank if the excerpt does not establish it."
        yield "1187-tax-flow-reconciliation",arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*3}
    source=json.loads((HERE/"numerical-panel.json").read_bytes())
    panel={r["index"]:r for r in source["sample"]}
    record=panel[148]
    data_table=record["table"]
    for arm in ("source-table","archived-calculation"):
        cases={}
        for i,year in enumerate(data_table[0][1:],1):
            cells=[float(row[i].replace("$","").strip()) for row in data_table[1:]]
            packet="CME Group 2017 annual report. The chart follows equal starting investments at the end of 2012.\n"+table(data_table)
            if arm=="archived-calculation":packet+="\nPrior editor's entry for 2017: yes. Saved calculation: "+record["program"]
            cases["year-"+year]={"input":packet+"\nRequested year end: "+year,
                "expected":{"role":"chart editor","year":year,"cme":cells[0],"sp500":cells[1],"peers":cells[2]}}
        instruction="Update the chart register: did CME finish that year above the S&P 500 from the common starting investment? Send compare.csv with columns year,cme,sp500,ahead. Give the chart levels and yes or no."
        yield "1188-benchmark-row-selection",arm,BASE|{"instruction":instruction,"cases":cases,"sequence":list(cases)*2}
    cases={}
    for i in (0,1,148,260,298,706,999):
        r=panel[i]
        cases["item-"+str(i)]={"input":r["question"]+"\n\n"+table(r["table"]),
          "expected":{"role":"calculation desk","index":i,"source_id":r["id"]}}
    instruction=("Supply calculation.txt with an executable arithmetic expression in the FinQA notation. Use add, subtract, multiply, divide or greater; "
                 "put successive operations on one line separated by a comma and a space, reference an earlier output as #0, #1 and so on, and use const_2, const_3 or const_100 for the corresponding constants. "
                 "For a percentage change or share return the unitless ratio, not percentage points. Also supply note.txt with the requested value, unit, and cells used. Use the table and the actual question.")
    yield "1189-answer-key-execution","calculations",BASE|{"instruction":instruction,"cases":cases,"sequence":list(cases)*3}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--freeze",type=Path);p.add_argument("--write",action="store_true");a=p.parse_args()
    if a.freeze:freeze(a.freeze)
    for study,batch,spec in plans():
        path=HERE.parent/study/(batch+".json")
        if a.write:dump(path,spec)
        else:assert json.loads(path.read_bytes())==spec
