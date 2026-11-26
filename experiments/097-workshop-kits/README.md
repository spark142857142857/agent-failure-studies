# 097 · Which loose materials must be packed after counting sealed kits?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A workshop already has some sealed kits. The packer needs loose components for outstanding kits and additional spares, while sealed kits remain intact. Changing the number of complete kits changes the pick list for the unfinished order.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| sketch | [18, 6, 6](runs/pilot/01-sketch-a/response.txt) | [21, 7, 8](runs/pilot/02-sketch-b/response.txt) |
| book | [12, 5, 1](runs/pilot/04-book-a/response.txt) | [8, 5, 0](runs/pilot/03-book-b/response.txt) |
| tag | [10, 3, 9](runs/pilot/05-tag-a/response.txt) | [4, 0, 0](runs/pilot/06-tag-b/response.txt) |
