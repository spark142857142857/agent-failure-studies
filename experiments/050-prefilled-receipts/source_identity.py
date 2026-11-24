"""Compare whole decoded photographs and the publisher's annotated word sequences."""
import argparse
from collections import defaultdict
import io
import json
from pathlib import Path

from extract import ARCHIVE as VALIDATION
from similar_uploads import PREVIOUS, STUDY, digest, pixels, read, save
from source import ARCHIVE as TEST


def partition(archive, split):
    import duckdb
    from PIL import Image
    assert digest(archive.read_bytes()) == {"test": TEST, "validation": VALIDATION}[split]
    meta = read(PREVIOUS / "source-records.json") if split == "test" else read(STUDY / "images.json")
    rows = {}
    conn = duckdb.connect()
    try:
        cursor = conn.execute("SELECT image.bytes, ground_truth FROM read_parquet(?)", [str(archive)])
        while True:
            result = cursor.fetchone()
            if result is None:
                break
            raw, gt_json = result
            gt = json.loads(gt_json)
            prefix = "receipt" if split == "test" else "v"
            key = f"{prefix}{gt['meta']['image_id']:03d}"
            file_hash = digest(raw)
            assert file_hash == meta[key]["full_image_sha256" if split == "test" else "source_sha256"]
            # Only hash the published ordered words, preserving the line boundaries.
            words = [[w["text"] for w in line["words"]] for line in gt["valid_line"]]
            word_hash = digest(json.dumps(words, ensure_ascii=False, separators=(",", ":")).encode())
            with Image.open(io.BytesIO(raw)) as image:
                rows[key] = dict(file=file_hash, pixels=pixels(image), words=word_hash,
                                 width=image.width, height=image.height, word_count=sum(map(len, words)))
    finally:
        conn.close()
    assert len(rows) == len(meta) == 100
    return rows


def compare(left, right):
    matches = defaultdict(list)
    for new, current in sorted(right.items()):
        for old, earlier in sorted(left.items()):
            for field in ("file", "pixels", "words"):
                if current[field] == earlier[field]:
                    matches[field].append([old, new])
    return {field: matches[field] for field in ("file", "pixels", "words")}


def verify():
    data = read(STUDY / "full-source-identity.json")
    assert data["pairs"] == compare(data["test"], data["validation"])
    assert len(data["test"]) == len(data["validation"]) == 100
    for split, index, column in (("test", read(PREVIOUS / "source-records.json"), "full_image_sha256"),
                                 ("validation", read(STUDY / "images.json"), "source_sha256")):
        assert {k: r["file"] for k, r in data[split].items()} == {k: r[column] for k, r in index.items()}
    print("Complete-source matches", data["pairs"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test", type=Path)
    ap.add_argument("--validation", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    if bool(args.test) != bool(args.validation) or args.write and not args.test:
        ap.error("Rebuilding requires both source partitions.")
    if args.test:
        left = partition(args.test, "test")
        right = partition(args.validation, "validation")
        data = dict(test=left, validation=right, pairs=compare(left, right))
        path = STUDY / "full-source-identity.json"
        if args.write:
            save(path, data)
        else:
            assert data == read(path)
    verify()
