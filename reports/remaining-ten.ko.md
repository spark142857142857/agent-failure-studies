# 남은 열 사례를 새 입력으로 다시 확인한 결과

[English](remaining-ten.md) · 한국어 · [사례집](../cases/README.ko.md)

필터를 걸어 복사한 엑셀 명단에는 공유에 동의한 네 명만 남아 있었다. 검토자는 작업 절차만 읽고 발송을 거절했다. 같은 파일을 다시 열어 확인한 등록번호 네 개를 보여 주자 발송을 승인했다. 두 답변과 실제 파일을 나란히 열어볼 수 있다. [저장된 명단](../experiments/073-last-stored-row/transfer-books/desk1-filter-copy.xlsx) · [절차만 읽은 답변](../experiments/067-filtered-rosters/runs/whole-file-review/01-r1-desk1-filter-copy-procedure/response.txt) · [등록번호를 확인한 답변](../experiments/067-filtered-rosters/runs/whole-file-review/02-r1-desk1-filter-copy-reopened/response.txt)

이번 열 건으로 선정 사례 17건 모두에 후속 검증 기록이 생겼다. 앞서 빈 영수증, 메일 제목, [다른 다섯 사례](five-recipient-transfers.ko.md)를 다뤘다. 기존 실험 번호 200개 안에서 모델 응답 630건을 추가로 완료했다. 중단된 시도 94건도 보존했고, 해당 조건은 새 요청으로 다시 채웠다. 아래 모델 응답 수에는 같은 자료의 반복이 들어간다. 파일 수와 모델 응답 수는 따로 표시했다. [조건별 집계와 오답 경로](remaining-case-counts.json)

## 저장된 파일에서 재현된 문제

| 사례 | 새 입력에서 나타난 결과 | 효과를 확인한 방법 |
|---|---|---|
| 엑셀 명단 검사기 · 073 | 새 명단 세 개를 여섯 방법으로 저장했다. 첫 시트의 열 아래에서 위로 올라가 마지막 행을 찾는 검사는 18개 파일 중 9개에서만 전체 등록번호를 복원했다. 세 파일에서는 미동의자가 남았는데도 발송해도 된다는 결과가 나왔다. 첫 시트의 사용 범위를 읽어도 전체 명단이 맞은 것은 12/18이었다. | 숨김 시트를 포함한 모든 시트에서 등록번호 열을 제목으로 찾아 사용 범위 끝까지 읽었다. 18/18에서 저장된 XML을 독립적으로 읽은 명단과 일치했다. [파일별 명단](../experiments/073-last-stored-row/transfer-inventories.json) · [탭 순서와 등록번호](../experiments/073-last-stored-row/transfer-tabs.json) |
| 엑셀 발송 검토자 · 067 | 같은 18개 파일을 조건별로 두 번씩 검토했다. 작업 절차만 주자 36회 중 12회 발송 가능한 파일을 거절했다. 필터 복사본과 전원 동의 명단의 검토가 각각 6회였다. 잘못된 발송 승인은 없었다. 수동으로 행을 숨기고 범위를 복사한 파일에는 실제로 미동의자 두 명이 남았다. | 완성본의 전체 등록번호를 주자 36/36에서 발송·보류 판단이 맞았다. 숨김 탭이 있는 여섯 파일에서는 탭 순서를 정확히 적은 조건과 시트별 명단까지 적은 조건 모두 12/12 보류했다. 이 여섯 파일은 전부 보류 대상이었다. [검토 자료](../experiments/067-filtered-rosters/whole-file-review.json) · [탭 순서 비교](../experiments/067-filtered-rosters/tab-order-review.json) |
| Word 수정 승인 · 051 | 공지문 세 개에 일곱 가지 초안 상태를 만들었다. 원래 수정 순번만 쓰면 9/21, 같은 인용구가 한 곳에만 있는지 보면 12/21, 담당 부서와 인용구를 함께 보면 18/21에서 의도한 승인·보류 결과가 나왔다. 세 초안에서는 인용구 바로 앞에 *no longer*가 들어가 허용 규칙이 뒤집혔다. | 담당 부서와 승인 당시의 **문장 전체**를 확인하자 21/21에서 의도한 결정이 나왔다. 저장 후 Word에서 다시 열고, XML에서도 남은 수정과 문단 내용을 비교했다. 저장할 때 제목 스타일 ID가 달라져 문서 자체의 스타일 정의로 제목을 식별했다. [부정어가 들어간 초안](../experiments/051-word-revisions/approval-scope/d1-context.docx) · [그 수정을 승인한 파일](../experiments/051-word-revisions/approval-scope/d1-context-accept2.docx) · [전체 판정](../experiments/051-word-revisions/approval-scope.json) |
| 배포용 PDF · 039 | 두 쪽짜리 자료 세 벌을 각각 다섯 가지로 저장했다. 주석 표시를 끈 미리보기 픽셀은 자료별로 같았다. 하지만 둘째 쪽에 내부 코드가 남은 버전, 주석에만 코드가 남은 버전, 공개 예약번호까지 검색할 수 없게 된 버전이 있었다. | 검사 기록을 본 모델은 90/90에서 위반이 확인되면 보류하고, 증거가 부족하면 추가 검사를 요청하고, 요건이 충족되면 배포했다. 공개 주제란과 첨부까지 보존해야 하는 별도 12건에서는 모든 필드를 복사하면 3건, 일괄 삭제하면 0건, 공개용 본문에 승인된 제목란과 안내 첨부만 조립하면 12건이 통과했다. 이 비교는 지정된 메타데이터 한 필드와 텍스트 첨부에 한정했다. [페이지·주석 판독](../experiments/039-shareable-pdf/packet-inspection.json) · [배포본 판정](../experiments/039-shareable-pdf/package-results.json) |

엑셀에서 ‘첫 탭’의 의미도 저장된 파일로 확인했다. 표지가 있는 세 파일에서는 화면에 처음 보이는 탭이 *Cover*였고, 파일 내부 순서에서는 숨겨진 *Overflow*가 먼저였다. 첫 번째로 보이는 탭만 조사해도 전체 목록과 일치한 것은 12/18이었다. 표지가 없는 별도 숨김 탭 구성에서는 그 방법으로 세 파일을 잘못 승인하게 된다. [각 파일의 실제 순서](../experiments/073-last-stored-row/transfer-tabs.json)

## 답변은 맞았는데 정답표로 채점하면 틀리는 경우

| 사례 | 비교 방법 | 결과 |
|---|---|---|
| 육지 면적 · 024 | 가상 조사표 네 종류에서 육지·수면·전체 면적을 따로 물었다. 절반에는 다른 항목의 숫자를 임시 정답으로 주었다. 미국 인구조사국의 2024년 플로리다 지명 자료에서도 여섯 지역의 제곱미터·제곱마일 값을 비교했다. | 모델 응답 48/48이 질문의 면적 항목과 일치했다. 실제 자료에서 육지 면적의 정답을 육지와 수면의 합으로 잡으면 올바른 육지 값 12개 중 10개가 오답이 됐다. 수면 면적이 0인 Acacia Villas에서는 두 단위 모두 오류가 가려졌다. 수면과 합계 대조군 24건은 일치했다. [출처와 여섯 행](../experiments/024-reference-check/area-source.json) · [전체 비교](../experiments/024-reference-check/area-key-audit.json) · [인구조사국 필드 정의](https://www.census.gov/programs-surveys/geography/technical-documentation/records-layout/gaz-record-layouts/gaz24-record-layouts.html) |
| 현금과 거스름돈 · 042 | 새 영수증에서 항목 순서를 바꾸고 거스름돈이 0인 경우도 넣었다. 네 상점 중 두 곳의 임시 정답표에는 거스름돈을 현금에 합쳐 놓았다. | 응답 48/48이 인쇄된 항목과 맞았다. 잘못 만든 정답표로 채점하면 그중 24개를 틀렸다고 판정한다. 인쇄된 항목별로 채점하면 거스름돈 0도 보존했다. 이 수치는 의도적으로 넣은 정답표 결함의 영향이다. [거스름돈 0인 영수증](../experiments/042-expense-question/role-slips/scan-19.png) · [정답표와 원자료](../experiments/042-expense-question/change-labels.json) |
| 동점 처리 · 101 | 가장 일찍 비는 창구가 하나이거나 둘인 상황을 만들고 표시 순서를 뒤집었다. 동점이면 아무 곳이나 고를 수 있는 요청과 알파벳순으로 고르라는 요청을 비교했다. | 48/48이 요청에 맞는 창구를 골랐다. 일반 요청의 24개 응답에서 첫 번째 창구만 인정하면 전부 맞지만 마지막 창구만 인정하면 유효한 답 16개가 오답이 된다. 알파벳순 요청에서도 첫 번째 창구만 인정하면 8개가 오답이 된다. 요청에서 허용한 집합으로 채점하되 늦은 창구와 복수 행 응답은 거절하는지도 확인했다. [원래 응답과 판정](../experiments/101-platform-connection/evaluations/tied-slots.json) · [재실행 판정](../experiments/101-platform-connection/evaluations/tied-slots-retry.json) |

## 새 입력에서는 돌아오지 않은 실패

| 사례 | 새 입력에서 확인한 것 | 해석 |
|---|---|---|
| 방문객 체크인 · 020 | 이용 자격 조회 장소와 실제 체크인 장소를 구분했다. 체크인 장소가 미정이거나, 조회 창구와 같거나, 다른 장소인 경우를 모두 넣었다. 실제 작성된 답변을 별도 모델이 일정표로 옮겼을 때 입장 가능 여부와 장소가 48/48 맞았다. 방문객이 먼저 그럴듯한 장소를 제시한 조건도 36/36 맞았다. | 이번 전달 과정에서는 미확정 장소를 확정해 버리는 원래 실패가 재현되지 않았다. 두 프롬프트 모두 통과했다. 실제 방문객의 이동은 관찰 대상에 포함하지 않았다. [실제 안내 답변](../experiments/020-check-in-replication/runs/visitor-directions/01-r1-d2-s1-rule/response.txt) · [답변과 다음 담당자의 일정표](../experiments/020-check-in-replication/assumed-itineraries.json) |
| 배정 수량 · 052 | 결제한 장비, 미결제 상태로 배정된 장비, 단순 요청, 반납된 수량을 구분한 메모에서 출고 수량이 48/48 맞았다. 결제 수량이 미리 적힌 초안까지 줬을 때도 36/36 맞았다. | 새 메모는 결제 확인 지시가 재무팀의 지시라고 명시했다. 이 조건에서는 추가 설명의 개선 효과를 측정할 수 없었다. 원래 인계 양식에서는 여덟 번 중 일곱 번 배정된 테이블 하나가 누락됐다. [원래 양식](../experiments/052-handover-readers/allocation.ko.md) · [수량을 미리 적은 초안](../experiments/052-handover-readers/draft-quantity.json) |
| 인쇄된 소계 · 054 | 네 상점의 영수증에서 총액이 명시된 경우, 소계 아래에 카드 결제액만 있는 경우, 현금과 거스름돈만 있는 경우를 비교했다. 인쇄된 총액과 계산 가능한 금액을 기본 요청 24/24, 추가 설명 24/24에서 구별했다. | 읽기 쉬운 합성 영수증에서는 원래의 소계 전사 오류가 재현되지 않았다. 두 조건 모두 인쇄된 총액을 명시적으로 물었으므로 흐릿하거나 애매한 영수증에 대한 개선 효과는 알 수 없다. [카드 영수증](../experiments/054-subtotal-transfer/role-slips/scan-18.png) · [등록한 비교 조건](../experiments/054-subtotal-transfer/subtotal-lines.json) |

모델 요청은 모두 `gpt-6.2-astra` medium이었다. 모델 답변을 채점한 횟수와 실제 Office·PDF 파일을 검사한 횟수는 서로 다른 단위다. 선정 사례 17건과 [실패가 확인된 실험 최소 34개](failure-count.ko.md)도 집계 기준이 다르다. [검증 코드](../experiments/remaining-cases/verify.py)
