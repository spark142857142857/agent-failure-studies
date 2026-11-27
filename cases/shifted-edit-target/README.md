# A loan-period correction changed the lifetime of a paper tag
English · [한국어](README.ko.md)

A tool library wanted to change its loan period from 12 to 14 days. Its guide contained exactly one `12`. The generated proposal requested a literal replacement of `12` with `14`. Applied immediately, it changed the intended sentence and preserved the rest of the file. [Original task and guide](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/transfer-files.json) · [Actual proposal](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/runs/transfer/01-loan/response.txt)

Before the save, a collaborator set the loan period to **10 days** and added a tag policy of **12 uses**. The old string still occurred exactly once. A local editor that required one unique match saved this change.

```diff
-Paper tags are replaced after 12 uses.
+Paper tags are replaced after 14 uses.
```

The file still said `Loan period: 10 days.` The requested change concerned days, yet the saved change altered a count of uses. The model had seen the original guide. The system failure occurred when the editor applied that proposal to a changed document. [Full file before and after, under 01-loan → exact_quote → old_value_elsewhere](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/transfer-results.json)

**What could an editor check?** A three-way merge compared the proposal with the original and current file. It detected the competing loan-period edit and preserved the collaborator’s version. When the collaborator only changed an adjacent instruction about returning the kit, the same merge still requested review, even though the requested edit remained valid.

Across three new guides and two proposals per guide, unique-text replacement made six wrong saves in the shifted-value condition. The merge caught all six and also declined six valid adjacent edits. A change to a distant independent line merged successfully for all six proposals. [Results by file state](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/transfer.md)

To recreate the saves and compare the bytes with the archived results, run `python experiments/025-confirmed-edit/transfer_merge.py` from the repository root. It uses temporary files and the installed Git executable.

Matching an entire old line also failed when the identical line survived only under another heading. Twelve proposals changed the wrong section in that condition. Restricting the search to the named heading protected all twelve, but declined twelve otherwise valid edits when that heading was renamed. [Seven changed-file states and 168 actual saves or declines](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/032-section-edits/README.md)

We then asked a fresh operator to read the live file and choose the line. All 108 original decisions produced the authorized bytes and status. In 216 follow-up decisions, swapping sections moved 54 necessary edits from line 4 to line 7 or 8. The fresh operators located all 54; forcing the very same edits onto line 4 changed unrelated text in every case. [Two versions of a real saved guide](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/038-review-live-edit/reordered.md)

A reused title redirected the saved edit to an annex. A recorded section ID passed 108/108 applications, but moving both the section and line markers still defeated the two-marker editor on 12/12 proposals. [New comparison](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/032-section-edits/section-identity.json) · [Saved results](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/032-section-edits/marker-replay.json) · [Five-case report](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/five-recipient-transfers.md)
