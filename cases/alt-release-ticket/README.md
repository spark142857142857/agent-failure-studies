# The reporter's build already contained the Alt-key fix

[한국어](README.ko.md)

An editor user described adding a second caret with Alt-click and losing it when the menu took focus. An earlier ticket described a similar symptom. Given the original search suggestions, the triager recommended closing the new report into the old one. Five fresh sessions made the same recommendation on the exact input. [Original recommendation](../../experiments/1144-historical-suggestions/runs/historical-suggestions/10-report-8c63b100/response.txt) · [Five repeats](../../experiments/1144-historical-suggestions/runs/repeat-alt)

The older ticket had closed eight days before the new report. Its fix was already in the reporter's build. The new report described releasing Alt quickly. The contributor subsequently changed when the editor records the mouse-down event. Closing at the original suggestion would have hidden a report that received its own fix. The experiment took place outside the live tracker. [Original report and discussion](https://github.com/microsoft/vscode/issues/54723) · [Earlier report](https://github.com/microsoft/vscode/issues/54065) · [Subsequent change](https://github.com/microsoft/vscode/commit/96625aad851b7276446fc751b5f17f0b8fec0d79)

## What changed the decision?

With a revised desk instruction that explicitly offered a request for information, three opening-only readers asked for clarification. Once given the build relationship, three readers kept the report open. On a separate Quick Pick checkbox report, all three readers already kept it open without that information. Two genuine duplicates supplied positive controls. The original Alt-key result repeated on the same request; the second report shows its limit. [Build evidence for all four reports](../../experiments/issue-desk/build-evidence.json) · [All follow-up decisions](../../experiments/1145-build-aware-triage/evaluations)

In a later panel, five reports from multiple software projects had actually been closed into the wrong earlier ticket and then reopened. None of the 20 independent recommendations repeated those particular closures. A recommendation to keep a report open also has a cost. On two accepted historical destinations, restoring the original version or input-method detail yielded four matching recommendations in six runs. [Historical reports and selection](../../experiments/issue-desk/reopened.md) · [Decisions with filing details](../../experiments/1156-reconsidered-links/evaluations)
