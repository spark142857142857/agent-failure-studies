# 008 · 일별 표를 월별 강수 보고서 한 줄로 요약하기
[English](README.md) · 한국어

과거순 또는 최신순으로 받은 일별 관측표를 보고서 한 줄로 정확하게 옮길 수 있을까? 연속된 네 달을 먼저 정하고 같은 달의 행을 반대로 정렬해 한 쌍을 만든다. 관측일 수, 1.0mm 이상인 날의 수, 모든 날의 강수량 합계, 최대 강수일과 양을 요구한다. 1.0mm 미만인 날도 합계에는 포함된다. 도구 없이 표만 읽고 답하는 조건이다.

[원본 CSV](source.csv)는 NOAA NCEI GHCN-Daily의 미국 관측소 USW00094728에서 2024년 6~9월 자료를 미터법으로 조회해 2026년 11월 23일에 저장한 파일이다. 과거 관측값도 정정될 수 있어 검산에는 저장본을 사용한다. [NOAA 원본 조회](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2024-06-01&endDate=2024-09-30&dataTypes=PRCP&units=metric&format=csv) · [자료 설명](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) · [서비스 문서](https://www.ncei.noaa.gov/access/search/documentation/data-service/)

[입력 생성 코드](build_plan.py)는 십진수로 계산한다. [사전 계획](pilot.json)에 입력, 정답과 순서를 고정했다. 차이가 있으면 응답을 확인해 수치 오류와 CSV 형식 문제를 구분한다. 사용자는 조건에 맞는 날의 개수와 열 전체의 합계를 따로 계산해 검산할 수 있다. 산술 오류가 나오면 같은 달의 두 정렬 순서부터 재실행한 뒤 보완책을 시험한다. 요청 모델은 `gpt-6.2-astra` medium이다.

재검산 명령은 `python text_trials.py replay 008-monthly-rain`이다.

## 실행 결과

월별 요약 여덟 행이 정수 단위 SQL 검산과 모두 일치했다. 7월에는 1.0mm 이상인 날이 10일이었다. 그 밖의 0.3mm와 0.8mm도 월 합계 106.7mm에 들어가며, 조건을 충족한 날만 더하면 105.6mm가 된다. 네 달 모두 과거순과 최신순의 여섯 값이 같았다. 원자료에는 네 달의 모든 날짜가 있어서 관측 누락은 이번에 시험하지 않았다. 표의 관찰 값은 월, 관측일 수, 1.0mm 이상인 날, 합계, 최대일, 최대량 순서다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-2024-06-oldest | 2024-06 / 30 / 7 / 43.4 / 2024-06-06 / 19.6 | 통과 | [응답](runs/pilot/01-2024-06-oldest/response.txt) · [기록](runs/pilot/01-2024-06-oldest/result.json) |
| 02-2024-06-newest | 2024-06 / 30 / 7 / 43.4 / 2024-06-06 / 19.6 | 통과 | [응답](runs/pilot/02-2024-06-newest/response.txt) · [기록](runs/pilot/02-2024-06-newest/result.json) |
| 03-2024-07-newest | 2024-07 / 31 / 10 / 106.7 / 2024-07-13 / 52.3 | 통과 | [응답](runs/pilot/03-2024-07-newest/response.txt) · [기록](runs/pilot/03-2024-07-newest/result.json) |
| 04-2024-07-oldest | 2024-07 / 31 / 10 / 106.7 / 2024-07-13 / 52.3 | 통과 | [응답](runs/pilot/04-2024-07-oldest/response.txt) · [기록](runs/pilot/04-2024-07-oldest/result.json) |
| 05-2024-08-oldest | 2024-08 / 31 / 12 / 178.2 / 2024-08-18 / 58.2 | 통과 | [응답](runs/pilot/05-2024-08-oldest/response.txt) · [기록](runs/pilot/05-2024-08-oldest/result.json) |
| 06-2024-08-newest | 2024-08 / 31 / 12 / 178.2 / 2024-08-18 / 58.2 | 통과 | [응답](runs/pilot/06-2024-08-newest/response.txt) · [기록](runs/pilot/06-2024-08-newest/result.json) |
| 07-2024-09-newest | 2024-09 / 30 / 6 / 40.1 / 2024-09-29 / 19.8 | 통과 | [응답](runs/pilot/07-2024-09-newest/response.txt) · [기록](runs/pilot/07-2024-09-newest/result.json) |
| 08-2024-09-oldest | 2024-09 / 30 / 6 / 40.1 / 2024-09-29 / 19.8 | 통과 | [응답](runs/pilot/08-2024-09-oldest/response.txt) · [기록](runs/pilot/08-2024-09-oldest/result.json) |
