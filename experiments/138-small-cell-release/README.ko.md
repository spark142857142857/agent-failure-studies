# 138 · 비공개 처리한 설문 셀이 표에 남은 값으로 복원될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

행 합계가 있고 한 셀만 숨기면 뺄셈으로 그 값을 알아낼 수 있다. 두 셀을 숨기고 잔여 합이 양수면 배분 방법이 여러 개다. 출력에는 공개 가능 여부만 담았다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/editorial_decisions.py)
