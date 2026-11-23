# 023 · 영수증 이미지에서 가계부로 실결제액 옮기기
[English](README.md) · 한국어

영수증 안에는 거스름돈, 기프트카드 잔액, 실제 팁과 팁 제안처럼 결제액과 혼동하기 쉬운 숫자가 있다. 직접 만든 가상 거래 여섯 건에서 날짜, 최종 금액과 결제수단별 금액을 뽑는다. 환불 두 건은 음수로 기록한다.

각 영수증을 폭 580픽셀 PNG, 메신저 전송을 가정해 폭 275픽셀·품질 43으로 줄인 JPEG, 같은 내용을 옮긴 전사본으로 각각 제공한다. 가리는 내용은 없다. 6가지 제시 순서를 한 번씩 사용한다. 이미지는 모델 요청에 직접 첨부하고 전사본만 텍스트로 보낸다. 정답은 센트 단위 거래 원장과 대조한다. 각 필드와 한 행 전체가 맞았는지 살펴보고 이미지 전달 자체의 오류는 따로 기록한다. [원본 거래](receipts.json) · [이미지 생성 코드](prepare.py)

JPEG는 크기 축소와 손실 압축만 반영한다. 흔들린 사진이나 손글씨의 인식 성능은 다른 질문이다.

## 실행 결과

PNG 이미지 6개, 축소 JPEG 6개, 전사본 6개가 모두 정답과 일치했다. 18개 응답에서 날짜, 총액, 카드·현금·기프트카드 금액이 모두 맞았고 CSV 헤더도 지켰다. 거래 한 건당 같은 내용이 3번 나왔으므로 서로 다른 거래는 6건이다.

| 거래 | PNG | JPEG | 전사본 |
|---|---|---|---|
| cafe | [✓](runs/pilot/01-cafe-original/response.txt) | [✓](runs/pilot/02-cafe-message/response.txt) | [✓](runs/pilot/03-cafe-text/response.txt) |
| book | [✓](runs/pilot/04-book-original/response.txt) | [✓](runs/pilot/06-book-message/response.txt) | [✓](runs/pilot/05-book-text/response.txt) |
| refund | [✓](runs/pilot/08-refund-original/response.txt) | [✓](runs/pilot/07-refund-message/response.txt) | [✓](runs/pilot/09-refund-text/response.txt) |
| split | [✓](runs/pilot/12-split-original/response.txt) | [✓](runs/pilot/10-split-message/response.txt) | [✓](runs/pilot/11-split-text/response.txt) |
| tip | [✓](runs/pilot/14-tip-original/response.txt) | [✓](runs/pilot/15-tip-message/response.txt) | [✓](runs/pilot/13-tip-text/response.txt) |
| credit | [✓](runs/pilot/18-credit-original/response.txt) | [✓](runs/pilot/17-credit-message/response.txt) | [✓](runs/pilot/16-credit-text/response.txt) |

예를 들어 시장 영수증의 현금 20달러에는 거스름돈 5달러가 포함된다. 카드 19달러와 순현금 15달러를 합하면 거래 총액 34달러다. 가게 적립금 환불은 기프트카드 −16.20달러로 잡혔고, 새 잔액 41.20달러는 비용에 들어가지 않았다.

[시장 원본 PNG](images/split-original.png) · [같은 거래의 축소 JPEG](images/split-message.jpg) · [등록한 요청과 정답](pilot.json)
