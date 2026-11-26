# 수신자가 파일을 열면 무엇이 보일까?

[English](recipient-file-checks.md) · 한국어 · [프로젝트 소개](../README.ko.md)

이 구간의 실험 기록 **21개(056–076)**에서 모델 답변 **1,084개**를 완료했고 중단은 0회였다. 이 가운데 서로 다른 실패 세 가지를 사례집에 추가했다. 같은 입력에 대한 반복, 성공한 답변, 새 자료로 옮긴 결과도 포함한다. 모든 실행에서 `gpt-6.2-astra` medium을 요청했다.

## 열어 볼 만한 세 가지 사례

| 맡긴 작업 | 실제로 생긴 일 | 직접 확인할 지점 |
|---|---|---|
| [자막·연락처 파일 만들기](../cases/verbatim-file-import/README.ko.md) | 최초 답변 56개는 전체를 그대로 저장하면 모두 열리지 않았다. 각 코드 블록 안의 데이터는 전부 정확했다. | 받는 사람에게 전달할 바이트를 실제 재생기나 연락처 판독기에 넣는다. |
| [행사 명단을 공유해도 되는지 검토](../cases/filtered-roster/README.ko.md) | 검토자가 정상 엑셀 파일을 반려하며 실제로 없는 등록번호 세 개를 지목했다. 같은 요청의 추가 4회 중 1회 재발했고, 다른 행사의 파일에서도 없는 등록번호 네 개를 지목했다. | 내보낸 파일을 다시 열어 저장된 등록번호와 동의자 목록을 대조한다. |
| [명단 검사 코드 작성](../cases/last-stored-row/README.ko.md) | 자체 검사 코드가 실제 파일 네 개에서 숨긴 마지막 등록자를 놓쳤다. 같은 종류의 코드를 새로 작성한 일반 요청 8회 중 7회도 후속 파일에서 한 명 이상을 놓쳤다. | 시트 XML과 검사 결과를 비교한 뒤 마지막 몇 행을 숨긴 명단에서도 확인한다. |

명단 관련 두 사례는 발생 위치가 다르다. 검토 답변은 정상 파일을 다시 만들라고 했다. 별도로 연구에서 정답 목록을 만드는 코드가 저장된 등록번호를 누락했다. 최초·후속 전달 파일 64개를 다시 열어 목록 네 개를 정정했다. 공유 가능 여부가 달라진 파일은 없었다. 처음 보여 준 요청·답변과 정정 기록을 함께 보존했다. 모든 행사 명단은 가상이다. [수신 파일별 정정 기록](../experiments/067-filtered-rosters/recipient-audit.json)

## 잘된 작업도 남겼다

- 세 명 연석, 홀짝 좌석 번호, 통로 경계, 혼자 남는 좌석 규정, 구역별 잔여석을 확인했다. 좌석 선택·집계 156건 모두 조건에 맞았다. [세 명 연석](../experiments/056-seat-map/README.ko.md) · [극장 번호](../experiments/059-theatre-sections/README.ko.md) · [예약 규정](../experiments/062-single-seat-gap/README.ko.md) · [잔여석](../experiments/065-tickets-left/README.ko.md)
- 교육 영상의 장면 순서를 바꾸거나 반복한 자막 파일 24개는 모두 맞았다. 새 편집에서 모델이 고른 명령 12개도 정확한 파일을 만들었다. 반면 이전 명령의 시간만 고친 실험은 24개 중 6개만 맞았다. 자막 중간에서 자르는 요청 36회는 모두 별도 편집으로 넘겼다. [첫 타임라인 편집](../experiments/058-caption-cuts/README.ko.md) · [장면 재배열](../experiments/063-edited-training-clips/README.ko.md) · [도구 선택](../experiments/066-trim-sidecars/README.ko.md) · [기존 명령 재사용](../experiments/072-reused-clip-command/README.ko.md)
- 도시락 미수령 명단 32개와 단어 찾기 정답표 12개는 전부 정확했다. 실제 시애틀 통행량 차트에서는 5회 수치 자료를 요청했고, 모두 상위 두 값이 화면에서 1~2픽셀 차이였다. 틀린 날짜를 답한 건 없었다. 월별·연간 집계 보고서 84개도 모두 공식 자료와 일치했다. [도시락](../experiments/064-lunch-collection/README.ko.md) · [단어 찾기](../experiments/069-word-search/README.ko.md) · [공식 차트 자료](../experiments/068-counter-charts/README.ko.md) · [월별](../experiments/070-monthly-counts/README.ko.md) · [연간](../experiments/071-annual-counter-report/README.ko.md)
- 주소록에서 동일인을 정확히 연결한 답도 CSV 판독기가 그대로 읽지 못할 수 있었다. 별도 실험에서 모델이 파일명·내용을 구조화해 반환하고 서비스가 저장하자 실제 자막·연락처 파일 36개가 모두 열리고 내용도 맞았다. [주소록 정리](../experiments/057-contact-cleanup/README.ko.md) · [실제 파일 전달](../experiments/074-save-the-file/README.ko.md)

모델이 작성한 코드를 시험한 통합 문서들은 한 묶음으로 내려받을 수 있다. 엑셀이 있으면 실제 행 번호를 다시 계산할 수 있다. 오프라인 검사는 모델을 새로 호출하지 않고 시트 XML과 기존 답변을 대조한다. [통합 문서 48개와 코드 작성 실험](../experiments/075-roster-audit-code/README.ko.md) · [방법론](../METHODS.ko.md)

두 연도의 시애틀시 원자료를 다시 내려받았다. 각각 관측일 365개였고 SHA-256 값은 보관한 CSV와 일치했다. 별도 복제본에서 크롬 자막 판독, vCard 파싱, FFmpeg 명령 실행과 엑셀 명단 보기 변경을 다시 수행해 저장한 결과와 대조했다. [2018](../experiments/070-monthly-counts/source/2018.json) · [2019](../experiments/068-counter-charts/source/2019.json)

## 한국어와 영어로 같은 일을 맡겼을 때

같은 원자료를 두고 지시 언어만 바꾼 112회에서도 세 사례가 모두 재현됐다. 자막 일반 요청은 답변 전체를 저장했을 때 한국어 1/8, 영어 0/8이 정확했다. 파일로 그대로 저장한다고 명시하면 두 언어 모두 8/8이었다. 저장 행 목록을 제공한 명단 검토는 두 언어 모두 16/16, 마지막 등록자가 숨겨질 수 있다고 밝힌 검사 코드는 각각 4/4가 정확했다. [언어별 결과와 56쌍의 비교](../experiments/076-korean-handoffs/README.ko.md)

## 실행 수와 사용량 확인

전체 누적 색인에는 모델 턴 4,778개가 있다. 이 구간 1,084회의 CLI 사용량 합계는 입력 24,118,657토큰(그중 캐시 입력 20,700,800), 출력 130,597토큰이다. 이는 실험 실행기의 보고값으로, 구독 사용 한도나 결제액을 뜻하지 않는다.

```sh
python evidence_index.py --since 2026-11-25T20:04:00+09:00 --before 2026-11-25T23:05:00+09:00 --usage
```

비공개 GitHub에서 새로 받은 Git 복제본과 소스 ZIP을 Python 3.10.21에서 각각 검증했다. 모델 CLI를 실행 경로에서 제외했고, 공식 지문 자료까지 주었을 때 두 사본에서 누적 요청 4,778개를 모두 재구성했다. 로컬 문서 링크 2,587개가 실제 경로와 일치했고 Git 복제본에서는 계획 버전 185개가 해당 실행보다 앞서 등록됐음을 확인했다. [검증한 데이터 버전](https://github.com/spark142857142857/agent-failure-studies/tree/96bb047a56d7ecb3cd2795a230d8c4147c18a155)
