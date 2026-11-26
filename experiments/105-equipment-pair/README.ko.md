# 105 · 녹음 내내 두 장비를 모두 쓸 수 있는 방은 어디일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

같은 방에서 카메라와 마이크를 처음부터 끝까지 쓸 수 있어야 한다. 직전 예약이 시작 시각에 딱 끝나는 경우와 1분 겹치는 경우를 비교했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/service_desks.py)
