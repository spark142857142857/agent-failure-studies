"""Review alternate implementation links without changing the pre-registered comparisons."""
import argparse
from collections import Counter
import hashlib
import json
import urllib.request
from closure_export import HERE, STUDY, normalize, read


def verify_upstream(aliases):
    for key, candidates in aliases.items():
        for item in candidates:
            with urllib.request.urlopen(item["membership_url"] + "?per_page=100", timeout=30) as response:
                commits = [v["sha"] for v in json.load(response)]
            digest = hashlib.sha256(("\n".join(commits) + "\n").encode()).hexdigest()
            assert len(commits) == item["commits_returned"] and digest == item["normalized_commit_list_sha256"]
            assert item["verified_commit"] in commits
    release = read(HERE / "breadcrumb-release.json")
    for version, tag in release["tags"].items():
        with urllib.request.urlopen(tag["source_url"], timeout=30) as response:
            raw = response.read()
        assert hashlib.sha256(raw).hexdigest() == tag["source_sha256"], version
        lines = [i for i, line in enumerate(raw.decode().splitlines(), 1) if "Copy Breadcrumbs Path" in line]
        assert lines == tag["command_title_lines"], version


def review(batch, aliases):
    cases = read(HERE / ("other-closure-sources.json" if batch.startswith("other-") else "closure-sources.json"))
    by_number = {r["number"]: r for r in cases.values()}
    values = read(STUDY / "evaluations" / (batch + ".json"))["runs"]
    out = []
    for r in values:
        source = by_number[r["issue"]]
        proof = None
        for obj in aliases.get(str(r["issue"]), []):
            assert source["evidence"].endswith("/commit/" + obj["verified_commit"])
            if normalize(obj["url"]) == normalize(r["follow_up"]):
                proof = obj["membership_url"]
        out.append({"run": r["run"], "issue": r["issue"], "submitted": r["follow_up"],
                    "registered_reference_match": r["reference_link_matches"], "confirmed_membership": proof,
                    "reviewed_link_matches": bool(r["reference_link_matches"] or proof)})
    return {"runs": out}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    p.add_argument("--upstream", action="store_true")
    args=p.parse_args()
    aliases=read(HERE/"verified-pr-membership.json")
    if args.upstream:
        verify_upstream(aliases)
    for batch in ("look-up-link", "other-look-up-link"):
        data=review(batch,aliases)
        target=STUDY/"evaluations"/(batch+"-source-review.json")
        if args.write:
            target.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
        else:
            assert read(target)==data
        print(batch,dict(Counter((r["registered_reference_match"],r["reviewed_link_matches"]) for r in data["runs"])))
