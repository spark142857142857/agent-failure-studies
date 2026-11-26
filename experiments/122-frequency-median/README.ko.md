# 122 · 대기 시간별 인원표에서 방문객의 중앙값은 얼마일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

인쇄된 시간 범주의 개수가 아니라 각 시간에 해당하는 방문 인원을 기준으로 중앙값을 구했다. 추가 인원이 가장 오래 기다린 집단에 들어가는 조건을 비교했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
