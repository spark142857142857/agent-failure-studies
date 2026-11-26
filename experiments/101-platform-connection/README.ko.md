# 101 · 승강장 이동 후 어느 열차에 탈 수 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

도착 시각에 각 승강장까지의 도보 시간을 더하고 문 닫는 시각과 대조했다. 마지막 환승역에서는 탈 수 있는 열차 두 대의 출발 시각이 같았다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 5 | 0 | [원문](runs/transfer) |
| [repeat](repeat.json) | 6 | 2 | 0 | [원문](runs/repeat) |
| [ties](ties.json) | 15 | 15 | 1 | [원문](runs/ties) |
| [retry-ties](retry-ties.json) | 1 | 1 | 0 | [원문](runs/retry-ties) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/service_desks.py)

원래 정답표는 T1만 허용했지만 마지막 환승역에서 T1과 T2는 모두 탈 수 있는 가장 이른 열차였다. 원래 점수와 모든 유효 출발편을 나란히 보관했다. [시간표 재검산](evaluations/transfer.json) · [채점 기준 사례](../../cases/unstated-scoring-rule/README.ko.md)

후속 검증 · [창구 선택 48건의 동점 처리](../../reports/remaining-ten.ko.md)
