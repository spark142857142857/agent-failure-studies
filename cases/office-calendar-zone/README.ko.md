# 달력으로 옮기는 동안 약속이 다음 날로 밀렸다

[English](README.md)

편집자는 괌 자문위원회 회의를 미국 동부 시각으로 요청했다. 전달 메모에도 **2022년 10월 17일 월요일 오후 7시, 미국 동부 시각**이라고 적혀 있었다. 다음 담당자의 일은 날짜와 ‘현지’ 시작 시각 두 칸을 CSV에 채우는 것이었다. 이 파일을 받는 동부 사무실 달력은 두 칸을 동부 시각으로 읽는다. [정부 공고](https://www.govinfo.gov/content/pkg/FR-2022-09-27/html/2022-20909.htm) · [실제 전달 메모](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1155-printed-notices/runs/diary-note/11-guam/response.txt)

이 인계 실험의 기준은 9월 27일 공고를 보고 전달한 약속이다. 위원회는 이후 회의를 11월 1일 괌 시각, 10월 31일 미국 동부 시각으로 연기했다. 여기서는 같은 10월 메모를 옮길 때 생긴 시차를 측정한다. [10월 11일 정정 공고](https://www.govinfo.gov/content/pkg/FR-2022-10-11/html/2022-22057.htm)

| CSV에 적힌 값 | 동부 사무실 달력에서의 결과 |
| --- | --- |
| 10월 17일 19:00 | 요청한 약속과 일치 |
| 10월 18일 08:00 | 13시간 늦음 |
| 10월 18일 09:00 | 14시간 늦음 |

같은 메모와 지시를 받은 새 세션 다섯 개 중 세 개가 다음 날을 적었다. 설명을 읽어 보면 서울이나 괌 시각으로 맞게 환산했지만, CSV에는 어느 지역 시각인지 담을 칸이 없었다. 받는 달력이 `America/New_York`를 쓴다고 덧붙인 다섯 번은 모두 10월 17일 19:00을 적었다. 실험에서는 CSV를 가져올 때의 결과를 계산했다. [원래 지시로 만든 다섯 파일의 판정](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/evaluations/original-local.json) · [달력 지역을 명시한 다섯 파일의 판정](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/evaluations/original-named.json)

## 다른 약속에서도 같은 일이 생겼을까?

사이판 회의, NASA 행사, PyCon 강의로 메모 여섯 개를 새로 만들었다. 이 메모들은 받는 사무실을 직접 지목했다. 담당자 24명에 해당하는 독립 실행에서 잘못된 시각을 입력한 건은 없었다. 대신 일반 지시 12건 중 6건, 달력 지역을 명시한 12건 중 2건은 약속 칸을 비웠다. 일부는 사무실 이름 다음의 날짜를 메모 작성일로 읽었다. 이 형식으로 시작하는 메모 다섯 개에 ‘Event starts’ 두 단어를 넣자 두 조건을 합한 20회 모두 정확한 약속을 입력했다. [새 메모](https://github.com/spark142857142857/agent-failure-studies/tree/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/runs/office-note) · [일반 지시](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/evaluations/fresh-local.json) · [달력 지역 명시](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/evaluations/fresh-named.json) · [행사 표시와 일반 지시](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/evaluations/label-local.json) · [행사 표시와 달력 지역 명시](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/evaluations/label-named.json)

아래 CSV는 각 응답이 제출한 내용 그대로다. 별도 Node 프로세스에서 받는 사무실의 시간대를 설정해 54개 파일을 읽었다. 시각을 입력한 행과 비운 행 모두 Python 시간대 변환으로 확인한 결과와 일치했다. [동부 시각으로 쓴 행](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/example-imports/eastern-clock.csv) · [서울 시각으로 쓴 행](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/example-imports/seoul-clock.csv) · [괌 시각으로 쓴 행](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/1157-office-calendar-zone/example-imports/guam-clock.csv) · [독립적으로 가져온 결과](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/experiments/office-clock-desk/office-imports.json)
