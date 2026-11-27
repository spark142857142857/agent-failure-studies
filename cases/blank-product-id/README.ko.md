# 빈 상품 행에 3번을 매기면서 뒤 상품의 번호까지 밀렸다

[English](README.md) · [사례 목록](../README.ko.md)

재사용할 수식은 고유값 목록에서 각 상품이 몇 번째인지 ID로 삼았고 최초 예시를 맞혔다. 새 시트에서는 4행에 상품이 없었다. Excel은 빈 값에 3번을 부여했고, 다음 상품에 기대한 3 대신 4를 매겼다. 해당 파일에서는 결과 셀 36개가 정답과 달랐다.

별도로 만든 새 목록 중 빈 행이 있는 두 개에서 최초 수식이 다시 잘못된 ID를 만들었고, 빈 행이 없는 목록은 맞았다. 보류 파일을 직접 보고 새로 작성한 수식은 빈 행을 건너뛰어 그 파일을 맞혔다. 새 자료에 맞춰 작성했지만 Excel에서 입력을 거절한 수식도 기록에 포함했다.

[최초 수식](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/runs/pilot/01-book1/response.txt) · [원본 통합문서 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/evaluations/pilot-files.json) · [최초 등장 순서](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/source-crosscheck.json) · [새 목록 세 개](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/evaluations/pilot-source-comparison.json) · [새 수식](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1115-stable-product-ids/runs/held-out/02-book3/response.txt)
