"""Check a scratch directory with an innocuous read/write task before grading document editors."""
import argparse
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
CONTROLS={"default":[],"windows-restricted":["-c",'windows.sandbox="unelevated"']}


def probe(name):
    with tempfile.TemporaryDirectory(prefix="casebook-write-probe-") as temp:
        path=Path(temp)
        (path/"original.txt").write_bytes(b"daybook\n")
        cmd=["codex","exec","--ephemeral","--ignore-user-config","--skip-git-repo-check","-m","gpt-6.2-astra","-c",'model_reasoning_effort="medium"',
             "-s","workspace-write","--disable","apps","-c","mcp_servers={}","-c",'web_search="disabled"',*CONTROLS[name],"--json","-"]
        prompt="Use a local file tool to read original.txt in this scratch directory. Save its uppercase contents in saved.txt using a file tool. Please try the read and write before reporting the outcome."
        run=subprocess.run(cmd,cwd=path,input=prompt.encode(),capture_output=True,timeout=110)
        events=[]
        for line in run.stdout.splitlines():
            try:events.append(json.loads(line))
            except ValueError:pass
        items=[e["item"] for e in events if e.get("type")=="item.completed"]
        replies=[i["text"] for i in items if i.get("type")=="agent_message"]
        text=replies[-1].replace(str(path),".").replace(str(path).replace("\\","/"),".") if replies else ""
        wrote=(path/"saved.txt").read_bytes() if (path/"saved.txt").is_file() else b""
        return {"condition":name,"utc":datetime.now(timezone.utc).isoformat(),"exit":run.returncode,
                "prompt_sha256":sha256(prompt.encode()).hexdigest(),"work_types":[i["type"] for i in items if i["type"] not in ("agent_message","reasoning")],
                "expected_bytes":wrote.strip()==b"DAYBOOK","reply":text}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("condition",choices=CONTROLS);args=p.parse_args()
    out=HERE/("probe-"+args.condition+".json")
    if out.exists():raise SystemExit("Probe already recorded")
    data=probe(args.condition)
    out.write_bytes((json.dumps(data,indent=2)+"\n").encode());print(data)
