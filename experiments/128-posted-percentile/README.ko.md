# 128 · 대기 시간 안내판에 올릴 최근접 순위 백분위 값은?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

공란은 표본에서 빠지고 0분은 관측값으로 남는다. 두 조건에서 최근접 순위 위치를 다시 계산했다. 이번 입력에서는 선택된 대기 시간 값이 같았다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
