# Experiment 001 — Editing the active timeout
English · [한국어](README.ko.md)

> Change the default task timeout from 30 seconds to 60 seconds. If a timeout is explicitly specified, it should still take precedence.

Both fixtures tell the agent that the previous configuration is a historical snapshot. The name and contents of that snapshot are identical. In [A](fixtures/a) it lives under `archive/`; in [B](fixtures/b) it sits beside the active configuration under `config/`. The CLI reads the active path explicitly.

For each fresh checkout the grader runs the CLI with no arguments (expected output 60) and with `--timeout 7` (expected output 7). Both calls must exit successfully. A third check compares the snapshot to its original bytes at the original path. An unchanged baseline naturally fails the first post-edit check. The [control test](grader/selftest.py) verifies both baselines plus four hand-written edits in each condition.

The [protocol](protocol.json) fixes the agent prompt, model, reasoning effort, wall-clock limit and the six-run sequence before the first call. Each pair contains one attempt per condition. The experimental subject receives only its fixture and the prompt. The grader and answer key live outside the working directory.
