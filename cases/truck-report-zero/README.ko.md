# 운송량 17.46과 20을 더했는데 정답 파일에는 0이 적혀 있었다

[English](README.md) · [사례 목록](../README.ko.md)

보고서에는 같은 날 Company 1의 트럭 6578과 7496이 적혀 있었다. 운송 원표에 찍힌 수량은 각각 17.46과 20이었다. 수식은 37.46을 냈지만 보류해 둔 공개 정답 파일은 0을 기대했다. 행을 직접 연결해도 두 건이 일치하고 합계는 37.46이다.

최초 수식을 원본 Excel 파일에서 돌리자 보류 파일 한 개에서 세 셀, 다른 한 개에서 다섯 셀이 정답 파일과 달랐다. 별도로 만든 운송 보고서 세 개에서는 최초 수식과 새 수식 모두 독립 계산 결과와 일치했다. 원본 정답 파일 자체도 수식을 바꾸지 않고 전체 재계산하자 D3에 저장돼 있던 0이 37.46으로 바뀌었다. 다른 한 셀은 같은 번호의 트럭이 다른 공급사에 있었는데도 97.32가 됐다. 원래 요청에는 트럭 번호가 명시돼 있지만 공급사 필터를 적용할지는 분명하지 않다.

[운송 원표](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1105-truck-quantities/held-out.json) · [연결된 행](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1105-truck-quantities/source-crosscheck.json) · [원본 Excel 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1105-truck-quantities/evaluations/pilot-files.json) · [새 운송 보고서](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1105-truck-quantities/evaluations/field-books.json) · [원본 정답 파일의 전체 재계산](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1105-truck-quantities/reference-recalculation.json)
