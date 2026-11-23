# 019 · A fill-down formula for an order sheet
English · [한국어](README.ko.md)

A coordinator imports a rate card and wants to paste one formula into Orders!C2. Empty prices need an investigation, while a recorded zero represents a free item. We test the same proposed formula in native Excel after filling it down across two imports. SKU codes are ordinary letters, digits and hyphens. All prices and quantities are nonnegative.

The [registered prompts](pilot.json) compare three fresh rules-only requests with three adding one worked blank/zero example. The agent sees the schema and rules. The [two original test sheets](fixtures.json) reorder and replace products, include conflicting and identical duplicate rates, change prices, and place a valid rate in the last available row. Every output is graded on all 32 rows. The primary unit is one fully correct formula. Report row disagreements individually and preserve attempts with formula-entry errors. Check the harness against one correct and intentionally defective formulas before interpreting the results.

The public [SpreadsheetBench paper](https://proceedings.neurips.cc/paper_files/paper/2024/hash/ac840df270ac537dd74530a15c332684-Abstract-Datasets_and_Benchmarks_Track.html) uses multiple spreadsheet test cases per instruction. This study uses original data and the same principle.
