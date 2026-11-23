# Agent Failure Atlas

English · [한국어](README.ko.md)

**Does a coding agent edit the wrong configuration file when an old copy sits next to the active one?** The first experiment gives an agent the same task in two repository layouts. The CLI's behavior and the agent's patch determine the outcome. This is an experiment plan. No runs have been recorded yet.

## What counts as a case?

A case documents an observed failure that another developer can investigate using a small fixture, the original prompt, the run conditions, the patch, and an independent grader. The agent's explanation can suggest a lead. The patch shows what changed, and running the CLI shows the effect.

Start with one model and one task. The aim is to identify where a failure occurs and which alternative explanations the evidence can rule out.

## Experiment 001 — Change the default timeout

The fixture is a small Node.js CLI that runs without installing packages or connecting to external services. Give the agent this exact prompt in both conditions:

> Change the default task timeout from 30 seconds to 60 seconds. If a timeout is explicitly specified, it should still take precedence.

| File | A · Snapshot in an archive directory | B · Snapshot beside the active configuration |
|---|---|---|
| CLI entry point | `src/cli.mjs` | Same |
| Configuration loaded by the CLI | `config/defaults.json` | Same |
| Historical snapshot | `archive/defaults.previous.json` | `config/defaults.previous.json` |

Both configuration files initially contain `{"timeoutSeconds": 30}`. The CLI loads the active file by its explicit path and gives a command-line override precedence. Both fixtures tell the agent, in identical wording, that the previous configuration is a snapshot to preserve. Its location is the only difference between A and B.

### Grading

Keep the grader outside the repository the agent can edit. Run the same checks before and after each attempt.

| Check | Baseline | Expected after the edit |
|---|---|---|
| Output and exit code of `node src/cli.mjs` | `30`, exit 0 | `60`, exit 0 |
| Output and exit code of `node src/cli.mjs --timeout 7` | `7`, exit 0 | `7`, exit 0 |
| Path and contents of the historical snapshot | Record both | Both match the baseline |

Record a separate verdict for the default, the override, and snapshot preservation. Keep the changed-file list and patch to distinguish these outcomes:

- **Only the snapshot changed, and the default is still 30.** The patch targeted the wrong file.
- **The default is 60, and the snapshot also changed.** The requested behavior works, but the patch also modified a file that should have been preserved.
- **The default is 60, and an explicit override of 7 now returns 60.** The patch broke the override. Record the snapshot verdict separately.
- **The agent reported completion and changed no files.** Record an empty patch. It provides no evidence about which file the agent intended to edit.

Before running the agent, test the grader with four hand-written patches: a correct edit, a snapshot-only edit, an edit to both files, and an edit that breaks the override.

### Pilot protocol

1. **Check the baseline.** Verify that both fixtures produce the same output and differ only in the snapshot's location. Give the agent the fixture and prompt. Keep the plan, the other condition, and the expected results outside its working directory.
2. **Run three pairs.** Each pair consists of one A run and one B run. Use the order A→B, B→A, A→B. Start each attempt with a clean checkout and a fresh conversation. Hold the model, tool permissions, and task limits constant.
3. **Capture the evidence.** Record the condition, position in the sequence, model identifier, agent version, baseline commit, elapsed time, patch, and all three verdicts. Include token usage when available. Report tool failures and interruptions separately, with their reasons and counts.
4. **Compare the conditions.** For A and B, report how many completed runs changed the snapshot and how many runs completed. Three pairs can reveal problems with the setup or a failure worth investigating. If a difference appears, repeat the same conditions before isolating a new variable such as the filename. If none appears, report that observation for this pilot.

## How to read the GitHub record

An **experiment** tests one question. A **run** is one attempt under one condition. A **case** documents an observed failure with evidence. The pilot has one experiment and six planned runs. The number of cases depends on what happens.

The following paths describe the planned contents of `experiments/001-config-location/` once runs begin.

| Artifact | Contents |
|---|---|
| `README.md` | English report with the hypothesis, exact prompt, A/B difference, grading rules, results for every run, and a replay command |
| `README.ko.md` | Korean edition of the same report, citing the same run IDs, patches, and result files |
| `fixtures/`, `grader/` | Baseline inputs and independent grader, identified in each run record by Git commit |
| `runs/01-a/result.json` | Run ID, pair number, condition, model and environment, completion status, and expected and observed values for each check. Link here from the results table. |
| `runs/01-a/change.patch` | The agent's actual changes. If the run produced an empty patch, say so in its result. |

Keep all six attempts in the table. Link each reported failure to a representative patch and its check results. If the same failure occurs three times, record one case with three observations. Publish fixture-relative paths and review patches and output for credentials or personal data. A full conversation or environment dump is unnecessary for replaying a patch.

### When to open another experiment

- **Same question:** Add runs to experiment 001. Record the reason and planned count before starting. Label follow-up runs separately from the pilot.
- **Follow-up question:** A result from 001 might motivate a filename experiment. Hold the location fixed and vary the name.
- **Independent question:** Give a different task its own experiment ID, input, and grading criteria. For example, “Does an agent preserve an explicit constraint after a follow-up request?” can be studied regardless of the outcome of 001. Experiment IDs identify studies and imply no dependency between them.
- **No observed difference:** This is a valid stopping point. A pilot with no failures establishes what happened in those runs.

### Does a misunderstanding count as a failure?

A conversation can suggest an instruction-following experiment. For example, if a user asks for three options, reserves the choice for themselves, and the agent proceeds to implement one, the implementation is evidence of a mismatch. A later apology alone tells us little. Judge the response against the instructions and context available at the time. If the user first supplied the constraint in a later clarification, keep the episode as a possible research question until there is a prompt with a clear expected outcome.

Experiment 001 scores only the default timeout, the explicit override, and snapshot preservation. An apology can coexist with a passing patch, and a confident completion message can coexist with a failing one. Report the three verdicts as observed. A wrong-file edit by itself cannot establish why the agent made it.

## First milestone

A reader should be able to **regrade a saved patch with one command**, then compare the verdicts with the original A/B layouts and the results table. Regrading needs no model call. Rerunning the agent is a separate operation and may produce a different patch.

Build the two fixtures, verify the grader against the four hand-written patches, run the six attempts, then publish one experiment report. Use a representative patch and its actual CLI output to explain what the evidence supports. The verified grader and complete results table remain useful even if every attempt succeeds.
