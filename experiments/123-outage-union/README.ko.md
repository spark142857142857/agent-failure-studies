# 123 · 키오스크 장애 기록이 겹칠 때 실제 운영 중단 시간은?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

장애 알림 여러 개가 같은 분을 가리킬 수 있다. 각 알림을 키오스크 운영 시간 안으로 자른 다음 중복 분을 한 번만 셌다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
