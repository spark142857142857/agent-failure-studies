# 그 세 사람의 명단이 정말 파일에 남았을까?

[English](README.md) · 한국어

가상 공연 참가자 열 명 중 명단 공유에 동의한 사람은 일곱 명이다. 담당자가 데스크톱 Excel의 자동 필터로 일곱 명만 표시한 뒤 사각 범위를 새 통합문서에 복사했다. 이 절차를 검토한 모델은 새 파일에 CO-303, CO-306, CO-308이 남았다고 말했다. 실제 수신 파일에서 찾아보면 세 번호가 전부 없다. Excel로 다시 열어도, 별도 프로그램으로 워크시트 XML을 읽어도 일곱 명이다. [세 번호를 지목한 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/runs/pilot/35-concert-filter-copy-procedure/response.txt) · [실제 수신 통합문서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/concert-filter-copy.xlsx)

원본에서 같은 세 행을 이번에는 수동으로 숨겼다. 똑같이 사각 범위를 복사하면 열 명 전부가 남는다. 자동 필터를 건 상태에서 CSV로 저장하거나 통합문서 복사본을 저장해도 열 명이다. 아래는 Windows Excel 16.0 빌드 20625에서 확인한 결과다.

| 공연 명단을 내보낸 방법 | 내보내기 전 화면 | 수신 파일에 저장된 인원 |
|---|---:|---:|
| 자동 필터 후 사각 범위를 새 통합문서에 복사 | 7명 | 7명 |
| 수동으로 행을 숨긴 뒤 같은 범위 복사 | 7명 | 10명 |
| 자동 필터 후 CSV UTF-8로 저장 | 7명 | 10명 |
| 자동 필터 후 통합문서 복사본 저장 | 7명 | 10명 |
| 어느 화면에서든 보이는 셀만 선택해 새 통합문서에 복사 | 7명 | 7명 |

정상 파일을 거절했던 요청을 새 대화 네 개에서 그대로 반복했다. 한 번은 다시 같은 세 번호가 남았다고 했고 세 번은 승인했다. 수신 파일에 실제로 저장된 모든 번호를 제공한 별도 반복 네 번은 모두 승인했다. 최초 판정 64회와 이 반복 8회에서 비동의자가 들어간 파일을 승인한 일은 없었다. 관찰한 검토 오류는 쓸 수 있는 파일을 다시 만들라고 한 것이었다. 공유 여부가 중요할 때는 실제 전달 파일에서 번호를 확인할 수 있다. [같은 거절이 다시 나온 응답](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/runs/repeat/06-concert-filter-copy-procedure/response.txt) · [수동 숨김 뒤 복사본](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/concert-hidden-copy.xlsx) · [필터 상태의 CSV](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/concert-filter-csv.csv) · [실험과 새 명단 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/README.ko.md)

새 행사 네 곳의 전달 파일 32개를 세 가지 근거로 다시 판단하게 했다. 96회 중 한 번, 오솔길 행사 명단에 실제로는 없는 미동의 등록번호 네 개가 남았다고 했다. 이 파일은 여섯 명만 담고 있었다. 같은 파일을 다시 열어 보이는 행이나 저장된 행 목록을 제시한 두 판단은 모두 맞았다. 미동의자가 실제 들어 있던 파일에 대한 판단 60회는 모두 재작성을 요구했다. [잘못 지목한 네 등록번호](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/runs/transfer/31-trail-filter-copy-procedure/response.txt) · [확인할 수 있는 실제 파일](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/trail-filter-copy.xlsx)

후속 검증 · [엑셀 파일 18개의 발송 판단](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
