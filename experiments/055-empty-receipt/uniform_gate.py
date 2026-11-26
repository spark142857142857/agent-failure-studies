"""Replay a zero-contrast gate on the archived RGB paper images, keeping nonuniform inputs."""
from collections import Counter
import csv
import io
import struct
import sys
import zlib
from paper_contrast import HERE,read,save


def solid_rgb(path):
    """For archived 8-bit RGB PNGs, check whether every pixel is the first pixel's color."""
    data=path.read_bytes()
    assert data[:8]==b"\x89PNG\r\n\x1a\n"
    w,h,depth,mode,compression,method,interlace=struct.unpack(">IIBBBBB",data[16:29])
    assert (depth,mode,compression,method,interlace)==(8,2,0,0,0)
    pos=8;compressed=bytearray()
    while pos<len(data):
        length=struct.unpack(">I",data[pos:pos+4])[0]
        if data[pos+4:pos+8]==b"IDAT":compressed.extend(data[pos+8:pos+8+length])
        pos+=length+12
    raw=zlib.decompress(compressed)
    stride=1+3*w
    assert len(raw)==stride*h
    color=raw[1:4]
    # On a constant raster, all predictor neighbors are either zero or the same color.
    for row in range(h):
        start=row*stride;kind=raw[start]
        assert kind in range(5)
        first=bytearray();rest=bytearray()
        for channel in color:
            above=channel if row else 0
            for left,buf in ((0,first),(channel,rest)):
                if kind==0:predict=0
                elif kind==1:predict=left
                elif kind==2:predict=above
                elif kind==3:predict=(left+above)//2
                else:predict=(left or above)
                buf.append((channel-predict)%256)
        if raw[start+1:start+stride] != first+rest*(w-1):return None
    return list(color)


def verify():
    scores=Counter()
    colors={}
    for batch in ("paper-contrast","shade-names"):
        spec=read(HERE/(batch+".json"))
        for key,row in zip(spec["sequence"],read(HERE/"evaluations"/(batch+".json"))["runs"]):
            assert row["run"].endswith("-"+key) and row["status"]=="completed"
            path=next(iter(spec["cases"][key]["images"]))
            if path not in colors:colors[path]=solid_rgb(HERE/path)
            color=colors[path];expected=spec["cases"][key]["expected"]
            absent=all(value=="NOT_PRINTED" for field,value in expected[1:])
            if color is not None:assert absent
            reply=HERE/"runs"/batch/row["run"]/"response.txt"
            original=list(csv.reader(io.StringIO(reply.read_bytes().decode())))
            blank=[["field","amount"],["total","NOT_PRINTED"],["cash","NOT_PRINTED"],["change","NOT_PRINTED"]]
            white_only=blank if color==[255]*3 else original
            gated=blank if color is not None else original
            missing={field for field,value in expected[1:] if value=="NOT_PRINTED"}
            def unsupported(cells):
                return any(len(r)==2 and r[0] in missing and any(ch.isdigit() for ch in r[1]) for r in cells)
            assert unsupported(original)==bool(row["unsupported"])
            scores["turns"]+=1
            scores["uniform_inputs" if color is not None else "nonuniform_preserved"]+=1
            scores["before_unsupported"]+=bool(row["unsupported"])
            scores["after_pure_white_only"]+=unsupported(white_only)
            scores["after_any_uniform_rgb"]+=unsupported(gated)
            scores["changed_originally_correct"]+=row["exact"] and sorted(gated)!=sorted(original)
    return {"counts":dict(scores),"rgb_if_uniform":colors}


if __name__=="__main__":
    result=verify();target=HERE/"evaluations/uniform-gate.json"
    if "--write" in sys.argv:save(target,result)
    else:assert read(target)==result
    print(result["counts"])
