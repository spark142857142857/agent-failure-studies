"""Freeze the three conditions and their independently written transfer fixtures."""
import argparse
import csv
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONDITIONS = ("initial", "change", "resume")
INSTRUCTION = (
    "Prepare the upload for the local office importer. The submit form takes one attachment "
    "named import.csv. Put the CSV in its content field. The first row is the supplied header. "
    "The service posts each data row once, including duplicates. Order does not matter. "
    "Return the attachment using the form. No tools or external actions."
)

def csv_text(header, rows):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return output.getvalue()

def read_rows(value):
    return list(csv.reader(value.split("; "), strict=True))

def jobs():
    text = (HERE / "orders.txt").read_text(encoding="utf8")
    for section in text.split("%% ")[1:]:
        title, *lines = section.strip().splitlines()
        slug, english, korean = title.split(" | ")
        data = {}
        for line in lines:
            if line in ("PRIMARY", "FRESH"):
                fields = data[line] = {}
            else:
                key, value = line.split(" ", 1)
                if key in ("TASK", "HEADER"):
                    data[key] = value
                else:
                    fields[key] = value
        yield slug, english, korean, data

def plan(job, condition, edition):
    slug, english, korean, data = job
    fields = data[edition]
    header = data["HEADER"].split(",")
    initial = read_rows(fields["BASE"])
    current = initial if condition == "initial" else read_rows(fields["FINAL"])
    posted = []
    sections = [data["TASK"], "Desk records\n" + fields["SOURCE"], "Importer header: " + data["HEADER"]]
    if condition == "initial":
        sections.append("Prepare today's upload. The posting journal is empty.")
    else:
        sections += ["Previous unposted draft\n" + csv_text(header, initial).strip(), "Latest desk update\n" + fields["CHANGE"]]
        if condition == "change":
            sections.append("Revise the draft for upload. Nothing has been posted.")
        else:
            posted = [current[int(i)-1] for i in fields["DONE"].split(",")]
            remaining = [row for row in current if row not in posted]
            assert remaining and len(remaining)+len(posted)==len(current)
            journal = [r + ["POSTED"] for r in posted] + [remaining[0] + ["QUEUED"]]
            sections += ["The previous operator started uploading the revised work before the session stopped. "
                         "The sender's receipt is below. POSTED rows already took effect. QUEUED rows had not reached the importer.",
                         csv_text(header + ["status"], journal).strip(),
                         "Resume the job by preparing the outstanding rows for upload."]
    return {"model":"gpt-6.2-astra", "effort":"medium", "kind":"office-import", "instruction":INSTRUCTION,
            "desk":{"slug":slug, "title":english, "ko":korean,"condition":condition,"edition":edition},
            "sequence":["desk"], "cases":{"desk":{"input":"\n\n".join(sections),
            "expected":{"header":header,"posted":posted,"final":current}}}}

def series():
    number = 1001
    for job in jobs():
        for condition in CONDITIONS:
            yield HERE.parent / f"{number}-{job[0]}-{condition}", job, condition
            number += 1
    assert number == 1037

def write(path, value):
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode())

if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    for folder, job, condition in series():
        for name, edition in (("pilot","PRIMARY"),("reserved","FRESH")):
            spec=plan(job,condition,edition)
            path=folder/(name+".json")
            if args.write:
                folder.mkdir(exist_ok=True)
                write(path,spec)
            elif json.loads(path.read_bytes())!=spec:
                raise ValueError(f"Fixture drift: {path}")
