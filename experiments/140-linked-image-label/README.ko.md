# 140 · 이미지 링크의 접근 가능한 이름을 정해진 우선순위로 찾을 수 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

실험에 명시한 간이 이름 결정 규칙을 사용했다. 링크 자체 레이블이 우선하며, 링크 안의 텍스트·이미지 대체 텍스트·밖의 툴팁을 구분했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/editorial_decisions.py)
