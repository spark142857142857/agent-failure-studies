# 087 · 창고 간 이동이 끝나지 않은 물품은 마감 시 어디에 잡힐까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

입고 예정 통지는 물건보다 먼저 올 수 있다. 마감표에서 출고·서명 인수·미서명 통지를 구분하고, 양쪽 매장의 재고와 이동 중 수량을 모두 계산했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| mugs | [23, 14, 2](runs/pilot/01-mugs-a/response.txt) | [23, 7, 9](runs/pilot/02-mugs-b/response.txt) |
| paper | [18, 19, 0](runs/pilot/04-paper-a/response.txt) | [16, 19, 2](runs/pilot/03-paper-b/response.txt) |
| ink | [21, 21, 3](runs/pilot/05-ink-a/response.txt) | [17, 21, 7](runs/pilot/06-ink-b/response.txt) |
