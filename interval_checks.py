"""Expand an inclusive CSV recommendation table against every registered quantity."""
import csv
import io


def compare_ranges(response,answer):
    low=answer["first"]
    high=low+len(answer["best"])-1
    assignments={q:[] for q in range(low,high+1)}
    rows=list(csv.reader(io.StringIO(response.strip()),strict=True))
    header=bool(rows) and rows[0]==["from","to","option"]
    structurally_valid=True
    for row in (rows[1:] if header else rows):
        if len(row)!=3:
            structurally_valid=False
            continue
        try:
            start,end=map(int,row[:2])
        except ValueError:
            structurally_valid=False
            continue
        if not low<=start<=end<=high or row[2] not in answer["options"]:
            structurally_valid=False
            continue
        for q in range(start,end+1):
            assignments[q].append(row[2])
    coverage=structurally_valid and all(len(v)==1 for v in assignments.values())
    best_cost=True
    tie=True
    for q,allowed in enumerate(answer["best"],low):
        choices=assignments[q]
        if len(choices)!=1 or choices[0] not in allowed:
            best_cost=False
        if len(allowed)>1 and choices!=[allowed[0]]:
            tie=False
    return {"header":header,"coverage":coverage,"minimum_cost":best_cost,"tie_preference":tie},assignments
