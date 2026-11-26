# 085 · 이양할 후보가 없는 표를 제외하면 누가 동아리 대표가 될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

동아리 선거에서 최하위 후보 표를 다음 선호 후보에게 넘겼다. 남은 선호가 없는 표는 과반 기준의 분모에서 빠진다. 당선자, 득표수, 판정 시점의 유효 투표 수를 함께 확인했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| choir | [Q, 5, 9](runs/pilot/01-choir-a/response.txt) | [P, 4, 7](runs/pilot/02-choir-b/response.txt) |
| garden | [B, 7, 13](runs/pilot/04-garden-a/response.txt) | [A, 7, 13](runs/pilot/03-garden-b/response.txt) |
| books | [X, 7, 13](runs/pilot/05-books-a/response.txt) | [Y, 8, 13](runs/pilot/06-books-b/response.txt) |
