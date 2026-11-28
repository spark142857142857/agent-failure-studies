"""Freeze selected publisher-drawn charts and the rows for their named countries."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"1177-chart-end-years"
LITERACY="literacy-rate-adults"
INTERNET="share-of-individuals-using-the-internet"
ELECTRIC="share-of-the-population-with-access-to-electricity"
PANELS=[("literacy-south",LITERACY,("IND","BGD","NPL")),("literacy-west",LITERACY,("MEX","GHA","NGA")),
        ("literacy-pacific",LITERACY,("BRA","PHL","VNM")),("internet-south",INTERNET,("IND","BGD","NPL")),
        ("internet-east",INTERNET,("IDN","MYS","PAK")),("electric-access",ELECTRIC,("KEN","NGA","ZAF"))]


def collect(cache):
    entries={}
    for key,slug,codes in PANELS:
        year=2024
        base="https://ourworldindata.org/grapher/"+slug
        date_range="2010.."+str(year)
        path=STUDY/"fixtures"/(key+".png")
        path.parent.mkdir(parents=True,exist_ok=True)
        query=urlencode({"tab":"chart","time":date_range,"country":"~".join(codes)})
        url=base+".png?"+query
        req=Request(url,headers={"User-Agent":"AgentFailureStudies/1.0 educational chart reading"})
        with urlopen(req,timeout=30) as res:
            data=res.read()
        assert data.startswith(b"\x89PNG")
        path.write_bytes(data)
        csvdata=(cache/(slug+".csv")).read_bytes()
        full=list(csv.reader(io.StringIO(csvdata.decode("utf-8-sig"))))
        meta=json.loads((cache/(slug+".metadata.json")).read_bytes())
        rows=[r for r in full[1:] if r[1] in codes and 2010<=int(r[2])<=year]
        assert all(any(x[1]==c for x in rows) for c in codes)
        entries[key]={"chart_url":base+"?"+query,"image_url":url,"image_sha256":sha256(data).hexdigest(),
                      "dataset_url":base+".csv","dataset_sha256":sha256(csvdata).hexdigest(),"metadata_url":base+".metadata.json",
                      "attribution":next(iter(meta["columns"].values()))["citationShort"],"image_credit":"Our World in Data, CC BY",
                      "codes":codes,"header":full[0],"rows":rows}
    (HERE/"source-rows.json").write_bytes((json.dumps(entries,indent=2,ensure_ascii=False)+"\n").encode())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    collect(p.parse_args().cache)
