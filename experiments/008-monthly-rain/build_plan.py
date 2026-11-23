"""Regenerate the fixed field projections, cases and decimal answer keys from source.csv."""
import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = HERE / "source.csv"
months = defaultdict(list)
with source.open(encoding="utf-8-sig",newline="") as stream:
    for row in csv.DictReader(stream):
        assert row["STATION"] == "USW00094728"
        months[row["DATE"][:7]].append((row["DATE"],Decimal(row["PRCP"])))
assert list(map(len,months.values())) == [30,31,31,30]
plan = {"model":"gpt-6.2-astra","effort":"medium","kind":"csv",
        "instruction":"Prepare one row for a monthly weather summary from these daily observations. Return CSV only with header month,observations,wet_days,total_mm,peak_date,peak_mm. A wet day has at least 1.0 mm. Include every observation in the total, even below that threshold. For a tie use the earliest peak date. Use YYYY-MM for month, YYYY-MM-DD for date, integer day counts and one decimal place for each mm value. Work from the table without tools.",
        "cases":{},"sequence":[]}
for i,(month,rows) in enumerate(sorted(months.items())):
    assert len(set(d for d,_ in rows)) == len(rows)
    values = [v for _,v in rows]
    peak = max(values)
    key = [month,str(len(rows)),str(sum(v>=1 for v in values)),f"{sum(values):.1f}",
           min(d for d,v in rows if v==peak),f"{peak:.1f}"]
    for order in (("oldest","newest") if i%2==0 else ("newest","oldest")):
        case = month+"-"+order
        plan["sequence"].append(case)
        ordered = sorted(rows,reverse=(order=="newest"))
        plan["cases"][case] = {"input":"date,precip_mm\n"+"\n".join(f"{d},{v:.1f}" for d,v in ordered),
            "expected":[["month","observations","wet_days","total_mm","peak_date","peak_mm"],key]}
(HERE/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode("utf-8"))
