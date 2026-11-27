# A runner in lane 5 matched the time. She did not win her heat.

[한국어](README.ko.md) · [Case index](../README.md)

A saved report asked about a winning mark of 7.25 seconds. The report found an athlete in lane 5 with exactly that mark, and the published WikiSQL recipe accepted the answer. The athlete finished fifth in heat 2. The three winning times in the source were 7.10, 7.12 and 7.12. No heat had the stated winning mark.

A blind review of previously accepted answers surfaced the discrepancy. The restricted report language can filter rows but cannot group athletes by heat and then select winners. When asked to answer in ordinary language, three fresh readers identified the false premise. Four new time sheets included both matching winners and similarly timed nonwinners.

[Original table and reference](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/569-2008-iaaf-world-indoor-championships-women-s-60-me/pilot.json) · [Accepted recipe](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/569-2008-iaaf-world-indoor-championships-women-s-60-me/runs/pilot/01-desk/response.txt) · [Independent answer](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1062-audit-saved-reports/runs/direct-reports/04-source569-1/response.txt) · [New time sheets](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1062-audit-saved-reports/new-races.json)
