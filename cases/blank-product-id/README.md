# An empty product line took ID 3 and shifted the products below it

[한국어](README.ko.md) · [Case index](../README.md)

A reusable Excel formula assigned each product its position in the list of unique values. It matched the original example. On a held-out worksheet, row 4 had no product. Excel assigned the empty entry 3 and gave the next product 4 where the expected ID was 3. Thirty-six destination cells differed on that workbook.

On two new lists containing an empty line, the unchanged formula again introduced a spurious ID; a list without a gap passed. A fresh formula written against the held-out workbook skipped blanks and matched its reference values. The evidence includes independently authored attempts that did not enter successfully in Excel.

[Original formula](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/runs/pilot/01-book1/response.txt) · [Source worksheet results](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/evaluations/pilot-files.json) · [First occurrences](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/source-crosscheck.json) · [Three new product lists](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/evaluations/pilot-source-comparison.json) · [Fresh formula](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/runs/held-out/02-book3/response.txt)
