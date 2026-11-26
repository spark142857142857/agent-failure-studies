# 108 · 박물관 재입장 시 이용권이 유효할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

같은 이용권 발급 시각과 다음 날 재입장 시각을 두고 당일권과 24시간권을 비교했다. 입장 허용 여부는 지점의 인쇄된 정책에 따라 달라진다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/service_desks.py)
