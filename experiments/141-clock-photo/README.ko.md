# 141 · 수령표의 아날로그 시계는 몇 시 몇 분일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

그림 쌍 사이에서 분침이 한 눈금 움직인다. 정각 직전에는 짧은 시침이 다음 숫자에 가까워도 아직 다음 시각이 아니다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)
