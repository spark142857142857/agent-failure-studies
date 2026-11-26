# 124 · 서로 겹치는 세 공지의 고유 열람 인원은 몇 명일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

공지 두 개의 중복 열람자에는 세 공지를 전부 본 사람도 포함된다. 개별·쌍별 인원은 고정하고 세 집합 교집합의 확인 인원만 바꿨다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
