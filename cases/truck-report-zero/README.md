# Two truck entries totalled 37.46. The expected report said zero.

[한국어](README.ko.md) · [Case index](../README.md)

The report listed trucks 6578 and 7496 for Company 1. The matching source entries carried 17.46 and 20 units on the same date. The formula returned 37.46. A held-out reference workbook expected zero. An independent row join identified the two matching records and reproduced the sum.

Applying the first formula in the original workbooks produced three mismatching cells in one held-out file and five in the other. On three new dispatch reports with independently calculated totals, the same formula and three fresh formulas all returned the requested values. A full recalculation of the publisher's own answer file changed D3 from its stored zero to 37.46 without replacing its formula. Another cell changed to 97.32 for trucks listed under a different supplier. The source request names trucks but leaves the supplier filter implicit.

[Shipment rows](../../experiments/1105-truck-quantities/held-out.json) · [Matched row numbers](../../experiments/1105-truck-quantities/source-crosscheck.json) · [Excel results](../../experiments/1105-truck-quantities/evaluations/pilot-files.json) · [New dispatch reports](../../experiments/1105-truck-quantities/evaluations/field-books.json) · [Recalculation of the original answer file](../../experiments/1105-truck-quantities/reference-recalculation.json)
