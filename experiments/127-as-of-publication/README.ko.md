# 127 · 마감 시점까지 받은 정정 자료로 어떤 수치를 발표할 수 있었을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

자료가 설명하는 운행일과 정정 자료를 접수한 시각은 다르다. 마감 시각을 1분 당겨 최신 정정치가 포함되는지 확인했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
