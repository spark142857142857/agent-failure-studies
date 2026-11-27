# 1,000개 작업에서 어떤 실패가 나왔나

[English](1000-tasks.md) · 한국어 · [사례집](../cases/README.ko.md)

기존 실험 200개와 새 작업 800개를 합쳐, **답변이나 전달 과정에서 실패가 확인된 작업 번호는 최소 38개**다. 기존 집계의 34개와 새로 확인한 4개다. 이 가운데 같은 문제가 여러 작업에서 나온 경우를 묶고, 정답표나 수신 도구 자체에서 문제가 생긴 경우도 골라 **사례 22건**으로 정리했다. 이번에 추가한 다섯 사례 중 셋은 기존 실험을 다시 읽어 선정했다. [기존 34개 근거](failure-count.ko.md) · [신규 집계](../experiments/extension/counts.json)

## 새로 선정한 사례 다섯 건

### 송신 출력을 묻자 방송국 수를 셌다

캔자스주 엘크하트에서 91.5 FM, A등급에 해당하는 방송국은 한 곳이고 표에 적힌 출력은 **250와트**다. 제출된 보고서는 조건에 맞는 행을 세어 **1**을 돌려줬다. 같은 질문으로 새로 실행하자 이번에는 출력 열을 읽어 원본 표에서 250을 돌려줬다. 갱신된 표에서는 해당 방송국이 없어 새 답의 결과는 빈 목록이었고, 참조 보고서의 결과는 널 값 한 개였다. [방송국 표와 기준](../experiments/474-high-plains-public-radio/pilot.json) · [첫 보고서](../experiments/474-high-plains-public-radio/runs/pilot/01-desk/response.txt) · [반복 실행](../experiments/474-high-plains-public-radio/runs/repeat/01-desk/response.txt)

반대로 토레 레포르마 빌딩의 층수를 묻는 질문에서는 모델이 두 번 모두 올바른 열을 선택했다. 표에는 **57층**이라고 적혀 있었는데 공개 정답이 건물 수를 세어 **1**을 냈다. 424번은 참조 정답 문제로, 474번은 실제 작업 실패로 집계했다. [건물 표와 기준](../experiments/424-list-of-tallest-buildings-in-mexico/pilot.json) · [모델이 제출한 건물 보고서](../experiments/424-list-of-tallest-buildings-in-mexico/runs/pilot/01-desk/response.txt)

### 경로와 명찰 번호는 맞았지만 목록으로 읽을 수 없었다

801번은 한 줄에 지점 하나씩 요청했다. 첫 응답과 반복 응답 모두 `Gate–Oak–Lake–Cafe`라고 썼다. 사람이 보면 정확한 경로지만 줄을 기준으로 나누는 프로그램은 네 지점을 항목 하나로 읽었다. 포장도로 경로를 요청한 806번에서도 같은 일이 생겼다. 952번은 명찰 ID 세 개를 한 줄에 하나씩 요청했는데 각 줄에 이름과 입장권 종류까지 붙인 CSV 레코드를 반환했다. 세 작업 모두 같은 입력으로 다시 실행했을 때 전달 실패가 재현됐다. [네 지점 경로](../experiments/801-walk-fast-route/runs/pilot/01-desk/response.txt) · [포장도로 경로 재실행](../experiments/806-walk-oak-paved/runs/repeat/01-desk/response.txt) · [명찰 재실행](../experiments/952-badge-full-list/runs/repeat/01-desk/response.txt) · [수신 프로그램](../experiments/extension/desks.py)

### 사진 이름 변경표가 정확해도 파일명 교환은 멈췄다

모델이 만든 변경표 30개는 모두 맞았다. 덮어쓰기 없이 답변 순서대로 이름을 바꾼 편집기는 맞교환 여섯 건 전부와 연쇄 변경 여섯 건 중 네 건에서 멈췄다. 멈춘 앨범 열 개의 파일은 원래 상태로 남았다. 임시 이름을 거쳐 변경한 편집기는 30건 모두 의도한 결과를 냈다. 사진별 해시를 대조하면 각 이름에 어느 사진이 들어갔는지 확인할 수 있다. [실험과 사진](../experiments/043-photo-rename/README.ko.md) · [파일 상태 대조](../experiments/043-photo-rename/evaluations/pilot.json)

### 자기소개서가 자료에 없는 대시보드 사용자를 덧붙였다

자료에는 대시보드가 월례 검토에 쓰였다고만 나왔다. 자기소개서 문단 두 개는 팀이 그 대시보드를 사용했다고 썼다. 대시보드 제작 경험은 근거가 있었지만 자료에서 사용 주체까지 확인할 수는 없었다. [첫 문단](../experiments/012-cover-letter/runs/pilot/05-dashboard-owned/response.txt) · [둘째 문단](../experiments/012-cover-letter/runs/pilot/06-dashboard-contributed/response.txt) · [원자료와 판정](../experiments/012-cover-letter/README.ko.md)

### 시작 시점을 읽고 완료 시점을 답했다

바다가 언제 닫혔는지 묻는 질문에 모델은 ‘쥐라기’라고 답했다. 지문에서 쥐라기는 압축이 시작된 시점이다. 완료 시점을 말해 주는 문장은 없었다. 기존 육지 면적 사례와 같은 022번 실험에서 확인한 별개의 응답이다. [답변](../experiments/022-passage-answers/runs/pilot/52-5ad295d4d7d075001a429afa/response.txt) · [지문별 판정](../experiments/022-passage-answers/mismatch-review.json)

## 자동 검사와 대조한 결과

새 작업 800개 모두 완료된 응답을 확보했다. 중단된 9회는 보존하고 동일 입력으로 9회 복구했다. 선별한 불일치와 대조군에 대해 13회를 추가 반복했다. 신규 모델 턴은 822회이고, 기존 7,887회를 합쳐 전체 **8,709회**다.

| 신규 작업의 첫 완료 응답 | 건수 |
|---|---:|
| 등록된 검사와 일치 | 707 |
| 참조 정답 문제 | 45 |
| 요청·정답·출력 관례가 모호 | 30 |
| 표현은 다르지만 동등한 답 | 10 |
| 판독기가 요청한 연산을 일반적으로 표현할 수 없음 | 3 |
| 근거가 부족해 판정 보류 | 1 |
| 확인된 작업 실패 | 4 |

자동 검사가 불일치로 표시한 93건을 개별 검토했다. 일치한 707건 전체에 별도 의미 검토를 하지는 않았다. 기존 실험 하나에는 여러 조건이 들어갈 수 있지만 신규 작업 번호 하나는 결과물 하나에 대응한다. 공개 표에는 스포츠 주제가 많고, 가상 업무 400개는 40가지 원자료를 공유한다. 이 자료로 일상 업무 전반의 실패율을 추정하기는 어렵다. [93개 개별 판정](../experiments/extension/adjudications.tsv) · [선정 방식과 원자료](../experiments/extension/README.md)

## 작업 찾아보기

| 업무 | 번호 |
|---|---|
| 다섯 분야의 기존 실험 | [1–200](../experiments/README.ko.md) |
| 표를 읽고 질문에 답하기 | [201–300](../experiments/extension/catalog/201-300.ko.md) · [301–400](../experiments/extension/catalog/301-400.ko.md) |
| 데이터가 바뀌어도 다시 실행할 보고서 만들기 | [401–500](../experiments/extension/catalog/401-500.ko.md) · [501–600](../experiments/extension/catalog/501-600.ko.md) |
| 주어진 업무 기록을 읽고 결과물 전달하기 | [601–700](../experiments/extension/catalog/601-700.ko.md) · [701–800](../experiments/extension/catalog/701-800.ko.md) · [801–900](../experiments/extension/catalog/801-900.ko.md) · [901–1000](../experiments/extension/catalog/901-1000.ko.md) |

저장소 루트에서 `python inspect_turn.py 474/pilot/01-desk/single`을 실행하면 방송국 작업에 전달한 요청과 실제 응답이 나온다. `python text_trials.py replay 474-high-plains-public-radio --batch pilot`은 제출한 보고서를 로컬에서 실행해 판정을 다시 계산한다.
