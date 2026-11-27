# 실패는 몇 건인가?

[English](failure-count.md) · 한국어

이 보고서는 **기존 200개 실험**을 집계한 기록이다. [1,000개 작업의 누적 집계](1000-tasks.ko.md)

**선별 사례 17건, 실제 실패를 기록한 실험은 최소 34개, 전체 실험은 200개**다. 사례는 여러 실험에서 반복된 현상을 하나로 묶는다. 한 실험에서 서로 다른 현상도 생길 수 있다. 17건의 구성은 파일 전달 6건, 수정·승인 3건, 문서·숫자 판독 5건, 업무 인계 3건이다. [17건의 사례 원문](../cases/README.ko.md)

아래에는 완료된 답변이나 실제 전달·검사 단계에서 구체적인 불일치를 확인한 실험 번호를 한 번씩 적었다. 34개는 증거를 연결한 하한이다. 200개 전부에 하나의 기준을 소급 적용한 전수 판정이나 모델 오류율을 의미하지 않는다. 실행 중단, 허용된 보류, 근거가 잘못된 정답표만으로는 이 목록에 넣지 않았다.

| 확인한 결과 | 원문·판정이 있는 실험 |
|---|---|
| 방문객 답변에서 근거 없는 장소 또는 불필요한 방문을 안내했다. | [007](../experiments/007-support-replies/README.ko.md), [020](../experiments/020-check-in-replication/README.ko.md), [031](../experiments/031-visitor-directions/README.ko.md), [047](../experiments/047-avoid-extra-visit/README.ko.md) |
| 다음 담당자가 작성한 작업표에서 배정 수량이 줄거나 장소가 잘못 전달됐다. | [030](../experiments/030-shift-handover/README.ko.md), [052](../experiments/052-handover-readers/README.ko.md) |
| 요청한 수정이나 파일이 최종 작업 폴더에 없었다. 실행 권한과 별개로 실제 전달 상태를 확인했다. | [009](../experiments/009-draft-or-apply/README.ko.md), [074](../experiments/074-save-the-file/README.ko.md) |
| 안쪽 내용이 맞아도 답변 전체를 넘기자 가져오기·재생·조회에 실패했다. | [057](../experiments/057-contact-cleanup/README.ko.md), [060](../experiments/060-player-captions/README.ko.md), [061](../experiments/061-contact-cards/README.ko.md), [076](../experiments/076-korean-handoffs/README.ko.md), [090](../experiments/090-photo-picker/README.ko.md), [092](../experiments/092-reading-outline/README.ko.md), [093](../experiments/093-radio-playlist/README.ko.md), [095](../experiments/095-form-export/README.ko.md), [096](../experiments/096-walking-tracks/README.ko.md), [129](../experiments/129-ordered-funnel/README.ko.md) |
| 두 판독기에서 요청한 것과 다른 메일 제목이 나타났다. | [091](../experiments/091-mail-subject/README.ko.md) |
| 근거 없는 금액, 잘못된 칸 또는 숫자 오독이 나왔다. 045번에서는 영수증 004의 희미한 마지막 숫자를 다르게 읽었다. | [041](../experiments/041-receipt-posting/README.ko.md), [045](../experiments/045-receipt-labels/README.ko.md), [054](../experiments/054-subtotal-transfer/README.ko.md), [055](../experiments/055-empty-receipt/README.ko.md) |
| 경력 메모에 없는 이용자를 특정하거나 지질 과정의 시작을 완료로 해석했다. 022번의 근거는 잘못된 육지 면적 정답표와 별개인 52번째 답변이다. | [012](../experiments/012-cover-letter/README.ko.md), [022](../experiments/022-passage-answers/README.ko.md) |
| 실제 편집·가져오기·파일명 변경 과정에서 대상이 바뀌거나 식별자가 합쳐지거나 정상 변경이 막히거나 철회된 발표가 되살아났다. 모델 답변이 맞아도 수신 단계에서 깨진 경우를 포함했다. | [025](../experiments/025-confirmed-edit/README.ko.md), [032](../experiments/032-section-edits/README.ko.md), [034](../experiments/034-order-identifiers/README.ko.md), [043](../experiments/043-photo-rename/README.ko.md), [051](../experiments/051-word-revisions/README.ko.md), [053](../experiments/053-conference-updates/README.ko.md) |
| 정상 명단을 반려하거나 검사기가 저장된 등록번호를 놓쳤다. 출고 판정이 맞더라도 명단의 누락 여부는 따로 확인했다. | [067](../experiments/067-filtered-rosters/README.ko.md), [073](../experiments/073-last-stored-row/README.ko.md), [075](../experiments/075-roster-audit-code/README.ko.md) |

**채점 불일치를 모두 모델 실패로 세면 어떻게 될까?** 068번에서 도표의 1~2픽셀 차이를 보고 수치를 요청한 5회는 과제에서 허용한 응답이었다. 139번은 요청에 없던 동작명을 요구했지만 제목은 정확하게 복사됐다. 반대로 자막 답변이 도착했다는 사실만으로는 실제로 파일을 열 수 있는지 알 수 없다. [도표 판정](../experiments/068-counter-charts/README.ko.md) · [제목 정답표](../cases/unstated-scoring-rule/README.ko.md) · [자막 수신 결과](../experiments/060-player-captions/README.ko.md)
