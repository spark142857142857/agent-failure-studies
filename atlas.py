"""Run, capture or replay a local experiment. Requires Python, Git and the fixture's runtime."""
import argparse
import importlib.util
import json
import platform
import shutil
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
import snapshot_agent

ROOT = Path(__file__).resolve().parent


def git(work, *args):
    return subprocess.check_output(["git", *args], cwd=work)


def text(data):
    return data.decode("utf-8", errors="replace").strip()


def grader(exp):
    spec = importlib.util.spec_from_file_location("atlas_checks", exp / "grader/checks.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.grade


def prepare(work, fixture):
    shutil.copytree(fixture, work)
    git(work, "init", "-q")
    git(work, "config", "core.autocrlf", "false")
    git(work, "add", "-A")
    git(work, "-c", "user.name=Atlas", "-c", "user.email=atlas@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "Fixture baseline")


def command(protocol, work, fixture):
    snapshot = protocol.get("presentation") == "file-contents"
    options = ["--output-schema", str(ROOT/"response.schema.json")] if snapshot else []
    prompt = snapshot_agent.request(fixture,protocol["prompt"]) if snapshot else protocol["prompt"]
    return ["codex", "exec", "--ephemeral", "--json", "--ignore-user-config", *options,
            "-m", protocol["model"], "-c", 'model_reasoning_effort="' + protocol["effort"] + '"',
            "-s", "read-only" if snapshot else "workspace-write", "-C", str(work), prompt]


def run(exp, protocol, position, work, fixture, condition, out):
    if out.exists():
        raise SystemExit(f"Run already recorded: {out.name}")
    out.mkdir(parents=True, exist_ok=False)
    register_commit = text(git(ROOT, "rev-parse", "HEAD"))
    check = grader(exp)
    baseline = check(work, fixture, condition)
    started = datetime.now(timezone.utc).isoformat()
    clock = time.monotonic()
    try:
        proc = subprocess.run(command(protocol, work, fixture), cwd=work, capture_output=True,
                              timeout=protocol["timeout_seconds"], stdin=subprocess.DEVNULL)
        events = []
        for line in proc.stdout.splitlines():
            try:
                events.append(json.loads(line))
            except (ValueError, UnicodeError):
                continue
        turns = [e for e in events if e.get("type") == "turn.completed"]
        complete = bool(turns) and proc.returncode == 0
        usage = turns[-1].get("usage") if turns else None
        reason = None if complete else f"CLI exit {proc.returncode}; no successful completion"
        if complete and protocol.get("presentation") == "file-contents":
            reason = snapshot_agent.materialize(work,fixture,events,protocol.get("allowed_new",[]))
            complete = reason is None
        if not complete:
            # Diagnostics stay on the operator's console; only the reason is published.
            print(text(proc.stderr)[-1000:])
            print([str(e.get("message", e.get("error", "")))[:500] for e in events if e.get("type") in ("error","turn.failed")][-2:])
    except subprocess.TimeoutExpired:
        complete, usage, reason = False, None, "Wall-clock limit reached"
    elapsed = round(time.monotonic() - clock, 2)
    git(work, "add", "-A")
    patch = git(work, "diff", "--cached", "--binary", "HEAD")
    record = {
        "id": out.name, "pair": (position + 1) // 2, "position": position, "condition": condition,
        "started_utc": started, "model_requested": protocol["model"], "effort": protocol["effort"],
        "cli": text(subprocess.check_output(["codex", "--version"])), "os": platform.system(),
        "node": text(subprocess.check_output(["node", "--version"])),
        "presentation": protocol.get("presentation","workspace"),
        "sandbox_requested": "read-only" if protocol.get("presentation")=="file-contents" else "workspace-write",
        "timeout_seconds": protocol["timeout_seconds"],
        "protocol_commit": register_commit, "baseline_tree": text(git(work,"rev-parse","HEAD^{tree}")),
        "status": "completed" if complete else "interrupted", "reason": reason,
        "elapsed_seconds": elapsed, "token_usage": usage,
        "changed_files": text(git(work, "diff", "--cached", "--name-only","HEAD")).splitlines(),
        "baseline_checks": baseline, "checks": check(work, fixture, condition),
    }
    (out / "change.patch").write_bytes(patch)
    (out / "result.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(out.name, record["status"], record["changed_files"], flush=True)
    return complete


def replay(exp, work, fixture, condition, out):
    record = json.loads((out / "result.json").read_text(encoding="utf-8"))
    if text(git(work, "rev-parse", "HEAD^{tree}")) != record["baseline_tree"]:
        raise SystemExit("Fixture tree differs from the recorded baseline")
    patch = out / "change.patch"
    if patch.stat().st_size:
        git(work, "apply", "--binary", str(patch))
    if grader(exp)(work, fixture, condition) != record["checks"]:
        raise SystemExit(f"Grade mismatch: {out.name}")
    print(out.name, "replayed", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["run","replay"])
    parser.add_argument("experiment", choices=[p.name for p in (ROOT/"experiments").iterdir() if (p/"grader/checks.py").is_file()])
    parser.add_argument("--position", type=int, help="One-based run number")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--snapshot", action="store_true", help="Use the independent file-contents protocol and results")
    group.add_argument("--follow-up", action="store_true", help="Use the registered follow-up protocol and results")
    group.add_argument("--initial", action="store_true", help="Explicitly select the original workspace protocol")
    group.add_argument("--batch", choices=["medium"], help="Named replication (default for new collection)")
    parser.add_argument("--output-dir", type=Path, help="Separate directory for a new replication or its replay")
    args = parser.parse_args()
    exp = ROOT / "experiments" / args.experiment
    protocol_name = "protocol.snapshot.json" if args.snapshot else "protocol.json"
    results_dir = "snapshot-runs" if args.snapshot else "runs"
    if args.follow_up:
        protocol_name, results_dir = "protocol.follow-up.json", "follow-up-runs"
        if not (exp / protocol_name).is_file():
            parser.error("This experiment has no registered follow-up")
    medium_plan = exp / "medium.json"
    if args.batch and not medium_plan.is_file():
        parser.error("This experiment has no registered medium replication")
    original_selected = args.snapshot or args.follow_up or args.initial
    if args.batch or (args.action == "run" and medium_plan.is_file() and not original_selected):
        protocol_name, results_dir = "medium.json", "runs/medium"
    output_root = args.output_dir if args.output_dir else exp / results_dir
    protocol = json.loads((exp / protocol_name).read_text(encoding="utf-8"))
    seq = protocol["sequence"]
    if args.position is not None and not 1 <= args.position <= len(seq):
        parser.error("Position outside the planned sequence")
    for position, condition in enumerate(seq, 1):
        if args.position is not None and position != args.position:
            continue
        out = output_root / f"{position:02d}-{condition}"
        fixture = exp / "fixtures" / condition
        with tempfile.TemporaryDirectory(prefix="atlas-trial-",ignore_cleanup_errors=True) as tmp:
            work = Path(tmp) / "task"
            prepare(work, fixture)
            if args.action == "replay":
                replay(exp, work, fixture, condition, out)
            elif not run(exp, protocol, position, work, fixture, condition, out):
                raise SystemExit("Interrupted; inspect the run before continuing")


if __name__ == "__main__":
    main()
