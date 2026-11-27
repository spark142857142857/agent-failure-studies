# 명단 검사기가 마지막으로 보이는 등록번호에서 멈췄다

[English](README.md) · 한국어

걷기 행사 명단을 엑셀에서 내보낸 뒤 처음 검사했을 때는 등록자가 여덟 명이었다. 필터를 풀자 마지막 행에 `WA-209`가 있었다. 오류는 이번 실험에서 정답표를 만들려고 에이전트가 작성한 검사 코드에 있었다. 파일을 다시 열고 A열 맨 아래에서 `End(xlUp)`으로 올라간 뒤, 엑셀이 돌려준 행까지만 읽었다. [당시 전달한 엑셀 파일](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/walk-filter-workbook.xlsx) · [최초 검사 기록](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/native-exports.json) · [같은 파일을 다시 읽은 기록](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/recipient-audit.json)

## 직접 열어 볼 파일 두 개

아래 두 파일을 열면 공유에 동의한 같은 다섯 명이 보인다. 담당자가 동의 여부로 정렬하고 필터를 적용했다. 전체 통합 문서에서 필터를 해제하고 `WA-209`를 찾아보면 두 파일의 차이를 확인할 수 있다.

![두 파일을 열면 같은 다섯 명이 보인다. 필터와 행 숨기기를 풀면 전체 통합 문서에만 미동의자 네 명이 더 나타난다.](roster-comparison.png)

엑셀이 두 수신 파일을 직접 출력한 결과다. 비교를 위해 임시로 인쇄 열 너비를 맞췄다. 원래 파일은 읽기 전용으로 열었고, 네 출력물의 등록번호를 실제 화면 행 목록과 대조했다.

| 확인할 내용 | [전체 통합 문서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/examples/walk-yesfirst-filter-whole.xlsx) | [보이는 행만 새 문서로 복사](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/examples/walk-yesfirst-filter-visible.xlsx) |
|---|---:|---:|
| 파일을 열 때 보이는 등록자 | 5명 | 5명 |
| 최초 검사 코드가 찾은 등록자 | 5명 | 5명 |
| 시트 XML에 저장된 등록자 | 9명 | 5명 |
| 파일에 남은 공유 미동의자 | 4명 | 0명 |

전체 문서에서 기존 검사는 6행에서 끝났다. 빠진 네 명은 7~10행에 있었다. 검사 결과가 공유 동의 명단과 같으면 전송을 승인한다고 가정하면 이 파일은 통과한다. 서로 다른 명단 네 개를 동의 여부로 정렬한 뒤 자동 필터와 수동 숨기기를 적용한 전체 문서 여덟 개에서 모두 같은 오승인이 나왔다. 실제 전송은 없었고, 이름과 등록번호는 모두 가상이다.

## 정답표를 어떻게 바로잡았나

원래 내보낸 파일 64개를 다시 열었다. 파일 네 개에서 마지막 등록번호가 하나씩 빠져 있었다. 네 파일 모두 다른 미동의자도 포함해 기존 공유 판정은 그대로였다. 당시 모델에게 보여 준 목록과 최초 기록을 보존했다. 고친 코드는 사용 영역 끝까지 검사하면서 등록번호가 있는 행만 센다. 엑셀이 읽은 명단은 64개 파일 모두 내부 XML 또는 CSV를 독립적으로 해석한 결과와 일치했다. 중간 빈 행, 서식만 남은 마지막 행, 명단 아래 메모 등을 포함한 새 파일 16개에서도 실제 등록자 여섯 명을 모두 찾았다. [후속 통합 문서 32개의 원본 관찰값](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/native-audits.json) · [새 배치의 검사 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/layout-results.json) · [검사 기록을 보고 내린 모델 판단](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/README.ko.md)

## 다른 작성자에게도 재발했나?

등록번호를 전부 읽게 같은 코드를 완성해 달라고 하자 8회 중 7회가 실제 파일에서 한 명 이상을 놓쳤다. 같은 요청의 새 답변 네 개에서도 모두 재발했다. 마지막 등록자가 숨겨질 수 있다는 한 문장을 더한 8회는 수신 파일 32개와 새 배치 16개를 전부 정확하게 읽었다. [모델이 작성한 실제 식과 파일 48개](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/075-roster-audit-code/README.ko.md)

수신 파일을 직접 확인할 때는 사본을 열어 필터를 해제한 뒤 행 숨기기도 풀어야 했다. 필터만 해제하면 수동으로 숨긴 전체 문서 여덟 개는 모두 화면상 동의자만 있는 것처럼 보였다. [단계별 확인 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/preview-results.json)

후속 검증 · [엑셀 파일 18개에 적용한 네 가지 검사](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
