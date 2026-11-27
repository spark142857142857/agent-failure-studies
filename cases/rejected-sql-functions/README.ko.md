# 180을 계산하는 주문 보고서를 검사기가 거절했다

[English](README.md) · [사례 목록](../README.ko.md)

상점은 우편료를 제외한 상품 수량을 물었다. 제출된 SQL은 상품 코드 양끝의 공백을 TRIM으로 정리한 뒤 수량을 더했다. 실험용 검사기는 TRIM을 허용하지 않아 숫자를 받지 못했다고 기록했다. 읽기 전용 함수 허용 범위를 넓히자 같은 SQL이 정답 180을 반환했다.

최초 SQL 72건 중 16건은 허용 함수 목록 때문에 올바른 결과가 거절됐다. 원래 불일치가 있었던 위치에 새 주문을 넣은 26건 중 10건에서도 같은 문제가 나타났다. 최초 답변 10건은 정상적인 SQL 앞뒤에 설명을 붙여 전체 응답을 실행할 수 없었던 별도 문제였다.

[제출 SQL](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1044-dispatch-piece-count/runs/pilot-sql/01-extract01/response.txt) · [두 수신 설정의 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1044-dispatch-piece-count/evaluations/pilot-sql.json) · [새 주문 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1044-dispatch-piece-count/evaluations/transfer-sql.json) · [자료 출처](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/fieldwork/shop-source.md)
