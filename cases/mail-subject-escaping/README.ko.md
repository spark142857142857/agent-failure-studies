# 같은 제목으로 보인 메일 두 개 중 하나는 원문과 달랐다

[English](README.md) · 한국어 · [사례집](../README.ko.md)

창구가 요청한 메일 제목은 `Mañana & Noël`이었다. 답변의 코드 블록 안에 들어 있던 메일을 읽으면 제목이 `Mañana &amp; Noël`로 표시됐다. 코드 블록을 벗겨도 제목 오류가 남았다. 같은 요청으로 새 대화에서 4회 반복했을 때는 네 번 모두 제목이 맞았다. [최초 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/runs/pilot/05-market-ordinary/response.txt) · [동일 요청 반복](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/repeat.json)

## 실제 파일 세 개 비교

다른 제목에서도 같은 문제가 나타났다. 아래 첫 두 파일은 코드 블록 없이 독립 메일로 전달됐다. 파이썬 메일 판독기와 Git의 `mailinfo`가 각각 표시한 제목을 발신자가 요청한 원문과 대조했다.

| 파일 | 요청한 제목 | 디코딩한 제목 |
|---|---|---|
| [앰퍼샌드를 요청한 직접 작성본](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/ampersand.eml) | `Café & Noël` | `Café &amp; Noël` |
| [엔티티 문자열을 요청한 직접 작성본](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/literal-entity.eml) | `Café &amp; Noël` | `Café &amp; Noël` |
| [모델이 준 필드로 조립한 메일](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/composed.eml) | `Café & Noël` | `Café & Noël` |

모든 `&amp;`를 `&`로 바꾸면 첫 번째 제목은 고쳐지고 두 번째 제목은 훼손된다. 발송 전에 디코딩한 제목을 원문과 대조하면 두 경우를 구별할 수 있다. 세 파일 모두 본문은 같은 한 줄이다. [세 파일에 사용한 실제 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/sources.json) · [MIME 제목 인코딩 명세](https://www.rfc-editor.org/rfc/rfc2047#section-4.2)

## 어디까지 재현됐나

첫 후속 비교에서 `Café & Noël`을 요청한 두 답변에 엔티티 문자열이 붙었다. 디코딩한 제목을 확인하라는 지시를 추가한 쪽도 마찬가지였다. 또 다른 제목 하나에는 공백이 하나 더 들어갔다. 나머지 21/24개 메일은 수신 측 검사를 통과했다. [디코딩 결과 전체](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/transfer.json)

새 제목 12개에서는 직접 작성과 모델이 준 JSON 필드로 메일을 조립하는 방식이 각각 12/12개를 통과했다. 이전에 틀린 제목을 포함해 원문 네 개를 따로 골라 반복하자 직접 작성은 15/16개, 조립 방식은 16/16개를 통과했다. 두 비교의 입력과 판독 결과를 각각 남겼다. [새 제목 비교](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/delivery.json) · [선별한 제목 반복](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/confirmation.json)

저장소 루트에서 `python cases/mail-subject-escaping/verify_examples.py`를 실행하면 원본 답변과 파일의 바이트를 대조하고 두 판독기로 메일 세 개를 다시 읽는다.
