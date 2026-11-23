# Agent Failure Atlas

English · [한국어](README.ko.md)

Small, replayable experiments on how coding agents handle concrete requirements. Each study includes the original task, paired inputs, actual patches, and an independent grader. Studies can ask unrelated questions, from editing configuration to transforming data.

## Experiments

The counts show **runs passing every check / completed runs** in the file-contents pilots. Each report links to the patch and observed values for every attempt.

| Experiment | Condition A | Condition B | A | B |
|---|---|---|---|---|
| [001 · Timeout configuration](experiments/001-config-location/README.md) | Historical copy in archive | Historical copy beside active settings | 3/3 | 3/3 |
| [002 · CSV sorting](experiments/002-csv-sort/README.md) | Plain text fields | Fields containing a comma and a line break | 1/1 | No completions |

In 002, one A attempt and both B attempts reached the 150-second limit. The one completed plain CSV passed all checks. With no completed B outputs, the pilot cannot compare accuracy across the two inputs.

Each file-contents run gave a fresh `gpt-6.2-astra` conversation every input file and graded its proposed edits in a temporary repository. Repository discovery remains a separate question. An earlier workspace attempt in 001 reached its 300-second limit with an empty patch. The other five workspace attempts were never started. [Workspace run record](experiments/001-config-location/runs/01-a/result.json)

## Replay the evidence

From the repository root, use Python 3.10+, Git and Node.js. Each command restores a fresh fixture, applies the recorded patch, and compares the observed checks with the original record. Replaying requires no model call or API key.

```sh
python atlas.py replay 001-config-location --snapshot
python atlas.py replay 002-csv-sort --snapshot
```

## What counts as a failure case?

Define the expected behavior before running the task. A case links a completed artifact to a specific unmet requirement. Repeated observations of the same behavior can share a case. An apology alone provides no verdict. If a user asks for three options and reserves the choice, an agent implementing one immediately could motivate a separate instruction-following experiment.

New studies may start with independent questions. Record additional repetitions of an existing question under that study. Assign a new experiment ID when changing the question or grading criteria.
