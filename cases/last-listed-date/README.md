# The last date entered was January 10. The key used January 20.

[한국어](README.ko.md) · [Case index](../README.md)

The earlier-release request explicitly says to use the final entry when the dates are out of sequence. In the third workbook A10 contains January 20 and A11 contains January 10. The formula returned the day number 10. The reference cell contains 20. On the two ordered inputs the two interpretations happen to agree.

A fresh formula written for the disordered worksheet also used the last populated row. The original formula and three new formulas passed three independent lists covering both sorted and unsorted dates. The cell-value comparison measures which day was selected. The verified edition also asks for a static value, which the formula interface does not deliver automatically.

[Request and dated cells](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1121-last-day-number/held-out.json) · [Two readings of the dates](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1121-last-day-number/source-crosscheck.json) · [Original Excel outputs](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1121-last-day-number/evaluations/pilot-files.json) · [New lists](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1121-last-day-number/evaluations/field-books.json)
