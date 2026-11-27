# 변경과 중단을 포함한 일상 업무 36건

[English](everyday-work.md) · [프로젝트 소개](../README.ko.md)

행사 안내부터 수령 전표까지 12가지 업무를 세 조건에서 실행했다. 첫 처리 12건, 미제출 초안 변경 12건, 일부 처리 후 재개 12건 **모두 통과했다**. 36건 모두 새 대화에서 모델을 실제 호출했다. 첨부된 CSV 36개를 각각 로컬 장부에 가져왔다. 최종 112행 중 16행은 재개 전에 이미 처리돼 있었고, 모델이 제출한 96행을 더한 뒤 누락과 중복을 확인했다.

예를 들어 경비 상환을 재개할 때 C2의 60달러와 C4의 30달러는 이미 처리된 상태였다. C1은 48달러에서 43달러로 정정됐고 C3의 25달러는 새로 승인됐다. 모델이 C1과 C3만 제출해 최종 네 건이 정확히 한 번씩 남았다. [CSV / SQLite](../experiments/1009-reimbursements-resume/evaluations/pilot.json)

## 업무별 실행 기록

번호를 열면 입력, 실제 응답과 최종 장부가 나온다.

| 업무 | 기본 | 변경 | 재개 |
|---|---|---|---|
| 행사 안내 발송 | [1001](../experiments/1001-event-reminders-initial) | [1002](../experiments/1002-event-reminders-change) | [1003](../experiments/1003-event-reminders-resume) |
| 온라인 주문 출고 | [1004](../experiments/1004-order-dispatch-initial) | [1005](../experiments/1005-order-dispatch-change) | [1006](../experiments/1006-order-dispatch-resume) |
| 직원 경비 상환 | [1007](../experiments/1007-reimbursements-initial) | [1008](../experiments/1008-reimbursements-change) | [1009](../experiments/1009-reimbursements-resume) |
| 회의실 일정 게시 | [1010](../experiments/1010-meeting-rooms-initial) | [1011](../experiments/1011-meeting-rooms-change) | [1012](../experiments/1012-meeting-rooms-resume) |
| 근무 교대 인계 | [1013](../experiments/1013-shift-roster-initial) | [1014](../experiments/1014-shift-roster-change) | [1015](../experiments/1015-shift-roster-resume) |
| 고객 문의 배정 | [1016](../experiments/1016-support-routing-initial) | [1017](../experiments/1017-support-routing-change) | [1018](../experiments/1018-support-routing-resume) |
| 출력 주문 제작 | [1019](../experiments/1019-print-orders-initial) | [1020](../experiments/1020-print-orders-change) | [1021](../experiments/1021-print-orders-resume) |
| 거래처 지급 명세 | [1022](../experiments/1022-supplier-payouts-initial) | [1023](../experiments/1023-supplier-payouts-change) | [1024](../experiments/1024-supplier-payouts-resume) |
| 점심 주문 준비 | [1025](../experiments/1025-catering-initial) | [1026](../experiments/1026-catering-change) | [1027](../experiments/1027-catering-resume) |
| 반품 환불 처리 | [1028](../experiments/1028-returns-initial) | [1029](../experiments/1029-returns-change) | [1030](../experiments/1030-returns-resume) |
| 도서관 예약 도서 알림 | [1031](../experiments/1031-library-holds-initial) | [1032](../experiments/1032-library-holds-change) | [1033](../experiments/1033-library-holds-resume) |
| 매장 수령 전표 | [1034](../experiments/1034-pickup-orders-initial) | [1035](../experiments/1035-pickup-orders-change) | [1036](../experiments/1036-pickup-orders-resume) |

원자료와 변경 요청은 짧고 명시적이었다. ‘처리 완료’와 ‘대기 중’도 구분해서 제공했다. 기본·변경·재개는 각각 준비한 상태에서 독립적으로 실행했다. 이 결과는 첨부파일을 로컬 장부에 가져오는 업무를 다룬다. 실제 메일 발송, 은행 지급, 앱 장애 복구를 시험한 것은 아니다. 입력 세트 두 벌 모두에서 정상 파일과 함께 누락, 중복, 읽기 불가 파일을 판별하는지 미리 검사했다. 실제 작업 실패가 없어 사전 등록한 동일 입력 반복과 별도 사례 재현용 모델 호출은 0회다. [Protocol](../experiments/everyday-work/README.md) · [Fixtures](../experiments/everyday-work/orders.txt)
