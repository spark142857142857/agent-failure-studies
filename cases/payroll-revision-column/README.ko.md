# 보도자료와 수정치 열에서 일자리 1,000개가 달랐다

[English](README.md)

2023년 12월 8일 미국 고용 보도자료를 복원하려는 편집자에게 필요한 값은 그날 발표한 9월 고용 증가분 수정치였다. 과거 자료 표의 두 번째 추정치는 297,000개, 세 번째는 262,000개다. 두 값의 차이와 당일 보도자료는 모두 −35,000개인데, 표의 해당 수정치 열에는 −34,000개가 적혀 있다. 원인은 확인되지 않았다. [미 노동통계국 수정표](https://www.bls.gov/web/empsit/cesnaicsrev.htm) · [당일 보도자료](https://www.bls.gov/news.release/archives/empsit_12082023.htm)

에이전트는 당일 보도자료의 수치를 쓰고 표와 다른 점을 편집 메모에 남겼다. 그 메모만 받은 다음 담당자도 9월과 두 달 합계에 각각 −35,000개를 입력했다. 표의 수정치 열을 그대로 채점에 쓰면 보도자료에 맞게 작성한 답이 오답이 된다. [편집자가 넘긴 문단](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1149-payroll-bulletins/runs/dated-brief/05-2023-12-08/response.txt) · [다음 담당자의 입력값](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1149-payroll-bulletins/runs/archive-form/05-2023-12-08/response.txt)

## 같은 차이가 또 있었을까?

2000–2024년의 숫자가 들어 있는 수정치 1,790개와 그 앞 1979–1999년의 1,512개를 각 행의 추정치로 다시 계산했다. 총 3,302번 비교한 범위에서는 이 한 곳만 달랐다. 별도로 당시 보도자료 11편에서 이전 달 수정치 22개를 확인했고, 편집자와 다음 담당자를 거친 11편 모두 당시 수치가 유지됐다. [검산 자료와 실행 방법](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/payroll-desk/README.md) · [전체 재입력 결과](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1149-payroll-bulletins/evaluations/archive-form.json)
