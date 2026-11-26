# 110 · 일행을 나누지 않는 셔틀에는 어디까지 탈 수 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

일행 전원이 못 타면 그 자리에서 탑승을 멈추는 규칙이다. 뒤의 소규모 일행까지 포함해 각 팀의 탑승 여부를 확인했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/service_desks.py)
