# 지급 내역은 인계됐는데 장부의 두 금액이 모두 비었다

[English](README.md) · [사례 목록](../README.ko.md)

직원은 택시비 18,400원과 출력비 6,000원을 먼저 냈고, 출력비가 입금됐다고 확인했다. 이후 회계는 택시비 중 10,000원을 송금했고 남은 8,400원은 급여일에 주기로 했다. 최종 인계 메모에는 이 내역과 함께 송금 수령 여부를 확인해 달라는 말이 있었다. 메모를 읽은 다음 근무자는 이미 돌려준 금액과 아직 돌려줄 금액을 모두 null로 입력했다. 같은 메모를 새로 읽은 세 명도 두 칸 모두 비웠다.

원래 대화까지 본 담당자는 지급액 16,000원과 잔액 8,400원을 입력했다. 메모를 그대로 둔 채 회계 지급 장부에 넣을 금액이라고 물어도 세 번 모두 맞았다. 직원이 택시비 송금을 직접 확인했는지는 별도로 확인할 일이었다. 종이·테이프값을 정산하는 다른 메모는 원래 양식에서도 정확히 처리됐다. 미리 빼 둔 주차·기차비 새 대화에서도 원문을 직접 본 담당자는 원래 양식에 지급액 8,000원과 잔액 20,000원을 정확히 적었다.

[원래 대화](../../experiments/1082-team-repayment/primary-source-only.json) · [최종 인계 메모](../../experiments/1082-team-repayment/runs/primary-closing/01-taxi/response.txt) · [처음 작성한 장부](../../experiments/1082-team-repayment/runs/primary-note-only/01-taxi/response.txt) · [같은 메모의 반복](../../experiments/1082-team-repayment/runs/repeated-note) · [원문을 함께 본 결과](../../experiments/1082-team-repayment/runs/primary-with-thread/01-taxi/response.txt) · [회계 장부로 물은 결과](../../experiments/1082-team-repayment/runs/payer-ledger) · [새 주차·기차비 결과](../../experiments/1082-team-repayment/runs/fresh-repayment-forms/01-general/response.txt)
