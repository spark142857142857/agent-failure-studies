# 079 · 대여 창구에서 다음 공구는 누구에게 배정할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

다음 예약 전까지 공구를 쓸 수 있는 사람을 대기 순서대로 골랐다. 현장에 없거나 반납 시간을 맞추지 못하는 사람의 순번은 보존한다. 다음 예약을 1분 옮기면 배정 대상이 바뀌고, 한 예시에서는 아무에게도 줄 수 없다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| drill | [Ava](runs/pilot/01-drill-a/response.txt) | [Ben](runs/pilot/02-drill-b/response.txt) |
| saw | [Kim](runs/pilot/04-saw-a/response.txt) | [NONE](runs/pilot/03-saw-b/response.txt) |
| sander | [Mae](runs/pilot/05-sander-a/response.txt) | [Luis](runs/pilot/06-sander-b/response.txt) |
