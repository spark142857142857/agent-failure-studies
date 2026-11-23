"""Cross-check a registered slice using the upstream SQuAD2 evaluation script."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from external import DIGEST, STUDY

SCORER_SHA = "710840ce2c2c61716334c056777032f24660b83eb9869a451036e6a24d8103c4"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--scorer", type=Path, required=True)
    ap.add_argument("--batch", default="pilot")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    source = args.source.read_bytes()
    if hashlib.sha256(source).hexdigest() != DIGEST or hashlib.sha256(args.scorer.read_bytes()).hexdigest() != SCORER_SHA:
        raise ValueError("Downloaded source or scorer differs from the referenced revision")
    plan = json.loads((STUDY / (args.batch + ".json")).read_text(encoding="utf8"))
    predictions = {}
    accumulated = 0
    for i, key in enumerate(plan["sequence"], 1):
        folder = STUDY / "runs" / args.batch / f"{i:02}-{key}"
        record = json.loads((folder/"result.json").read_text(encoding="utf8"))
        if record["status"] != "completed":
            continue
        response = (folder / "response.txt").read_text(encoding="utf8").strip()
        predictions[key] = "" if response == "NOT STATED" else response
        accumulated += record["checks"]["normalized_exact"]
    dataset = json.loads(source)
    for article in dataset["data"]:
        for paragraph in article["paragraphs"]:
            paragraph["qas"] = [q for q in paragraph["qas"] if q["id"] in predictions]
    with tempfile.TemporaryDirectory(prefix="atlas-squad-score-") as temp:
        work = Path(temp)
        (work/"data.json").write_text(json.dumps(dataset), encoding="ascii")
        (work/"pred.json").write_text(json.dumps(predictions), encoding="ascii")
        subprocess.run([sys.executable,str(args.scorer.resolve()),"data.json","pred.json","-o","metrics.json"],
                       cwd=work, check=True)
        result = json.loads((work/"metrics.json").read_text())
    assert result["total"] == len(predictions)
    assert abs(result["exact"] - 100*accumulated/len(predictions)) < 1e-9
    target = STUDY / ("official-" + args.batch + ".json")
    if args.write:
        target.write_bytes((json.dumps(result,indent=2)+"\n").encode())
    else:
        assert json.loads(target.read_text()) == result
    print(args.batch, result)


if __name__ == "__main__":
    main()
