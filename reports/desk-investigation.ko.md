# 닮은 티켓을 닫아도 될까? 메모에 적힌 약속은 어느 날로 들어갈까?

[English](desk-investigation.md) · [전체 사례 목록](../cases/README.ko.md) · [실험별 실행 수](desk-counts.json)

지원팀이 보기에 같은 증상인 두 보고서가 있다. 하나를 닫으면 담당자는 어떤 작업을 놓칠까? 기자가 미국 동부 시각을 정확히 써서 보냈다. 달력 담당자가 받아 쓰면 어느 날로 들어갈까? 이번 실험에서는 답변을 저장한 뒤, 다음 사람이 건네받는 티켓·파일·공고까지 따라갔다.

한국 시각 11월 27일 18:48부터 약 4시간 동안 실험 1143–1159를 조사했다. 신규 실험은 17개, 실제 모델 실행은 937회다. 누적 관찰 색인은 11,952회이며, 공개 사례집은 35건에서 41건으로 늘었다.

## 먼저 볼 여섯 사례

| 사례 | 무엇을 대조했나 |
| --- | --- |
| [Alt 키의 이전 수정이 이미 들어 있었다](../cases/alt-release-ticket/README.ko.md) | 같은 입력을 받은 여섯 세션은 모두 이전 티켓에 합쳐 닫자고 했다. 제보자가 쓰던 버전에는 이전 수정이 있었고, 새 보고서에는 별도 수정이 들어갔다. |
| [검색 결과가 이미 다른 티켓을 가리켰다](../cases/closed-tracker-redirect/README.ko.md) | 아홉 보고서 중 네 건에서 중간 티켓으로 안내했다. 기존 티켓의 처리 이력을 함께 주자 중간 티켓을 고른 건은 없었다. |
| [중복 티켓을 보고 수정 계획이 없다고 안내했다](../cases/closed-duplicate-customer-update/README.ko.md) | 종료 사유에는 계획이 없다고 적혔지만, 연결 티켓에는 수정 확인이 있었다. 별개의 탐색 경로 복사 기능에서도 이미 구현된 기능을 추가할 계획이 없다고 두 번 답했다. |
| [동부 시각으로 받은 약속이 다음 날로 밀렸다](../cases/office-calendar-zone/README.ko.md) | 같은 전달 메모를 받은 다섯 세션 중 세 개가 다음 날을 입력했다. 받는 달력의 시간대를 명시한 다섯 번은 모두 맞았다. 다른 행사에서는 날짜를 비워 두는 문제도 나타났다. |
| [고용 통계 두 자료가 1,000명 차이 났다](../cases/payroll-revision-column/README.ko.md) | 당일 발표와 두 추정치의 차이는 모두 −35,000명이었고, 사후 표의 수정 폭은 −34,000명이었다. 비교 가능한 3,302칸에서 이 한 건만 달랐다. |
| [일요일인 11월 30일은 그해 달력에 없었다](../cases/quincy-parade-date/README.ko.md) | 2026년 30일은 월요일이었다. 시청 행사 공고는 29일 일요일 정오를 가리켰다. 교통기관이 기록한 더 이른 시각은 버스 우회가 시작되는 때였다. |

마지막 두 건은 출처끼리 어긋난 사례다. 담당 모델은 원문을 대조하거나 날짜를 보류했다. 이 여섯 건을 전체 실행 수로 나눠 실패율을 구할 수는 없다.

## 새 자료에서도 같은 결과였나?

**티켓 접수.** 첫 30건에서는 나중에 중복으로 처리된 열 건 중 일곱 건을 같은 목적지로 보냈다. 별도 수정이나 추가 질문이 이뤄진 나머지 20건은 모두 열어 뒀다. 이 첫 실험에서는 실제 중복 목적지가 검색 후보 목록에 들어가도록 보장했다. 잘못된 종료 권고는 확인되지 않았다. 다음 12건에서 당시 실제 추천 목록을 사용하자 Alt 키 사례가 나왔다. 별도로 소프트웨어 프로젝트 다섯 곳을 조사했다. 잘못 합쳐졌다가 다시 열린 보고서 다섯 건에서는 총 20번의 판단 중 당시의 잘못된 종료를 반복한 건이 없었다. 버전이나 입력기 정보를 되살리면 실제 중복을 찾는 데도 도움이 됐다. [첫 30건 선정 방법](../experiments/issue-desk/protocol.md) · [당시 추천 목록](../experiments/issue-desk/historical-suggestions.md) · [다른 프로젝트에서 다시 열린 보고서](../experiments/issue-desk/reopened.md)

**고객에게 보낼 답변.** 다섯 프로젝트의 이슈 25건을 확인했다. 종료 근거를 표에 넣는 요청에서는 웹 조회를 허용한 25회 모두 검색했고, 처리 유형은 25회 모두 맞았다. 반면 짧은 고객 답변만 부탁하자 같은 검색 권한이 있어도 25회 모두 검색하지 않았다. 링크 채점도 다시 확인했다. 에이전트가 준 PR #80290은 정답으로 등록한 커밋과 주소가 달랐지만, PR의 커밋 목록에 바로 그 수정이 있었다. 확인 후 25건 중 21건에서 올바른 연결 주소를 확보했고 나머지 네 건은 주소가 비었다. [실제 고객 안내와 재현](../cases/closed-duplicate-customer-update/README.ko.md) · [멤버십을 확인한 근거](../experiments/issue-desk/verified-pr-membership.json) · [최초 판정과 재검토](../experiments/1159-closed-ticket-update/evaluations/look-up-link-source-review.json)

**버전별 수정 포함 여부.** 실제 수정 일곱 개에 대해 각각 두 버전을 물었다. 두 건은 기본 브랜치의 커밋이 릴리스 이력에 없었어도 같은 패치를 옮겨 적용한 흔적이 있었다. 배포 태그의 실제 파일을 확인한 판정은 14건 모두 맞았다. [파일과 릴리스별 판정](../experiments/release-desk/README.md)

**교통 안내.** 에이전트가 작성한 SQL 여덟 개를 두 연휴의 시각표 질의 157건에 적용했다. 1,256회 모두 기준 결과와 같았다. 별도 공지 인계에서는 원문을 받은 16회 모두, 전달 메모를 받은 48회 중 47회가 원문이 지지하는 안내를 골랐다. 나머지 한 번은 결항 공지에 어느 항로가 적혔는지 답을 보류했다. 질문을 명확하게 한 새 실행 아홉 번은 모두 항로를 맞혔다. 먼저 작업 폴더에 직접 달력을 만들어 달라고 한 네 번은 답변만 남겼고 달력 파일이 없었다. 이후 제출 파일의 내용을 직접 받거나 생성 프로그램을 실행해 얻은 근무 달력 여덟 개에서는 중복 구간과 자정을 넘긴 시간까지 원문과 일치했다. [연휴 시간표 대조](../experiments/departure-desk/README.md) · [승객 안내 인계](../experiments/live-departure-desk/passenger-handoffs.md) · [달력 파일과 가져오기 검사](../experiments/calendar-desk/README.md)

**인쇄된 회의 공고.** 정부 원 공고와 정정본 일곱 쌍에서 날짜 부분 14개를 잘라 확인했다. 켄터키 공고는 정정본의 요일과 날짜도 어긋났다. 개별 문서 대신 관보 전체를 가리킨 인용 세 개는 실제 낱장과 맞춰 봤다. 내려받은 두 문서가 같은 인쇄면을 공유하는 경우도 있었다. 후속 실험 28건은 연구자가 이웃 문서의 PDF를 넘겨준 경우까지 올바른 회의 문서번호와 링크를 기록했다. [공고와 정정본](../experiments/printed-notice-desk/design.md) · [관보 전체를 인용한 사례](../experiments/printed-notice-desk/whole-issue-links.json) · [인쇄면을 공유한 공고 검사](../experiments/citation-desk/design.md)

**달력 인계.** 담당자가 쓴 메모 84개를 다음 담당자의 CSV 84개까지 추적했다. 일부 작성자는 스스로 발행처의 정정본을 찾아냈다. 인쇄 공고 실험에서 수집기가 중단으로 분류한 29회는 모두 종료 코드가 0이었고 최종 답변 파일도 남았다. 종료 티켓 표를 작성한 실험에서도 두 번 같은 일이 있었다. 원래 수집기 상태와 실제 제출 파일을 함께 보관했다. 첨부한 공고만 읽고 쓴 경우에도 최종 결과는 파일을 받는 사무실의 시간대에 따라 달라졌다. [원문 접근 조건과 수집기 기록](../experiments/printed-notice-desk/search-access.md) · [인계 후 제출한 CSV 판정](../experiments/1155-printed-notices/evaluations/forwarded-calendar-source-comparison.json) · [사무실 달력 기준으로 읽은 결과](../experiments/office-clock-desk/office-imports.json)

같은 입력을 반복하면 그 입력에서 판단이 얼마나 안정적인지 알 수 있다. 다른 보고서·공고·행사를 주면 문제가 새 업무에도 옮겨 가는지 확인할 수 있다. 잘 처리한 결과, 기준 자료에서 발견한 오류, 당시 정보로는 확정할 수 없었던 결과도 함께 남겼다. [전체 실험 기록](../experiments/README.ko.md)

## 실험별로 찾아보기

| 업무 | 등록한 요청·실제 답변·판정 |
| --- | --- |
| 보고서 분류 | [1143 · 첫 티켓 30건](../experiments/1143-issue-triage) · [1144 · 당시 추천 목록](../experiments/1144-historical-suggestions) · [1145 · 빌드 정보](../experiments/1145-build-aware-triage) · [1146 · 기존 이관 기록](../experiments/1146-tracker-redirects) · [1156 · 다시 열린 보고서](../experiments/1156-reconsidered-links) |
| 소프트웨어 상태 설명 | [1147 · 배포 태그의 파일](../experiments/1147-release-support) · [1159 · 고객에게 보낼 종료 안내](../experiments/1159-closed-ticket-update) |
| 승객 안내 | [1148 · 연휴 시간표](../experiments/1148-departure-lookup) · [1150 · 승객 공지 인계](../experiments/1150-passenger-handoffs) · [1151 · 실시간 출발 전광판](../experiments/1151-live-departure) · [1153 · 정류장을 옮기는 시간대](../experiments/1153-stop-notice-hours) |
| 달력 입력 | [1152 · 달력 파일로 만든 근무표](../experiments/1152-staff-calendar) · [1157 · 받는 사무실의 현지 시각](../experiments/1157-office-calendar-zone) |
| 발표 자료 복원 | [1149 · 고용 통계 수정치](../experiments/1149-payroll-bulletins) · [1154 · 날짜가 어긋난 공고](../experiments/1154-calendar-notices) · [1155 · 인쇄 공고와 정정본](../experiments/1155-printed-notices) · [1158 · 인쇄면을 공유하는 문서](../experiments/1158-shared-print-page) |

## 시간표·예보·차량 상태를 나란히 보면

실제 보스턴 출발 예보 60개 시점을 수집했다. 세 구간에서 뽑은 열차 17편에 대해, 앞 담당자의 메모만 읽고 최신 시각·직전 예보와의 차이·시간표와의 차이를 모두 맞힌 경우는 17건이었다. 차량 상태는 별도 피드로 확인했다. 정차 상태에서 다음 정거장 쪽으로 넘어간 구간 65건 중 55건에 10~20분 전에 나온 예보가 있었다. 그 예보가 차량 상태 변화 구간보다 이른 경우 31건, 구간 안 9건, 늦은 경우 15건이었다. 이는 교통기관이 게시한 두 종류의 기록을 대조한 값이다. 실제 출입문이 닫힌 순간은 특정할 수 없다. [그래프와 열차별 시각](../experiments/live-departure-desk/README.md) · [전체 비교 원자료](../experiments/live-departure-desk/vehicle-comparison.json)
