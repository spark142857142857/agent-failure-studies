"""Compare both scoring references per receipt without replacing the original evaluation."""
import argparse
from collections import Counter
from source import STUDY,read,save
from source_audit import equal,validate
from verify_keys import FIELDS,score

def compare(batch,partial):
    notes=read(STUDY/"source-audit.json")
    original=read(STUDY/"source-records.json")
    validate(notes,original,not partial)
    results=[]
    for row in score(batch,partial)["runs"]:
        if row["status"]!="completed":continue
        key=row["case"].split("-")[0]
        if key not in notes:
            assert partial
            continue
        fields={}
        for f,primary in row["fields"].items():
            received=primary["delivered"]
            printed=notes[key][f]
            expected=None if printed is None else printed or ["NOT_PRINTED"]
            printed_match=equal(expected,received)
            published_match=primary["numeric"]
            outcome=("undetermined_from_crop" if printed_match is None else
                     "agrees_both" if printed_match and published_match else
                     "agrees_printed_only" if printed_match else
                     "agrees_published_only" if published_match else "agrees_neither")
            fields[f]=dict(published_match=published_match,printed_match=printed_match,comparison=outcome)
        results.append(dict(run=row["run"],receipt=key,presentation=row["case"].split("-")[1],fields=fields))
    return {"runs":results}
def main(action):
    summaries=read(STUDY/"page-readings.json") if (STUDY/"page-readings.json").exists() else {}
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        if action=="progress" and not (STUDY/"runs"/batch).exists():continue
        data=compare(batch,action=="progress")
        totals=Counter((r["presentation"],v["comparison"]) for r in data["runs"] for v in r["fields"].values())
        print(batch,dict(totals))
        if action=="progress":continue
        source=score(batch,False)["runs"]
        required={r["case"].split("-")[0] for r in source if r["status"]=="completed" and not r["exact"]}
        assert required<=set(summaries),f"Missing receipt readings: {sorted(required-set(summaries))}"
        for key in required:
            summary=summaries[key]
            assert summary["printed"] and summary["fields"]
        dest=STUDY/"evaluations"/(batch+"-source-comparison.json")
        if action=="write":save(dest,data)
        else:assert read(dest)==data
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["check","write","progress"])
    main(ap.parse_args().action)
