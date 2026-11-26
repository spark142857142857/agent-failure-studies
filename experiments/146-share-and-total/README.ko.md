# 146 · 비율 그래프가 바뀌었을 때 방문자 실인원도 늘었을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

둘째 주의 현장 방문 비중은 높아졌다. 전체 방문 규모가 줄면 실인원은 반대로 움직일 수 있어 두 주의 총계와 비율을 함께 읽었다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)
