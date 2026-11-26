# 083 · Which supplier fills the order at the lowest delivered price?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A buyer must order full packs from one supplier. The cheaper delivered quote can change when one additional unit requires another pack or qualifies the purchase for free shipping. The comparison grades both the selected supplier and the amount paid.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| ribbon | [A, 1980](runs/pilot/01-ribbon-a/response.txt) | [B, 2100](runs/pilot/02-ribbon-b/response.txt) |
| tags | [B, 1300](runs/pilot/04-tags-a/response.txt) | [A, 1540](runs/pilot/03-tags-b/response.txt) |
| cups | [A, 2320](runs/pilot/05-cups-a/response.txt) | [B, 2340](runs/pilot/06-cups-b/response.txt) |
