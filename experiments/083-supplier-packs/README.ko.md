# 083 · 포장 단위와 배송비를 합치면 어느 공급처가 저렴할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

한 공급처에서 묶음 단위로만 주문할 수 있다. 수요가 한 개 늘면 묶음을 더 사야 하거나 무료 배송 기준을 넘을 수 있다. 공급처 이름과 배송비를 더한 최종 금액을 함께 확인했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| ribbon | [A, 1980](runs/pilot/01-ribbon-a/response.txt) | [B, 2100](runs/pilot/02-ribbon-b/response.txt) |
| tags | [B, 1300](runs/pilot/04-tags-a/response.txt) | [A, 1540](runs/pilot/03-tags-b/response.txt) |
| cups | [A, 2320](runs/pilot/05-cups-a/response.txt) | [B, 2340](runs/pilot/06-cups-b/response.txt) |
