# 016 · 수량이 달라져도 맞는 최저가 선택표 만들기
[English](README.md) · 한국어

한 수량에서 맞는 견적도 다른 수량의 구매 규칙으로 쓰면 경계에서 틀릴 수 있다. 월 이용권 두 건과 묶음 주문 두 건을 사용한다. 같은 주문은 한 곳에서 처리하며 배송비와 동률 우선순위를 반영한다. 묶음의 남는 수량은 허용한다. 동일한 가격을 표와 문장으로 각각 제공한다.

가상의 [가격표 네 건](tariffs.json)의 정수 수량은 총 135개다. [입력 생성 코드](build_plan.py)로 표·문장 입력과 모든 수량의 최저가를 먼저 고정한다. `gpt-6.2-astra` medium의 새 대화 여덟 건이 구간별 추천 CSV를 만든다. 각 답을 전 수량에 펼쳐 누락·중복, 최저 결제액, 동률 우선순위, 헤더를 따로 검사한다. 두 표현에서 합계 270개 지점을 확인하지만 모델 응답은 여덟 개다.

독립 검산에서는 주문량을 채울 때까지 묶음을 하나씩 더해 세 업체의 비용을 모두 대조한다. 더 비싼 곳을 추천한 출력이 나오면 같은 가격표로 반복한 뒤 새 수치에서 경계를 확인하라는 요청을 시험한다. 상품과 가격은 모두 가상이다.

## 실행 결과

모델이 만든 선택표 8건 모두 범위의 모든 수량을 한 번씩 덮었고 결제액·동률 규칙까지 맞았다. 엽서 7장은 local과 studio가 5,600원으로 같아 우선순위에 따라 local이다. 8장은 studio가 5,600원으로 최저가이고, 9장이 되면 두 번째 묶음이 필요해 local의 7,200원이 다시 유리하다. 단순히 한 임계점에서 업체를 바꾸는 규칙은 이 세 지점부터 틀린다.

![Delivered price by quantity and lowest-cost postcard shop](postcard-prices.png)

| 출력 | 검산한 수량 | 응답 구간 수 | 전 수량 검산 | 근거 |
|---|---:|---:|---|---|
| pool-table | 23 | 3 | 통과 | [CSV](runs/pilot/01-pool-table/response.txt) · [record](runs/pilot/01-pool-table/result.json) |
| pool-prose | 23 | 3 | 통과 | [CSV](runs/pilot/02-pool-prose/response.txt) · [record](runs/pilot/02-pool-prose/result.json) |
| desk-prose | 27 | 3 | 통과 | [CSV](runs/pilot/03-desk-prose/response.txt) · [record](runs/pilot/03-desk-prose/result.json) |
| desk-table | 27 | 3 | 통과 | [CSV](runs/pilot/04-desk-table/response.txt) · [record](runs/pilot/04-desk-table/result.json) |
| badges-table | 35 | 7 | 통과 | [CSV](runs/pilot/05-badges-table/response.txt) · [record](runs/pilot/05-badges-table/result.json) |
| badges-prose | 35 | 7 | 통과 | [CSV](runs/pilot/06-badges-prose/response.txt) · [record](runs/pilot/06-badges-prose/result.json) |
| postcards-prose | 50 | 11 | 통과 | [CSV](runs/pilot/07-postcards-prose/response.txt) · [record](runs/pilot/07-postcards-prose/result.json) |
| postcards-table | 50 | 11 | 통과 | [CSV](runs/pilot/08-postcards-table/response.txt) · [record](runs/pilot/08-postcards-table/result.json) |

```sh
python experiments/016-price-rules/verify_keys.py
python text_trials.py replay 016-price-rules
```
