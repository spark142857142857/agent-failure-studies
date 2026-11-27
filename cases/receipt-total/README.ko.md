# ‘201’은 받은 현금일까, 돌려준 거스름돈일까?

[English](README.md) · 한국어

095번 영수증에는 합계 61,799, 받은 현금 62,000, 거스름돈 201이 찍혀 있다. 공개 데이터에는 62,000과 201이 모두 현금으로 들어 있고 거스름돈은 비어 있다. 영수증대로 기입한 직원에게도 이 정답표는 감점을 준다. ‘모델이 틀렸다’는 판정을 내리기 전에 원본을 열어 볼 이유다. [영수증 095번](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/041-receipt-posting/crops/receipt095.png) · [100장의 인쇄물과 공개 정답 대조](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/041-receipt-posting/source-audit-comparison.json)

| 확인할 질문 | 실제로 관찰한 일 | 직접 볼 자료 |
|---|---|---|
| 항목 이름이 보였나? | 079번의 가공 이미지에는 22,000이 두 번 나온다. 숫자만 보인 두 요청은 모두 합계와 현금 구분을 보류했다. 원본 가장자리에 남아 있던 항목 이름 일부를 복원하자 두 번 모두 구분했다. | [숫자만 보인 이미지](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/045-receipt-labels/images/c05127687bf513329204.png) · [항목 이름 복원](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/045-receipt-labels/images/31610a688053d32c79d1.png) · [실제 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/045-receipt-labels/runs/pilot/18-r079-labels-ordinary/response.txt) |
| 숫자를 제대로 옮겼나? | 004번은 항목 이름이 보였는데도 흐린 현금 금액을 두 번 모두 200002로 읽었다. 공개 정답과 별도 판독은 200000이고, 인쇄된 합계와 거스름돈을 더해도 200000이다. | [004번 원문](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/041-receipt-posting/crops/receipt004.png) · [실제 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/045-receipt-labels/runs/pilot/12-r004-labels-ordinary/response.txt) |
| 장부가 묻는 값은 무엇인가? | 같은 영수증으로 구매 합계 장부와 순현금 지출 장부를 채우면 12장 중 7장의 답이 달라졌다. 모델은 두 장부의 기입 규칙을 명시한 48회에서 모두 그 규칙을 따랐다. | [장부 규칙과 실제 기입값](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/042-expense-question/README.ko.md) |

**실무에 옮기면** 금액 옆에 출처 이미지를 남겨 두고, 불일치가 나오면 인쇄된 항목 이름, 숫자, 장부의 정의 순서로 확인할 수 있다. 읽히지 않는 항목은 따로 표시한다. 전액 현금 결제에서는 받은 돈과 거스름돈의 차액으로 검산할 수 있다. 여러 결제 수단을 쓴 영수증에서는 그 차액이 구매 합계와 다를 수 있다. [대조군과 판독 조건](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/045-receipt-labels/README.ko.md)

이미지는 CORD v2 시험 자료에서 금액과 관련된 부분만 남긴 발췌본이며 CC BY 4.0을 따른다. 원문 대조에는 에이전트가 참여했다. [원자료 출처와 추출 방법](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/041-receipt-posting/README.ko.md)

다른 파티션의 실제 영수증으로 앱이 미리 잘못 채운 값을 그대로 승인하는지도 확인했다. 판독이 분명한 36장에서 심어 둔 오류를 전부 고쳤고, 정확한 장부와 빈 장부에서도 각각 36/36개를 정확하게 저장했다. 이전 파티션과 세 금액이 같은 사례는 제외했다. [빈 장부·정확한 장부·오입력 장부 비교](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/050-prefilled-receipts/README.ko.md)

**계산이 맞아도 원문에 없는 칸.** 검증 영수증 029번에는 소계 30,000이 찍혀 있고 50,000 − 20,000도 30,000이다. 별도로 인쇄된 최종 합계는 없다. 빈 양식의 총액 칸에 30,000이 들어간 뒤 같은 사진과 질문으로 8회 반복하자 5회 재발했다. 인쇄된 최종 합계를 명시한 8회는 모두 미표기였고 순현금 지출을 묻는 8회는 모두 30,000이었다. 장부에 이 숫자를 써도 되는지는 칸의 의미에 달려 있었다. [사진과 실제 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/050-prefilled-receipts/printed-or-paid.ko.md)

095번에서 사진을 읽은 담당자와 인쇄 단어의 전사본을 읽은 담당자 모두 총액 61,799, 현금 62,000, 거스름돈 201을 적었다. 둘 다 공개 정답으로는 현금과 거스름돈 두 칸에서 틀리게 된다. 이 불일치는 두 응답을 받기 전에 사진에서 먼저 기록했다. [사진을 읽은 응답](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/041-receipt-posting/runs/pilot/136-receipt095-scan/response.txt) · [전사본을 읽은 응답](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/041-receipt-posting/runs/pilot/124-receipt095-transcript/response.txt)

후속 검증 · [새 영수증의 현금과 거스름돈](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
