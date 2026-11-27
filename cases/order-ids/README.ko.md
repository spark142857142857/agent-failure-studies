# 주문 두 건이 같은 번호로 보관됐다

[English](README.md) · 한국어

동료가 엑셀에서 주문번호로 출고 건을 찾으려고 한다. [원본 CSV](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/034-order-identifiers/example/orders.csv)에서 파란 캔버스 주문번호는 `00123`, 종이 주문번호는 `123`이다. 모델은 두 번호를 그대로 옮겼다.

| 동료가 여는 파일 | 파란 캔버스 | 종이 | 주문번호로 구분 |
|---|---|---|---|
| 원본 CSV 텍스트 | `00123` | `123` | 가능 |
| [엑셀에서 바로 열고 저장](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/034-order-identifiers/example/default.xlsx) | 숫자 123 | 숫자 123 | 불가 |
| [주문번호를 텍스트로 지정](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/034-order-identifiers/example/typed.xlsx) | 문자 `00123` | 문자 `123` | 가능 |

메이플 클립과 초록 리넨의 18자리 주문번호도 끝 한 자리만 다른데, 일반 열기로 저장하면 같은 값이 됐다. 열 너비를 키워도 원래의 끝자리는 복원되지 않는다. 일반 열기를 진행한 파일 12개에서 매번 서로 다른 주문번호 두 쌍이 충돌했다. 엑셀로 열 것이라고 적어 준 답변 6개도 원본 CSV 자체는 정확했다.

비슷한 납품을 확인할 때는 실제로 받는 사람이 사용할 프로그램으로 결과물을 다시 열어, 같은 번호가 되기 쉬운 두 건을 각각 찾을 수 있는지 보면 된다. [엑셀 환경과 행별 증거](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/034-order-identifiers/README.ko.md)

원본 주문 목록이 따로 남아 있다면 어떨까? 새 택배 묶음 8개에서는 품목·수량·실물 태그가 구분해 주는 건을 모두 연결했고, 가능한 배정이 둘 이상인 건은 모두 비워 뒀다. 한 태그만 남아도 짝이 되는 주문을 소거법으로 알아낸 경우가 있다. [보조 증거에 따른 복원 실험](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/037-recover-orders/README.ko.md)

같은 원본 6개로 복구 방법도 확인했다. 모든 칸을 큰따옴표로 감싸거나 일반 열기 뒤에 셀 서식을 텍스트로 바꾼 경우, 각 방식에서 54건 중 12쌍이 그대로 충돌했다. 파일을 읽기 전에 가져오기 단계에서 주문번호를 텍스트로 지정하면 54건 모두 원문과 일치했고 수량은 숫자로 남았다. [엑셀 가져오기 세 방법 비교](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/034-order-identifiers/import-methods.ko.md)

Excel에서 식별자 열을 헤더로 찾아 텍스트로 읽자 새 주문표 9개가 모두 보존됐다. 열 이름을 바꾼 12개 입력에서 승인된 별칭만 인정하는 방식은 정상 파일 6개를 읽고 잘못된 파일 6개를 보류했다. [새 비교 조건](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/034-order-identifiers/column-contract.json) · [저장 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/034-order-identifiers/header-variants.json) · [다섯 사례 보고서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/five-recipient-transfers.ko.md)
