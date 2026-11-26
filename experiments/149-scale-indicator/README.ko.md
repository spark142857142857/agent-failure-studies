# 149 · 포장 저울의 표시 모드에 따라 순중량을 얼마로 기록할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

저울 숫자가 같아도 모드가 총중량인지 순중량인지에 따라 의미가 달라진다. 총중량일 때만 용기 무게를 차감했다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 5 | 5 | 1 | [원문](runs/pilot) |
| [transfer](transfer.json) | 5 | 5 | 1 | [원문](runs/transfer) |
| [retry-pilot](retry-pilot.json) | 1 | 1 | 0 | [원문](runs/retry-pilot) |
| [retry-transfer](retry-transfer.json) | 1 | 1 | 0 | [원문](runs/retry-transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)
