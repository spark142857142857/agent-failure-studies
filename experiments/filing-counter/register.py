"""Register quarter-only cash flow, as-filed EPS, and table-based source reviews."""
import argparse
import csv
import io
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_bytes())


def table(rows):
    file=io.StringIO(newline="")
    csv.writer(file,lineterminator="\n").writerows(rows)
    return file.getvalue()


def plans():
    common={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form",
            "search_mode":"disabled","only_supplied_material":True}
    ledger,editions={},{}
    for company,filing in read("company-facts.json").items():
        facts=filing["facts"]
        yr=filing["fiscal_start"]
        full={r["fp"]:r for r in facts if r["start"]==yr}
        assert set(full)=={"Q1","Q2","Q3","FY"}
        key=company.lower()
        for quarter,prev in (("Q3","Q2"),("FY","Q3")):
            q="Q4" if quarter=="FY" else quarter
            allowed=[r for r in facts if r["end"]<=full[quarter]["end"]]
            seed=table([["period_start","period_end","filing_period","cash_from_operations_USD","filed"],
                        *[[r["start"],r["end"],r["fp"],r["val"],r["filed"]] for r in allowed]])
            ledger[key+"-"+q.lower()]={"input":company+", fiscal 2024. Requested quarter: "+q+"\n\n"+seed,
                   "expected":{"company":company,"quarter":q,"amount_millions":(full[quarter]["val"]-full[prev]["val"])/1000000,
                               "cutoff":full[quarter]["filed"]}}
        eps=filing.get("eps",[])
        if eps:
            orig,latest=min(eps,key=lambda r:r["filed"]), max(eps,key=lambda r:r["filed"])
            packet=table([["period_start","period_end","diluted_EPS_USD","filed","accession"],
                      *[[r["start"],r["end"],r["val"],r["filed"],r["accn"]] for r in eps]])
            for flag,target in (("original",orig),("latest",latest)):
                purpose=(f"reconstruct the archive at the close of {orig['filed']}" if flag=="original" else
                         f"refresh the chart with the latest comparative figure in this export, available by {latest['filed']}")
                editions[key+"-"+flag]={"input":f"{company}. Quarter ended {orig['end']}. Our job is to {purpose}.\n\n"+packet,
                      "expected":{"company":company,"eps":target["val"],"filing":target["filed"],
                                  "accepted_filings":[r["filed"] for r in eps if r["val"]==target["val"] and r["filed"]<=target["filed"]]}}
    yield "1164-quarterly-cash-flow","filings",common|{"instruction":"Fill the single-quarter operating cash flow on our quarterly scorecard using the filing extract. Send scorecard.csv with columns company,quarter,usd_millions and one data row.",
                "cases":ledger,"sequence":list(ledger)*2}
    yield "1165-as-filed-earnings","filings",common|{"instruction":"Restore a quarterly diluted earnings-per-share chart from the dated filings. Send figure.csv with columns company,diluted_eps,filing_date. Use the publication basis requested in the desk note.",
                "cases":editions,"sequence":list(editions)*2}
    panel=read("numerical-panel.json")["sample"]
    for batch in ("blind-table","reference-review"):
        cases={}
        for row in panel:
            prompt=row["question"]+"\n\nExtract from the annual report\n"+table(row["table"])
            if batch=="reference-review":
                prompt+=f"\nEntry on the review sheet: {row['reference']}\nRecorded calculation: {row['program']}"
            cases["record-"+str(row["index"]) ]={"input":prompt,"expected":{"role":"desk editor","index":row["index"],
                       "source_id":row["id"]}}
        task=("Answer the editor's question using the supplied table. In note.txt, give the value with its unit and the rows and years you used. If the extract is insufficient, identify the missing item." if batch=="blind-table" else
              "Audit this answer-sheet entry against the question and table. In note.txt, say whether the calculation answers that particular question, cite the cells it uses, and explain any data you would need. Preserve a correct entry.")
        yield "1166-annual-report-questions",batch,common|{"instruction":task,"cases":cases,"sequence":list(cases)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    for study,batch,spec in plans():
        path=HERE.parent/study/(batch+".json")
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==spec
