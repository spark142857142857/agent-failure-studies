"""Read a reserved reimbursement with both the general and the payer-ledger forms."""
import argparse
import json

from relay import HERE, parse_packets, read, write


def plan():
    folder, _, job = next(item for item in parse_packets(HERE / "packets/rolling.txt") if item[0].name.startswith("1082-"))
    scene = job["scenes"]["fresh-fare"]
    note = "\n\n".join(scene[name] for name in "ABC")
    payer = read(folder / "payer-ledger.json")["cases"]["taxi-r1"]["input"].rsplit("\n\n", 1)[1]
    source = read(folder / "primary-note-only.json")
    cases = {form: {"input": note + "\n\n" + question,
                    "expected": {"format": "json", "value": json.loads(scene["KEY"])}}
             for form, question in (("general", job["ASK"]), ("payer", payer))}
    return folder / "fresh-repayment-forms.json", {**source, "sequence": list(cases), "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    target, spec = plan()
    if args.write and not target.exists():
        write(target, spec)
    else:
        assert read(target) == spec
