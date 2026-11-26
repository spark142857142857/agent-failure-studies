# 103 · 공용 건조기를 쓰는 두 번째 세탁물은 언제 찾을 수 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

세탁기는 동시에 시작하지만 초록 세탁물이 나왔을 때 건조기가 아직 사용 중일 수 있다. 옮겨 담는 시간도 건조기 점유 시간에 넣어 수령 시각을 계산했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/service_desks.py)
