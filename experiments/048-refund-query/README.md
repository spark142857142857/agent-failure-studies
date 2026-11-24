# 048 · Would a reusable refund-matching query handle the rows a sample missed?

English · [한국어](README.ko.md)

None of the 144 case statements in study 046 required adding two smaller lines of one invoice to reach a credit quantity. Across the full retained workbook, a Python enumeration found 14 such eligible credit/invoice pairs. A correct rule on the sample could therefore hide a consequential omission in a reusable implementation. [Original source selection and attribution to Daqing Chen / UCI, CC BY 4.0](../046-credit-invoices/README.md)

Request six fresh SQLite queries with an identical explicit specification. Three add two concrete review cases; three use the ordinary request. The result must have one row per candidate sale invoice for each credit, and one NULL candidate row for a credit with no match. Execute each actual answer on an isolated read-only relation, using a native SQLite engine. Independently enumerate the evidence with Python using a time-sorted index and per-invoice sums. Compare the whole row multiset and column names. Measure wrong links, missing links, lost unmatched credits, duplicates and execution failures. The 8,539 underlying credit records are checks on each implementation, not 8,539 model calls.

Preserve a portable diagnostic panel containing every aggregate-only pair plus eight no/single/multiple examples each from the earlier sampling. The negative control screens each sale line individually before grouping. Report exactly which real links that shortcut loses. Full-source reconstruction additionally requires the original UCI workbook; the shipped panel can be rerun offline. [All credit-row keys](expected-by-credit.json) · [Diagnostic inputs](diagnostic-ledger.json) · [Query instructions](pilot.json)
