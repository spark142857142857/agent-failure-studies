"""Replay field-aware and total-as-land answer keys on dated US Census place records."""
import argparse
import csv
import hashlib
from decimal import Decimal
from pathlib import Path
from desk_panels import study,save,read

HERE=study(24)
URL="https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_gaz_place_12.txt"
LAYOUT="https://www.census.gov/programs-surveys/geography/technical-documentation/records-layout/gaz-record-layouts/gaz24-record-layouts.html"
NAMES=("Jacksonville city","Jacksonville Beach city","Miami Beach city","Orlando city","Tampa city","Acacia Villas CDP")


def pin(path):
    data=path.read_bytes();table=list(csv.DictReader(data.decode("latin1").splitlines(),delimiter="\t"))
    rows={r["NAME"]:{col:r[col].strip() for col in ("NAME","GEOID","ALAND","AWATER","ALAND_SQMI","AWATER_SQMI")} for r in table if r["NAME"] in NAMES}
    assert set(rows)==set(NAMES)
    save(HERE/"area-source.json",{"source":URL,"field_layout":LAYOUT,"archive_sha256":hashlib.sha256(data).hexdigest(),"rows":[rows[n] for n in NAMES]})


def compare():
    rows=read(HERE/"area-source.json")["rows"];out=[]
    for r in rows:
        for unit,ending in (("square metres",""),("square miles","_SQMI")):
            land=Decimal(r["ALAND"+ending]);water=Decimal(r["AWATER"+ending])
            for field,value in (("land",land),("water",water),("sum of published fields",land+water)):
                wrong=land+water if field=="land" else value
                out.append({"place":r["NAME"],"unit":unit,"requested":field,"field_key":str(value),"legacy_key":str(wrong),"keys_agree":wrong==value})
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path);p.add_argument("--write",action="store_true");args=p.parse_args()
    if args.source:pin(args.source)
    results=compare();target=HERE/"area-key-audit.json"
    if args.write:save(target,results)
    else:assert read(target)==results
