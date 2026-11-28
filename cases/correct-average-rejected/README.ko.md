# 평균은 79.33인데 채점기는 61을 기대했다

[English](README.md)

Aon의 연차보고서에 실린 3개 연도의 옵션 행사 내재가치는 104, 61, 73백만 달러다. 평균은 79.33백만 달러다. FinQA의 사람이 읽는 정답도 79.3이지만, 실행 결과를 채점할 때 비교하는 값은 61.0이다. [연차보고서 96쪽](https://www.annualreports.com/HostedData/AnnualReportArchive/a/NYSE_AON_2015.pdf#page=96) · [공개된 두 정답 필드](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/filing-counter/filing-crosschecks.json) · [공식 채점 코드](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/code/evaluate/evaluate.py#L418-L445)

새 세션 세 번 모두 세 숫자를 더해 3으로 나누는 프로그램을 제출했다. 원래 평가기로 실행하면 모두 79.33333이 나와 실행 채점에서 탈락한다. 서로 다른 일곱 문제를 세 번씩 푼 후속 실험에서는 21개 프로그램 모두 원표의 계산과 일치했고, 그중 12개가 공개 실행 정답과 달랐다. 불일치가 발견된 네 문제를 의도적으로 포함한 결과다. [제출한 평균 계산식](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1189-answer-key-execution/runs/calculations/05-item-298/response.txt) · [21회 실행 결과](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1189-answer-key-execution/evaluations/calculations.json)
