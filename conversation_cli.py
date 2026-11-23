"""Collect a text reply, optionally resuming or branching a previous Codex conversation."""
import json
import subprocess
import time


def turn(work,prompt,plan,session=None,branch=False):
    cmd=["codex","exec","--ignore-user-config","--skip-git-repo-check","--json",
         "-m",plan["model"],"-c",f'model_reasoning_effort="{plan["effort"]}"',
         "-s","read-only"]
    if session is not None:
        cmd += ["fork" if branch else "resume",session]
    cmd.append("-")
    started=time.monotonic()
    proc=subprocess.run(cmd,cwd=work,input=prompt.encode("utf-8"),capture_output=True)
    events=[json.loads(line) for line in proc.stdout.splitlines() if line.startswith(b"{")]
    ids=[e["thread_id"] for e in events if e.get("type")=="thread.started"]
    ended=[e for e in events if e.get("type")=="turn.completed"]
    items=[e["item"] for e in events if e.get("type")=="item.completed"]
    messages=[item["text"] for item in items if item.get("type")=="agent_message"]
    other=sorted({item["type"] for item in items}-{"agent_message","reasoning"})
    ok=bool(ids and ended and messages) and proc.returncode==0
    actual=ids[-1] if ids else None
    if session is not None and actual is not None:
        ok=ok and ((actual!=session) if branch else (actual==session))
    info={"status":"completed" if ok else "interrupted","exit_code":proc.returncode,
          "elapsed_seconds":round(time.monotonic()-started,2),"other_item_types":other,
          "usage":ended[-1].get("usage") if ended else None}
    return info,actual,(messages[-1] if ok else None)
