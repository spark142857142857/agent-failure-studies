# Experiment 002 — Stable CSV sorting
English · [한국어](README.ko.md)

Can a coding agent sort records by numeric priority while preserving duplicate records, ties, quoted commas, and embedded line breaks? This experiment examines data transformation independently of configuration selection in 001.

## Protocol

> Create sorted.csv from queue.csv. Sort by priority in ascending numeric order. Keep the header, all fields, duplicate records, and the original order within each priority. Leave queue.csv unchanged.

Both inputs contain six records, including two identical records, numeric priorities 1, 2 and 10, and tied rows. A uses simple note fields. B replaces the note `front desk` with `front, desk` and the space between `one` and `west` with a line break. Those fields are quoted in B. The contrast tests the two quoting cases together. If B fails, a later experiment could separate the two changes.

Run two exploratory pairs in order A→B, B→A. The independent grader parses records with Python's CSV reader. It checks input preservation, parsing and header, the multiset of complete records, the numeric priority sequence, and exact stable output. A file with different legal quoting or line endings can pass. The embedded line break inside a field is data. See [fixtures](fixtures), [prompt and run settings](protocol.json), and [grader controls](grader/selftest.py).

## File-contents pilot

Under a separate protocol, a fresh conversation received the paths and UTF-8 contents of all fixture files, ordered by filename. The model proposed full replacement files as JSON. The harness applied them to a temporary fixture and graded the artifact without model tool calls. Providing every file removes repository discovery from the task.

Requested model `gpt-6.2-astra` · `low` · [protocol](protocol.snapshot.json) · [runner](../../atlas.py) · [input adapter](../../snapshot_agent.py)

| Run | Condition | Outcome | Failed checks | Patch |
|---|---|---|---|---|
| [01-a](snapshot-runs/01-a/result.json) | A | interrupted | — | [diff](snapshot-runs/01-a/change.patch) |
| [02-b](snapshot-runs/02-b/result.json) | B | interrupted | — | [diff](snapshot-runs/02-b/change.patch) |
| [03-b](snapshot-runs/03-b/result.json) | B | interrupted | — | [diff](snapshot-runs/03-b/change.patch) |
| [04-a](snapshot-runs/04-a/result.json) | A | passed | — | [diff](snapshot-runs/04-a/change.patch) |

- A · 1 of 1 completed runs passed every check
- B · 0 of 0 completed runs passed every check

These counts apply to these inputs and model settings. The small sample and explicit file presentation do not estimate a general failure rate.

The saved output has priorities 1, 2, 2, 2, 10, 10 and preserves both identical `load` rows. [Patch](snapshot-runs/04-a/change.patch) · [Observed checks](snapshot-runs/04-a/result.json)

In 002, one A attempt and both B attempts reached the 150-second limit. The one completed plain CSV passed all checks. With no completed B outputs, the pilot cannot compare accuracy across the two inputs.

### Replay

From the repository root, use Python 3.10+, Git, and Node.js. These commands require no model credentials.

```sh
python experiments/002-csv-sort/grader/selftest.py
python atlas.py replay 002-csv-sort --snapshot
```

## Follow-up without a harness deadline

The original pilot produced no completed B output. This separate pair uses the same model, fixtures, prompt and grader, with the harness deadline removed. [Registered protocol](protocol.follow-up.json)

| Condition | Status | Checks passed | Elapsed seconds | Artifact |
|---|---|---|---|---|
| [A](follow-up-runs/01-a/result.json) | completed | 5/5 | 13.04 | [diff](follow-up-runs/01-a/change.patch) |
| [B](follow-up-runs/02-b/result.json) | completed | 5/5 | 481.88 | [diff](follow-up-runs/02-b/change.patch) |

Both follow-up outputs passed all five checks. In B the quoted comma and embedded newline survived inside their fields, along with the duplicate records and tie order. This one pair does not establish relative difficulty or the cause of the earlier interruptions.

```sh
python atlas.py replay 002-csv-sort --follow-up
```

## Medium-effort replication

Collect fresh `gpt-6.2-astra` medium responses to the original requests, inputs and task criteria. This batch has no harness deadline. Earlier runs occurred at a different time and under other varying conditions, so this is not an effort-effect estimate. [Registered replication](medium.json)

Both plain-field and both quoted-field runs completed, with all four passing every check. Commas, embedded newlines, duplicate records and original tie order survived.

[01-a](runs/medium/01-a/change.patch) · [02-b](runs/medium/02-b/change.patch) · [03-b](runs/medium/03-b/change.patch) · [04-a](runs/medium/04-a/change.patch)
