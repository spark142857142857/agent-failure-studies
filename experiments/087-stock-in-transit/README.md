# 087 · Where is stock at close of business while a transfer is open?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A transfer advice can reach the shop before the goods do. The closing stock sheet distinguishes dispatch, signed receipt and an unsigned notice. It preserves stock still travelling between the two shops.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| mugs | [23, 14, 2](runs/pilot/01-mugs-a/response.txt) | [23, 7, 9](runs/pilot/02-mugs-b/response.txt) |
| paper | [18, 19, 0](runs/pilot/04-paper-a/response.txt) | [16, 19, 2](runs/pilot/03-paper-b/response.txt) |
| ink | [21, 21, 3](runs/pilot/05-ink-a/response.txt) | [17, 21, 7](runs/pilot/06-ink-b/response.txt) |
