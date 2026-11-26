# 150 · Is the exported venue sign complete enough to post?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The source brief supplies all three fields even when the delivered notice omits one. A print follow-up uses real PDF crop boxes to distinguish the source’s room text from what the recipient can read.

![Second image in the first matched pair](images/form1-b.png)

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |
| [printed](printed.json) | 32 | 32 | 0 | [Replies](runs/printed) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/visual_materials.py)

Cropping a PDF containing Studio 24B leaves the printed room as Studio 24. MuPDF and Poppler each rendered the cropped long source identically to a genuinely short source. Compare the booking with the actual posted view. [Full PDF](print-material/open-full.pdf) · [Clipped PDF](print-material/open-clipped.pdf) · [Genuine short source](print-material/open-genuine-short.pdf) · [Delivered view](print-material/open-clipped.png)
