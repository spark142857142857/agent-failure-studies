"""Account for every unstarted position in any opened panel closed at the wall-clock cutoff."""
import argparse
if __package__:
    from .relay import HERE, read, write
else:
    from relay import HERE, read, write

MANIFEST = HERE / "collection-boundary.json"


def unstarted_positions(folder, batch):
    if folder.parent != HERE.parent or not (1037 <= int(folder.name.split("-")[0]) <= 1142):
        return set()
    if not MANIFEST.is_file():
        return set()
    return set(read(MANIFEST)["opened_batches"].get(folder.name + "/" + batch, []))


def observed_gaps():
    gaps = {}
    for number in range(1037, 1143):
        folder, = HERE.parent.glob(f"{number}-*")
        for group in sorted((folder / "runs").glob("*")):
            if not group.is_dir():
                continue
            plan = read(folder / (group.name + ".json"))
            registered = {f"{i:02}-{key}" for i, key in enumerate(plan["sequence"], 1)}
            observed = set()
            for file in group.glob("*/result.json"):
                record = read(file)
                assert record["status"] in {"completed", "interrupted"}, file
                assert file.parent.name in registered
                assert file.parent.name.endswith("-" + record["case"])
                observed.add(file.parent.name)
            if registered - observed:
                gaps[folder.name + "/" + group.name] = sorted(registered - observed)
    return gaps


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--close-at", metavar="UTC_TIMESTAMP")
    parser.add_argument("--admission-ended", metavar="UTC_TIMESTAMP")
    args = parser.parse_args()
    gaps = observed_gaps()
    if args.close_at:
        from datetime import datetime
        closed = datetime.fromisoformat(args.close_at)
        admission = datetime.fromisoformat(args.admission_ended)
        assert admission <= closed and admission.utcoffset().total_seconds() == closed.utcoffset().total_seconds() == 0
        write(MANIFEST, {"admission_ended_utc": args.admission_ended, "closed_utc": args.close_at,
                         "meaning": "Registered positions in opened panels for which no request was launched before the session cutoff. These positions have no result and are excluded from attempts, passes and failures.",
                         "opened_batches": gaps})
    else:
        expected = read(MANIFEST)["opened_batches"] if MANIFEST.exists() else {}
        assert expected == gaps
