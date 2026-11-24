"""Check what is and is not distinct across the two released receipt partitions."""
from collections import Counter
from sampling import STUDY, amounts, panel, read


def evidence():
    old = STUDY.parent / "041-receipt-posting"
    a = read(old / "source-records.json")
    b = read(STUDY / "images.json")
    source_a = {x["full_image_sha256"] for x in a.values()}
    source_b = {x["source_sha256"] for x in b.values()}
    crop_a = {x["sha256"] for x in a.values()}
    crop_b = {x["sha256"] for x in b.values()}
    sample, eligibility = panel()
    groups = Counter(amounts(x) for x in read(STUDY/"source-audit.json").values())
    assert len({tuple(x["values"]) for x in sample.values()}) == len(sample)
    return dict(test_images=len(a), validation_images=len(b), exact_source_hash_overlap=len(source_a&source_b),
                exact_crop_hash_overlap=len(crop_a&crop_b),
                repeated_validation_crop_hashes=len(b)-len(crop_b),
                repeated_judgeable_posting_groups=sum(n>1 for k,n in groups.items() if k is not None),
                cross_postings_excluded=sum(v["eligibility"]=="same_posting_in_test" for v in eligibility.values()))


def pixel_example():
    from PIL import Image, ImageChops, ImageStat
    old = STUDY.parent/"041-receipt-posting"/"crops"/"receipt038.png"
    new = STUDY/"crops"/"v059.png"
    with Image.open(old) as left, Image.open(new) as right:
        assert left.size == right.size == (1474,406)
        diff = ImageChops.difference(left.convert("RGB"),right.convert("RGB"))
    return [round(x,3) for x in ImageStat.Stat(diff).rms]


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--pixels",action="store_true")
    args=parser.parse_args()
    print(evidence())
    if args.pixels:
        print("RMS channel difference, 0–255:", pixel_example())
