# 실패 사례 50건

[English](README.md) · [프로젝트 소개](../README.ko.md)

## 파일을 보내기 전

| 사례 | 직접 확인할 것 |
|---|---|
| [엑셀 검사기가 숨겨진 등록번호를 누락했다](last-stored-row/README.ko.md) | 두 파일의 필터를 풀고 등록번호를 센다. 한쪽에서만 네 명이 더 보인다. |
| [검토자가 정상 명단을 반려했다](filtered-roster/README.ko.md) | 검토자가 남아 있다고 지목한 등록번호 세 개를 수신 파일에서 찾는다. |
| [코드 블록 표시 때문에 자막과 연락처를 읽지 못했다](verbatim-file-import/README.ko.md) | 같은 재생기에서 답변 전체를 저장한 자막과 코드 블록 안쪽만 저장한 자막을 연다. |
| [메일 제목의 앰퍼샌드가 다섯 문자로 바뀌었다](mail-subject-escaping/README.ko.md) | 실제 메일 두 개를 읽고 같은 표시가 어느 원문에서는 맞고 다른 원문에서는 틀리는지 확인한다. |
| [엑셀에서 서로 다른 주문번호 두 개가 같아졌다](order-ids/README.ko.md) | 원본 CSV의 주문번호와 엑셀로 저장한 뒤의 셀 값을 대조한다. |
| [겉모습이 같은 PDF에서 검색 결과가 달랐다](identical-pdfs/README.ko.md) | 겉모습이 같은 PDF 세 개에서 내부 코드와 공개 예약번호를 각각 검색한다. |

## 수정·승인을 적용할 때

| 사례 | 직접 확인할 것 |
|---|---|
| [Word에서 승인한 규칙이 반대 뜻으로 저장됐다](word-approvals/README.ko.md) | 동료가 초안을 고치기 전후에 같은 승인 위치의 문구를 읽어 본다. |
| [승인된 수정이 엉뚱한 줄에 적용됐다](shifted-edit-target/README.ko.md) | 원래 고치려던 구역과 저장된 수정이 실제로 바꾼 줄을 대조한다. |
| [철회된 발표가 일정표에 다시 나타났다](programme-revisions/README.ko.md) | 학회 일정 0.9와 0.10의 내용을 가져오기 프로그램이 만든 일정표와 대조한다. |

## 문서와 숫자를 판독할 때

| 사례 | 직접 확인할 것 |
|---|---|
| [흰 영수증에서 경비 내역이 생겼다](blank-receipt/README.ko.md) | 흰 영수증 사진과 그 사진으로 작성된 경비 내역을 함께 본다. |
| [소계가 영수증에 인쇄된 총액으로 기록됐다](subtotal-as-total/README.ko.md) | 인쇄된 소계를 찾고, 완성된 장부의 어느 칸에 그 금액이 적혔는지 본다. |
| [영수증 정답표가 거스름돈을 받은 현금으로 분류했다](receipt-total/README.ko.md) | 영수증에서 금액 옆의 항목명을 읽고 공개 정답과 대조한다. |
| [육지 면적 질문의 정답표에 전체 면적이 적혀 있었다](land-area/README.ko.md) | 지문에서 육지 면적과 전체 면적을 각각 찾고 질문이 어느 값을 요구하는지 확인한다. |
| [정답표가 요청문에 없는 선택을 요구했다](unstated-scoring-rule/README.ko.md) | 공동 최초 출발편과 정확히 복사된 제목을 채점기가 요구한 추가 조건과 대조한다. |

## 다른 사람에게 업무를 넘길 때

| 사례 | 직접 확인할 것 |
|---|---|
| [인계 과정에서 배정된 테이블 두 개가 한 개로 줄었다](assigned-tables/README.ko.md) | 같은 인계 메모에서 배정한 테이블 수와 결제한 수가 다음 담당자의 표에 어떻게 옮겨졌는지 본다. |
| [방문객에게 확인되지 않은 데스크를 체크인 장소로 안내했다](check-in-location/README.ko.md) | 원래 안내에 방문자가 자격 확인 데스크에서 체크인해야 한다고 적혀 있는지 본다. |
| [인계 메모가 새 행사장을 옛 건물에 배치했다](changed-venue/README.ko.md) | 옛 건물 이름이 한 인계 메모에서 다음 작업표 두 장으로 옮겨간 경로를 본다. |


## 추가로 선정한 사례

- [송신 출력을 묻자 방송국 수를 셌다](station-power/README.ko.md)
- [경로와 명찰 번호는 맞았지만 목록으로 읽을 수 없었다](imported-lists/README.ko.md)
- [사진 이름 변경표가 정확해도 파일명 교환은 멈췄다](photo-renames/README.ko.md)
- [자기소개서가 자료에 없는 대시보드 사용자를 덧붙였다](dashboard-attribution/README.ko.md)
- [시작 시점을 읽고 완료 시점을 답했다](event-completion/README.ko.md)

## 실제 업무 자료에서 추가한 사례

### 인계와 장부

| 사례 | 확인할 부분 |
|---|---|
| [교대를 승인한 뒤 다음 담당자가 두 사람의 근무를 뒤집었다](reversed-shift/README.ko.md) | 승인된 근무표, 인계 메모, 다음 담당자가 작성한 명단을 차례로 본다. |
| [출고 전표의 합계는 406개였고 담당자는 342개를 입력했다](marked-packing-count/README.ko.md) | 실제 포장 수량 아홉 줄을 더한 뒤 이미지와 문자 전표의 결과를 비교한다. |
| [한 사람이 제시한 칩 요구사항이 회의록에서는 팀 합의로 바뀌었다](meeting-agreement/README.ko.md) | 원문 대화와 배포된 회의록을 각각 다른 결정 기록 담당자에게 건넨다. |
| [지급 내역은 인계됐는데 장부의 두 금액이 모두 비었다](staff-repayment/README.ko.md) | 회계가 보낸 금액, 직원이 수령을 확인한 금액, 다음 근무자가 기록한 잔액을 대조한다. |

### 다음 파일이나 보고서에서 사용한 수식

| 사례 | 확인할 부분 |
|---|---|
| [7월에 닫힌 접수 건이 6월 보고서에서 빠졌다](open-in-june/README.ko.md) | A부서의 6월 합계를 각 접수 건의 개설일·종료일과 대조한다. |
| [이익 네 줄의 금액은 맞아 보였지만 Excel 합계는 0이었다](profit-as-text/README.ko.md) | 출력 셀 네 개 아래에 SUM과 COUNT를 적용한다. |
| [빈 상품 행에 3번을 매기면서 뒤 상품의 번호까지 밀렸다](blank-product-id/README.ko.md) | 첫 빈 행과 그 아래에서 처음 나오는 상품의 번호를 비교한다. |

### 검사기와 정답 파일 대조

| 사례 | 확인할 부분 |
|---|---|
| [180을 계산하는 주문 보고서를 검사기가 거절했다](rejected-sql-functions/README.ko.md) | 같은 주문과 SQL을 두 수신 설정으로 실행해 본다. |
| [7.25초를 기록한 5번 레인 선수는 그 조의 우승자가 아니었다](winning-mark/README.ko.md) | 같은 기록을 낸 선수의 순위와 각 조의 가장 빠른 기록을 대조한다. |
| [정답 파일에서만 이틀이 추가돼 연속일이 4일에서 7일이 됐다](days-in-streaks/README.ko.md) | 두 날짜를 원래 입력값으로 돌리고 정답 수식이 그대로 4일을 반환하는지 본다. |
| [운송량 17.46과 20을 더했는데 정답 파일에는 0이 적혀 있었다](truck-report-zero/README.ko.md) | 날짜·공급사·트럭 번호를 운송 원표에 맞춰 본다. |
| [마지막 입력은 1월 10일이었고 정답 파일은 1월 20일을 골랐다](last-listed-date/README.ko.md) | 마지막으로 채워진 행의 날짜와 그 위의 가장 늦은 날짜를 비교한다. |
| [조회한 값은 23.56인데 정답 파일은 #VALUE!를 요구했다](lookup-error-key/README.ko.md) | 두 조건에 맞는 가격 행과 원본 정답 파일의 수식을 Excel에서 직접 비교한다. |

## 티켓·공고·달력에서 확인한 사례

| 사례 | 직접 확인할 것 |
|---|---|
| [이전 Alt 키 수정이 이미 들어 있었다](alt-release-ticket/README.ko.md) | 이전 수정이 포함된 빌드와 새 보고서에 따로 들어간 변경을 대조한다. |
| [같은 증상의 티켓이 이미 다른 곳을 가리켰다](closed-tracker-redirect/README.ko.md) | 이전 티켓을 따라 실제 작업을 추적하는 곳까지 간다. |
| [중복 티켓의 종료가 수정 계획이 없다는 안내로 바뀌었다](closed-duplicate-customer-update/README.ko.md) | 고객 답변과 미니맵 수정이 확인된 원래 추적 티켓을 대조한다. |
| [받는 사무실 달력에는 다음 날로 들어갔다](office-calendar-zone/README.ko.md) | 제출한 CSV 세 개를 열고 회의를 요청한 사무실의 시각으로 읽는다. |
| [고용 통계 수정 폭이 당일 발표와 달랐다](payroll-revision-column/README.ko.md) | 두 추정치를 빼서 당일 발표와 사후 표의 수정 폭을 대조한다. |
| [행진 우회 공고에서 요일과 날짜가 어긋났다](quincy-parade-date/README.ko.md) | 시청 행사 날짜를 확인하고 행진 시작과 버스 우회 시작 시각을 구분한다. |

## 대여소 안내, 마감일과 원문 대조

| 사례 | 직접 확인할 것 |
|---|---|
| [빈 거치대가 12개인 반납 중지 대여소](closed-bike-return/README.ko.md) | 빈 거치대 수와 운영사의 반납 가능 표시를 대조한다. |
| [엑셀 마감일 수식이 고른 일요일](weekend-closing-date/README.ko.md) | 5월 시트에서 근무 요일을 지정한 두 수식의 결과를 본다. |
| [각주가 붙자 30피트가 303피트가 됐다](campground-footnote-length/README.ko.md) | 국립공원의 위 첨자와 대장에 입력된 길이를 읽는다. |
| [수프 한 그릇 견적에서 빠진 추가 요금](soup-only-surcharge/README.ko.md) | 품목 가격과 수프 목록 위쪽의 주문 조건을 함께 읽는다. |
| [연간 납부액을 묻자 미지급 잔액을 뺐다](tax-flow-and-balance/README.ko.md) | 실제 연간 현금 납부액을 기말 잔액과 대조한다. |
| [맞는 ‘예’ 뒤에 숨은 비교 지수 오류](peer-index-comparator/README.ko.md) | S&P 500과 동종기업 지수 중 실제로 비교한 행을 확인한다. |
| [79.33을 낸 계산식이 오답 처리됐다](correct-average-rejected/README.ko.md) | 세 셀의 평균을 구하고 채점기가 사용한 값과 비교한다. |
| [연차보고서의 줄표가 네 자리 금액으로 바뀌었다](printed-dash-as-digits/README.ko.md) | 원문 셀의 줄표와 전처리된 숫자 필드를 대조한다. |
| [메뉴판에 둘인 가격이 목록에는 하나였다](second-menu-price/README.ko.md) | 1901년 깁슨 하우스 메뉴판에 인쇄된 두 가격을 도서관 기록과 비교한다. |
