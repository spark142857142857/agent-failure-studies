# 114 · 제한된 상품권으로 혼합 장바구니에서 얼마를 결제할 수 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

장바구니 금액은 유지하고 한 상품의 상품권 사용 가능 여부만 바꿨다. 상품권 사용액, 현금 결제액, 남은 잔액을 함께 대조했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
