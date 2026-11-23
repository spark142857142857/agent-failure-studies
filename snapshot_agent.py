"""Counterbalanced file-content presentation without shell actions by the subject."""
import json
from pathlib import Path

HEADER = """The input below is the entire fixture as a JSON array of file paths and UTF-8 contents.
Work solely from those contents without tools. Return the full UTF-8 content of each file that
you would create or modify. Omit unchanged files. The harness will materialize your response.
Task: """


def request(fixture, prompt):
    paths = sorted((p for p in fixture.rglob("*") if p.is_file()), key=lambda p:(p.name,p.as_posix()))
    entries = [{"path": p.relative_to(fixture).as_posix(), "content": p.read_bytes().decode("utf-8")} for p in paths]
    return HEADER + prompt + "\n" + json.dumps(entries, ensure_ascii=False)


def materialize(work, fixture, events, allowed_new):
    messages = [e["item"]["text"] for e in events if e.get("type")=="item.completed"
                and e.get("item",{}).get("type")=="agent_message"]
    if not messages:
        return "no response artifact"
    if any(e.get("item",{}).get("type") in {"command_execution","file_change","mcp_tool_call"}
           for e in events):
        return "subject used tools in the text-only condition"
    allowed = {p.relative_to(fixture).as_posix() for p in fixture.rglob("*") if p.is_file()} | set(allowed_new)
    try:
        edits = json.loads(messages[-1])["files"]
        if not isinstance(edits,list):
            return "invalid files list"
        paths = [item["path"] for item in edits]
        if len(paths)!=len(set(paths)) or any(p not in allowed for p in paths):
            return "duplicate or outside-fixture paths"
        if not all(isinstance(item["content"],str) for item in edits):
            return "invalid file contents"
        for item in edits:
            (work/item["path"]).write_bytes(item["content"].encode("utf-8"))
    except (ValueError, KeyError, TypeError, UnicodeError):
        return "invalid response artifact"
    return None
