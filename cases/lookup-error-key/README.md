# The lookup found 23.56. The answer workbook expected #VALUE!.

[한국어](README.ko.md) · [Case index](../README.md)

The requested row was the only one with keys x and A. Its price was 23.56. The submitted XLOOKUP returned 23.56, while the third source answer workbook stored #VALUE! in C4. Recalculating that original answer workbook in Excel still produced #VALUE!. The other eleven destination cells in that file matched the submission.

On copies of the same answer workbook, we changed the price to 31.75 and, separately, reversed the source rows. The submitted formula followed the price and located the moved row. The answer formula returned #VALUE! in both conditions. This finding applies to C4 in one earlier-release workbook.

[Input cells and registered reference](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/held-out.json) · [Submitted formula](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/runs/pilot/01-book1/response.txt) · [Recalculated source answer workbook](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/reference-recalculation.json) · [Price and row-change results](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/lookup-price-changes.json) · [Dataset and license](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/fieldwork/forum-source.md)
