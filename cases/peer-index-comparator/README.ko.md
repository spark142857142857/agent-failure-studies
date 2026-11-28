# ‘예’는 맞았지만 비교한 지수가 달랐다

[English](README.md)

2017년까지 5년간 CME가 S&P 500보다 높은 성과를 냈는지 묻는 문제의 답은 ‘예’다. 그런데 공개 계산식은 CME의 370.32를 동종기업 지수 323.23과 비교했다. 같은 기준으로 환산한 S&P 500의 연말 값은 208.14다. 두 비교 모두 ‘예’여서 마지막 답만 보면 오류가 보이지 않는다. [회사 원본 그래프 40쪽](https://www.annualreports.com/HostedData/AnnualReportArchive/c/NASDAQ_CME_2017.pdf#page=40) · [공개 계산식 148번](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/filing-counter/filing-crosschecks.json)

같은 그래프에서 2013년을 보면 CME는 164.01, S&P 500은 132.39, 동종기업 지수는 176.61이다. 비교할 행을 잘못 고르면 이번에는 답까지 뒤집힌다. 2015년에도 같은 현상이 나타난다. 5개 연말을 대상으로 한 새 요청 20회에서는 모델이 모두 올바른 지수를 골랐다. 이 사례의 오류는 공개 계산식에 있었다. [기존 계산식을 보여 준 결과](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1188-benchmark-row-selection/evaluations/archived-calculation.json) · [표만 준 결과](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1188-benchmark-row-selection/evaluations/source-table.json)
