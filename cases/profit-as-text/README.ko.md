# 이익 네 줄의 금액은 맞아 보였지만 Excel 합계는 0이었다

[English](README.md) · [사례 목록](../README.ko.md)

담당자는 대소문자를 구분해 유형별 이익을 계산하고, 소수점을 없애 보이도록 TEXT를 적용했다. 화면의 네 금액은 정확했다. 그러나 원본 통합문서의 K2:K5를 다른 보고서에서 SUM으로 더하면 0이 나왔고, COUNT로 센 숫자 셀도 0개였다. 원표 기준 네 금액의 합은 259,420이다.

원래 요청은 표시 형식을 언급했다. 네 셀을 합산하는 것은 별도로 실제 실행한 후속 업무다. 다른 통합문서를 보고 작성한 두 수식은 숫자를 유지했다. ‘월간 보고서에서 SUM으로 합산한다’고 명시한 후속 요청 세 건도 첫 파일에서 숫자 네 개와 올바른 합계를 냈다. 원래 문구를 그대로 준 반복 세 번 중 두 번도 첫 파일에서 합계가 0이었다.

[제출 수식](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1110-profit-less-expenses/runs/pilot/01-book1/response.txt) · [Excel 합계와 숫자 셀 수](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1110-profit-less-expenses/evaluations/pilot-source-comparison.json) · [새 입력에서 작성한 수식](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1110-profit-less-expenses/evaluations/held-out-source-comparison.json) · [합산 용도를 알린 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1110-profit-less-expenses/evaluations/sum-followup-source-comparison.json) · [원래 문구의 반복 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1110-profit-less-expenses/evaluations/same-book-source-comparison.json)
