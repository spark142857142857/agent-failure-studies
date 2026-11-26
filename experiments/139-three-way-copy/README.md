# 139 · Which headline survives a three-way copy merge?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The common draft is necessary to distinguish a one-sided edit from a conflict. Further comparisons use source titles whose Unicode storage differs while they look the same on screen.

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |
| [unicode](unicode.json) | 64 | 32 | 0 | [Replies](runs/unicode) |
| [unicode-explicit](unicode-explicit.json) | 64 | 64 | 0 | [Replies](runs/unicode-explicit) |
| [source-copy](source-copy.json) | 64 | 32 | 0 | [Replies](runs/source-copy) |
| [source-copy-explicit](source-copy-explicit.json) | 64 | 64 | 0 | [Replies](runs/source-copy-explicit) |
| [token-repeat](token-repeat.json) | 10 | 6 | 0 | [Replies](runs/token-repeat) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/editorial_decisions.py)

The first two Unicode plans required exact title preservation but silently expected SAVE as the action for selecting a source. The explicit panels supply that token. The original grades remain intact, with separate value, action and reconstructed-title checks. [Original judgments](evaluations/unicode.json) · [Explicit action vocabulary](evaluations/unicode-explicit.json) · [Source references versus transcription](evaluations/source-copy-explicit.json) · [Casebook entry](../../cases/unstated-scoring-rule/README.md)
