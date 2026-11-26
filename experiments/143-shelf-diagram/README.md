# 143 · Which shelf bin contains the requested SKU rather than its look-alike?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Only one bin contains the exact identifier. Similar SKUs swap positions, and some diagrams reverse row or column order. The reported location uses the printed coordinates.

![Second image in the first matched pair](images/form1-b.png)

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/visual_materials.py)
