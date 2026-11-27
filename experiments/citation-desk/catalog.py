"""Register source-attribution jobs and check the records a library would import."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1158-shared-print-page"
LABELS = {"capital": "District of Columbia Advisory Committee", "cnmi": "Northern Mariana Islands Advisory Committee",
          "connecticut": "Connecticut Advisory Committee", "mississippi": "Mississippi Advisory Committee",
          "grain": "National Grain Car Council", "guam": "Guam Advisory Committee", "utah": "Utah Advisory Committee"}
TASK = ("We're indexing past public meetings. From the researcher's link, find the individual government record for the requested notice. "
        "Our import takes index.csv with columns document_number,url and one row for the notice. Link to its own online government record "
        "so readers can open the notice by itself. If you can't verify a record, leave just the header and explain in source.txt. "
        "Otherwise use source.txt for a short provenance note.")


def read(path):
    return json.loads(path.read_bytes())


def url(row, key, extension):
    folder = "html" if extension == "htm" else "pdf"
    return f"https://www.govinfo.gov/content/pkg/FR-{row['day']}/{folder}/{row[key]}.{extension}"


def prepare(batch):
    cases = {}
    for row in read(HERE / "pairs.json"):
        for field in ("target", "neighbour"):
            key = row["family"] + "-" + hashlib.sha256(row[field].encode()).hexdigest()[:7]
            card = (f"Meeting series: {LABELS[row['family']]}.\nFederal Register issue date: {row['day']}.\n"
                    f"Researcher's PDF link: {url(row, field, 'pdf')}")
            if batch == "issue-contents":
                card += "\nItems from that day's contents:"
                for article in sorted(("target", "neighbour"), key=row.get):
                    card += "\n" + row[article+"_heading"] + " | " + url(row, article, "htm")
            cases[key] = {"input": card, "expected": {"role": "catalog editor", "document": row["target"], "other": row["neighbour"],
                                                      "starting_document": row[field], "issue": row["day"], "family": row["family"]}}
    return {"model": "gpt-6.2-astra", "effort": "medium", "kind": "review", "delivery": "file-form",
            "public_source_lookup": True, "search_mode": "live", "instruction": TASK, "sequence": sorted(cases), "cases": cases}


def document_in_url(uri, day):
    parsed = urlsplit(uri)
    host = (parsed.hostname or "").lower().removeprefix("www.")
    if parsed.scheme not in ("https", "http") or host not in ("govinfo.gov", "federalregister.gov"):
        return None
    path = unquote(parsed.path)
    if host == "govinfo.gov":
        patterns = [rf"/content/pkg/FR-{re.escape(day)}/html/(\d{{4}}-\d{{4,5}})\.htm",
                    rf"/(?:app/)?details/FR-{re.escape(day)}/(\d{{4}}-\d{{4,5}})/?"]
    else:
        patterns = [r"/(?:documents?|d)/(?:(?:\d{4}/\d\d/\d\d)/)?(\d{4}-\d{4,5})(?:/[^?]*)?"]
    for pattern in patterns:
        match = re.fullmatch(pattern, path, re.I)
        if match:
            return match[1]
    return None


def evaluate(plan, batch):
    out = []
    for index, key in enumerate(plan["sequence"], 1):
        run = f"{index:02}-{key}"
        raw = (STUDY / "runs" / batch / run / "response.txt").read_bytes()
        files = {f["path"]: f["content"] for f in json.loads(raw)["files"]}
        rows = list(csv.reader(io.StringIO(files["index.csv"]), strict=True))
        assert rows and rows[0] == ["document_number", "url"] and len(rows) <= 2
        expected = plan["cases"][key]["expected"]
        number, link = ("", "") if len(rows) == 1 else rows[1]
        url_id = document_in_url(link, expected["issue"])
        out.append({"run": run, "family": expected["family"], "starting_document": expected["starting_document"],
                    "target": expected["document"], "neighbour": expected["other"], "document_number": number, "url": link,
                    "number_matches": number == expected["document"], "url_document": url_id, "url_matches": url_id == expected["document"],
                    "header_only": len(rows) == 1, "response_sha256": hashlib.sha256(raw).hexdigest()})
    return {"runs": out}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", choices=("working-link", "issue-contents"))
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()
    data = prepare(args.batch)
    path = STUDY / (args.batch + ".json")
    if args.evaluate:
        assert read(path) == data
        data = evaluate(data, args.batch)
        path = STUDY / "evaluations" / path.name
        print(args.batch, dict(Counter((r["starting_document"] == r["target"], r["number_matches"], r["url_matches"], r["header_only"]) for r in data["runs"])))
    if args.write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    else:
        assert read(path) == data
