# 107 · 안내원의 최장 연속 근무가 내부 기준을 넘을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

최소 휴식 시간을 채워야 연속 근무가 끊긴다. 짧은 공백을 포함한 최장 근무 구간을 구해 안내원을 교대해야 하는지 판단했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/service_desks.py)
