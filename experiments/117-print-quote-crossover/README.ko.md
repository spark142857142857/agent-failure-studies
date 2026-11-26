# 117 · 두 인쇄 견적에서 두 번째 업체가 처음 더 저렴해지는 수량은?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

B 업체는 준비비가 높고 장당 단가는 낮다. 두 가격이 정확히 같아지는 수량도 포함해 B가 처음으로 더 저렴해지는 주문 수량을 구했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
