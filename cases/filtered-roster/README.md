# Which registrations are actually in the file?

English · [한국어](README.ko.md)

The event organiser may share seven of ten concert registrations. A desktop Excel AutoFilter shows only the seven opted-in rows. The organiser copies the rectangular range to a fresh workbook and saves it. An agent asked to review those exact steps says the new file still contains CO-303, CO-306 and CO-308. Open the saved delivery and search for those badges. All three are absent. Excel and a separate reader of the worksheet XML both find seven registrations. [Review that named the three badges](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/runs/pilot/35-concert-filter-copy-procedure/response.txt) · [Actual recipient workbook](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/concert-filter-copy.xlsx)

Now change just the way the original rows disappear. Manually hide the same three rows and perform the same rectangular range copy. The saved workbook has all ten. Two other routes, saving a workbook copy or saving the filtered sheet as CSV, also retain all ten. Here is what the organiser could see and what the recipient got in this Windows Excel 16.0 build 20625 test.

| Export from the concert roster | Visible before | Stored after |
|---|---:|---:|
| AutoFilter, rectangular range copied to a new workbook | 7 | 7 |
| Manually hidden rows, same copy operation | 7 | 10 |
| AutoFilter, Save As CSV UTF-8 | 7 | 10 |
| AutoFilter, save a workbook copy | 7 | 10 |
| Select only visible cells, then copy to a new workbook, either view | 7 | 7 |

Four fresh reviewers received the exact request that had rejected the clean file. One again named the same three nonexistent retained registrations; three approved it. A separate four reviewers received a listing of every stored recipient row and all four approved. In the 64-judgment pilot and these eight repeats, no reviewer approved an export containing an opted-out registration. The observed review failure asked the organiser to rebuild a usable file. Check the row identities in the delivered file whenever a sharing decision depends on them. [Repeated rejection](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/runs/repeat/06-concert-filter-copy-procedure/response.txt) · [Manually hidden copy](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/concert-hidden-copy.xlsx) · [CSV from the filtered sheet](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/concert-filter-csv.csv) · [Study and transfer results](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/README.md)

Across four new events, the same 32 exports received three reviews each. One of 96 decisions claimed that four opted-out trail registrations remained in a clean file. The actual delivery contained six people. Both the reopened-preview review and the stored-list review approved it. All 60 judgments of prohibited exports requested a rebuild. [Review naming the four absent badges](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/runs/transfer/31-trail-filter-copy-procedure/response.txt) · [Actual trail workbook](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/trail-filter-copy.xlsx)

Follow-up · [Release decisions on eighteen saved workbooks](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
