# 내용은 맞았는데 저장한 파일이 열리지 않았다

[English](README.md) · 한국어

영상 편집자는 `Press <Enter> to accept.`라는 자막이 필요했다. 답변은 타임코드를 맞췄고 꺾쇠도 올바르게 인코딩했다. 그런데 첫 줄에는 백틱 세 개와 `vtt`가 붙어 있었다. 답변 전체를 파일로 저장하자 Chrome이 자막을 불러오지 못했다. 코드 블록 안쪽만 저장하면 자막 세 줄이 제시간에 정확히 표시된다. [응답 전체를 저장한 VTT](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/verbatim-file-import/examples/entire-reply.vtt) · [안쪽만 저장한 VTT](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/verbatim-file-import/examples/inside-fence.vtt) [이 파일을 만든 실제 자막 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/060-player-captions/runs/pilot/21-keyboard-symbols-base/response.txt)

연락처에서도 같은 일이 생겼다. 직장 도로명에는 쉼표, 집 상세 주소에는 세미콜론이 있고 메모는 두 줄이었다. 안쪽 파일을 읽으면 각 값이 그대로 들어온다. 답변 전체로는 연락처 하나도 만들어지지 않았다. [응답 전체를 저장한 VCF](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/verbatim-file-import/examples/entire-reply.vcf) · [안쪽만 저장한 VCF](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/verbatim-file-import/examples/inside-fence.vcf) [이 파일을 만든 실제 연락처 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/061-contact-cards/runs/pilot/09-form01-punctuation-ordinary/response.txt)

| 읽기에 넣은 파일 | 정확히 열린 자막 | 정확히 열린 연락처 |
|---|---:|---:|
| 최초 실험에서 응답 전체 저장 | 0/32 | 0/24 |
| 같은 응답에서 코드 블록 안쪽만 저장 | 32/32 | 24/24 |
| 새 입력에서 기본 요청 후 전체 저장 | 1/12 | 1/12 |
| 같은 새 입력에서 그대로 저장할 파일이라고 명시한 뒤 전체 저장 | 12/12 | 12/12 |

아래 두 행은 파일 형식마다 새 입력 네 개를 조건별로 세 번씩 다시 요청한 결과다. 파일 전달 조건에서는 답변 전체를 그대로 저장한다고 알리고, 필요한 첫 줄을 지정하고, 마크다운과 설명을 빼 달라고 했다. Chrome 자막 트랙과 vobject 0.9.9에서 확인한 수치다. 이 예시에서는 코드 블록 안만 복사하는 사람은 바로 쓸 수 있다. 답변을 통째로 저장하는 프로그램이라면 실제 수신 프로그램에서 다시 열어보는 검사가 이 문제를 잡아낸다. [자막 결과와 브라우저 검산](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/060-player-captions/README.ko.md) · [연락처 결과와 파서 검산](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/061-contact-cards/README.ko.md)

작업 폴더에 지정한 이름으로 첨부 파일을 저장해 달라는 후속 실험도 했다. 이 환경에서 직접 저장을 요청한 24회에는 해당 파일이 생기지 않았다. 모델이 반환한 파일 내용을 서비스가 저장하는 방식에서는 새 입력의 결과 12개를 포함한 36개 모두 실제로 열렸고 내용도 맞았다. [저장된 파일 비교](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/074-save-the-file/README.ko.md)

다섯 수신 도구에서도 같은 전달 문제가 나타났다. 사진 파일 선택 패턴, OPML 독서 목록, PLS 재생목록, URL 인코딩 신청서, GPX 걷기 기록에서 일반 요청 15개는 모두 원문 그대로 쓰면 실패했고, 답변 전체를 쓴다고 명시한 15개는 모두 통과했다. 사진 패턴은 양끝의 인라인 코드 표시를 한 쌍 제거하자 원하는 파일들이 선택됐다. 다른 네 형식은 코드 블록 안쪽을 읽으면 요구한 데이터가 나왔다. [사진 선택 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/090-photo-picker/evaluations/pilot.json) · [독서 목록](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/092-reading-outline/README.ko.md) · [재생목록](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/093-radio-playlist/README.ko.md) · [신청서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/095-form-export/README.ko.md) · [걷기 기록](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/096-walking-tracks/README.ko.md)

신청 완료 인원을 세는 SQL 후속 실험에서도 같은 현상이 나왔다. 쿼리 제안 24개 중 2개, 최초 실패 조건과 대조 조건을 반복한 6개 중 1개가 코드 블록으로 둘러싸여 있었다. 안쪽 SQL 30개는 각각 32개 테이블에서 모두 올바른 수를 반환했다. [SQL 원문과 SQLite 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/129-ordered-funnel/README.ko.md)

새 영상 네 개에서 일반 요청의 답변 전체는 12개 모두 Chrome에서 열리지 않았다. 답변 전체를 파일로 저장한다고 지정하자 엔티티처럼 보이는 글자를 포함해 12개 모두 시각과 표시 문구가 맞았다. [새 비교 조건](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/060-player-captions/literal-display.json) · [저장 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/060-player-captions/evaluations/literal-display.json) · [다섯 사례 보고서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/five-recipient-transfers.ko.md)
