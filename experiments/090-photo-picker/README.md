# 090 · Does the album selector match literal brackets and a single digit?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A filename picker applies the supplied string to a real list of candidate names with Python’s case-sensitive matcher. Proof brackets, a question mark and a star appear literally in three naming schemes. The recipient uses punctuation surrounding the pattern as part of the pattern.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| proof | [Miss](runs/pilot/01-proof-ordinary/response.txt) | [Pass](runs/pilot/02-proof-verbatim/response.txt) |
| roll | [Miss](runs/pilot/04-roll-ordinary/response.txt) | [Pass](runs/pilot/03-roll-verbatim/response.txt) |
| star | [Miss](runs/pilot/05-star-ordinary/response.txt) | [Pass](runs/pilot/06-star-verbatim/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [Replies and checks](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [Replies and checks](runs/repeat) |

The [actual filename selections](evaluations/pilot.json) also show what happens after removing a single pair of inline Markdown ticks. This is a separate diagnostic from extracting a fenced block.
