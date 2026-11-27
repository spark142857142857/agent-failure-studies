"""Replay the issue, release, timetable, bulletin and editorial evidence with their native checks."""
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def run(script,*args):
    subprocess.run([sys.executable,"-X","utf8",str(HERE/script),*map(str,args)],check=True)


def main():
    for script in ("issue-desk/decisions.py","issue-desk/followup_results.py","release-desk/evaluate.py",
                   "departure-desk/requests.py","departure-desk/evaluate.py","departure-desk/controls.py",
                   "payroll-desk/audit.py","payroll-desk/reader.py","live-departure-desk/passengers.py",
                   "calendar-desk/file_forms.py","calendar-desk/replay.py","date-notice-desk/register.py",
                   "date-notice-desk/assignments.py"):
        run(script)
    for script in ("live-departure-desk/ferry_scope.py","live-departure-desk/stop_scope.py","printed-notice-desk/desk.py"):
        run(script,"--evaluate")
    print("All completed desks matched their registered sources, evidence and results.")


if __name__=="__main__":
    main()
