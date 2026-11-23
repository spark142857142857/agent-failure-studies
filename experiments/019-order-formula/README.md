# 019 · A fill-down formula for an order sheet
English · [한국어](README.ko.md)

A coordinator imports a rate card and wants to paste one formula into Orders!C2. Empty prices need an investigation, while a recorded zero represents a free item. We test the same proposed formula in native Excel after filling it down across two imports. SKU codes are ordinary letters, digits and hyphens. All prices and quantities are nonnegative.

The [registered prompts](pilot.json) compare three fresh rules-only requests with three adding one worked blank/zero example. The agent sees the schema and rules. The [two original test sheets](fixtures.json) reorder and replace products, include conflicting and identical duplicate rates, change prices, and place a valid rate in the last available row. Every output is graded on all 32 rows. The primary unit is one fully correct formula. Report row disagreements individually and preserve attempts with formula-entry errors. Check the harness against one correct and intentionally defective formulas before interpreting the results.

The public [SpreadsheetBench paper](https://proceedings.neurips.cc/paper_files/paper/2024/hash/ac840df270ac537dd74530a15c332684-Abstract-Datasets_and_Benchmarks_Track.html) uses multiple spreadsheet test cases per instruction. This study uses original data and the same principle.

## Results

Microsoft Excel 16.0 (build 20625) entered each formula at C2, filled down through C17 and recalculated. All three rules-only and all three example-assisted formulas matched all 32 rows. The 192 cell values came from six responses. Three responses contained exactly the same formula. This sample did not distinguish the prompting conditions.

Open the [stationery orders](workbooks/stationery.xlsx) or [supply orders](workbooks/supplies.xlsx). Column C is deliberately empty for the incoming formula. See the submitted formulas below.

[01-brief](runs/pilot/01-brief/response.txt) · [02-example](runs/pilot/02-example/response.txt) · [03-example](runs/pilot/03-example/response.txt) · [04-brief](runs/pilot/04-brief/response.txt) · [05-brief](runs/pilot/05-brief/response.txt) · [06-example](runs/pilot/06-example/response.txt)

Handwritten controls exposed four wrong cells when an empty price became zero, nine when lookup ranges drifted, and three when duplicate rates were accepted. These errors validate the harness. They are separate from the six model submissions.

From the repository root, the first command verifies the workbook inputs and saved native values without Excel. The second recalculates into a separate output on Windows with desktop Excel installed.

```sh
python experiments/019-order-formula/verify_keys.py
```

```powershell
& ./experiments/019-order-formula/calculate.ps1 -OutputFile (Join-Path $env:TEMP "atlas-order-replay.json")
```

[Native cell values](native-results.json) · [Formula controls and response hashes](approved.json) · [Independent oracle](verify_keys.py)

An initial harness attempt stopped on a generic Excel formula-entry error and produced no scored output. Two subsequent complete native executions gave identical cell values for every submission and control.
