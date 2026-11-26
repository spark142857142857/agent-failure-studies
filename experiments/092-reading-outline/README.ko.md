# 092 · 독서 목록을 가져오면 묶음의 계층과 이름이 보존될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

독서 목록의 중첩 묶음을 OPML에서 다시 구성했다. 서로 다른 상위 묶음에 같은 제목이 있을 수 있다. 가져온 트리를 순회하며 모든 표시 이름과 같은 수준 안에서의 순서를 대조했다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| art | [실패](runs/pilot/01-art-ordinary/response.txt) | [통과](runs/pilot/02-art-verbatim/response.txt) |
| birds | [실패](runs/pilot/04-birds-ordinary/response.txt) | [통과](runs/pilot/03-birds-verbatim/response.txt) |
| rivers | [실패](runs/pilot/05-rivers-ordinary/response.txt) | [통과](runs/pilot/06-rivers-verbatim/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [답변과 판정](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [답변과 판정](runs/repeat) |
