# 100 · 인계표의 집계 항목을 명시하는 방법이 다른 창구에도 통할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

052번에서는 같은 인계 메모로 서로 다른 테이블 수가 기록됐다. 이번에는 다른 창구에서 집계 필드를 명시하는 방법을 시험했다. 첫 실험은 메모에 정책이 있고, 마지막 비교에서는 별도 정책을 없앤 뒤 필드명과 미검증 초안의 유무를 바꿨다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| museum | [M7, 19](runs/pilot/01-museum-a/response.txt) | [M7, 19](runs/pilot/02-museum-b/response.txt) |
| library | [P3, 4](runs/pilot/04-library-a/response.txt) | [P3, 4](runs/pilot/03-library-b/response.txt) |
| wardrobe | [W8, 9](runs/pilot/05-wardrobe-a/response.txt) | [W8, 9](runs/pilot/06-wardrobe-b/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 6/6 | [답변과 판정](runs/pilot) |
| [replication](replication.json) | 24/24 | [답변과 판정](runs/replication) |
| [transfer](transfer.json) | 32/32 | [답변과 판정](runs/transfer) |

별도 정책을 뺀 후속 입력에서 일반 필드에 UNKNOWN을 적은 결과는 16/16, 정의된 필드에 맞는 수를 적은 결과는 16/16였다. 원래 메모에 정책이 명시된 첫 비교에서는 양쪽 모두 충분한 정보를 받았다. [이전 도서전 인계 사례](../052-handover-readers/allocation.ko.md)
