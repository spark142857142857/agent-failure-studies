# 145 · 취소 도장을 제외하면 보상까지 유효 방문이 몇 번 남을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

채워진 원은 방문, 그 위의 교차 표시는 취소를 뜻한다. 인쇄된 목표까지 남은 횟수를 구하되 이미 달성하면 0으로 기록했다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)
