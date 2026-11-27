# The answer workbook counted two days absent from the input

[한국어](README.ko.md) · [Case index](../README.md)

A clerk counted days marked 1 in runs of at least two. In the input that the model received, column B had singles at rows 5 and 11 and pairs at 8–9 and 13–14. The submitted formula returned four eligible days. In two held-out answer files the corresponding total was seven.

Comparing the original packages exposed the cause. B3 and B4 were both 0 in the input and 1 in each answer file. Restoring just those two cells to 0 in copies of the answer files made their unmodified formulas return four. Three separately constructed worksheets covered isolated days, long runs and runs at the edges. The first formula and three newly authored formulas also returned the independently calculated counts on those worksheets.

[Held-out worksheets](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/held-out.json) · [Original-workbook receipts](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/evaluations/pilot-files.json) · [Run boundaries and counts](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/source-crosscheck.json) · [Independently constructed worksheets](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/evaluations/pilot-source-comparison.json) · [Restored cells and recalculated answer](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/reports/fieldwork-restored-answers.json)
