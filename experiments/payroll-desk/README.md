# Which revision did the dated bulletin publish?

An editor reconstructs eleven archived U.S. employment briefs from the period 2023–2024. The current historical revisions table can give a later estimate for the same month. The reader needs the payroll change announced in that edition, each change to the two prior months and their combined revision. The desk supplies independently transcribed numeric facts from the contemporary release along with the corresponding retrospective table rows. A subsequent reader will enter the figures from the agent's paragraph without seeing either source.

The agency describes an initial sample-based estimate and two monthly revisions. Each can also be affected by later benchmarking. We use *third estimate* for the third figure in this specific table. None of the study inputs asks for today's payroll level. [BLS revision table](https://www.bls.gov/web/empsit/cesnaicsrev.htm) · [BLS explanation of revisions](https://www.bls.gov/web/empsit/cesfaq.htm)

## Source check before model collection

We compared every numeric revision cell with its two displayed operands for all 300 months in 2000–2024. This yields 1,790 comparisons across seasonally adjusted and unadjusted columns. Entries marked unavailable in March and April 2003 remain missing. We then checked the preceding 252 months in 1979–1999. Among those 1,512 comparisons there were no differences. Within the eleven dated news releases we also checked 22 individual revisions and the combined amounts.

For September 2023, the retrospective table shows 297,000 and 262,000 as the second and third estimates. Its displayed revision between them is −34,000. The December 8 bulletin reports −35,000, which also follows from the displayed estimates. The cause of the discrepancy is undetermined. A difference in an answer key is evidence about that key. A model reply must be inspected independently before attributing a failure to the model. [December 8 release](https://www.bls.gov/news.release/archives/empsit_12082023.htm) · [Source comparison](source-checks.json) · [All eleven original bulletin links and values](bulletins.json)

The normalized tables preserve monthly numbers and source units. Run `python experiments/payroll-desk/audit.py` to repeat the arithmetic and dated-release checks offline. Direct HTTP requests to the source HTML returned 403 in this environment. The numbers were read from the public indexed BLS pages. [Registered editor desk](../1149-payroll-bulletins/dated-brief.json)
