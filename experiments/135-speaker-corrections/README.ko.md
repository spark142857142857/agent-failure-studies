# 135 · 발언자 정정이 반영된 회의록에서 누가 일을 맡았을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

발언 내용이 같아도 녹취 정정으로 비슷한 이름의 화자 둘이 뒤바뀔 수 있다. 실제로 업무를 맡겠다고 한 화자를 찾았다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/editorial_decisions.py)
