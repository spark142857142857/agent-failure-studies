# 147 · 진열 가격표에서 낱개 하나에 실제로 적용되는 가격은?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

진열표에 크게 표시한 숫자는 회원 할인가다. 고객은 한 개만 사며, 할인 최소 구매량이 한 개일 때와 두 개일 때를 비교했다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 5 | 5 | 1 | [원문](runs/transfer) |
| [retry-transfer](retry-transfer.json) | 1 | 1 | 0 | [원문](runs/retry-transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)
