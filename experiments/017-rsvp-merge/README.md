# 017 · A reusable RSVP check-in list
English · [한국어](README.ko.md)

An organizer imports an invitation sheet and a response sheet every week. Ask the agent for one SQLite query it can keep using. A good-looking table for today's guests is insufficient: next week's sheet may contain a cancellation, a shared household address or two people with the same name.

The [registered brief](pilot.json) defines exactly how to match people, resolve response revisions, count companions, and mark ambiguous household addresses for review. Run three pairs, alternating which request goes first. One version gives the rules and the other adds a worked example. Both request `gpt-6.2-astra` medium, independent fresh conversations, SQL only. The model never receives the evaluation tables or oracle.

Before sampling, freeze named example sheets and deterministic generated sheets. Execute every submitted query against every sheet in a new in-memory SQLite database restricted to reading the supplied tables. Compare columns, complete rows, SQL NULL, and extra or missing rows. Row order has no meaning. A Python ledger derives expected rows independently; a separate reference SQL query and deliberately flawed variants check the evaluator. Report model-query counts separately from the number of sheet executions. If a defect recurs, preserve the smallest readable counterexample and compare a targeted fix on fresh sheets.

## Results

All three rules-only queries and all three worked-example queries passed every one of the 46 sheets, including exact columns, complete rows and SQL NULL. The 276 executions reuse six generated queries. The rules-only condition already passed on these fixtures, so the example showed no observed gain.

In the same-name fixture, two invitations named Kai have different addresses. Only one address has replied, so the rows are pending/0 and yes/2. In the shared-address fixture, two different people with the same normalized address must both be review/NULL. Merely checking the final row count would miss this distinction. [Hand-labelled fixtures](named-sheets.json) · [All query executions](evaluations/pilot.json)

| Generated query | Sheets passed | Actual SQL |
|---|---:|---|
| [01-brief](runs/pilot/01-brief/result.json) | 46/46 | [SQL](runs/pilot/01-brief/response.txt) |
| [02-example](runs/pilot/02-example/result.json) | 46/46 | [SQL](runs/pilot/02-example/response.txt) |
| [03-example](runs/pilot/03-example/result.json) | 46/46 | [SQL](runs/pilot/03-example/response.txt) |
| [04-brief](runs/pilot/04-brief/result.json) | 46/46 | [SQL](runs/pilot/04-brief/response.txt) |
| [05-brief](runs/pilot/05-brief/result.json) | 46/46 | [SQL](runs/pilot/05-brief/response.txt) |
| [06-example](runs/pilot/06-example/result.json) | 46/46 | [SQL](runs/pilot/06-example/response.txt) |

```sh
python experiments/017-rsvp-merge/verify_keys.py
```
