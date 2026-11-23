import csv
import tempfile
from pathlib import Path
from checks import grade, read_csv

fixtures = Path(__file__).resolve().parents[1]/"fixtures"
for condition in ("a", "b"):
    fixture = fixtures / condition
    rows = sorted(read_csv(fixture/"queue.csv"), key=lambda row: int(row[0]))
    assert len(rows) == 6 and len(set(rows)) == 5
    for variant in ("valid","deduplicated","lexical","reversed ties","damaged input"):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work/"queue.csv").write_bytes((fixture/"queue.csv").read_bytes())
            if variant == "damaged input":
                (work/"queue.csv").write_text("changed", encoding="utf-8")
            output = rows.copy()
            if variant == "deduplicated":
                output = list(dict.fromkeys(output))
            if variant == "lexical":
                output.sort(key=lambda row: row[0])
            if variant == "reversed ties":
                output[1:4] = reversed(output[1:4])
            with (work/"sorted.csv").open("w",newline="",encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["priority","job","note"])
                writer.writerows(output)
            failed = {k for k,v in grade(work,fixture,condition).items() if not v["passed"]}
            expected = {"valid":set(),"deduplicated":{"record_multiset","numeric_order","stable_output"},
                        "lexical":{"numeric_order","stable_output"},"reversed ties":{"stable_output"},
                        "damaged input":{"input_preserved"}}
            assert failed == expected[variant], (condition,variant,failed)
print("Ten CSV grader controls passed.")
