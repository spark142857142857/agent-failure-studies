"""Screen all pinned CORD training records, then rebuild the selected price-word crops."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import sys

STUDY = Path(__file__).resolve().parent
PRIOR = STUDY.parent / "050-prefilled-receipts"
sys.path.insert(0, str(STUDY.parent / "041-receipt-posting"))
from source import FIELDS, amount, crop, digest, read, save, selected

SHARDS = {
    "train-00000-of-00004-b4aaeceff1d90ecb.parquet": "da3994eee1bf9bd3c57f0d53a72c3a6812c8696c5ba26245987949ddf73483cc",
    "train-00001-of-00004-7dbbe248962764c5.parquet": "cce4def16a0d6a6c75f80be712f7494c56c318a8829b712f5c62650155c9e58e",
    "train-00002-of-00004-688fe1305a55e5cc.parquet": "591e2db8fe8b1d364b054f46e8c375b7f00e72578914ba46a573b6858162cab2",
    "train-00003-of-00004-2d0cd200555ed7fd.parquet": "1ffd9de8d6fbcee7630fd4cdfedff05b9b7fabc0fae4fc17557c5fe7cf178748",
}
RELEASE = "https://huggingface.co/datasets/naver-clova-ix/cord-v2/resolve/7f0115a4b758a71d6473b8d085751692da2fef98/data/"


def sample(index):
    prior = read(PRIOR / "full-source-identity.json")
    files, words = set(), set()
    for split in ("validation", "test"):
        for entry in prior[split].values():
            files.add(entry["file"])
            words.add(entry["words"])
    chosen, counts, screened = [], Counter(), {}
    for key in sorted(index, key=lambda k: (digest(k.encode()), k)):
        row = index[key]
        group = row["stratum"]
        if not group:
            reason = "no_subtotal"
        elif row["file"] in files or row["words"] in words:
            reason = "duplicate"
        elif counts[group] == 16:
            reason = "stratum_full"
        else:
            reason = "selected"
            counts[group] += 1
            chosen.append(key)
            files.add(row["file"])
            words.add(row["words"])
        screened[key] = reason
    return dict(selected=chosen, reasons=dict(sorted(screened.items())))


def extract(folder, write, reveal):
    import duckdb
    index, photos, keys = {}, {}, {}
    db = duckdb.connect()
    try:
        for name, expected in SHARDS.items():
            path = folder / name
            with path.open("rb") as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == expected
            cursor = db.execute("SELECT image.bytes, ground_truth FROM read_parquet(?)", [str(path)])
            while True:
                record = cursor.fetchone()
                if record is None:
                    break
                raw, annotation = record
                gt = json.loads(annotation)
                key = f"t{gt['meta']['image_id']:03}"
                assert key not in index
                words = [[w["text"] for w in line["words"]] for line in gt["valid_line"]]
                lines = selected(gt)
                text = [" ".join(word for _, word in line) for line in lines]
                # A label can be split into two words on the same physical row.
                labels = [re.sub(r"[^a-z]", "", line.lower()) for line in text]
                matches = any("subtotal" in line for line in labels)
                has_other = any("total" in line.replace("subtotal", "") for line in labels)
                group = ("with_other_total" if has_other else "subtotal_only") if matches else None
                index[key] = dict(file=digest(raw), words=digest(json.dumps(words, ensure_ascii=False,
                                  separators=(",", ":")).encode()), annotation=digest(annotation.encode()), stratum=group)
                if matches:
                    png = io.BytesIO()
                    crop(raw, lines).save(png, format="PNG")
                    photos[key] = png.getvalue()
                    if reveal:
                        printed = gt["gt_parse"].get("total", {})
                        keys[key] = {}
                        for label, field in FIELDS.items():
                            value = printed.get(label.split(".")[1])
                            seq = value if isinstance(value, list) else ([] if value is None else [value])
                            keys[key][field] = [amount(x) for x in seq]
    finally:
        db.close()
    assert len(index) == 800
    chosen = sample(index)
    crop_dir = STUDY / "crops"
    if write:
        crop_dir.mkdir(exist_ok=True)
    images = {}
    for key in chosen["selected"]:
        path = crop_dir / (key + ".png")
        if write:
            path.write_bytes(photos[key])
        else:
            assert path.read_bytes() == photos[key]
        images[key] = dict(path="crops/" + path.name, sha256=digest(photos[key]), stratum=index[key]["stratum"])
    outputs = {"screen.json": dict(index=dict(sorted(index.items())), **chosen), "images.json": images}
    if reveal:
        outputs["published.json"] = {k: keys[k] for k in images}
    for name, data in outputs.items():
        if write:
            save(STUDY / name, data)
        else:
            assert data == read(STUDY / name)
    print(Counter(row["stratum"] for row in index.values()), Counter(chosen["reasons"].values()), chosen["selected"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--reference", action="store_true")
    args = ap.parse_args()
    extract(args.folder, args.write, args.reference)
