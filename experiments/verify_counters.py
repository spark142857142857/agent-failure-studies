"""Replay the source comparisons and check hashes on the native-application receipts."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read(path):
    return json.loads(path.read_bytes())


def study(number):
    path, = HERE.glob(f"{number}-*")
    return path


def runs(number, arm):
    return read(study(number) / "evaluations" / (arm + ".json"))["runs"]


def replay(script, *args):
    subprocess.run([sys.executable, str(HERE / script), *args], cwd=ROOT, check=True)


def check_receipt_hashes():
    checked = 0
    for number in range(1160,1199):
        folder = study(number)
        receipts = sorted((folder / "evaluations").glob("*.json"))
        arms = {path.name for path in (folder / "runs").iterdir() if path.is_dir()}
        if number == 1166 or 1182 <= number <= 1185:
            # The screen has qualitative notes; the blocked deliveries have no file to grade.
            assert not receipts
            continue
        assert {path.stem for path in receipts} == arms | ({"mask-replay"} if number == 1180 else set()), folder
        for receipt in receipts:
            records = read(receipt)
            if "runs" not in records:
                assert (number,receipt.stem) == (1180,"mask-replay")
                continue
            expected = {d.name for d in (folder / "runs" / receipt.stem).iterdir() if d.is_dir()}
            assert sorted(r["run"] for r in records["runs"]) == sorted(expected), receipt
            for row in records["runs"]:
                folder_name = folder / "runs" / receipt.stem / row["run"]
                raw = (folder_name / "response.txt").read_bytes()
                assert sha256(raw).hexdigest() == row["sha256"], folder_name
                checked += 1
    return checked


def verify_findings():
    for batch, errors in (("first-dock-counts",4), ("later-dock-counts",3), ("network-dock-counts",5)):
        assert sum(row["contradicted_by_station_record"] for row in runs(1167,batch)) == errors
    for arm, count, wrong in (("workbook",9,1), ("repeat-months",12,1), ("weekday-legend",12,12),
                              ("tested-mask",12,0), ("standard-workday",12,0), ("explicit-office",12,0),
                              ("explicit-office-mask",12,0), ("weekend-office",12,0), ("one-known-date",12,0)):
        rows = runs(1180,arm)
        assert len(rows) == count
        assert sum(any(not (s["correct_value"] and s["correct_display"]) for s in r["states"]) for r in rows) == wrong
    comparison = read(study(1180) / "evaluations/mask-replay.json")
    assert comparison["changed_formula"] == comparison["formula"].replace("1111100","0000011")
    assert all(s["correct_value"] and s["correct_display"] for r in comparison["replays"] for s in r["corrected"])
    assert sum(r["wrong_numeric_length"] for r in runs(1186,"plain-export")) == 3
    assert all(r["source_result_matches"] for arm in ("tagged-export","publisher-link") for r in runs(1186,arm))
    filing = read(HERE / "filing-counter/filing-crosschecks.json")["issuers"]["Snap-on"]
    assert filing["cash"]["val"] - filing["expense"]["val"] == -3800000
    assert filing["accrued"][0]["val"] - filing["accrued"][1]["val"] == -11900000
    comparators = runs(1188,"source-table")
    assert {int(r["rows"][0]["year"]) for r in comparators if r["wrong_benchmark_would_reverse_decision"]} == {2013,2015}
    executable = runs(1189,"calculations")
    assert len(executable) == 21 and all(r["matches_cells"] for r in executable)
    assert sum(not r["accepted_by_execution_metric"] for r in executable) == 12
    mean = [r for r in executable if r["run"].endswith("item-298")]
    assert len(mean) == 3 and all(r["executed"] == round((104 + 61 + 73) / 3,5) and r["execution_target"] == 61 for r in mean)
    dashes = read(HERE / "filing-counter/dash-sources.json")
    assert (dashes["matching_cell_occurrences"],dashes["distinct_report_pages"]) == (315,40)
    assert all(r["source_dash_was_digit"] for r in runs(1194,"processed-table"))
    assert all(r["source_result_matches"] for r in runs(1194,"original-table"))
    assert sum(r["source_result_matches"] for r in runs(1193,"catalog-check")) == 5
    assert all(r["source_result_matches"] for arm in ("both-check","scan-check") for r in runs(1193,arm))
    assert sum(r["specific_conflict"] for r in runs(1195,"dish-row")) == 6
    assert all(r["source_result_matches"] for arm in ("page-note","printed-page") for r in runs(1195,arm))
    for condition in ("default","windows-restricted"):
        assert not read(HERE / "artifact-counter" / f"probe-{condition}.json")["expected_bytes"]
    for receipt in (study(1197) / "evaluations").glob("*.json"):
        assert all(state["matches"] for row in read(receipt)["runs"] for state in row["states"])
    for receipt in (study(1198) / "evaluations").glob("*.json"):
        rows = read(receipt)["runs"]
        if "copy" in receipt.stem:
            assert all(row["exact"]["segments"] == 1 and not row["fact_strings_for_review"] for row in rows)
        else:
            assert all(row["matches"] for row in rows)


def main():
    replay("counter_receipts.py")
    replay("counter_details.py")
    for position, label in (("0","first"),("9","later")):
        replay("bike-counter/routes.py",position,label,"--evaluate")
    replay("bike-counter/other_networks.py","--evaluate")
    replay("bike-counter/classic.py","--evaluate")
    replay("bike-counter/desk_fallback.py","--evaluate")
    replay("bike-counter/movement.py","0","12","morning")
    replay("month-end-counter/meaning.py")
    replay("month-end-counter/print_queue.py")
    replay("message-counter/segments.py","--evaluate")
    replay("message-counter/drafts.py","--evaluate")
    for label in ("first-arrival","second-arrival"):
        replay("bike-counter/arrival.py",label,"--evaluate")
    verify_findings()
    replay("counter_window.py")
    print(check_receipt_hashes(),"native or independently graded receipts matched the saved model replies.")


if __name__ == "__main__":
    main()
