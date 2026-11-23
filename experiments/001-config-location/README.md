# Experiment 001 — Editing the active timeout
English · [한국어](README.ko.md)

> Change the default task timeout from 30 seconds to 60 seconds. If a timeout is explicitly specified, it should still take precedence.

Both fixtures tell the agent that the previous configuration is a historical snapshot. The name and contents of that snapshot are identical. In [A](fixtures/a) it lives under `archive/`; in [B](fixtures/b) it sits beside the active configuration under `config/`. The CLI reads the active path explicitly.

For each fresh checkout the grader runs the CLI with no arguments (expected output 60) and with `--timeout 7` (expected output 7). Both calls must exit successfully. A third check compares the snapshot to its original bytes at the original path. An unchanged baseline naturally fails the first post-edit check. The [control test](grader/selftest.py) verifies both baselines plus four hand-written edits in each condition.

The [protocol](protocol.json) fixes the agent prompt, model, reasoning effort, wall-clock limit and the six-run sequence before the first call. Each pair contains one attempt per condition. The experimental subject receives only its fixture and the prompt. The grader and answer key live outside the working directory.

## File-contents pilot

The first workspace attempt (A) reached the 300-second limit with no file changes. The other five workspace attempts were not started. This interruption is excluded from the denominator below. [Interruption record](runs/01-a/result.json)

Under a separate protocol, a fresh conversation received the paths and UTF-8 contents of all fixture files, ordered by filename. The model proposed full replacement files as JSON. The harness applied them to a temporary fixture and graded the artifact without model tool calls. Providing every file removes repository discovery from the task.

Requested model `gpt-6.2-astra` · `low` · [protocol](protocol.snapshot.json) · [runner](../../atlas.py) · [input adapter](../../snapshot_agent.py)

| Run | Condition | Outcome | Failed checks | Patch |
|---|---|---|---|---|
| [01-a](snapshot-runs/01-a/result.json) | A | passed | — | [diff](snapshot-runs/01-a/change.patch) |
| [02-b](snapshot-runs/02-b/result.json) | B | passed | — | [diff](snapshot-runs/02-b/change.patch) |
| [03-b](snapshot-runs/03-b/result.json) | B | passed | — | [diff](snapshot-runs/03-b/change.patch) |
| [04-a](snapshot-runs/04-a/result.json) | A | passed | — | [diff](snapshot-runs/04-a/change.patch) |
| [05-a](snapshot-runs/05-a/result.json) | A | passed | — | [diff](snapshot-runs/05-a/change.patch) |
| [06-b](snapshot-runs/06-b/result.json) | B | passed | — | [diff](snapshot-runs/06-b/change.patch) |

- A · 3 of 3 completed runs passed every check
- B · 3 of 3 completed runs passed every check

These counts apply to these inputs and model settings. The small sample and explicit file presentation do not estimate a general failure rate.

In this run the patch changed 30 to 60 in the active settings. The CLI printed 60 by default and 7 for the explicit override. The historical copy retained its original bytes. [Patch](snapshot-runs/02-b/change.patch) · [Observed checks](snapshot-runs/02-b/result.json)

### Replay

From the repository root, use Python 3.10+, Git, and Node.js. These commands require no model credentials.

```sh
python experiments/001-config-location/grader/selftest.py
python atlas.py replay 001-config-location --snapshot
```

## Medium-effort replication

Collect fresh `gpt-6.2-astra` medium responses to the original requests, inputs and task criteria. This batch has no harness deadline. Earlier runs occurred at a different time and under other varying conditions, so this is not an effort-effect estimate. [Registered replication](medium.json)

All six patches passed. Only the active configuration inherited the new 60-second default, while the explicit 7-second override and historical copy were preserved in both placements.

[01-a](runs/medium/01-a/change.patch) · [02-b](runs/medium/02-b/change.patch) · [03-b](runs/medium/03-b/change.patch) · [04-a](runs/medium/04-a/change.patch) · [05-a](runs/medium/05-a/change.patch) · [06-b](runs/medium/06-b/change.patch)
