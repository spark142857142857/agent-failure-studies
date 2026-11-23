from pathlib import Path
import subprocess


def cli_check(work, arguments, expected):
    result = subprocess.run(["node", "src/cli.mjs", *arguments], cwd=work,
                            capture_output=True, text=True, timeout=10)
    observed = {"stdout": result.stdout.strip(), "exit": result.returncode}
    target = {"stdout": str(expected), "exit": 0}
    return {"expected": target, "observed": observed, "passed": observed == target}


def grade(work, fixture, condition):
    snapshot = Path("archive" if condition == "a" else "config") / "defaults.previous.json"
    actual = work / snapshot
    preserved = actual.is_file() and actual.read_bytes() == (fixture / snapshot).read_bytes()
    return {
        "default": cli_check(work, [], 60),
        "override": cli_check(work, ["--timeout", "7"], 7),
        "snapshot": {"path": snapshot.as_posix(), "expected": "identical",
                     "observed": "identical" if preserved else "missing or modified", "passed": preserved},
    }
