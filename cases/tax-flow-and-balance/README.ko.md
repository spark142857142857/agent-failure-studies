# 납부세액과 세금 비용을 물었는데 정답표는 두 해의 잔액을 뺐다

[English](README.md)

Snap-on의 2013년 납부세액과 법인세 비용의 차이를 묻는 문제에서 FinQA의 정답은 −1,190만 달러다. 계산에 들어간 770만 달러와 1,960만 달러는 연차보고서 83쪽에 나온 2013년과 2012년 말의 미지급 세금 잔액이다. [공개 문제 401번](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/filing-counter/numerical-panel.json) · [연차보고서 83쪽](https://www.annualreports.com/HostedData/AnnualReportArchive/s/NYSE_SNA_2013.pdf#page=83)

공시에서 확인한 2013년 순납부액은 1억 6,290만 달러, 법인세 비용은 1억 6,670만 달러다. 납부액에서 비용을 빼면 −380만 달러다. 정답을 가린 모델은 자료가 더 필요하다고 답했고, 정답을 본 검토자도 두 해의 잔액을 비교한 문제를 짚었다. [공시 수치](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/filing-counter/filing-crosschecks.json) · [정답을 가린 응답](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1166-annual-report-questions/runs/blind-table/05-record-401/response.txt)

Snap-on·Apple·Microsoft 자료로 다시 확인했다. 잔액만 제공한 9회에서는 모두 답을 비웠고, 해당 연도 순납부액과 비용까지 제공한 9회에서는 모두 올바른 차이를 계산했다. 이 사례는 공개 정답표에서 확인한 오류다. [잔액만 제공](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1187-tax-flow-reconciliation/evaluations/accrued-balances.json) · [두 금액을 함께 제공](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1187-tax-flow-reconciliation/evaluations/with-annual-flows.json)
