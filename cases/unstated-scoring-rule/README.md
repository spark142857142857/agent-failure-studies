# The key required a choice the request left open

English · [한국어](README.ko.md) · [Casebook](../README.md)

An automatic check flagged a train choice and a newsroom copy edit. Both tasks had a hidden requirement in the expected answer. The original grades remain in the archive so the changes in interpretation can be inspected.

## Two trains left at 09:37

The group arrived at 09:26. Train doors closed two minutes before departure. T1 was a nine-minute walk away, so the group could reach its doors exactly at closing. T2 was four minutes away. Both services departed at **09:37**. The reply listed both IDs. The saved key accepted only T1.

The prompt used the singular “train ID”, so returning two rows raises a separate format question. It supplied no way to prefer T1 to T2. All four unchanged repeats listed both trains again. The timetable audit reports which submitted IDs were actually boardable, alongside the original single-row score. [Original reply](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/runs/transfer/06-form6-a/response.txt) · [All admissible services](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/evaluations/transfer.json) · [Repeated replies](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/evaluations/repeat.json)

With an explicit instruction to list all tied services or choose the shortest walk, the 16 completed comparisons on four new stations followed the requested rule, including the fresh rerun of one interrupted request. [New timetable requests and results](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/README.md)

## The title was preserved, but the positive action token was never specified

A copy editor had to merge two versions of a headline and preserve the exact selected string. Some titles use a separate combining accent, which matters if a publishing desk compares code points. The request named `REVIEW` for conflicts and said to select a source for successful merges. The grader silently expected the literal action `SAVE`.

In one reply the action was `LEFT`. Its title preserved the exact decomposed spelling from the left source, including the separate diaeresis in *Noël*. Adding a single sentence specifying `SAVE` produced the same title with the expected action. [Original reply](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/runs/unicode/01-choir-same-exact-codepoints/response.txt) · [Explicit vocabulary, same proofs](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/runs/unicode-explicit/01-choir-same-exact-codepoints/response.txt)

The first two Unicode panels contained 128 replies. Every value cell matched the requested source key or title, but only 64 replies passed the whole registered check. The intervention reused all 128 inputs and expected results and specified the permitted action words. The study report gives its outcomes alongside the preserved original scores. [Value-level checks](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/evaluations/unicode.json) · [Source-key checks](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/evaluations/source-copy.json) · [Full paired results](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/README.md)

Before counting a failed exact match as a task failure, check whether the request specifies every distinction the scorer makes. For tied choices, enumerate the valid options. For structured answers, inspect the action token and the delivered value separately.

Follow-up · [Tie-breaks across 48 selections](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
