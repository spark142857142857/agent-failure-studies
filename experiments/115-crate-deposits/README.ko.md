# 115 · 반납이 접수된 뒤 고객 계정에 남는 상자 보증금은 얼마일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

빈 상자와 새 상자를 일대일로 교환하면 보증금 개수는 그대로다. 별도 반납이 접수됐는지 수거 예정인지에 따라 미결 상자와 보증금이 달라진다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
