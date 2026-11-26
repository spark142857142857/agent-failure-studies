"""Verify stored Chromium text tracks, or re-import exact files into a fresh local browser."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTROL = "WEBVTT\n\n00:00:00.100 --> 00:00:01.350\n"
CONTROLS = {"escaped":CONTROL+"&lt;b&gt;Go&lt;/b&gt;", "markup":CONTROL+"<b>Go</b>", "invalid":"not a caption file"}
IMPORT = """async text => {
  const video=document.createElement('video');
  document.body.append(video);
  const t=document.createElement('track');
  t.kind='captions';
  const url=URL.createObjectURL(new Blob([text],{type:'text/vtt'}));
  try {
    const loaded=new Promise((resolve,reject)=>{
      t.onload=()=>resolve(true);
      t.onerror=()=>resolve(false);
      setTimeout(()=>reject(new Error('Track did not settle')),5000);
    });
    t.src=url;
    video.append(t);
    t.track.mode='hidden';
    const ok=await loaded;
    return {loaded:ok,cues:Array.from(t.track.cues||[], c=>[
      Math.round(c.startTime*1000),Math.round(c.endTime*1000),c.getCueAsHTML().textContent
    ])};
  } finally {video.remove(); URL.revokeObjectURL(url);}
}"""


def digest(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def inputs(root,batch):
    spec = json.loads((root/f"{batch}.json").read_text(encoding="utf8"))
    blobs = {digest(value):value for value in CONTROLS.values()}
    refs = {}
    for i,key in enumerate(spec["sequence"],1):
        run = f"{i:02}-{key}"
        folder = root/"runs"/batch/run
        result=json.loads((folder/"result.json").read_text(encoding="utf8"))
        if result["status"]=="interrupted":
            continue
        assert result["status"]=="completed", run
        raw = (folder/"response.txt").read_bytes().decode("utf8")
        fenced=re.fullmatch(r"\s*```[^\r\n]*\r?\n(.*?)\r?\n```\s*",raw,re.S)
        inner = fenced[1] if fenced else raw
        for text in (raw,inner):
            blobs[digest(text)]=text
        refs[run] = {"raw":digest(raw),"inner":digest(inner),"expected":spec["cases"][key]["expected"]}
    return blobs,refs


def observe(blobs, browser_path, runtime):
    if runtime:
        sys.path.insert(0,str(runtime))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as service:
        browser=service.chromium.launch(executable_path=str(browser_path),headless=True)
        page=browser.new_page()
        page.set_content("<html><body></body></html>")
        observed={key:page.evaluate(IMPORT,text) for key,text in blobs.items()}
        version=browser.version
        browser.close()
    return {"browser_version":version,"tracks":observed}


def scores(track,expected):
    cues=track["cues"]
    return {"load":track["loaded"],"timing":[c[:2] for c in cues]==[c[:2] for c in expected],
            "text":[c[2] for c in cues]==[c[2] for c in expected]}


def main(root=ROOT):
    ap=argparse.ArgumentParser()
    ap.add_argument("--browser",type=Path)
    ap.add_argument("--runtime",type=Path)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    if args.record and not args.browser:
        ap.error("Provide the local Chromium executable to record a new observation.")
    for batch in ([args.batch] if args.batch else sorted(p.name for p in (root/"runs").iterdir() if p.is_dir())):
        blobs,refs=inputs(root,batch)
        path=root/"evaluations"/f"{batch}.json"
        if args.browser:
            snapshot=observe(blobs,args.browser,args.runtime)
        else:
            snapshot=json.loads(path.read_text(encoding="utf8"))
        tracks=snapshot["tracks"]
        assert set(tracks)==set(blobs)
        assert tracks[digest(CONTROLS["escaped"])]=={"loaded":True,"cues":[[100,1350,"<b>Go</b>"]]}
        assert tracks[digest(CONTROLS["markup"])]=={"loaded":True,"cues":[[100,1350,"Go"]]}
        assert tracks[digest(CONTROLS["invalid"])]=={"loaded":False,"cues":[]}
        outcomes={}
        for run,ref in refs.items():
            outcomes[run]={}
            for kind in ("raw","inner"):
                key=ref[kind]
                outcomes[run][kind]={"sha256":key,**scores(tracks[key],ref["expected"])}
        snapshot["runs"]=[{"run":run,**row} for run,row in outcomes.items()]
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(snapshot,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            archived=json.loads(path.read_text(encoding="utf8"))
            assert snapshot["tracks"]==archived["tracks"] and snapshot["runs"]==archived["runs"],batch
        print(batch,len(refs),"files. Raw and inner fully correct:",
              [sum(all(v[k][f] for f in ("load","timing","text")) for v in outcomes.values()) for k in ("raw","inner")])


if __name__=="__main__":
    from literal_display import plan as literal_plan
    assert literal_plan()==json.loads((ROOT/"literal-display.json").read_bytes())
    main()
