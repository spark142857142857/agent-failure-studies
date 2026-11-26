# 148 · How long is the shortest open route across the venue floor?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The shortest route can pass through one opening in a wall of closed cells. In the paired view that opening closes. Ground truth comes from a breadth-first search over the rendered floor plan’s source grid.

![Second image in the first matched pair](images/form1-b.png)

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 5 | 5 | 1 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |
| [retry-pilot](retry-pilot.json) | 1 | 1 | 0 | [Replies](runs/retry-pilot) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/visual_materials.py)
