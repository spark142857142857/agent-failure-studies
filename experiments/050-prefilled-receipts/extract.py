"""Rebuild the validation receipt crops from original polygons, before consulting field keys."""
from argparse import ArgumentParser
import hashlib
import io
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY.parent / "041-receipt-posting"))
from source import FIELDS, amount, crop, digest, read, save, selected

ARCHIVE = "0d0f6dac11fdcc549de2746aa9f53136a3bc22a2a1aff2b0b847f7622ad60c15"


def extract(archive, write, reveal):
    import duckdb
    assert digest(archive.read_bytes()) == ARCHIVE
    index = {}
    reference = {}
    prior = read(STUDY.parent / "041-receipt-posting" / "source-records.json")
    prior_images = {r["full_image_sha256"] for r in prior.values()}
    if write:
        (STUDY / "crops").mkdir(exist_ok=True)
    db = duckdb.connect()
    for raw, annotation in db.execute("select image.bytes, ground_truth from read_parquet(?)", [str(archive)]).fetchall():
        gt = json.loads(annotation)
        receipt = f"v{gt['meta']['image_id']:03d}"
        pixels = io.BytesIO()
        crop(raw, selected(gt)).save(pixels, format="PNG")
        image = pixels.getvalue()
        path = "crops/"+receipt+".png"
        if write:
            (STUDY / path).write_bytes(image)
        else:
            assert (STUDY / path).read_bytes() == image
        source_hash = digest(raw)
        assert source_hash not in prior_images
        index[receipt] = dict(path=path, sha256=digest(image), source_sha256=source_hash,
                             annotation_sha256=digest(annotation.encode()))
        reference[receipt] = {}
        for category,field in FIELDS.items():
            value = gt["gt_parse"].get("total",{}).get(category.split(".")[1])
            values = [] if value is None else value if isinstance(value,list) else [value]
            reference[receipt][field] = [amount(s) for s in values]
    db.close()
    assert len(index)==100 and len({r["source_sha256"] for r in index.values()})==100
    for name, data in [("images.json",index),("published.json",reference)]:
        if name=="published.json" and not reveal:
            continue
        data = dict(sorted(data.items()))
        if write:
            save(STUDY / name,data)
        else:
            assert read(STUDY / name)==data
    print(len(index), "distinct validation images, no full-image hash in common with the test partition")

if __name__=="__main__":
    ap=ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("--write",action="store_true")
    ap.add_argument("--reference",action="store_true")
    args=ap.parse_args()
    extract(args.archive,args.write,args.reference)
