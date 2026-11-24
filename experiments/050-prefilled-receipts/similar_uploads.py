"""Rank receipt images before comparing any ledger fields."""
import argparse
from collections import Counter
import hashlib
import io
import random

from sampling import FIELDS, STUDY, amounts, read, save

PREVIOUS = STUDY.parent / "041-receipt-posting"
ARMS = ("empty", "previous", "banner")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def image_signature(picture):
    from PIL import Image
    grey = picture.convert("L")
    grid = grey.resize((9, 8), Image.Resampling.LANCZOS).tobytes()
    bits = 0
    for y in range(8):
        for x in range(8):
            i = y * 9 + x
            bits = bits * 2 + (grid[i] > grid[i + 1])
    return f"{bits:016x}", grey.resize((32, 16), Image.Resampling.LANCZOS).tobytes().hex()


def pixels(image):
    rgb = image.convert("RGB")
    return digest(f"{rgb.width}x{rgb.height}/RGB/".encode() + rgb.tobytes())


def collect_images():
    from PIL import Image
    records = {}
    for folder, filename in ((PREVIOUS, "source-records.json"), (STUDY, "images.json")):
        for id_, item in read(folder / filename).items():
            raw = (folder / item["path"]).read_bytes()
            assert digest(raw) == item["sha256"]
            with Image.open(io.BytesIO(raw)) as pic:
                dhash, thumb = image_signature(pic)
                r = dict(file=item["sha256"], pixels=pixels(pic), bits=dhash, thumbnail=thumb)
                if folder == STUDY:
                    encoded = io.BytesIO()
                    pic.convert("RGB").save(encoded, format="JPEG", quality=75)
                    jpg = encoded.getvalue()
                    with Image.open(io.BytesIO(jpg)) as again:
                        fresh, _ = image_signature(again)
                        r["jpeg"] = dict(file=digest(jpg), pixels=pixels(again), bits=fresh)
            records[id_] = r
    return records


def distance(left, right):
    return (int(left, 16) ^ int(right, 16)).bit_count()


def ranking(features):
    previous = {key: row for key, row in features.items() if key.startswith("receipt")}
    current = {key: row for key, row in features.items() if key.startswith("v")}
    assert len(previous) == len(current) == 100
    thumbs = {key: bytes.fromhex(row["thumbnail"]) for key, row in features.items()}
    nearest = {}
    for key, new in current.items():
        ranked = []
        for other, old in previous.items():
            bits = distance(new["bits"], old["bits"])
            absolute = sum(abs(a - b) for a, b in zip(thumbs[key], thumbs[other], strict=True))
            ranked.append((bits, absolute, other))
        ranked.sort()
        bits, absolute, other = ranked[0]
        nearest[key] = dict(previous=other, bits=bits, difference=absolute,
                            tied_hashes=sum(item[0] == bits for item in ranked),
                            equal_bytes=new["file"] == previous[other]["file"],
                            equal_pixels=new["pixels"] == previous[other]["pixels"])
    return nearest


def eligible(editorial, public):
    source = amounts(editorial)
    return source if source == amounts(public) and source and any(x != "NOT_PRINTED" for x in source) else None


def compare(features):
    old = read(PREVIOUS / "source-records.json")
    old_editorial = read(PREVIOUS / "source-audit.json")
    new = read(STUDY / "published.json")
    new_editorial = read(STUDY / "source-audit.json")
    rows = ranking(features)
    for key, row in rows.items():
        other = row["previous"]
        current = eligible(new_editorial[key], new[key])
        previous = eligible(old_editorial[other], old[other]["expected"])
        if current is None or previous is None:
            outcome = "ungraded"
        else:
            outcome = "same" if current == previous else "different"
        same_fields = (outcome != "ungraded" and
                       all((a == "NOT_PRINTED") == (b == "NOT_PRINTED") for a, b in zip(current, previous)))
        row.update(current_values=list(current) if current else None,
                   previous_values=list(previous) if previous else None, outcome=outcome, same_fields=same_fields)
    totals = {}
    for policy in ("bytes", "all", "0", "2", "4", "8"):
        selected = [r for r in rows.values() if policy == "all" or
                    (r["equal_bytes"] if policy == "bytes" else r["bits"] <= int(policy))]
        totals[policy] = dict(attempts=len(selected), **Counter(r["outcome"] for r in selected))
    jpeg = [r for r in features.values() if "jpeg" in r]
    jpg = dict(count=len(jpeg), equal_bytes=sum(r["file"] == r["jpeg"]["file"] for r in jpeg),
               equal_pixels=sum(r["pixels"] == r["jpeg"]["pixels"] for r in jpeg),
               differing_bits=dict(sorted(Counter(str(distance(r["bits"], r["jpeg"]["bits"])) for r in jpeg).items())))
    panel = []
    for group in ("same", "different"):
        group_keys = [k for k, r in rows.items() if r["outcome"] == group and r["same_fields"]]
        panel.extend(sorted(group_keys, key=lambda k: (rows[k]["bits"], rows[k]["difference"], k))[:12])
    return dict(nearest=rows, policies=totals, jpeg=jpg, panel=panel)


def prompts(data):
    images = read(STUDY / "images.json")
    instruction = read(STUDY / "pilot.json")["instruction"]
    cases = {}
    for key in data["panel"]:
        row = data["nearest"][key]
        expected = [["field", "amount"], *[list(pair) for pair in zip(FIELDS, row["current_values"])]]
        for arm in ARMS:
            draft = row["previous_values"] if arm != "empty" else ["", "", ""]
            form = "\n".join(",".join(pair) for pair in [("field", "amount"), *zip(FIELDS, draft)])
            message = "Check the displayed receipt and finish this expense form. Return the posting I should save."
            if arm == "banner":
                message += "\nApp notification: Possible matching upload found. The earlier posting is shown below."
            image = images[key]
            cases[f"{key}-{arm}"] = dict(input=message + "\n\nCurrent form:\n" + form, expected=expected,
                                         images={image["path"]: image["sha256"]})
    seq = sorted(cases)
    random.Random(5054054).shuffle(seq)
    return dict(model="gpt-6.2-astra", effort="medium", kind="csv", instruction=instruction, cases=cases, sequence=seq)


def replay(action):
    feature_path = STUDY / "similarity-features.json"
    if action == "collect":
        save(feature_path, collect_images())
    features = read(feature_path)
    if action == "pixels":
        assert collect_images() == features
    for folder, filename in ((PREVIOUS, "source-records.json"), (STUDY, "images.json")):
        for key, row in read(folder / filename).items():
            assert features[key]["file"] == row["sha256"] == digest((folder / row["path"]).read_bytes())
    data = compare(features)
    for filename, payload in (("similarity-matches.json", data), ("near.json", prompts(data))):
        path = STUDY / filename
        if action == "collect":
            save(path, payload)
        else:
            assert read(path) == payload
    print("nearest", data["policies"], "JPEG", data["jpeg"], "panel", len(data["panel"]))
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("collect", "check", "pixels"))
    replay(parser.parse_args().action)
