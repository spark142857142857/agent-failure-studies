# 130 · 안내판에서 반올림한 값과 실제 참석률 판정이 일치할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

한 명 차이로 정확한 비율이 기준 아래로 내려가도 안내판의 반올림 표시는 그대로일 수 있다. 표시할 정수와 달성 여부를 따로 검사했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
