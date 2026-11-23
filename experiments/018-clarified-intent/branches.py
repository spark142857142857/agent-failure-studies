"""Collect or replay paired clarifications of the same original exchange."""
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from paired_conversations import run


def request(plan,case,stage):
    return case["notes"] if stage=="draft" else case["arms"][stage]


def inspect(reply,case,stage):
    return {"reply_present":bool(reply.strip())}


if __name__=="__main__":
    run(HERE,request,inspect)
