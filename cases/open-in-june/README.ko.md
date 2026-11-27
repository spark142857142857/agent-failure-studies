# 7월에 닫힌 접수 건이 6월 보고서에서 빠졌다

[English](README.md) · [사례 목록](../README.ko.md)

6월 30일 A부서에서 열려 있던 접수 건은 두 건이었다. 1번에는 종료일이 없었고, 6번은 6월 21일에 열려 7월 10일에 닫혔다. 제출된 수식은 종료일이 비었거나 문자 그대로 PLACEHOLDER인 행만 세어 J2에 1을 냈다. 원본 통합문서를 Excel로 열어도 결과는 같았다.

원래 요청에는 월말 시점과 해당 월에 하루라도 열려 있던 기간이라는 두 표현이 섞여 있다. 이 두 건은 어느 해석으로도 6월 집계 대상이다. 실제 출력값을 본 후속 담당자는 종료일 조건을 바꿔 J2를 맞혔다. 최초 수식은 별도로 만든 6월 자료 세 개에서도 일부 건을 놓쳤고, 새 자료를 보고 작성한 수식은 세 합계를 모두 맞혔다.

[요청과 날짜](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1106-open-records/pilot.json) · [최초 수식](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1106-open-records/runs/pilot/01-book1/response.txt) · [원본 통합문서 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1106-open-records/evaluations/pilot-files.json) · [행별 재계산](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1106-open-records/source-crosscheck.json) · [출력 후 재검토](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1106-open-records/evaluations/checkback.json) · [독립 자료](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1106-open-records/evaluations/field-books.json)
