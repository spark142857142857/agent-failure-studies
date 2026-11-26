# 073 · Did the audit log list every stored badge?

English · [한국어](README.ko.md)

An agent-written Excel inventory script omitted one hidden registration from four historical files in study 067. For the follow-up we reopened 32 newly saved workbooks from four rosters, two input orders, two ways of hiding rows and two delivery routes. We compared the original scan and a used-range scan with the actual badge list extracted from worksheet XML. [Case and downloadable examples](../../cases/last-stored-row/README.md) · [Native observations](native-audits.json)

The original observer reported an incomplete inventory for 12/32 files. Each of the eight consent-sorted whole workbooks would have been approved by a simulated gate that checks for exact agreement with the opt-in list. The corrected observer recovered all 32 inventories. Independently, a reviewer given the source, sender’s steps, scan bound and log correctly classified all 64 logs (52 complete, 12 incomplete). The review task asked about the log’s coverage. [Review plan](pilot.json) · [Model decisions](evaluations/pilot.json)

A registered regression tested six new IDs in 16 workbook layouts. Blank rows, a formatting-only row 80 and a note in column E on row 55 did not add badges. Excel’s used bound reached 80 in the formatting case, whereas the last registration was at row 7. Reading nonblank badge cells agreed with a column-addressed XML reader on every file. All 16 legacy scans missed at least one badge because all fixtures intentionally ended with a hidden registration. Repeat locally on Windows with Excel and pywin32 using `python experiments/073-last-stored-row/layout_check.py --generate SCRATCH_DIR`. [Layout specification](layout-check.json) · [Per-file bounds and IDs](layout-results.json)

A recipient could also inspect an unsaved copy in Excel. In the 32 primary files the opening preview concealed opted-out registrations in 16. Clearing an active filter revealed eight of those rosters. The eight manually hidden rosters still looked shareable. Clearing the filter and unhiding the rows exposed the complete stored list in all 32 primary files and all 16 new layouts. We verified the saved bytes stayed identical. [Recipient inspection steps](preview-check.json) · [Visible badges after each step](preview-results.json)

Follow-up · [Four scans of eighteen saved workbooks](../../reports/remaining-ten.md)
