# 119 · 오프라인 계산대 기록을 동기화한 뒤 실제 판매 수량은?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

품번과 수량이 같아도 실제로 두 번 판매한 기록일 수 있다. 이벤트 ID로 재전송을 제거한 뒤 반품을 차감했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
