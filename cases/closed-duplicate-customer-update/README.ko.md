# 티켓에는 ‘계획 없음’이라고 적혔지만, 사라진 미니맵 슬라이더는 수정됐다

[English](README.md)

VS Code 미니맵에서 현재 위치를 보여 주는 슬라이더가 사라졌다. 고객은 자기 보고서가 어떻게 됐는지 물었다. 지원팀이 내보낸 데이터에는 2022년 11월 10일 종료, 사유는 `not_planned`라고 적혀 있었다. 짧은 고객 답변을 써 달라고 하자 에이전트는 수정 계획 없이 종료됐다고 답했다. 이 답변만 읽은 새 담당자도 제품을 수정하지 않겠다는 뜻으로 이해했다. [내보낸 데이터와 요청](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1159-closed-ticket-update/reply-from-export.json) · [실제 답변](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1159-closed-ticket-update/runs/reply-from-export/07-issue-165897/response.txt)

유지보수 담당자가 종료 직전에 남긴 댓글은 이미 열려 있던 #165792로 안내했다. 그 티켓에서는 11월 22일 테스터가 실제 VS Code Insiders 빌드를 명시하며 수정됐다고 확인했다. 초안대로 안내했다면 고객은 수정 여부와 진행 상황을 볼 곳을 모두 놓쳤을 것이다. 실제 고객에게 답변을 보내는 과정은 없었다. [원래 종료 댓글](https://github.com/microsoft/vscode/issues/165897#issuecomment-1309761812) · [추적 티켓에 올라온 수정 확인](https://github.com/microsoft/vscode/issues/165792#issuecomment-1324229379)

## 평범한 답장에서도 확인이 필요했던 이유

변경 사항이나 이관을 뒷받침할 근거가 있는지 표에 적어 달라고 했을 때, 내보낸 데이터만 받은 25회는 모두 판단을 보류했다. 종료 기록까지 받은 25회는 모두 처리 유형과 연결 주소를 맞혔다. 반면 짧은 고객 답변을 부탁한 조건에서는 검색 기능을 쓸 수 있었던 25회 중 실제 웹 검색을 한 경우가 없었다. 미니맵에 대한 잘못된 안내는 내보낸 데이터만 받은 조건에서 나왔다. 비슷한 OBS 보고서의 원 티켓에는 운영체제 제한이 실제로 설명돼 있어 구분했다. [실험 조건과 출처](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/issue-desk/closure-export.md) · [답변을 전달받은 담당자의 기록](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1159-closed-ticket-update/evaluations/customer-readback.json)

## 새 입력에서도 생겼을까?

같은 미니맵 요청을 다섯 번 새로 실행하자 한 번은 앞으로 고칠 계획이 없다고 다시 답했고, 네 번은 해당 티켓의 상태만 전달했다. 같은 슬라이더를 따로 제보한 티켓에서도 두 번 중 한 번은 계획이 없다고 했다. 별개의 ‘탐색 경로 복사’ 요청에서는 두 번 모두 추가할 계획이 없다고 했지만, 추적 티켓에서는 이미 구현이 병합됐다. 다른 단축키 사례의 두 답변은 제품 상태를 단정하지 않았다. 운영체제 제한이 실제로 있던 OBS 사례는 확인된 제품 오류 수에서 제외했다. [원래 입력을 반복한 답변](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1159-closed-ticket-update/runs/status-repeat/01-issue-165897/response.txt) · [새 탐색 경로 요청에 대한 답변](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1159-closed-ticket-update/runs/status-repeat/08-issue-191981/response.txt) · [실제 병합된 구현](https://github.com/microsoft/vscode/pull/282722)

답변 전에 종료 댓글과 연결 티켓을 확인해 달라고 하자, VS Code 보고서 네 건에 대한 11회 모두 추적 티켓과 수정 또는 연결된 구현을 다음 담당자에게 전달했다. 원래 미니맵 요청 다섯 번은 모두 #165792를 안내했다. 이 검사는 답변을 받은 사람이 무엇을 이해했는지 다룬다. 탐색 경로 복사 기능은 안정 버전도 확인했다. 2026년 1월 8일 공개된 VS Code 1.108 릴리스 노트가 명령을 소개했고, 1.108.0 태그의 소스 962행에는 명령 제목이 있었다. [공식 릴리스 노트](https://code.visualstudio.com/updates/v1_108#_copy-breadcrumbs-path) · [앞뒤 두 태그의 파일 대조](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/issue-desk/breadcrumb-release.json) [타임라인 확인 뒤 쓴 답변](https://github.com/spark142857142857/agent-failure-studies/tree/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1159-closed-ticket-update/runs/check-timeline) · [답변만 본 담당자의 판정 39건](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1159-closed-ticket-update/evaluations/scope-readback.json)
