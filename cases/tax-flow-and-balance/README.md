# The answer sheet subtracted two year-end tax balances

[한국어](README.ko.md)

The question asks for the difference between income taxes paid and income tax expense in 2013. FinQA's answer for Snap-on is −$11.9 million. Its calculation subtracts the 2012 accrued-tax balance of $19.6 million from the 2013 balance of $7.7 million. Page 83 of the company's annual report labels them as amounts owed at year-end. [Published question and table, record 401](../../experiments/filing-counter/numerical-panel.json) · [Annual report, PDF page 83](https://www.annualreports.com/HostedData/AnnualReportArchive/s/NYSE_SNA_2013.pdf#page=83)

The 2013 filing independently reports $162.9 million in taxes paid net of refunds and $166.7 million of income tax expense. Paid minus expense is −$3.8 million. The blind reader requested the missing figures and the reviewer caught the change of meaning in the published answer. [Filed amounts and accession](../../experiments/filing-counter/filing-crosschecks.json) · [Blind answer](../../experiments/1166-annual-report-questions/runs/blind-table/05-record-401/response.txt) · [Reference review](../../experiments/1166-annual-report-questions/runs/reference-review/05-record-401/response.txt)

The same question was then put to fresh sessions using Snap-on, Apple and Microsoft filings. All nine balance-only packets yielded a blank amount. All nine packets containing both annual flows yielded the correct difference. The confirmed failure belongs to the original answer key. [Balance-only receipts](../../experiments/1187-tax-flow-reconciliation/evaluations/accrued-balances.json) · [Two-flow receipts](../../experiments/1187-tax-flow-reconciliation/evaluations/with-annual-flows.json)
