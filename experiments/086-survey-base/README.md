# 086 · What percentage selected an option in a multiple-response survey?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Multi-select survey percentages need a denominator of people who answered. A person choosing two items counts once, a skip leaves the base and an explicit NONE stays in it. The pairs change a single respondent’s answer.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| club | [2, 4, 50.0](runs/pilot/01-club-a/response.txt) | [2, 5, 40.0](runs/pilot/02-club-b/response.txt) |
| market | [3, 6, 50.0](runs/pilot/04-market-a/response.txt) | [4, 6, 66.7](runs/pilot/03-market-b/response.txt) |
| library | [2, 5, 40.0](runs/pilot/05-library-a/response.txt) | [3, 6, 50.0](runs/pilot/06-library-b/response.txt) |
