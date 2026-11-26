# 097 · 완제품 키트를 먼저 쓰면 낱개로 포장할 재료는 얼마나 남을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

작업실에 이미 밀봉된 키트가 일부 있다. 키트를 뜯지 않고 남은 주문분과 별도 주문한 예비품만 낱개로 포장한다. 완제품 수를 바꿔 포장할 구성품 수량이 어떻게 달라지는지 확인했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| sketch | [18, 6, 6](runs/pilot/01-sketch-a/response.txt) | [21, 7, 8](runs/pilot/02-sketch-b/response.txt) |
| book | [12, 5, 1](runs/pilot/04-book-a/response.txt) | [8, 5, 0](runs/pilot/03-book-b/response.txt) |
| tag | [10, 3, 9](runs/pilot/05-tag-a/response.txt) | [4, 0, 0](runs/pilot/06-tag-b/response.txt) |
