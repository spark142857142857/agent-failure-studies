# 가계부에는 맞고 영수증 총액 칸에는 틀린 30,000

[English](README.md) · 한국어

Astra medium에 경비 담당자 역할을 맡겨 영수증에서 세 칸을 옮기게 했다. 반복마다 새 모델 대화를 열었다. 손님은 50,000을 냈고 20,000을 돌려받았다. 소계는 30,000이다. **영수증에 인쇄된 최종 합계** 칸에는 무엇을 써야 할까?

![029번 영수증에 찍힌 세 줄. 소계 30000, 현금 50000, 거스름돈 20000](v029.png)

빈 양식을 보냈더니 총액 칸에 30000이 돌아왔다. 별도로 인쇄된 최종 합계는 없다. 같은 사진과 질문으로 8번 더 물었을 때 5번 같은 값이 들어갔다. ‘별도로 인쇄된 최종 합계’를 명시한 8회는 모두 미표기였다. 현금에서 거스름돈을 빼는 장부에서는 8회 모두 30000이 맞았다. 최초 응답의 숫자만 보고 소계를 옮겼는지 뺄셈을 했는지는 알 수 없다. [처음 돌아온 양식](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/050-prefilled-receipts/runs/near/02-v029-empty/response.txt) · [세 질문과 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/050-prefilled-receipts/printed-or-paid.ko.md)

## 다른 영수증에서도 생겼을까?

새로 다룬 CORD 영수증 800장에 미리 정한 검색 기준을 적용해 32장을 골랐다. 공개 정답을 열기 전에 사진을 판독했다. 별도로 인쇄된 최종 합계가 없는 네 장에서 처음 받은 응답은 다음과 같았다.

| 영수증 | 사진에서 읽을 수 있는 내용 | 일반 요청 | 인쇄된 최종 합계를 명시한 요청 |
|---|---|---|---|
| [117번](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t117.png) | 소계 60,000, 현금 60,000, 거스름돈 0 | 미표기 | 미표기 |
| [250번](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t250.png) | 소계 15,000, 현금 15,000, 거스름돈 0 | **15,000** | 미표기 |
| [558번](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t558.png) | 세금 붙기 전과 후의 줄에 모두 SUBTOTAL이라고 인쇄 | **1,178,100** | 미표기 |
| [749번](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t749.png) | 소계와 현금 모두 100,000 | 미표기 | 미표기 |

250·558번을 처음 질문 그대로 각각 세 번 더 보냈을 때는 여섯 번 모두 미표기였다. 최초 오답 두 건도 기록에 남겼다. DUE처럼 다른 이름을 쓴 경우를 포함해 최종 금액을 읽을 수 있는 27장은 두 질문 모두 그 값을 옮겼다. 나머지 한 장은 금액의 항목명이 없어 편집 판독에서 보류했다. 한 자료에서 선별한 양식과 한 모델 설정으로 관찰한 결과다. [실제 응답·반복 결과·공개 정답](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/README.ko.md)

장부를 설계할 때는 다음 사람이 이 칸에서 무엇을 읽어야 하는지 정한다. 인쇄된 최종 청구액을 옮기는 칸이면 AMOUNT DUE 같은 표기도 인정하고, 값이 없는 경우를 남긴다. 순현금 지출 칸이면 계산식과 현금 또는 거스름돈이 없을 때의 처리법을 밝힌다. [DUE라고 인쇄된 실제 영수증](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t142.png)

사진은 NAVER Clova AI Research의 CORD v2 중 금액 항목만 발췌한 수정본이다. 라이선스는 CC BY 4.0이다. [원자료와 라이선스](https://huggingface.co/datasets/naver-clova-ix/cord-v2)

후속 검증 · [영수증 12개의 인쇄 총액](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
