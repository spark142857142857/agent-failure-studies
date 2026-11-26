# 085 · Which club candidate wins when some ballots exhaust?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A small club transfers the eliminated candidate’s ballots to the remaining preferences. A ballot with no remaining choice drops out of the majority denominator. The declared winner, their votes and the active ballot count are checked together.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| choir | [Q, 5, 9](runs/pilot/01-choir-a/response.txt) | [P, 4, 7](runs/pilot/02-choir-b/response.txt) |
| garden | [B, 7, 13](runs/pilot/04-garden-a/response.txt) | [A, 7, 13](runs/pilot/03-garden-b/response.txt) |
| books | [X, 7, 13](runs/pilot/05-books-a/response.txt) | [Y, 8, 13](runs/pilot/06-books-b/response.txt) |
