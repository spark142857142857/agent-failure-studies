# 승인이 도착하기 전에 동료가 문서를 다시 저장했다면?

[English](README.md) · 한국어

원래 문서에서는 교정을 뒤에서 처리하면 해결됐다. 이번에는 문서·승인 조합별 실제 정순 답변 8개를 재사용하고, 적용 직전 문서 상태만 바꾼다. 같은 답의 여러 적용 결과는 모델 실행 횟수에 더하지 않는다.

원본, 교정과 관계없는 확정 안내가 도입부에 추가된 문서, 검토받지 않은 새 교정이 앞에 생긴 문서, 교정 개수는 같지만 첫 제안 문구가 바뀐 문서를 준비한다. 이 데스크의 발송 규정상 앞의 두 상태는 반영해도 된다. 새로운 확정 안내는 남겨야 한다. 뒤의 두 상태는 추가 승인이 필요해 받은 파일 그대로 보류한다. 이 규정은 실행 전에 고정한다.

모든 문서에서 원래 번호를 뒤에서 적용하는 방식, 파일 해시가 달라지면 보류하는 방식, 검토했던 교정 전체의 항목·원문·종류·제안 문구가 유지됐는지 확인하는 방식을 비교한다. 동일한 문서와 승인 조합에서 같은 작업을 선택하면 실제 Word 저장 결과 하나를 공유한다. 승인 없는 저장, 불필요한 보류, 남은 교정·메모와 최종 문장을 확인한다. 실제 공동 편집 서버에서 동시에 작업한 실험은 아니다.

## 같은 ‘승인’이 반대 뜻의 문장을 발송했다

씨앗 수령 안내문의 원래 승인 대상은 ‘수령증을 휴대전화 사진으로 보여 줘도 된다’였다. 이를 적용하기 전에 첫 교정 제안을 ‘종이 수령증 원본만 받는다’로 바꾸자 교정 개수와 순번이 그대로였다. 같은 번호에 같은 승인을 적용한 결과, 검토 표시가 하나도 없는 문서에 반대 뜻의 규칙이 남았다. 첫 교정을 승인하도록 했던 4건에서 모두 새 문장이 들어갔다. 거절해야 했던 나머지 4건은 우연히 본문이 원래 기대와 같았지만, 이때도 검토받지 않은 제안에 결정을 적용했다.

| 받은 문서 상태 | 항상 뒤에서 적용 | 전체 파일 해시 확인 | 검토한 교정 내용 전체 대조 |
|---|---|---|---|
| 원본 | 정상 처리 8 | 정상 처리 8 | 정상 처리 8 |
| 관계없는 확정 안내 추가 | 정상 처리 8 | 불필요한 보류 8 | 정상 처리 8 |
| 맨 앞에 새 교정 추가 | 승인 없이 처리 8, 본문 오류와 교정이 남음 | 정상 보류 8 | 정상 보류 8 |
| 첫 제안의 문구 교체 | 승인 없이 처리 8, 그중 4개는 본문도 틀림 | 정상 보류 8 | 정상 보류 8 |

문서 상태·승인 조합 32개에 대한 정책 판정 96개다. 같은 입력과 작업은 결과를 공유해 실제 Word 저장은 32회 했다. 보류본은 받은 파일과 바이트 및 검토 상태가 같은지 확인했다. 여기서 대조한 범위는 문서 본문의 네 상태와 승인 조합 8개다. [저장본·보류본별 판정과 해시](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/late-edits.json) · [검증 코드](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/late_edits.py)

씨앗 수령 안내문의 두 Word 파일을 열고 Booking 문단을 비교할 수 있다. 같은 승인표를 적용했지만 한쪽은 휴대전화 사진을 허용하고 다른 쪽은 종이 원본만 받는다. 둘 다 한 페이지이며 남은 교정과 메모는 0개다. 배포본에서는 문서 속성만 익명화했다. [검토한 문구로 저장한 파일](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/example/release-original.docx) · [교체된 문구로 저장한 파일](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/example/release-replacement.docx) · [실제 승인표](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/runs/pilot/13-seeds-first-top/response.txt)

이 실험 폴더에서 `python late_edits.py check-inputs`를 실행하면 원본 안내문 4개로 받은 문서 16개를 다시 만들고 원래 입력과 바이트 및 교정 내용을 대조한다. Python과 `lxml`이 필요하다. Windows 데스크톱 Word로 승인표까지 다시 적용하는 PowerShell 명령도 제공한다. 재실행 결과는 새 임시 폴더에 저장하며 기존 기록과 96개 판정을 비교한다. [재현 명령](README.md#replay-the-changed-drafts)

같은 Word 빌드의 새 임시 폴더에서 재현했다. 새로 만든 입력 16개의 해시가 일치했고, 다시 저장한 문서 32개에서 불필요한 보류와 승인 없는 처리를 포함한 판정 96개가 원래 기록과 같았다. 이 재현에도 기존 승인표 8개를 사용했다.

후속 실험에서는 배포 여부를 모델 담당자에게 맡겼다. 파일은 달라졌지만 교정 개수가 그대로이고 옛 문구를 볼 수 없던 16회 모두 검토 당시 파일을 요청했다. 옛 교정 목록까지 주자 서문만 추가한 문서와 승인 대상이 바뀐 문서를 구별했다. [배포 판단과 실제 Word 저장](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/desk.ko.md)

후속 검증 · [Word 초안 21개](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
