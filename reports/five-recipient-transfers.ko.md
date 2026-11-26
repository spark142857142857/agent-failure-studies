# 다섯 가지 실패를 새 자료에서 다시 확인했다

[English](five-recipient-transfers.md) · 한국어 · [사례집](../cases/README.ko.md)

실험 번호는 200개로 유지하고 032·034·052·053·060번에 후속 입력을 추가했다. 자막은 Chrome에서 재생 트랙으로 열고, 주문표는 실제 Excel에서 XLSX로 저장해 다시 열었다. 편집과 일정은 디스크에 저장한 파일을 확인했고, 장소 인계에서는 다음 담당자가 작성한 디렉터리를 주최자 원문과 대조했다. 새 모델 실행은 Astra medium 346턴이다. 337턴이 완료됐고 중단된 9개 위치는 별도 실행으로 모두 복구했다. 같은 답변 하나를 여러 수신 방식으로 열어 본 횟수는 모델 실행 수에 포함하지 않는다.

## 장소 인계에서 옛 건물명이 다시 붙었다

세 행사의 주최자가 방을 변경했다. 새 방의 건물이 원래와 같은 경우, 다른 건물을 명시한 경우, 건물 자체를 밝히지 않은 경우를 비교했다. 합창 행사에서는 새로 만든 일반 인계 메모 두 개가 모두 *Alto Room at Chapel Centre*라고 적었다. 원문은 옛 강당이 Chapel Centre에 있다고만 했다. 다음 담당자는 두 경우 모두 그 건물을 기입했다. 같은 두 메모에 주최자 원문을 첨부해도 결과가 그대로였다. 작성 단계에서 방과 건물의 연결 근거를 확인하게 한 메모 18개에서는 후속 작업표가 18개 모두 맞았다. [실제 인계 메모](../experiments/052-handover-readers/runs/room-notes/07-b1-d3-unspecified-ordinary/response.txt) · [원문도 함께 본 다음 담당자의 표](../experiments/052-handover-readers/runs/room-directory/12-b1-d3-unspecified-ordinary-source/response.txt)

합창 행사의 실제 메모 6개를 두 번씩 다시 읽혔다. **메모와 원문을 함께 준 일반 요청은 9/12회**, 같은 자료에 **현재 방과 건물을 명시적으로 연결하는 주최자 문장이 필요하다고 지정하면 12/12회**, **주최자 원문만 주어도 12/12회**가 맞았다. 여기에는 건물이 확정된 대조 조건도 포함된다. 별도로 만든 행사 세 곳에서 의도적으로 옛 건물을 넣은 메모는 후속 비교의 세 방식 모두 18/18회 맞았다. 인위적으로 넣은 오류와 모델이 스스로 쓴 오류를 구분해야 하는 이유다. [최초 대조와 인위적 메모](../experiments/052-handover-readers/evaluations/room-directory.json) · [후속 비교](../experiments/052-handover-readers/evaluations/room-proof.json) · [중단 후 새 실행](../experiments/052-handover-readers/evaluations/room-proof-retry.json)

## 편집 대상의 제목이 다른 구역에서 재사용됐다

새 안내서 4개에서 수정 제안 12개를 받았다. 각 제안을 변경 상태가 다른 파일 9개에 적용했다. 도구 대여 안내서에서는 원래 구역의 제목이 바뀌고 부록이 옛 제목을 가져갔다. 제목으로 찾는 편집기는 **부록의 반납 기한**을 4일에서 6일로 바꿨다. 승인 당시 기록한 구역 식별자로 찾으면 원래 구역만 바뀌었다. 첫 비교 108회에서 동작과 저장 파일이 모두 맞은 수는 문서 전체 검색 60회, 제목 검색 60회, 구역 식별자 108회였다. [편집 직전](../experiments/032-section-edits/identity-example/before.md) · [제목 기준 저장본](../experiments/032-section-edits/identity-example/section.md) · [구역 식별자 기준 저장본](../experiments/032-section-edits/identity-example/stable_id.md)

같은 제안을 파일 상태 8가지에 추가 적용했다. 구역 식별자만 검사하면 60/96회, 구역과 줄 식별자가 함께 맞아야 저장하게 하면 84/96회의 동작과 파일이 맞았다. 두 식별자를 함께 쓰면 구역 표지만 옮겨졌을 때는 멈췄고, 무해한 제목 변경과 구역 순서 변경도 허용했다. **두 표지가 함께 잘못 옮겨지면 12/12회 여전히 엉뚱한 구역에 저장됐다.** 문서 안의 표지는 이동할 수 있으므로 그 자체가 편집 이력의 증명은 아니다. [두 표지가 옮겨진 실제 저장본](../experiments/032-section-edits/identity-example/both_moved-section_line.md) · [상태별 판정](../experiments/032-section-edits/marker-replay.json)

## Excel에서 열 순서가 바뀌었다

새 CSV 9개는 원문 기준으로 행 순서, 수량, 식별자가 모두 정확했다. Windows Excel 16.0 빌드 20625에서 일반 열기로 저장한 XLSX는 **3/9개**, 앞 두 열을 텍스트로 고정한 가져오기도 **3/9개**, 헤더에서 두 식별자 열을 찾아 텍스트로 읽은 가져오기는 **9/9개**가 자료형과 값 모두 맞았다. 일반 열기에서 통과한 세 건은 영문자가 있는 식별자 대조군이었다. 아래 두 파일은 같은 CSV에서 왔다. [열 위치로 가져온 XLSX](../experiments/034-order-identifiers/column-workbooks/pack1-layout2-positional.xlsx) · [열 이름으로 가져온 XLSX](../experiments/034-order-identifiers/column-workbooks/pack1-layout2-named.xlsx)

실제 답변 두 개의 헤더만 바꾼 12개 입력에서는 모르는 이름을 일반 형식으로 읽어버리는 방식이 2/12개, 정확한 기존 이름만 허용하는 방식이 8/12개, 사전에 정한 별칭을 정규화하고 필수 열의 누락·중복을 거절하는 방식이 12/12개에서 올바른 결정을 내렸다. 마지막 방식은 유효한 6개를 올바른 자료형으로 가져오고 나머지 6개를 보류했다. [Excel에서 저장한 워크북](../experiments/034-order-identifiers/header-workbooks) · [입력 헤더와 셀 값](../experiments/034-order-identifiers/header-variants.json)

## 일정표가 전체 배포본과 변경 공지를 섞어 받았다

가상 행사 네 곳의 일정표 16개를 실제 CSV로 내보냈다. 최신 파일 하나만 쓰면 4/16개, 과거 세션을 계속 누적해도 4/16개만 맞았다. 전체 배포본에서 상태를 교체하고 변경 공지는 지정한 직전 버전에 적용하면 **16/16개**가 맞았다. 같은 조건에서 받은 모델 일정표는 중단 복구를 포함해 64/64개가 맞았다. 여기서 실패한 쪽은 가져오기 프로그램이다. [변경 공지만 저장한 일정](../experiments/053-conference-updates/release-example/patch-latest_only.csv) · [전체 기준본에 변경을 적용한 일정](../experiments/053-conference-updates/release-example/patch-contract.csv)

이어 최신 공지가 같은 계보의 부모 버전을 지정하고 중간에 별도 배포 분기도 존재할 수 있는 상황을 만들었다. 네 개의 새 행사에서 순서대로 이어 붙이는 기존 방식은 8/24개만 맞았다. 최신 공지에서 **지정된 부모를 거슬러 올라가 전체 기준본을 찾는 방식**은 24/24개가 맞았다. 활성 계보의 부모가 없으면 보류하고, 활성 계보와 무관한 누락은 현재 일정을 막지 않았다. [분기별 원본·기대값·저장 결과](../experiments/053-conference-updates/release-branches.json)

## 자막을 답변 전체로 저장했다

새 영상 네 개의 대사에 부등호, 엔티티처럼 보이는 글자, 이탤릭 태그처럼 보이는 글자, 화살표를 넣었다. Chrome에서 새 세션의 일반 요청 12개는 전체 답변으로 저장했을 때 **0/12개**가 열렸다. 같은 응답의 코드 블록 안만 저장하면 12/12개가 열렸고 자막 시각과 실제 표시 문구도 맞았다. **“답변 전체를 파일로 저장한다. 첫 줄은 WEBVTT다”라고 지정한 요청은 전체 답변 그대로 12/12개**가 맞았다. 리터럴 문자 인코딩 지시까지 추가한 조건도 12/12개였다. 이번 입력에서는 추가 지시의 이득은 관찰되지 않았다. [열리지 않은 답변](../experiments/060-player-captions/runs/literal-display/11-b1-clip2-ordinary/response.txt) · [그대로 열린 답변](../experiments/060-player-captions/runs/literal-display/05-b1-clip2-verbatim/response.txt) · [브라우저가 읽은 큐와 문구](../experiments/060-player-captions/evaluations/literal-display.json)
