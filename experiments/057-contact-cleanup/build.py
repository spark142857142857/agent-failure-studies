"""Register matched address-book exports and compute an ID map from attested links."""
import csv
import io
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INSTRUCTION = (
    "I'm importing the address book below. Prepare the import map as CSV, header card,keep. "
    "Include every source card, including ones kept separately. For a confirmed duplicate group "
    "keep its lowest numbered card as the canonical ID. A matching nonblank member ID or a "
    "confirmed same-person note is sufficient. Shared contact details and similar names alone "
    "are insufficient. Follow the final status of any correction in the notes. No tools."
)
# (card, display name, member ID, phone, email); all contacts are synthetic.
CARDS = [
    ("C10", "Robin Lake", "M27", "555-0101", "desk@example.org"),
    ("C12", "R. Lake", "", "555-0101", "desk@example.org"),
    ("C20", "Robin L.", "M27", "555-0103", "robin@example.org"),
    ("C25", "Robin Lake", "M94", "555-0101", "desk@example.org"),
    ("C36", "Sam North", "", "555-0108", "north@example.org"),
    ("C41", "S. North", "", "555-0108", "north@example.org"),
    ("C49", "Ari South", "", "555-0109", "ari@example.org"),
]
SITUATIONS = {
    "desk": ("C12 and C20", ("C12","C20"), []),
    "partners": ("C36 and C41", ("C36","C41"), []),
    "alias": ("C12 and C36", ("C12","C36"), [("C36","C49")]),
    "chain": ("C41 and C49", ("C41","C49"), [("C12","C20"),("C36","C49")]),
}


def mapping(links):
    groups = [{row[0]} for row in CARDS]
    for a,b in links:
        touched = [g for g in groups if a in g or b in g]
        combined = set().union(*touched)
        groups = [g for g in groups if g not in touched] + [combined]
    return [["card","keep"]] + sorted([card,min(g)] for g in groups for card in g)


def main():
    cases = {}
    for i,(name,(label,edge,other)) in enumerate(SITUATIONS.items()):
        stream = io.StringIO(newline="")
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(["card","display_name","member_id","phone","email"])
        cards = list(CARDS)
        random.Random(570+i).shuffle(cards)
        writer.writerows(cards)
        prefix = stream.getvalue()+"\nImport desk notes, oldest first:\n"
        for a,b in other:
            prefix += f"Account holder confirmed {a} and {b} belong to the same person.\n"
        prefix += f"First pass flagged {label} as possible duplicates.\n"
        for status, message in [("merge","Confirmed by the account holder: same person."),("split","Correction from the account holder: two different people. Keep separate.")]:
            notes = prefix + f"Final review of {label}: {message}"
            cases[name+"-"+status] = {"input":notes,"expected":mapping([("C10","C20")]+other+([edge] if status=="merge" else []))}
    sequence = list(cases)
    random.Random(57).shuffle(sequence)
    plan = {"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":sequence,
            "design":"Four matched fictional import reviews. One final identity note changes per pair. Score the entire map, false merges of distinct people, and false splits of linked cards; record canonical-ID or format errors separately. Repeat the first wrong map and its opposite-note counterpart four times each. An entirely correct pilot stops here."}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()

