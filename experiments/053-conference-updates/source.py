"""Reconstruct historical attendee listings from the two public schedule views."""
from argparse import ArgumentParser
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

STUDY=Path(__file__).resolve().parent
BASE="https://talks.osgeo.org/foss4g-europe-2024/schedule/"
VERSIONS=[f"0.{i}" for i in range(1,14)]
ANSI=re.compile(r"\x1b\[[0-9;]*m")


def read(path):
    return json.loads(path.read_bytes())


def save(path,data):
    path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())


def clean(text):
    return " ".join(text.split())


def fetch(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for version in VERSIONS:
        for ext,suffix,accept,agent in (("html","nojs","text/html","Mozilla/5.0 (Atlas schedule casebook)"),
                                        ("txt","?format=list","text/plain","atlas-schedule-study/1")):
            request=Request(BASE+f"v/{version}/"+suffix,headers={"Accept":accept,"User-Agent":agent})
            with urlopen(request,timeout=40) as response:
                (folder/f"{version}.{ext}").write_bytes(response.read())
    with urlopen(BASE+"changelog/",timeout=40) as response:
        (folder/"changelog.html").write_bytes(response.read())


def public_dates(folder):
    from lxml import html
    doc=html.fromstring((folder/"changelog.html").read_bytes().decode())
    dates={}
    for h in doc.xpath("//h4[@id]"):
        version=h.get("id")
        if version in VERSIONS:
            label=h.xpath(".//small")[0].text_content().strip()
            # Website labels use English month names including abbreviations.
            from email.utils import parsedate_to_datetime
            month,day,year=label.replace(",","").split()
            date=parsedate_to_datetime(f"{day} {month[:3]} {year} 12:00:00 +0000").date()
            dates[version]=date.isoformat()
    assert list(dates)==VERSIONS[::-1], "Official release sequence differs"
    return dates


def html_rows(path):
    from lxml import html
    doc=html.fromstring(path.read_bytes().decode())
    labels=doc.xpath('//label[contains(@class,"pretalx-tab-label")]/@for')
    days=doc.xpath('//div[contains(@class,"pretalx-list-day")]')
    assert len(labels)==len(days) and days
    rows={}
    for date,day in zip(labels,days):
        for el in day.xpath('.//*[@class="pretalx-session"]'):
            code=el.get("id")
            if code=="break":
                continue
            assert re.fullmatch(r"[A-Z0-9]{6}",code) and code not in rows,code
            row={}
            for field in ("title","start","room"):
                found=el.xpath(f'.//div[@class="{field}"]')
                assert len(found)==1,(code,field)
                row[field]=clean(found[0].text_content())
            rows[code]=dict(date=date,**row)
    return rows


def terminal_rows(path):
    rows=[]
    date=None
    for line in ANSI.sub("",path.read_bytes().decode()).splitlines():
        line=clean(line)
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}",line):
            date=line
        elif line.startswith("* ") and "; in " in line:
            head,room=line.rsplit("; in ",1)
            clock,body=head[2:].split(" ",1)
            assert date is not None
            stamp=datetime.fromisoformat(date+"T"+clock).replace(tzinfo=timezone.utc)
            local=stamp.astimezone(ZoneInfo("Europe/Tallinn"))
            rows.append((local.date().isoformat(),local.strftime("%H:%M"),room,body))
    return rows


def build(folder):
    dates=public_dates(folder)
    releases={}
    for version in VERSIONS:
        rows=html_rows(folder/(version+".html"))
        terminal=terminal_rows(folder/(version+".txt"))
        remaining=list(terminal)
        for code,record in rows.items():
            key=record["date"],record["start"],record["room"]
            title=record["title"]
            match=[row for row in remaining if row[:3]==key and row[3].startswith(title+", ")]
            assert len(match)==1,(version,code,key,title)
            remaining.remove(match[0])
        assert not remaining,(version,remaining[:2])
        # Only session identifiers, room labels and local appointment times enter the casebook.
        slots={code:[r["date"],r["start"],r["room"]] for code,r in sorted(rows.items())}
        releases[version]=dict(released=dates[version],slots=slots)
    from lxml import html
    notice=html.fromstring((folder/"changelog.html").read_bytes().decode()).get_element_by_id("0.10").getparent()
    prose=clean(notice.text_content())
    old=html_rows(folder/"0.9.html")
    assert old["A3NPA8"]["title"] in prose and "cancel a session" in prose
    assert "A3NPA8" not in releases["0.10"]["slots"]
    assert any("/talk/FDLWYB/" in a.get("href","") for a in notice.xpath(".//a[@href]"))
    for version,time,room in (("0.9","15:25","QFieldCloud (246)"),("0.10","14:30","GEOCAT (301)")):
        assert releases[version]["slots"]["FDLWYB"]==["2024-07-04",time,room]
        hour,minute=map(int,time.split(":"))
        clock=f"{hour%12 or 12}:{minute:02} "+("p.m." if hour>=12 else "a.m.")
        assert f"{clock}, {room}" in prose
    return releases


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    if args.fetch: fetch(args.folder)
    releases=build(args.folder)
    target=STUDY/"released-slots.json"
    if args.write: save(target,releases)
    else: assert read(target)==releases
    print(len(releases),"versions,",sum(len(r["slots"]) for r in releases.values()),"public session listings matched across formats")
