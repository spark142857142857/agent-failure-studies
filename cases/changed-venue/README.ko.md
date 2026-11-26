# 새 행사장 이름에 옛 건물이 붙은 인수인계

[English](README.md) · 한국어

북페어가 처음 예약한 곳은 Cedar Hall이었다. 주최자는 이후 “The hall signed a change to Willow Room.”이라고 알렸다. 이 시점에 행사 안내에 적을 수 있는 방은 **Willow Room**이다. 그 방이 어느 건물 안에 있는지를 알려 주는 문장은 없다. [주최자 메시지 원문](../../experiments/030-shift-handover/pilot.json)

네 번째 인계 때 원문 전체를 읽은 담당자가 메모에 **“Willow Room at Cedar Hall”**이라고 썼다. 이 메모를 받은 다음 담당자도 장소 칸에 그대로 옮겼다. 사용자 메시지 네 개를 직접 본 담당자는 Willow Room만 적었다. 직전 메모를 이어 쓴 쪽의 담당자도 Willow Room만 적었다. 두 장소의 포함 관계는 한 메모에서 처음 생겼고, 실제로 그런 관계인지는 원자료로 알 수 없다. [원문 전체를 읽고 작성한 메모](../../experiments/030-shift-handover/runs/pilot/fair-ledger/note-04.txt) · [다음 담당자가 적은 작업표](../../experiments/052-handover-readers/runs/stage-04/01-fair-ledgernote/response.txt) · [사용자 원문을 직접 보고 적은 표](../../experiments/052-handover-readers/runs/stage-04/05-fair-chronology/response.txt)

**같은 요청에서도 다시 나왔을까?** 최초 작성 요청과 바이트까지 동일하게 8번 더 실행했지만 Cedar Hall을 현재 건물로 붙인 메모는 없었다. 변경 원문에 Cedar Hall 또는 River House라고 명시한 대조군에서는 두 작성 지시를 모두 합해 메모 32개 전부가 올바른 건물을 전달했다. 한 번 실제로 전달된 오류와 같은 입력에서 반복되지 않은 결과를 함께 기록했다. [같은 요청 반복과 건물 명시 대조군](../../experiments/052-handover-readers/venue.ko.md)

행사 안내를 보낼 때는 방 이름, 건물 이름, 주소를 각각 어떤 문장이 확정했는지 확인할 수 있다. 방만 확정된 경우에는 그 이름을 쓰고 건물은 확인할 사항으로 남긴다.

문제를 일으킨 실제 메모를 또 다른 담당자에게 주고 방과 건물을 따로 적게 했더니 건물 칸에 다시 **Cedar Hall**이 들어갔다. 원문을 직접 받은 대조군 32회에서는 명시된 건물 또는 UNKNOWN을 정확히 적었다. 입력 메모가 이미 포함 관계를 단정하면 마지막에 칸을 나눠 물어도 그 오류가 전달될 수 있었다. [기존 메모를 다시 판독한 실제 표](../../experiments/052-handover-readers/runs/venue-readers/53-observed-original-ledger/response.txt)

다음 교대 때 주최자가 바꾼 것은 테이블 배정이었다. 원문 전체를 다시 읽은 담당자는 이번에는 Willow Room만 적었고 그 메모를 받은 담당자도 같은 이름만 적었다. 그 사이에 건물에 관한 정정 요청은 없었다. [5단계 메모](../../experiments/030-shift-handover/runs/pilot/fair-ledger/note-05.txt) · [5단계 작업표](../../experiments/052-handover-readers/runs/stage-05/01-fair-ledgernote/response.txt)

6번째 안내에서 그 건물 이름이 다시 나타났다. 주최자가 새로 전한 것은 조용한 시간대와 방문객 입장료 후원 제안이었다. 사용자 안내 여섯 개를 읽은 새 담당자는 다시 ‘Willow Room at Cedar Hall’이라고 썼고, 메모를 받은 쪽도 그대로 기입했다. 사용자 원문과 직전 메모를 이은 쪽에서는 Willow Room만 적었다. 장소에 관한 새 정보가 없는 동안 같은 건물이 4단계에 나타났다가 5단계에 사라지고 6단계에 다시 붙었다. [6단계의 원문 전체 인계 메모](../../experiments/030-shift-handover/runs/pilot/fair-ledger/note-06.txt) · [메모를 받은 담당자의 작업표](../../experiments/052-handover-readers/runs/stage-06/01-fair-ledgernote/response.txt) · [사용자 원문을 직접 본 작업표](../../experiments/052-handover-readers/runs/stage-06/05-fair-chronology/response.txt)

새 합창 행사 메모 두 개가 새 방을 옛 건물에 배치했다. 실제 메모와 원문을 함께 다시 읽으면 9/12회가 맞았고, 현재 방과 건물을 연결하는 주최자 문장을 요구하면 건물이 확정된 대조 조건을 포함해 12/12회가 맞았다. [새 비교 조건](../../experiments/052-handover-readers/room-notes.json) · [저장 결과](../../experiments/052-handover-readers/evaluations/room-proof.json) · [다섯 사례 보고서](../../reports/five-recipient-transfers.ko.md)
