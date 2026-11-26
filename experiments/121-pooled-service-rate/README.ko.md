# 121 · 두 교대조를 합치면 어느 창구의 해결 비율이 높을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

교대조별 처리 건수가 다르므로 분자와 분모를 각각 합산한 뒤 창구를 비교했다. 후속 입력에서는 버클리 입학 집계표의 실제 도수로 같은 계산을 확인했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |
| [public-counts](public-counts.json) | 16 | 16 | 0 | [원문](runs/public-counts) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/record_analysis.py)

1973년 버클리 입학 집계표의 실제 도수로 학과 부분집합 8개를 비교했다. 동일한 표를 거절 건수 또는 전체 건수로 제시한 16개 응답을 따로 기록했다. X와 Y는 원래 집단을 가린 표식이며 학과 부분집합은 서로 겹친다. [사용한 도수](source-counts.csv) · [집단 대응과 원본 해시](source-info.json) · [R 데이터셋 설명](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html)
