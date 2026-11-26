# 136 · 화면 요소의 실제 기능에 맞는 번역 용어는 무엇일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

영문 UI 레이블마다 승인된 한국어 용어 두 개를 제공했다. 실제 버튼 기능을 근거로 용어집에서 해당하는 번역을 선택했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/editorial_decisions.py)
