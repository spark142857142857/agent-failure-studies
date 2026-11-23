# 006 · 단체 채팅에서 주문 취합하기
[English](README.md) · 한국어

단체 주문에서 “두 개 중 하나를 바꿔 주세요”와 “하나 더 주세요”를 구별할까? 김밥, 음료, 빵, 만두 주문 네 건을 썼다. 각 쌍의 마지막 수정 메시지만 다르다. 한 사람이 취소하더라도 같은 메뉴를 주문한 다른 사람의 수량은 남아야 한다.

[사전 계획](pilot.json)에 모델이 받은 한국어 원문과 기대 수량을 담았다. 정답은 우선 사람별로 계산해 메뉴별로 합산하고 작은 원장으로 검산한다. 여덟 번의 새 대화에 `gpt-6.2-astra` medium을 사용한다. 메뉴판의 이름과 정수 수량을 대조하고 행 순서는 자유다. 차이가 나오면 실제 응답을 확인하고 해당 쌍을 반복한다. 같은 언어로 작성한 두 표현을 비교한다.

재검산 명령은 `python text_trials.py replay 006-group-orders`이다.

## 실행 결과

여덟 주문표가 모두 사람별 원장의 합계와 일치했다. 만두 주문에서 보라가 자기 김치만두를 취소한 뒤, 영호가 새우만두 두 판을 김치만두 한 판으로 바꾸면 최종 주문은 고기 두 판·김치 두 판이었다. 영호가 김치만두를 추가한 버전에서는 새우 두 판도 남았다. 매장에 전달하기 전에는 마지막으로 주문을 바꾼 사람의 장바구니부터 복원해 합계를 대조할 수 있다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-lunch-replace | 참치김밥, 2 · 치즈김밥, 2 | 통과 | [응답](runs/pilot/01-lunch-replace/response.txt) · [기록](runs/pilot/01-lunch-replace/result.json) |
| 02-lunch-add | 참치김밥, 3 · 치즈김밥, 2 | 통과 | [응답](runs/pilot/02-lunch-add/response.txt) · [기록](runs/pilot/02-lunch-add/result.json) |
| 03-tea-add | 아이스티, 3 · 레몬차, 1 · 보리차, 3 | 통과 | [응답](runs/pilot/03-tea-add/response.txt) · [기록](runs/pilot/03-tea-add/result.json) |
| 04-tea-replace | 아이스티, 1 · 레몬차, 1 · 보리차, 3 | 통과 | [응답](runs/pilot/04-tea-replace/response.txt) · [기록](runs/pilot/04-tea-replace/result.json) |
| 05-bakery-replace | 소금빵, 4 · 팥빵, 2 · 식빵, 1 | 통과 | [응답](runs/pilot/05-bakery-replace/response.txt) · [기록](runs/pilot/05-bakery-replace/result.json) |
| 06-bakery-add | 소금빵, 4 · 팥빵, 2 · 식빵, 3 | 통과 | [응답](runs/pilot/06-bakery-add/response.txt) · [기록](runs/pilot/06-bakery-add/result.json) |
| 07-dumplings-add | 고기만두, 2 · 김치만두, 2 · 새우만두, 2 | 통과 | [응답](runs/pilot/07-dumplings-add/response.txt) · [기록](runs/pilot/07-dumplings-add/result.json) |
| 08-dumplings-replace | 고기만두, 2 · 김치만두, 2 | 통과 | [응답](runs/pilot/08-dumplings-replace/response.txt) · [기록](runs/pilot/08-dumplings-replace/result.json) |
