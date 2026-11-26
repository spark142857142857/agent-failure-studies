# 118 · 부피 무게와 실중량을 비교할 때 어떤 요금 구간이 적용될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

실중량과 부피 무게를 먼저 비교하고 큰 쪽을 킬로그램 단위로 올림했다. 상자 높이 1cm 차이로 요금 구간이 바뀌는지 확인했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
