# The profit figures looked right. Excel added them to zero.

[한국어](README.ko.md) · [Case index](../README.md)

The analyst calculated four case-sensitive category totals and used TEXT to display them without decimals. The four profit amounts were correct on screen. In the original workbook, another report's SUM over K2:K5 returned zero and COUNT found no numeric cells. The four source totals add up to 259,420.

The original user had asked about the display format. The SUM is a separate, observed downstream use. Two fresh formulas on other workbooks kept numeric results, and all three replies to an explicit follow-up about adding the cells produced four numbers and the correct total on the first workbook. Two of three independent authors given the original wording also produced a zero SUM on the initial file.

[Submitted formula](../../experiments/1110-profit-less-expenses/runs/pilot/01-book1/response.txt) · [SUM and COUNT in Excel](../../experiments/1110-profit-less-expenses/evaluations/pilot-source-comparison.json) · [Fresh workbook authors](../../experiments/1110-profit-less-expenses/evaluations/held-out-source-comparison.json) · [Explicit downstream use](../../experiments/1110-profit-less-expenses/evaluations/sum-followup-source-comparison.json) · [Original-wording repeats](../../experiments/1110-profit-less-expenses/evaluations/same-book-source-comparison.json)
