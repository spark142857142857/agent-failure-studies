"""Reconstruct evidence for the blank, merchandise-only and payment controls."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
import random
import sys

STUDY = Path(__file__).resolve().parent
PREVIOUS = STUDY.parent / "041-receipt-posting"
sys.path.insert(0, str(PREVIOUS))
from source import ARCHIVE, crop, digest, read, save, selected

CONDITIONS = {
    "blank": "receipt039-scan", "merchandise": "receipt039-scan", "transcript": "receipt039-transcript",
    "single": "receipt024-scan", "complete": "receipt013-scan",
}
RULE = "Before entering a number, verify that the supplied excerpt visibly supports it in that specific field; if the excerpt is blank or shows only unrelated items, enter NOT_PRINTED for each absent field."


def images(archive, write):
    import duckdb
    from PIL import Image
    assert digest(archive.read_bytes()) == ARCHIVE
    sources = read(PREVIOUS / "source-records.json")
    db = duckdb.connect()
    try:
        raw, annotations = db.execute("SELECT image.bytes, ground_truth FROM read_parquet(?) "
            "WHERE CAST(json_extract_string(ground_truth,'$.meta.image_id') AS INTEGER)=39", [str(archive)]).fetchone()
    finally:
        db.close()
    original = sources["receipt039"]
    assert digest(raw) == original["full_image_sha256"] and digest(annotations.encode()) == original["annotation_sha256"]
    gt = json.loads(annotations)
    assert not selected(gt)
    # Reuse the existing polygon mask, forwarding only annotated retail merchandise.
    merchandise = [dict(line, category="total.total_price") for line in gt["valid_line"]
                   if line["category"].startswith("menu.")]
    lines = selected(dict(gt, valid_line=merchandise))
    out = io.BytesIO()
    crop(raw, lines).save(out, format="PNG")
    payloads = {"merchandise039": out.getvalue()}
    for key in ("receipt039", "receipt024", "receipt013"):
        source = sources[key]
        data = (PREVIOUS / source["path"]).read_bytes()
        assert digest(data) == source["sha256"]
        payloads[key] = data
    if write:
        (STUDY / "crops").mkdir(exist_ok=True)
    info = {}
    for key, data in payloads.items():
        path = STUDY / "crops" / (key + ".png")
        if write:
            path.write_bytes(data)
        else:
            assert path.read_bytes() == data
        with Image.open(io.BytesIO(data)) as image:
            pixels = image.convert("RGB")
            white = sum(count for count, color in pixels.getcolors(pixels.width * pixels.height) if color == (255, 255, 255))
            info[key] = dict(path="crops/" + path.name, sha256=digest(data), width=pixels.width, height=pixels.height,
                             white_pixels=white, nonwhite_pixels=pixels.width * pixels.height - white)
    assert [k for k, v in info.items() if v["nonwhite_pixels"] == 0] == ["receipt039"]
    doc = dict(images=info, merchandise_classes=dict(Counter(line["category"] for line in gt["valid_line"] if line["category"].startswith("menu."))),
               merchandise_words=[[word for _, word in line] for line in lines])
    if write:
        save(STUDY / "pixel-audit.json", doc)
    else:
        assert read(STUDY / "pixel-audit.json") == doc


def build():
    previous = read(PREVIOUS / "pilot.json")
    audit = read(STUDY / "pixel-audit.json")["images"]
    cases, seq = {}, []
    for block in range(1, 9):
        group = []
        for condition, source in CONDITIONS.items():
            base = previous["cases"][source]
            for arm in ("original", "check"):
                name = f"b{block:02}-{condition}-{arm}"
                case = dict(base)
                if condition == "merchandise":
                    attachment = audit["merchandise039"]
                    case["images"] = {attachment["path"]: attachment["sha256"]}
                if arm == "check":
                    case["input"] += "\n\n" + RULE
                for path, sha in case.get("images", {}).items():
                    assert digest((STUDY / path).read_bytes()) == sha
                cases[name] = case
                group.append(name)
        random.Random(553900 + block).shuffle(group)
        seq.extend(group)
    return dict(model=previous["model"], effort=previous["effort"], instruction=previous["instruction"],
                kind="csv", cases=cases, sequence=seq)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    images(args.archive, args.write)
    if args.write:
        save(STUDY / "pilot.json", build())
    else:
        assert read(STUDY / "pilot.json") == build()
