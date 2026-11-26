# 129 · 신청 절차를 정해진 순서로 끝낸 방문자는 누구일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

앞선 START가 순서에 맞지 않아도 그 뒤에 유효한 신청 순서가 있을 수 있다. 후속 비교에서는 제안된 SQLite 집계문을 처음 보는 방문 로그에 실행했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |
| [programs](programs.json) | 24 | 22 | 0 | [원문](runs/programs) |
| [query-repeat](query-repeat.json) | 6 | 5 | 0 | [원문](runs/query-repeat) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)

SQL 배치의 통과 기준은 응답 전체가 SQLite에서 실행되고 처음 보는 테이블 32개의 인원수를 모두 맞추는 것이다. 답변 하나는 모델 턴 하나로 센다. 코드 블록 안쪽만 실행한 결과도 보관했다. [사용한 방문 로그](hidden-logs.json) · [SQL별 32개 실행 결과](evaluations/programs.json) · [반복 실행](evaluations/query-repeat.json)
