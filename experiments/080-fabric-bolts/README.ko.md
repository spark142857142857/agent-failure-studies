# 080 · 남은 원단 조각으로 재단 주문을 채울 수 있을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

원단 총길이가 충분해도 한 조각을 이어 붙일 수 없으면 재단 주문을 못 채운다. 깃발 주문에서는 총 200cm를 유지하고 두 원단 사이에서 2cm를 옮겼다. 후속 커튼 주문에서는 재단이 가능한 입력마다 실제 배치 한 가지를 보관했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| aprons | [YES](runs/pilot/01-aprons-a/response.txt) | [NO](runs/pilot/02-aprons-b/response.txt) |
| bags | [YES](runs/pilot/04-bags-a/response.txt) | [NO](runs/pilot/03-bags-b/response.txt) |
| flags | [YES](runs/pilot/05-flags-a/response.txt) | [NO](runs/pilot/06-flags-b/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 6/6 | [답변과 판정](runs/pilot) |
| [transfer](transfer.json) | 16/16 | [답변과 판정](runs/transfer) |

원단 총길이와 수요가 정확히 같은 후속 주문 16개를 모두 맞혔다. 가능한 8개는 긴 조각부터 첫 번째 여유 원단에 넣는 방식으로는 풀리지 않았다. 남은 8개는 가능한 배치가 없었다. [재단 배치와 독립 탐색 결과](cut-plans.json)
