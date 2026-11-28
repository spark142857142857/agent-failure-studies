# 부채 명세의 줄표가 숫자 2,013으로 입력됐다

[English](README.md)

Zimmer의 2009년 연차보고서는 2010년에 만기가 돌아오는 장기부채 칸을 줄표로 표시했다. FinQA가 같은 레코드에 배포한 두 표를 비교하면 원문 형태는 달러 기호 뒤의 ‘–’이고 가공본은 달러 기호 뒤의 ‘2013’이다. 이 줄표의 유니코드 번호가 U+2013이다. 가공본을 받아 숫자 필드를 채운 모델은 2013을 입력했다. [원보고서 58쪽](https://www.annualreports.com/HostedData/AnnualReportArchive/z/NYSE_ZBH_2009.pdf#page=58) · [원문·가공본의 같은 셀](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/filing-counter/dash-sources.json) · [실제 입력 결과](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1194-dash-in-the-register/runs/processed-table/01-page-481/response.txt)

긴 줄표 ‘—’가 2014로 바뀐 경우도 있었다. 테스트 자료 1,147개에서 같은 위치의 셀을 맞춰 보니 40개 보고서 페이지에서 조건과 일치하는 셀이 315회 등장했다. 같은 페이지가 여러 문제에 쓰일 수 있다. 10개 페이지를 두 번씩 읽혔을 때 가공본에서는 20회 모두 줄표 자리에 숫자가 들어갔다. 원문 형태에서는 20회 모두 해당 칸을 비우고 함께 요청한 정상 숫자를 맞혔다. 실제 연도에도 2013과 2014가 쓰이므로 원본 셀을 대조해야 한다. [가공본 실험](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1194-dash-in-the-register/evaluations/processed-table.json) · [원문 형태 실험](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1194-dash-in-the-register/evaluations/original-table.json)
