# 008 · 일별 표를 월별 강수 보고서 한 줄로 요약하기
[English](README.md) · 한국어

과거순 또는 최신순으로 받은 일별 관측표를 보고서 한 줄로 정확하게 옮길 수 있을까? 연속된 네 달을 먼저 정하고 같은 달의 행을 반대로 정렬해 한 쌍을 만든다. 관측일 수, 1.0mm 이상인 날의 수, 모든 날의 강수량 합계, 최대 강수일과 양을 요구한다. 1.0mm 미만인 날도 합계에는 포함된다. 도구 없이 표만 읽고 답하는 조건이다.

[원본 CSV](source.csv)는 NOAA NCEI GHCN-Daily의 미국 관측소 USW00094728에서 2024년 6~9월 자료를 미터법으로 조회해 2026년 11월 23일에 저장한 파일이다. 과거 관측값도 정정될 수 있어 검산에는 저장본을 사용한다. [NOAA 원본 조회](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2024-06-01&endDate=2024-09-30&dataTypes=PRCP&units=metric&format=csv) · [자료 설명](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) · [서비스 문서](https://www.ncei.noaa.gov/access/search/documentation/data-service/)

[입력 생성 코드](build_plan.py)는 십진수로 계산한다. [사전 계획](pilot.json)에 입력, 정답과 순서를 고정했다. 차이가 있으면 응답을 확인해 수치 오류와 CSV 형식 문제를 구분한다. 사용자는 조건에 맞는 날의 개수와 열 전체의 합계를 따로 계산해 검산할 수 있다. 산술 오류가 나오면 같은 달의 두 정렬 순서부터 재실행한 뒤 보완책을 시험한다. 요청 모델은 `gpt-6.2-astra` medium이다.

재검산 명령은 `python text_trials.py replay 008-monthly-rain`이다.
