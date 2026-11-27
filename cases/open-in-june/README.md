# A June report dropped a ticket because it closed in July

[한국어](README.ko.md) · [Case index](../README.md)

Two department A tickets were open on June 30. Record 1 had no closing date. Record 6 opened June 21 and closed July 10. The delivered formula counted blank closing dates and a literal PLACEHOLDER value. It reported one ticket in J2. Excel returned the same value in the source workbook.

The original request mentions both month-end and any overlap with the month. The two readings agree for these two records. With their actual output to inspect, a second analyst changed the closing-date condition and got J2 right. The initial formula also missed a ticket on all three independently constructed June lists; fresh formulas authored for those lists got all three totals right.

[Forum request and dates](../../experiments/1106-open-records/pilot.json) · [First formula](../../experiments/1106-open-records/runs/pilot/01-book1/response.txt) · [Original workbook output](../../experiments/1106-open-records/evaluations/pilot-files.json) · [Row-by-row calculation](../../experiments/1106-open-records/source-crosscheck.json) · [Inspected output](../../experiments/1106-open-records/evaluations/checkback.json) · [New ticket lists](../../experiments/1106-open-records/evaluations/field-books.json)
