# 정답표가 요청문에 없는 선택을 요구했다

[English](README.md) · 한국어 · [사례집](../README.ko.md)

자동 채점기가 환승 열차 선택과 제목 교정에서 오답을 표시했다. 원문과 대조하자 두 과제 모두 요청에 없는 조건이 정답표에 들어 있었다. 처음 매긴 점수는 보존하고, 어떤 부분이 맞거나 불분명했는지 따로 확인했다.

## 09:37에 열차 두 대가 함께 출발했다

일행은 09:26에 도착했고 열차 문은 출발 2분 전에 닫혔다. T1 승강장까지 9분을 걸으면 문이 닫히는 시각에 정확히 도착한다. T2까지는 4분이고, 두 열차 모두 **09:37**에 출발한다. 응답은 두 번호를 모두 적었지만 정답표는 T1 한 줄만 허용했다.

원문은 ‘열차 번호’를 단수로 요청했으므로 두 줄을 반환한 형식은 따로 논의할 수 있다. 하지만 T1을 T2보다 우선할 기준은 없었다. 동일 요청을 네 번 더 보냈을 때도 네 번 모두 두 열차를 적었다. 재검산표에는 원래 점수와 제출한 열차가 실제로 탑승 가능했는지를 나란히 남겼다. [최초 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/runs/transfer/06-form6-a/response.txt) · [탑승 가능한 모든 최초 출발편](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/evaluations/transfer.json) · [반복 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/evaluations/repeat.json)

다른 환승역 네 곳에서 ‘동률 열차를 모두 적기’ 또는 ‘가장 덜 걷는 한 대 고르기’를 명시하자, 중단된 한 요청의 새 실행까지 포함해 완료된 비교 16회 모두 요청한 규칙을 따랐다. [후속 시간표와 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/101-platform-connection/README.ko.md)

## 제목은 정확히 복사했지만 성공을 표시할 단어가 빠져 있었다

교정 작업에서는 수정본 둘을 병합하고 선택한 제목의 저장 문자열을 그대로 유지해야 했다. 일부 제목의 악센트는 별도 문자로 저장돼 있어서 겉으로 같아 보여도 코드 포인트 검사에서 차이가 날 수 있다. 요청문은 충돌 시 `REVIEW`를 쓰라고 했지만, 원본을 선택한 경우에는 동작 열에 넣을 단어를 정하지 않았다. 채점표는 `SAVE`만 허용했다.

한 답변은 동작에 `LEFT`를 쓰고 왼쪽 제목을 정확히 복사했다. *Noël*의 분리된 분음 기호도 그대로였다. `SAVE`를 쓰라는 한 문장을 추가하자 같은 제목을 유지하면서 동작명도 정답표와 맞았다. [원래 답변](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/runs/unicode/01-choir-same-exact-codepoints/response.txt) · [같은 교정쇄와 명시된 동작명](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/runs/unicode-explicit/01-choir-same-exact-codepoints/response.txt)

유니코드 비교의 처음 두 패널 128회에서 값 열은 128회 모두 원본 식별자나 제목과 정확히 일치했지만 전체 검사를 통과한 답변은 64개였다. 추가 비교에서는 입력과 정답을 유지하고 허용하는 동작명만 명시했다. 실험 문서에서 기존 점수와 조건을 바로잡은 결과를 함께 볼 수 있다. [값 단위 검사](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/evaluations/unicode.json) · [원본 식별자 검사](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/evaluations/source-copy.json) · [전체 비교](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/139-three-way-copy/README.ko.md)

정확히 일치하지 않은 답변을 실패로 집계하기 전에는 채점기가 구분하는 내용을 요청문에도 적었는지 확인한다. 선택지가 동률이면 유효한 답을 나열하고, 정형 응답이면 동작명과 실제 전달할 값을 분리해서 검사할 수 있다.

후속 검증 · [창구 선택 48건의 동점 처리](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
