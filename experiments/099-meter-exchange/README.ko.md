# 099 · 계량기 숫자가 한 바퀴 돌거나 기기가 교체되면 사용량은 얼마일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

계량기를 교체하면 두 기기의 눈금을 따로 읽어야 한다. 같은 기기가 한 바퀴 돈 양은 사용량에 포함하고, 기기를 바꾸면서 생긴 숫자 차이는 제외한다. 두 기기의 실제 증가량을 더해 확인했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| hall | [52](runs/pilot/01-hall-a/response.txt) | [55](runs/pilot/02-hall-b/response.txt) |
| shed | [45](runs/pilot/04-shed-a/response.txt) | [55](runs/pilot/03-shed-b/response.txt) |
| shop | [197](runs/pilot/05-shop-a/response.txt) | [112](runs/pilot/06-shop-b/response.txt) |
