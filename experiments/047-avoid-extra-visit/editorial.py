"""Expose only message text during the editorial reading and then link its citations to source bytes."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from prepare import STUDY, read, save

CODES = {"TRIP", "FINISH", "BEFORE", "ASK", "NONE"}


def messages():
    plan = read(STUDY / "repeat-writers.json")
    order = sorted(enumerate(plan["sequence"], 1),
                   key=lambda x: sha256(("atlas-recipient-editorial/" + x[1]).encode()).digest())
    result = {}
    for position, (index, case) in enumerate(order, 1):
        folder = STUDY / "runs/repeat-writers" / f"{index:02}-{case}"
        raw = (folder / "response.txt").read_bytes()
        result[f"M{position:03}"] = (folder.name, case, raw)
    return result


def audit():
    messages_by_id = messages()
    editorial = read(STUDY / "editorial-readings.json")
    assert set(messages_by_id) == set(editorial)
    classified = read(STUDY / "evaluations/repeat-writers.json")["runs"]
    decisions = {row["case"]: row for row in classified}
    rows = []
    for masked, (run, case, raw) in messages_by_id.items():
        entry = editorial[masked]
        action, quotes = entry["action"], entry["quotes"]
        assert action in CODES and isinstance(quotes, list)
        assert quotes or action == "NONE"
        message = raw.decode()
        assert all(quote.strip() and quote in message for quote in quotes), masked
        primary = decisions[case]
        rows.append(dict(masked=masked, run=run, case=case, response_sha256=sha256(raw).hexdigest(),
                         editorial=action, quotes=quotes, state=primary["state"], arm=primary["arm"],
                         code=primary["code"], quote_reader=primary["quote_decision"]))
    return {"runs": rows}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("show", "write", "check"))
    parser.add_argument("--first", type=int, default=1)
    parser.add_argument("--last", type=int, default=128)
    args = parser.parse_args()
    if args.action == "show":
        for masked, (_, _, raw) in messages().items():
            if args.first <= int(masked[1:]) <= args.last:
                print(masked, raw.decode().strip(), "\n")
    else:
        data = audit()
        path = STUDY / "evaluations/editorial-comparison.json"
        if args.action == "write":
            save(path, data)
        else:
            assert read(path) == data
        print(Counter((r["state"], r["arm"], r["editorial"]) for r in data["runs"]))
