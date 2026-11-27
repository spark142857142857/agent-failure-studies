# 일요일은 29일이었고 교통 공지에는 30일이라고 적혀 있었다

[English](README.md)

지역 뉴스룸은 퀸시 크리스마스 퍼레이드 취재를 어느 날로 잡아야 할까? 2026년 11월 교통 공지에는 버스 우회 날짜가 ‘11월 30일 일요일’로 적혀 있었다. 그해 11월 30일은 월요일이었다. 교통기관의 타임스탬프는 보스턴 시각 29일 일요일 오전 10시 30분부터 오후 3시 30분까지였고, 퀸시시의 독립적인 행사 안내는 같은 일요일 정오부터 오후 3시 30분까지였다. 오전 10시 30분은 버스 우회 시작 시각이다. 여기서 확인한 자료는 행사 전 공지다. [퀸시시 행사 안내](https://www.quincyma.gov/specialevents/christmas_parade.php) · [당시 교통 데이터](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/date-notice-desk/source-checks.json)

교통 공지 문구만 받은 편집자 세 명은 취재 CSV의 날짜를 비워 두고 확인을 요청했다. 시청 일정과 교통기관 타임스탬프를 주자 세 명 모두 29일을 넣었다. 다른 기관 두 곳의 실제 정정 공지도 확인했다. 그 두 회의는 원래의 숫자 날짜가 맞았고 요일이 틀렸다. 모델은 정정 전에는 여섯 번 모두 보류했고, 정정 후에는 여섯 번 모두 확인된 날짜를 입력했다. 날짜와 요일이 일치하는 일반 공지 두 건은 여섯 번 모두 바로 등록했다. [퀸시 최초 답변과 CSV](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1154-calendar-notices/runs/first-notice/01-quincy/response.txt) · [근거를 추가한 뒤의 CSV](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1154-calendar-notices/runs/editor-confirmation/01-quincy/response.txt) · [공지 다섯 건의 출처](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/date-notice-desk/notices.json)

이번에 발견한 문제는 공개된 원문 안의 불일치였다. 달력 계산으로 모순은 찾을 수 있어도 어느 쪽을 고쳐야 하는지는 출처를 추가로 확인해야 했다. [취재 날짜 판정 24개](https://github.com/spark142857142857/agent-failure-studies/tree/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1154-calendar-notices/evaluations)

같은 날 UTC 11:14부터 13:41까지 공개 알림 API를 21분 간격으로 다시 읽었다. 성공한 8회 중 8회에서 같은 요일·날짜 문구를 확인했다. 이 기록은 교통기관이 무엇을 계속 게시했는지 보여 준다. 행진 날짜를 따로 뒷받침하는 자료는 시청 공고다. [응답 시각과 문구별 집계](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/date-notice-desk/observed-editions.json) · [각 요청의 출처와 응답 해시](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/date-notice-desk/observed-editions.jsonl)
