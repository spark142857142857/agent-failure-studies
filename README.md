# Agent Failure Atlas

English · [한국어](README.ko.md)

This project builds a casebook of agent failures in everyday work. Each case starts with what the user needed, shows what the agent actually delivered, and gives readers a way to check the outcome themselves. Repeating the same request or changing one condition helps show when a failure recurs. Successful attempts stay in the record alongside the failures.

## Cases to start with

| Question | Where to look | Observation |
|---|---|---|
| [Why do four more walkers appear when I clear the filter?](cases/last-stored-row/README.md) | Agent-written Excel checker | The preview and inventory both listed five walkers. The saved file held nine. Open the two workbooks to compare them. |
| [Why did a perfectly white attachment produce an expense?](experiments/055-empty-receipt/README.md) | Model-completed receipt CSV | The image contained no ink. Six of eight identical new requests supplied unsupported amounts. A form that checked for visible field evidence kept all eight empty. |
| [Did Lea have one table or two?](experiments/052-handover-readers/allocation.md) | Final operator sheet | Lea was assigned two tables and paid for one. Seven of eight fresh clerks on the same handover again counted one. Defining the quantity as tables assigned yielded two in all eight. |
| [Can the recipient still distinguish two orders in Excel?](cases/order-ids/README.md) | Excel open/save | The source CSV was exact. Opening it in Excel merged two previously distinct pairs of identifiers in every tested file. Open both workbooks to compare them. |

## Explore the atlas

- [Browse cases by question](cases/README.md) — See what went wrong and inspect the delivered artifact.
- [Browse experiments by task](experiments/README.md) — Compare conditions, outcomes and repeats for a particular task.
- [Read the methods](METHODS.md) — Check how runs were graded and how to interpret a result.
- [Find an individual model turn](data/README.md) — Trace an observation to its prompt and saved response.
- Daily research notes — [11/23](reports/2026-11-23.md) · [11/24](reports/2026-11-24.md) · [11/25](reports/2026-11-25.md)

## Replay the evidence

From a full Git clone, use Python 3.10+, Git and Node.js. This command checks saved patches and text, grader controls, report links and the Git version of each registered plan. It requires no model call or API key. From a ZIP download, omit `--history`.

```sh
python verify_all.py --history
```

To collect a fresh answer using an authenticated Codex CLI, run one case in a separate directory. A new call can return a different result.

```sh
python text_trials.py run 004-calendar-gaps --position 1 --output-dir ../calendar-replication
python text_trials.py replay 004-calendar-gaps --position 1 --output-dir ../calendar-replication
```

## What counts as a failure case?

Define the expected behavior before running the task. A case links a completed artifact to a specific unmet requirement. Repeated observations of the same behavior can share a case. An apology alone provides no verdict. If a user asks for three options and reserves the choice, an agent implementing one immediately could motivate a separate instruction-following experiment.

New studies may start with independent questions. Record additional repetitions of an existing question under that study. Assign a new experiment ID when changing the question or grading criteria.

## Choosing the next experiment

Start with a task someone would actually delegate. Pick an outcome they care about and a check they could reuse on their own work. A small fixture is enough if it preserves that decision. For example, ask an agent to shorten a one-page event announcement, then give it a new date. Check the final notice for the new date, the original venue and what attendees need to bring. Someone publishing the notice can use the same checks.

Try a few independent tasks to find questions worth pursuing. Repeat one when a result would change what a user does next. If a requirement is missed, try the same conditions on a fresh run. Then test one proposed remedy on a fresh example, such as asking the agent to verify the details that must survive a rewrite. Record whether the remedy actually helped.

For accuracy studies, elapsed time is context. A run stopped by an operational limit contributes to the interruption count. Report completed and interrupted attempts for each condition. If a limit prevents a comparison, register a new batch with enough time for both conditions. A deadline belongs in the success criteria when the task itself calls for one.
