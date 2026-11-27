"""Compare two independent deliveries on the same workbook, retaining all reference outcomes."""
import argparse
from collections import Counter

from relay import HERE, ROOT, read, write


def judgment(measurement):
    if measurement["status"] != "measured":
        return measurement["status"]
    return "differs" if measurement["differences"] else "matches"


def compare():
    rows = []
    totals = Counter()
    previewed_jobs = 0
    for number in range(1093, 1131):
        folder, = HERE.parent.glob(f"{number}-*")
        first, = read(folder / "evaluations/pilot-files.json")["runs"]
        deliveries = {}
        previews = Counter()
        for file in sorted((folder / "evaluations").glob("desk-*.json")):
            for row in read(file)["runs"]:
                run_path = folder / "runs" / file.stem / row["run"]
                book = read(run_path / "result.json")["case"]
                if row["decision"] == "preview":
                    previews[book] += 1
                elif row["decision"] == "delivered":
                    assert book not in deliveries
                    deliveries[book] = (row, run_path)
        assert set(deliveries) == {"book1", "book2"}, folder
        previewed_jobs += len(previews)
        interactive, run_path = deliveries["book1"]
        for book in ("book1", "book2", "book3"):
            single = judgment(first["tests"][book])
            sheet = judgment(interactive["tests"][book])
            totals[(book, single, sheet)] += 1
            rows.append({
                "study": number, "evaluated_on": book,
                "single_delivery": single, "interactive_delivery": sheet,
                "previews_before_interactive_delivery": previews["book1"],
                "single_measurement": (folder / "evaluations/pilot-files.json").relative_to(ROOT).as_posix(),
                "interactive_response": (run_path / "response.txt").relative_to(ROOT).as_posix(),
            })
    return {
        "scope": "Both authors saw book1. Single delivery was recalculated in the original packages, and interactive delivery in the typed cell-map reader. See forum-source.md for the comparison of these readers.",
        "previewed_jobs_out_of_76": previewed_jobs,
        "counts": [{"book": book, "single": single, "interactive": sheet, "requests": count}
                   for (book, single, sheet), count in sorted(totals.items())],
        "pairs": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    destination = ROOT / "reports/fieldwork-excel-pairs.json"
    comparison = compare()
    if args.write:
        write(destination, comparison)
    else:
        assert read(destination) == comparison
