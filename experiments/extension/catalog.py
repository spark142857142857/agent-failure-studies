"""Build or check the bilingual task index from recorded requests and replies."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
LABELS = {
    "matched": ("Matched registered checks", "등록 검사 일치"),
    "equivalent": ("Equivalent answer", "동등한 답"),
    "reference_issue": ("Reference issue", "참조 정답 문제"),
    "ambiguous": ("Ambiguous request or key", "요청·채점 기준 모호"),
    "instrument_limit": ("Reader cannot express the task", "판독기 표현 한계"),
    "inconclusive": ("Inconclusive", "판정 보류"),
    "observed_error": ("Observed task failure", "확인된 작업 실패"),
}

def read(path):
    return json.loads(path.read_bytes())

def clean(value):
    return re.sub(r"[\r\n]+", " ", value).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;").replace("<","&lt;").replace(">","&gt;")

def make_catalog():
    with (HERE / "adjudications.tsv").open(encoding="utf8", newline="") as f:
        notes = {int(row["task"]): row for row in csv.DictReader(f, delimiter="\t")}
    numbered = list(EXPERIMENTS.glob("[0-9]*-*"))
    folders = {int(s.name.split("-")[0]): s for s in numbered}
    assert len(numbered) == len(folders) and set(range(1,1001)).issubset(folders)
    used = set()
    outcomes, attempts = Counter(), Counter()
    pages = {}
    for start in range(201,1001,100):
        tables = [[], []]
        for n in range(start,start+100):
            study = folders[n]
            plan = read(study / "pilot.json")
            runs = {}
            for run in sorted((study / "runs").glob("*/01-desk/result.json")):
                batch = run.parent.parent.name
                record = read(run)
                assert record["status"] in ("completed", "interrupted")
                attempts[batch, record["status"]] += 1
                runs[batch] = record
                if batch != "pilot":
                    assert read(study / (batch+".json")) == plan
            primary = "pilot" if runs["pilot"]["status"] == "completed" else "recovery"
            evidence = runs[primary]
            assert evidence["status"] == "completed"
            flagged = not all(evidence["checks"].values())
            assert flagged == (n in notes), f"Review coverage: {n}"
            if flagged:
                used.add(n)
            verdict = notes[n]["verdict"] if flagged else "matched"
            outcomes[verdict] += 1
            source = plan.get("source_record", {})
            case = plan["cases"]["desk"]
            request = plan["desk"]["request"] if n>600 else source["question"] if n>400 else case["input"].rsplit("Question: ",1)[1]
            for lang, rows in enumerate(tables):
                stem = "../../"+study.name+"/"
                proof = stem+"runs/"+primary+"/01-desk/"
                refs = [
                    "["+("Plan","입력·기준")[lang]+"]("+stem+"pilot.json)",
                    "["+("Reply","원응답")[lang]+"]("+proof+"response.txt)",
                    "["+("Checks","판정")[lang]+"]("+proof+"result.json)",
                ]
                if primary == "recovery":
                    refs.append("["+("Interrupted","중단 기록")[lang]+"]("+stem+"runs/pilot/01-desk/result.json)")
                if "repeat" in runs:
                    refs.append("["+("Repeat","반복")[lang]+"]("+stem+"runs/repeat/01-desk/response.txt)")
                if source:
                    title = source["page_title"]
                    wiki = ("https://en.wikipedia.org/w/index.php?oldid="+source["article_revision"]
                            if "article_revision" in source else "https://en.wikipedia.org/wiki/"+quote(title.replace(" ","_"),safe=""))
                    context = "["+clean(title)+"]("+wiki+")"
                else:
                    context = clean(plan["desk"][("name","name_ko")[lang]])
                rows.append(f"| {n} | {context} · {clean(request)} | {LABELS[verdict][lang]} | {' · '.join(refs)} |")
        for lang, rows in enumerate(tables):
            suffix = ("",".ko")[lang]
            header = ("Task | Source and request | Outcome | Evidence", "번호 | 원자료와 요청 | 결과 | 근거")[lang]
            other = f"{start}-{start+99}"+(".ko.md",".md")[lang]
            intro = ("The outcome uses the first completed attempt. A repeat is a separate observation. Read the rationale for every flagged primary reply in the review ledger.",
                     "첫 완료 응답의 판정을 표시한다. 반복 실행은 별도 관찰이다. 검사가 표시한 불일치의 개별 판정 근거는 검토표에 있다.")[lang]
            page = f"# {('Tasks','작업')[lang]} {start}–{start+99}\n\n[{('한국어','English')[lang]}]({other}) · [{('1,000-task report','1,000건 결과')[lang]}](../../../reports/1000-tasks{suffix}.md)\n\n{intro} [TSV](../adjudications.tsv)\n\n| {header} |\n|---:|---|---|---|\n"
            pages[HERE/"catalog"/f"{start}-{start+99}{suffix}.md"] = page+"\n".join(rows)+"\n"
    assert used == set(notes)
    counts = {"tasks":sum(outcomes.values()), "first_completed":dict(sorted(outcomes.items())),
              "attempts":{b:{s:v for (batch,s),v in attempts.items() if batch==b} for b in sorted({b for b,s in attempts})}}
    pages[HERE/"counts.json"] = json.dumps(counts, indent=2,sort_keys=True)+"\n"
    return pages

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    for path, content in make_catalog().items():
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content.encode("utf8"))
        elif path.read_text(encoding="utf8") != content:
            raise ValueError(f"Stale catalog: {path}")
