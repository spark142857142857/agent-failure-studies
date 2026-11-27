# 송신 출력을 묻자 방송국 수를 셌다

[English](README.md) · [사례 목록](../README.ko.md)

캔자스주 엘크하트에서 91.5 FM, A등급에 해당하는 방송국은 한 곳이고 표에 적힌 출력은 **250와트**다. 제출된 보고서는 조건에 맞는 행을 세어 **1**을 돌려줬다. 같은 질문으로 새로 실행하자 이번에는 출력 열을 읽어 원본 표에서 250을 돌려줬다. 갱신된 표에서는 해당 방송국이 없어 새 답의 결과는 빈 목록이었고, 참조 보고서의 결과는 널 값 한 개였다. [방송국 표와 기준](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/474-high-plains-public-radio/pilot.json) · [첫 보고서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/474-high-plains-public-radio/runs/pilot/01-desk/response.txt) · [반복 실행](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/474-high-plains-public-radio/runs/repeat/01-desk/response.txt)

반대로 토레 레포르마 빌딩의 층수를 묻는 질문에서는 모델이 두 번 모두 올바른 열을 선택했다. 표에는 **57층**이라고 적혀 있었는데 공개 정답이 건물 수를 세어 **1**을 냈다. 424번은 참조 정답 문제로, 474번은 실제 작업 실패로 집계했다. [건물 표와 기준](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/424-list-of-tallest-buildings-in-mexico/pilot.json) · [모델이 제출한 건물 보고서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/424-list-of-tallest-buildings-in-mexico/runs/pilot/01-desk/response.txt)
