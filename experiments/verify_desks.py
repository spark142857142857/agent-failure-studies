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
    run("issue-desk/reopen.py","--evaluate")
    for stage in ("authors","reader","evaluate"):
        run("printed-notice-desk/handoffs.py",stage)
    run("printed-notice-desk/forwarded_sources.py")
    run("printed-notice-desk/pdf_links.py")
    run("printed-notice-desk/publisher.py","--evaluate")
    run("office-clock-desk/clock.py","office-note")
    for batch in ("original-local","original-named","fresh-local","fresh-named","label-local","label-named"):
        run("office-clock-desk/clock.py",batch,"--evaluate")
    run("office-clock-desk/import_rows.py")
    for batch in ("working-link","issue-contents"):
        run("citation-desk/catalog.py",batch,"--evaluate")
    for prefix in ("","other-"):
        for batch in ("closed-export","look-up-link","closing-record"):
            run("issue-desk/closure_export.py",prefix+batch,"--evaluate")
    run("issue-desk/review_links.py")
    for batch in ("reply-from-export","reply-with-lookup","customer-readback"):
        run("issue-desk/customer_notes.py",batch)
    run("issue-desk/customer_notes.py","customer-readback","--evaluate")
    for batch in ("status-repeat","check-timeline","source-timeline","scope-readback"):
        run("issue-desk/closure_scope.py",batch)
    run("issue-desk/closure_scope.py","scope-readback","--evaluate")
    archive = HERE / "live-departure-desk" / "stream.jsonl.gz"
    run("live-departure-desk/stream.py")
    for batch in ("early-board","morning-board","later-board"):
        run("live-departure-desk/board.py",batch,archive)
        run("live-departure-desk/board_reader.py",batch,"register")
        run("live-departure-desk/board_reader.py",batch,"evaluate")
    run("live-departure-desk/vehicle_comparison.py")
    run("live-departure-desk/interval_replay.py")
    run("date-notice-desk/edition_checks.py")
    print("All completed desks matched their registered sources, evidence and results.")


if __name__=="__main__":
    main()
