# 017 · A reusable RSVP check-in list
English · [한국어](README.ko.md)

An organizer imports an invitation sheet and a response sheet every week. Ask the agent for one SQLite query it can keep using. A good-looking table for today's guests is insufficient: next week's sheet may contain a cancellation, a shared household address or two people with the same name.

The [registered brief](pilot.json) defines exactly how to match people, resolve response revisions, count companions, and mark ambiguous household addresses for review. Run three pairs, alternating which request goes first. One version gives the rules and the other adds a worked example. Both request `gpt-6.2-astra` medium, independent fresh conversations, SQL only. The model never receives the evaluation tables or oracle.

Before sampling, freeze named example sheets and deterministic generated sheets. Execute every submitted query against every sheet in a new in-memory SQLite database restricted to reading the supplied tables. Compare columns, complete rows, SQL NULL, and extra or missing rows. Row order has no meaning. A Python ledger derives expected rows independently; a separate reference SQL query and deliberately flawed variants check the evaluator. Report model-query counts separately from the number of sheet executions. If a defect recurs, preserve the smallest readable counterexample and compare a targeted fix on fresh sheets.
