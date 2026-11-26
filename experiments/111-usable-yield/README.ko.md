# 111 · 손질 후 실제 사용량을 기준으로 어느 포장이 저렴할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

표시 중량에서 물을 빼고 손질한 뒤의 실사용량을 기준으로 비교했다. 큰 포장의 손질 손실이 작은 포장의 두 배를 조금 넘거나 밑도는 경우를 나눴다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
