# 120 · 확정 입고와 예약분을 반영해 오늘 몇 상자를 발주할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

현재고에서 예약분을 빼고 마감 전에 확정 입고될 물량만 더했다. 늦거나 미확정인 배송분은 오늘 발주할 묶음 수를 줄여 주지 않는다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
