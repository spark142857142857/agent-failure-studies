# 125 · 첫 주 신규 방문자 중 다음 주에 돌아온 인원은?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

첫 주에 들렀어도 그 전에 온 기록이 있으면 신규 방문자가 아니다. 다음 주의 중복 방문은 한 명으로 세고, 한 방문객의 재방문일을 주 경계 전후로 바꿨다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
