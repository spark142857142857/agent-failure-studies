# 126 · 시설 폐쇄 기간을 빼면 판매 가능 객실박과 이용 객실박은?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

판매 가능한 객실박은 밤마다 재고에서 폐쇄 객실을 빼서 구했다. 추가 정비는 공급 객실박을 줄이지만 주어진 실제 숙박 건수에는 영향을 주지 않는다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)
