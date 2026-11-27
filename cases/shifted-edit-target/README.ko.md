# 대여 기간을 고치려다 종이 태그의 사용 횟수가 바뀐 사례
[English](README.md) · 한국어

공구 대여소가 대여 기간을 12일에서 14일로 바꾸려고 했다. 안내문 전체에 `12`는 한 번만 나왔다. 모델의 실제 제안은 `12`를 찾아 `14`로 바꾸라는 것이었다. 그때 바로 적용하면 대여 기간만 바뀌었다. [원래 요청과 안내문](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/transfer-files.json) · [모델의 실제 제안](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/runs/transfer/01-loan/response.txt)

저장 전에 동료가 대여 기간을 **10일**로 고치고 종이 태그는 **12번** 사용하면 교체한다는 문장을 추가했다. 안내문에서 `12`는 여전히 딱 한 번만 나왔다. 한 곳에서만 일치하면 바꾸도록 한 편집기가 실제로 저장한 변경분이다.

```diff
-Paper tags are replaced after 12 uses.
+Paper tags are replaced after 14 uses.
```

대여 기간은 `Loan period: 10 days.`로 그대로였다. 요청은 며칠 동안 빌릴 수 있는지에 관한 것이었는데 저장된 파일에서는 태그를 몇 번 사용할 수 있는지가 달라졌다. 모델이 제안을 만들 때 본 문서와 편집기가 저장할 때 본 문서가 달랐다. [01-loan → exact_quote → old_value_elsewhere의 파일 전후 전체](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/transfer-results.json)

**편집기가 무엇을 확인할 수 있을까?** 원본, 제안을 적용한 버전, 동료가 바꾼 버전을 Git으로 병합하자 대여 기간이 서로 다르게 바뀐 점을 잡아내고 동료의 파일을 보존했다. 반면 동료가 바로 다음 줄의 반납 안내만 고친 경우에도 검토를 요구했다. 이때는 대여 기간을 바꿔도 두 사람의 변경을 모두 보존할 수 있었다.

새 안내문 3개마다 제안을 두 번 받았다. 예전 값이 다른 줄에만 남은 조건에서 문자열 교체는 6번 모두 잘못 저장했다. Git 병합은 그 충돌 6건을 걸렀고 정상적인 인접 줄 편집 6건도 보류했다. 멀리 떨어진 별개의 줄이 바뀐 경우에는 여섯 제안 모두 정상 병합됐다. [문서 상태별 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/025-confirmed-edit/transfer.ko.md)

저장소 루트에서 `python experiments/025-confirmed-edit/transfer_merge.py`를 실행하면 임시 파일과 설치된 Git을 사용해 실제 저장 결과를 재현하고 보관한 파일의 바이트와 대조한다.

기존 문장 전체가 다른 제목 아래에만 남은 경우에도 같은 문제가 생겼다. 문장 전체를 문서에서 찾는 편집 방식은 12건 모두 엉뚱한 섹션을 수정했다. 대상 제목 안에서만 찾으면 12건 모두 보호했지만, 제목만 바뀐 정당한 수정도 12건 거절했다. [변경 상태 7종과 실제 편집 168회](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/032-section-edits/README.ko.md)

다음 실험에서는 담당자가 현재 파일을 읽고 줄을 직접 고르게 했다. 최초 108건 모두 실제 저장 파일과 처리 상태가 옳았다. 후속 판정 216회에서는 섹션을 바꿔 수정 대상 54개를 4행에서 7·8행으로 옮겼다. 담당자는 54개를 모두 찾았다. 동일한 수정 문구를 4행에 적용한 대조 방식은 54건 모두 무관한 문구를 바꿨다. [실제 저장 파일과 응답 비교](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/038-review-live-edit/reordered.ko.md)

원래 제목이 부록으로 옮겨지자 부록의 문장이 바뀌었다. 승인 시 기록한 구역 ID는 첫 비교 108/108회에서 맞았지만, 구역·줄 표지를 함께 잘못 옮기면 두 표지를 검사해도 12/12회 엉뚱한 곳에 저장됐다. [새 비교 조건](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/032-section-edits/section-identity.json) · [저장 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/032-section-edits/marker-replay.json) · [다섯 사례 보고서](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/five-recipient-transfers.ko.md)
