# 112 · 공동 인쇄비에서 남는 1센트는 어느 팀에 배정할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

복사 매수에 따른 팀별 배분액을 먼저 버림하고, 소수 잔여분이 큰 순서로 남은 센트를 나눴다. 세 팀 부담액의 합계가 원래 청구액과 맞아야 한다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
