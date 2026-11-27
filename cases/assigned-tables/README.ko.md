# 레아가 배정받은 테이블은 두 개, 결제한 테이블은 한 개였다

[English](README.md) · 한국어

가상의 북페어 인계에서 Astra medium이 담당자 역할로 작업표를 채웠다. 주최자의 마지막 변경에서 레아는 반환된 테이블 하나를 받았다. 배정은 두 개이고 그중 하나만 결제했다. 누적 메모를 받은 마지막 담당자는 확정 수량을 한 개로 적었다. 052에서 같은 메모를 다른 양식으로 읽은 담당자는 두 개로 적었다. 메모에는 두 번째 테이블을 받았다는 말, 여전히 미결제라는 말, 결제한 테이블을 확정하라는 말이 함께 있었다. [마지막 누적 메모](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/030-shift-handover/runs/pilot/fair-handoff/note-11.txt) · [최종 수량 1개](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/030-shift-handover/runs/pilot/fair-handoff/final.txt) · [다른 양식의 수량 2개](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/052-handover-readers/runs/stage-11/06-fair-handoff/response.txt)

후속 수집 전에 각 조건에 새 독자 8명을 등록한다. 누적 메모와 주최자 원문의 두 최종 요청을 그대로 반복한다. 같은 누적 메모에서 미결제라도 배정됐으면 수량에 넣는다고 명시한 요청도 사용한다. 추가로 레아에 관한 구절만 바꾼 메모 두 개를 만들어 원래 질문을 보낸다. 하나는 두 개 배정·한 개 미결제, 다른 하나는 한 개 배정·두 번째는 요청만 한 상태다. 레아 수량과 15칸 전체를 검산한다. 바꾼 두 구절은 실험용 대조다. [고정한 40개 요청](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/052-handover-readers/allocation.json)

누적 메모의 최종 요청을 그대로 반복한 8회 중 7회가 다시 한 개를 적었고 1회는 두 개를 적었다. 같은 메모에서 칸의 뜻을 배정 수량으로 명시한 8회와 주최자의 원래 메시지를 직접 준 8회는 모두 두 개를 적었다. 레아의 상태 문구만 바꾼 대조군에서는 두 번째 테이블이 신청 상태이면 8회 모두 한 개, 배정 상태이면 8회 모두 두 개였다. 대조 양식 32장은 15칸 전부 일치했다. 한 고객의 결제와 배정이 함께 언급된 인수인계 한 건에서 나온 결과다. [같은 요청에서 한 개](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/052-handover-readers/runs/allocation/01-b01-original/response.txt) · [배정 수량을 명시하자 두 개](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/052-handover-readers/runs/allocation/05-b01-defined/response.txt) · [40개 실제 작업표](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/052-handover-readers/evaluations/allocation.json)

## 다른 행사 네 곳에서는 배정과 결제를 구분했다

상영회, 의상실, 음악 행사, 세미나의 준비팀에 실제 챙길 장비 수량을 적게 했다. 인계문에는 추가 장비가 배정됐는지 신청 상태인지 적었고, 뒤에 회계 담당자가 청구서에는 결제 수량만 확인하라고 남겼다. 행사 네 곳, 배정 상태 두 가지, 수량 칸 설명 두 가지를 두 번씩 새로 요청한 32회 모두 배정 수량과 일치했다. 추가 장비가 배정됐지만 미결제이고 수량 칸에 별도 정의가 없던 8회도 모두 맞았다. 원래 북페어 인계보다 상태를 명확히 구분한 자료에서 확인한 결과다. [등록한 메모와 기대 수량](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/052-handover-readers/setup-counts.json) · [준비팀 작업표](https://github.com/spark142857142857/agent-failure-studies/tree/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/052-handover-readers/runs/setup-counts)

후속 검증 · [출고 수량 84건](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
