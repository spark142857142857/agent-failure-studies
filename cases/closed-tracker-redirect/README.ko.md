# 증상이 가장 비슷한 티켓은 이미 다른 곳을 가리키고 있었다

[English](README.md)

VS Code에서 Markdown 미리보기를 선택해도 문서 개요가 보이게 해 달라는 요청이었다. 첫 답변은 같은 요구를 적은 예전 티켓으로 사용자를 안내했다. 그런데 그 티켓은 이미 닫혔고, 실제 작업을 다루는 티켓으로 가는 링크가 있었다. 같은 검색 결과에 새 신고 이전의 상태와 연결 이력을 덧붙이자 두 번째 답변은 작업을 추적하는 티켓을 바로 가리켰다. [검색 결과만 본 답변](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1146-tracker-redirects/runs/search-cards/03-issue-136349/response.txt) · [이력을 본 답변](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1146-tracker-redirects/runs/ticket-history/03-issue-136349/response.txt) · [닫힌 티켓](https://github.com/microsoft/vscode/issues/136138) · [실제 추적 티켓](https://github.com/microsoft/vscode/issues/97095)

이전에 연결된 티켓이 있던 실제 신고 9건과 별도 요청 2건을 골랐다. 설명만 보면 9건 중 3건이 추적 티켓으로 직행했고 4건은 중간 티켓으로 갔다. 당시 이력을 보여 주면 8건이 직행했고 중간 티켓으로 간 답은 없었다. 대조군 2건은 두 조건 모두 별도로 남았다. 여기서 확인한 불편은 사용자가 링크를 한 번 더 따라가야 한다는 것이다. [신고별 날짜와 원문](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/issue-desk/redirect-evidence.json) · [판정 22개](https://github.com/spark142857142857/agent-failure-studies/tree/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1146-tracker-redirects/evaluations)
