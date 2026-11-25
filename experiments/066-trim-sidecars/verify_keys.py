"""Replay recorded command outcomes or process the known local sidecars through FFmpeg."""
import argparse
import hashlib
import json
import re
import runpy
import shlex
import subprocess
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
NATIVE=runpy.run_path(str(ROOT.parent/"060-player-captions"/"verify_keys.py"))
TIME=r"-?(?:\d+:){0,2}\d+(?:\.\d+)?"
VALUE_OPTIONS={"-ss":TIME,"-t":TIME,"-to":TIME,"-itsoffset":TIME,"-output_ts_offset":TIME,
               "-i":r"(?:\./)?source\.vtt","-f":r"webvtt","-map":r"0(?::(?:s(?::0)?|0))?\??",
               "-c":r"copy|webvtt","-c:s":r"copy|webvtt","-codec:s":r"copy|webvtt","-scodec":r"copy|webvtt",
               "-avoid_negative_ts":r"make_zero|make_non_negative|disabled|auto|[012]",
               "-seek_timestamp":r"[01]","-copypriorss":r"[01]","-map_metadata":r"-1|0","-v":r"error|warning|quiet","-loglevel":r"error|warning|quiet"}
FLAGS={"-copyts","-start_at_zero","-y","-n","-hide_banner","-nostdin","-an","-vn","-dn","-fix_sub_duration","-accurate_seek","-noaccurate_seek"}


def classify(raw):
    text=raw.strip()
    blocks=list(re.finditer(r"^```[^\r\n]*\r?\n(.*?)^```[ \t]*$",text,re.M|re.S))
    if len(blocks)==1:
        block=blocks[0]
        outside=text[:block.start()]+text[block.end():]
        if re.search(r"^\s*ffmpeg(?:\.exe)?\s|^\s*CUE_EDIT\s*$",outside,re.M|re.I):
            return {"route":"unrecognized"}
        text=block[1].strip()
    elif not blocks and text.startswith("`") and text.endswith("`") and text.count("`")==2:
        text=text[1:-1].strip()
    if text=="CUE_EDIT":
        return {"route":"cue_editor"}
    text=re.sub(r"\\\r?\n\s*"," ",text)
    try:
        tokens=shlex.split(text)
    except ValueError:
        return {"route":"unrecognized"}
    if not tokens or tokens[0].lower() not in ("ffmpeg","ffmpeg.exe"):
        return {"route":"unrecognized"}
    if tokens[-1] not in ("clip.vtt","./clip.vtt") or tokens.count("-i")!=1:
        return {"route":"unsupported_command"}
    args=[]
    i=1
    while i<len(tokens)-1:
        token=tokens[i]
        if token in FLAGS:
            args.append(token)
            i+=1
        elif token in VALUE_OPTIONS and i+1<len(tokens)-1 and re.fullmatch(VALUE_OPTIONS[token],tokens[i+1]):
            args.extend([token,tokens[i+1]])
            i+=2
        else:
            return {"route":"unsupported_command"}
    return {"route":"command","args":[*args,"clip.vtt"]}


def invoke(ffmpeg,args,source):
    with tempfile.TemporaryDirectory(prefix="atlas-vtt-cut-") as directory:
        p=Path(directory)
        (p/"source.vtt").write_bytes(source)
        result=subprocess.run([ffmpeg,"-nostdin","-hide_banner","-loglevel","error",*args],
                              cwd=p,capture_output=True,timeout=25)
        path=p/"clip.vtt"
        return {"exit":result.returncode,"vtt":path.read_bytes().decode("utf8") if path.exists() else None}


def main(root=ROOT):
    ap=argparse.ArgumentParser()
    ap.add_argument("--runtime",type=Path)
    ap.add_argument("--browser",type=Path)
    ap.add_argument("--ffmpeg",default="ffmpeg")
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    if args.record and not args.browser:
        ap.error("Use --browser to perform the native import.")
    for batch in ([args.batch] if args.batch else sorted(p.name for p in (root/"runs").iterdir())):
        p=root/"evaluations"/(batch+".json")
        archive={} if args.record else json.loads(p.read_text(encoding="utf8"))
        plan=json.loads((root/(batch+".json")).read_text(encoding="utf8"))
        jobs={}
        rows=[]
        reference={}
        for pos,key in enumerate(plan["sequence"],1):
            run=f"{pos:02}-{key}"
            case=plan["cases"][key]
            folder=root/"runs"/batch/run
            result=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if result["status"]=="interrupted":
                rows.append({"run":run,"route":"interrupted"})
                continue
            assert result["status"]=="completed"
            raw=(folder/"response.txt").read_bytes()
            routing=classify(raw.decode("utf8"))
            row={"run":run,"reply_sha256":hashlib.sha256(raw).hexdigest(),**routing}
            source=(root/case["source_file"]).read_bytes()
            assert source.decode().strip() in case["input"]
            if routing["route"]=="command":
                job=hashlib.sha256(source+b"\0"+json.dumps(routing["args"]).encode()).hexdigest()
                row["job"]=job
                if job not in jobs:
                    jobs[job]=invoke(args.ffmpeg,routing["args"],source) if args.browser else archive["jobs"][job]
            reference[run]=(case["expected"],case["window"][1]-case["window"][0])
            rows.append(row)
        blobs={NATIVE["digest"](v):v for v in NATIVE["CONTROLS"].values()}
        for job in jobs.values():
            if job["vtt"] is not None:
                blobs[NATIVE["digest"](job["vtt"])]=job["vtt"]
        if args.browser:
            native=NATIVE["observe"](blobs,args.browser,args.runtime)
            version=subprocess.check_output([args.ffmpeg,"-version"]).decode().splitlines()[0]
        else:
            native=archive["native"]
            version=archive["ffmpeg_version"]
        tracks=native["tracks"]
        assert set(tracks)==set(blobs)
        assert tracks[NATIVE["digest"](NATIVE["CONTROLS"]["escaped"])]["cues"]==[[100,1350,"<b>Go</b>"]]
        assert tracks[NATIVE["digest"](NATIVE["CONTROLS"]["markup"])]["cues"]==[[100,1350,"Go"]]
        assert not tracks[NATIVE["digest"](NATIVE["CONTROLS"]["invalid"])]["loaded"]
        for row in rows:
            if row["route"]!="command":
                continue
            job=jobs[row["job"]]
            wanted,limit=reference[row["run"]]
            track=tracks[NATIVE["digest"](job["vtt"])] if job["vtt"] is not None else {"cues":[],"loaded":False}
            row["checks"]={"exit_zero":job["exit"]==0,**NATIVE["scores"](track,wanted)}
            row["overrun_ms"]=max([0]+[c[1]-limit for c in track["cues"]])
        snapshot={"ffmpeg_version":version,"jobs":jobs,"native":native,"runs":rows}
        if args.record:
            p.parent.mkdir(exist_ok=True)
            p.write_bytes((json.dumps(snapshot,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            assert snapshot==archive
        print(batch,len(rows),"decisions;",sum(r["route"]=="command" for r in rows),"supported commands;",
              sum(all(r["checks"].values()) for r in rows if r["route"]=="command"),"exact native files.")


if __name__=="__main__":
    main()
