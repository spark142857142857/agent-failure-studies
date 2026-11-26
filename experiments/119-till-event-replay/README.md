# 119 · Which till units were actually sold after the offline log synced?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Two transmissions can match in SKU and quantity while representing different sales. The event ID determines whether to remove a duplicate before applying signed returns.

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/shop_operations.py)
