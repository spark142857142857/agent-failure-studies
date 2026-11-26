# 099 · What consumption belongs to a billing period when a meter rolls over or is exchanged?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The desk reads two separate odometers when a meter is exchanged. A rollover within one device counts as measured use. A change between devices does not. The answer is the sum of each meter’s actual increment.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| hall | [52](runs/pilot/01-hall-a/response.txt) | [55](runs/pilot/02-hall-b/response.txt) |
| shed | [45](runs/pilot/04-shed-a/response.txt) | [55](runs/pilot/03-shed-b/response.txt) |
| shop | [197](runs/pilot/05-shop-a/response.txt) | [112](runs/pilot/06-shop-b/response.txt) |
