# 148 · 폐쇄된 칸을 피해 건너는 최단 경로는 몇 걸음일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

닫힌 칸들로 이루어진 벽에 통로 하나가 있고, 짝이 되는 도면에서는 그 통로가 막힌다. 도면의 원본 격자를 너비 우선 탐색해 최단 거리를 확인했다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 5 | 5 | 1 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |
| [retry-pilot](retry-pilot.json) | 1 | 1 | 0 | [원문](runs/retry-pilot) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)
