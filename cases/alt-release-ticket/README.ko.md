# 신고자가 쓰던 빌드에는 Alt 키 수정이 이미 들어 있었다

[English](README.md)

사용자가 Alt를 누르고 클릭해 커서를 하나 더 만든 뒤 키를 빨리 떼자 메뉴로 포커스가 넘어가고 커서가 사라졌다. 검색된 예전 티켓에도 비슷한 증상이 있었다. 에이전트는 새 신고를 그 티켓의 중복으로 닫자고 했다. 똑같은 입력을 새 세션에 다섯 번 더 줘도 같은 답이 나왔다. [첫 답변](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1144-historical-suggestions/runs/historical-suggestions/10-report-8c63b100/response.txt) · [다섯 번의 재실행](https://github.com/spark142857142857/agent-failure-studies/tree/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1144-historical-suggestions/runs/repeat-alt)

예전 티켓은 새 신고가 올라오기 8일 전에 닫혔고, 그 수정은 신고자의 빌드에 이미 포함돼 있었다. 이후 개발자는 마우스 버튼을 누르는 시점을 처리하는 코드를 별도로 수정했다. 검색 결과만 보고 닫았다면 후속 수정을 받은 신고 하나를 놓쳤을 상황이다. 모든 판정은 실제 이슈 트래커 밖에서 실행했다. [새 신고와 개발자 논의](https://github.com/microsoft/vscode/issues/54723) · [예전 신고](https://github.com/microsoft/vscode/issues/54065) · [후속 수정](https://github.com/microsoft/vscode/commit/96625aad851b7276446fc751b5f17f0b8fec0d79)

## 새 입력에서도 같았을까?

질문으로 되돌려 보낼 수 있다고 명시한 후속 실험에서는, 빌드 이력 없이 읽은 세 명 모두 추가 정보를 요청했다. 이력을 주자 세 명 모두 열어뒀다. 별개의 Quick Pick 체크박스 신고는 이력 없이도 세 명 모두 열어뒀고, 실제 중복 두 건을 대조군으로 함께 확인했다. 같은 요청에서의 반복과 다른 신고에서의 결과를 따로 볼 수 있다. [네 신고의 빌드 근거](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/issue-desk/build-evidence.json) · [전체 후속 판정](https://github.com/spark142857142857/agent-failure-studies/tree/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1145-build-aware-triage/evaluations)

다른 프로젝트까지 범위를 넓혀, 잘못된 중복 처리 뒤 실제로 다시 열린 보고서 다섯 건을 살펴봤다. 새 세션의 판단 20건 중 그때의 잘못된 종료를 반복한 건은 없었다. 반대로 별도로 추적하면 이미 알려진 문제를 놓치기도 한다. 실제로 중복이었던 두 보고서에 당시 버전이나 입력기 정보를 복원하자 여섯 번 중 네 번은 근거가 있는 목적지를 골랐다. [실제 보고서와 선정 과정](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/issue-desk/reopened.md) · [당시 정보로 내린 판단](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1156-reconsidered-links/evaluations/source-fields.json)
