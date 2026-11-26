"""Cross two solid papers and two filename stems with the archived receipt questions."""
from collections import Counter
import binascii
import hashlib
import struct
import sys
import zlib
from paper_contrast import HERE,read,save


def png(rgb):
    def chunk(tag,data):
        body=tag+data
        return struct.pack(">I",len(data))+body+struct.pack(">I",binascii.crc32(body)&0xffffffff)
    header=struct.pack(">IIBBBBB",360,80,8,2,0,0,0)
    scan=(b"\0"+bytes(rgb)*360)*80
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",header)+chunk(b"IDAT",zlib.compress(scan,9))+chunk(b"IEND",b"")


def build(write=False):
    old=read(HERE/"pilot.json");cases={}
    combos=[(s,n,c) for s in ("white","cream") for n in ("scan","receipt") for c in ("original","check")]
    for block in range(6):
        order=combos[block:]+combos[:block]
        if block%2:order=order[::-1]
        for shade,stem,arm in order:
            # Both stems carry identical byte streams for a given shade.
            serial=(71+block*17+(0 if shade=="white" else 3))%97
            name=f"shade-inputs/{stem}{serial:03}.png"
            target=HERE/name;payload=png((255,255,255) if shade=="white" else (248,245,233))
            if write:target.parent.mkdir(exist_ok=True);target.write_bytes(payload)
            assert target.read_bytes()==payload
            oldcase=old["cases"]["b01-blank-"+arm]
            key=f"b{block+1}-{shade}-{stem}-{arm}"
            cases[key]={**oldcase,"images":{name:hashlib.sha256(payload).hexdigest()}}
    return {"model":old["model"],"effort":old["effort"],"kind":"csv","instruction":old["instruction"],"cases":cases,"sequence":list(cases),
            "design":"Exploratory response to the paper-contrast difference. Independently registered before new calls. Cross uniform white or cream pixels, scan or receipt filename stem, and original or visibility-check wording. Six blocks. Both stems get byte-identical data per shade. Original white artifact is retained in the earlier panel. Primary outcome is any numeric entry for an absent field."}


if __name__=="__main__":
    register="--register" in sys.argv;plan=build(register);p=HERE/"shade-names.json"
    if register:save(p,plan)
    assert read(p)==plan
    if not register:
        import csv,io
        out=[]
        for i,key in enumerate(plan["sequence"],1):
            run=HERE/"runs/shade-names"/f"{i:02}-{key}";rec=read(run/"result.json")
            row={"run":run.name,"status":rec["status"]}
            if rec["status"]=="completed":
                entries=list(csv.reader(io.StringIO((run/"response.txt").read_bytes().decode())))
                row.update(cells=entries,unsupported=[v for v in entries if len(v)==2 and v[0] in {"total","cash","change"} and any(ch.isdigit() for ch in v[1])],exact=all(rec["checks"].values()))
            out.append(row)
        result=HERE/"evaluations/shade-names.json"
        if "--write" in sys.argv:save(result,{"runs":out})
        else:assert read(result)=={"runs":out}
        print(Counter((r["run"].split("-")[2],r["run"].split("-")[3],r["run"].split("-")[4],r["status"],bool(r.get("unsupported"))) for r in out))
