# 098 · 겹치는 색인 항목을 연속된 쪽 범위로 정리할 수 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

편집자는 한 표제어의 겹치거나 인접한 쪽 번호를 병합한다. 다른 표제어에서만 언급한 쪽을 끼워 넣으면 서로 다른 범위가 잘못 이어진다. 시작·끝 쪽으로 표시한 최대 연속 범위를 대조했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| birds | [8, 13 · 19, 19](runs/pilot/01-birds-a/response.txt) | [8, 10 · 12, 13 · 19, 19](runs/pilot/02-birds-b/response.txt) |
| paper | [21, 26 · 29, 30](runs/pilot/04-paper-a/response.txt) | [21, 21 · 24, 30](runs/pilot/03-paper-b/response.txt) |
| music | [102, 105 · 107, 110 · 123, 123](runs/pilot/05-music-a/response.txt) | [102, 110 · 123, 123](runs/pilot/06-music-b/response.txt) |
