# 121 · Which desk resolved a larger share of its combined requests?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Two shifts have different workloads. Pool their numerators and denominators before comparing desks. A further panel uses actual counts from the historical Berkeley admissions table.

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |
| [public-counts](public-counts.json) | 16 | 16 | 0 | [Replies](runs/public-counts) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/record_analysis.py)

Eight overlapping subsets of the historical 1973 Berkeley admissions table were each shown using rejection counts or applicant totals. X and Y mask the original group names. The 16 requests test arithmetic on the printed counts. [Counts used](source-counts.csv) · [Mapping and source hash](source-info.json) · [R dataset documentation](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html)
