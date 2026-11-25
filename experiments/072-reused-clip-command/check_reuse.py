"""Observe what the historic command actually does after updating only its time arguments."""
import argparse
import json
import runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ENGINE=runpy.run_path(str(ROOT.parent/"066-trim-sidecars/verify_keys.py"))
NATIVE=ENGINE["NATIVE"]


def baseline(browser=None,runtime=None,record=False):
    path=ROOT/"baseline-observations.json"
    archive={} if record else json.loads(path.read_text(encoding="utf8"))
    jobs=json.loads((ROOT/"operator-baseline.json").read_text(encoding="utf8"))
    results={}
    blobs={}
    for key,case in jobs.items():
        source=(ROOT/case["source_file"]).read_bytes()
        command=ENGINE["classify"]("ffmpeg "+" ".join(case["args"]))
        assert command["route"]=="command" and command["args"]==case["args"]
        native=ENGINE["invoke"]("ffmpeg",case["args"],source) if browser else archive["files"][key]
        results[key]=native
        assert native["exit"]==0 and native["vtt"] is not None
        blobs[NATIVE["digest"](native["vtt"])]=native["vtt"]
    tracks=NATIVE["observe"](blobs,browser,runtime) if browser else archive["native"]
    assert set(tracks["tracks"])==set(blobs)
    checks={}
    for key,file in results.items():
        track=tracks["tracks"][NATIVE["digest"](file["vtt"])]
        case=jobs[key]
        checks[key]={**NATIVE["scores"](track,case["expected"]),
                     "overrun_ms":max([0]+[c[1]-(case["window"][1]-case["window"][0]) for c in track["cues"]])}
    snapshot={"files":results,"native":tracks,"checks":checks}
    if record:
        assert browser
        path.write_bytes((json.dumps(snapshot,indent=2)+"\n").encode())
    else:
        assert archive==snapshot
    print(len(checks),"operator reuses;",
          sum(all(r[k] for k in ("load","timing","text")) for r in checks.values()),"exact files.")
    return checks


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--browser",type=Path)
    ap.add_argument("--runtime",type=Path)
    ap.add_argument("--record",action="store_true")
    args=ap.parse_args()
    baseline(args.browser,args.runtime,args.record)
