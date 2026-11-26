# 133 · 대리인이 지금 이 물품을 수령할 권한이 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

수령자의 이름, 물품, 유효일, 취소 여부를 함께 확인했다. 다른 물품에 대한 옛 위임장으로 현재 물품을 내줄 수는 없다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/editorial_decisions.py)
