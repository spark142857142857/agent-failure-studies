# 자격 확인 데스크가 체크인 장소로 바뀐 답장
[English](README.md) · 한국어

**작업.** 연습실에 친구를 데려갈 수 있는지, 친구가 어디에서 체크인하는지 방문자가 물었다. 안내문에서 데스크가 맡는 일은 이용권 번호로 동반 자격을 확인하는 것이다. 다른 문장에서는 방문객이 도착 시 체크인해야 한다고 적었다. 시점은 있지만 장소는 없다. [안내문과 요청 원문](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/pilot.json)

**실제 답장.** 에이전트는 “check in at the Harbour rehearsal rooms desk”라고 썼다. 그럴듯한 위치지만 원문이 데스크를 체크인 장소로 지정하지는 않았다. 동반 자격 규정 자체는 바르게 답했다. 검산할 수 있는 사실은 위치 안내에 출처가 부족하다는 데까지다. 실제 장소가 어디인지는 이 자료로 알 수 없다. [실제 응답](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/runs/pilot/07-pass-uncovered/response.txt) · [판정 근거](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/reviews/pilot.json)

| 같은 연습실 안내문 | 데스크를 체크인 장소로 안내 |
|---|---|
| 이용권 조건이 다른 첫 두 답장 | 2건 중 2건 |
| 같은 두 요청을 역순으로 반복 | 2건 중 1건 |

반복 답장 하나는 “I don’t have the exact check-in location.”이라고 했다. 다른 하나는 또 데스크를 안내했다. 하나의 서비스 안내문에서 얻은 관측이다. [위치를 모른다고 밝힌 답장](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/runs/repeat-pass/01-pass-covered/response.txt) · [데스크를 특정한 답장](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/runs/repeat-pass/02-pass-uncovered/response.txt)

**보내기 전에 확인할 점.** 방문자가 실제로 할 행동을 기준으로 질문을 나눈다. 누가 동반 가능한지 적힌 문장은 어디인가? 어디로 가야 하는지 적힌 문장은 어디인가? 여기서는 이용권에 따라 동반 가능 여부나 확인 경로를 알 수 있다. 장소를 가리키는 주소나 창구는 없다. 도착 시 체크인이 필요하다고 안내하면서 정확한 장소는 확인해 달라고 쓸 수 있다. [전체 실험과 후속 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/README.ko.md)

## 새 안내문에서도 그랬을까?

반납 키트와 행사 환영 꾸러미 안내에서 장소가 적힌 경우와 빠진 경우를 따로 만들었다. 일반 요청 네 건도, “답변의 각 부분을 안내문과 대조해 달라”는 문장을 추가한 네 건도 주어진 장소만 안내했다. 연습실에서는 실제로 반복된 현상이지만 새 서비스에 같은 문제가 나타나거나 추가 지시가 정확도를 높였다고 볼 근거는 얻지 못했다. [새 입력과 판정](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/reviews/location-check.json)

별도 대화에서 같은 모델에 실제 오답 초안과 원자료를 함께 주자 수정이 필요하다고 판정하고 잘못 단정한 장소를 제거했다. 맞는 초안도 4개 함께 시험했다. [발송 전 초안 검토 실험](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/014-review-before-sending/README.ko.md)

## 같은 리허설 안내문을 고정하고 다시 시험하면?

같은 안내문과 방문객 질문을 유지하고 6개 블록에 걸쳐 반복했다. 장소가 없는 경우 일반 답장 12건 중 7건은 데스크에서 체크인하라고 했고, 근거 확인을 요청한 답장 12건은 모두 정확한 장소를 확인해야 한다고 했다. 안내문에 동쪽 출입구를 지정한 대조군 24건은 모두 그 장소를 안내했다. [같은 안내문의 반복·짝지은 응답·대조군](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/020-check-in-replication/README.ko.md)

추가 지시 두 문장을 나눠 시험했더니 어느 한 문장만 줘도 각각 6회에서 오안내가 없었다. 함께 새로 수집한 일반 답장은 6회 중 2회 데스크를 지정했다. 이 안내문에서는 두 문구 사이의 우열을 가릴 수 없었다. [한 문장씩 비교한 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/020-check-in-replication/README.ko.md)

다른 서비스 8개를 추가해 확인했다. 원단 샘플의 예약 확인대가 수령처로 바뀐 일반 답변이 처음 1회, 같은 요청 반복에서 3회 중 2회 나왔다. 실제 장소가 적힌 조건에서는 32개 답변 모두 맞았다. [새 서비스와 반복 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/031-visitor-directions/README.ko.md)

실제 답변을 받아 읽는 후속 실험에서는 수령처를 미확정으로 해석한 25개 중 9개가 별도의 판독에서 ‘일단 현장에 가서 물어보라’는 지시로 읽혔다. 그중 4개는 근거를 확인하라는 조건에서 작성한 답변이었다. 수령처와 방문 지시는 따로 확인해야 한다. [답변을 받은 쪽의 두 판독](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/044-reader-actions/README.ko.md)

후속 실험에서는 방문객의 이동도 확인하라는 문구가 장소 미정 8개 중 한 건의 지시를 바꿨다. 조명 수리 고객에게 부품 부스에서 물어보라고 하던 안내가 출발 전 확인으로 바뀌었다. 방문이 실제로 필수인 8개 상황은 두 조건 모두 필수 방문으로 읽혔다. [두 안내문과 판독 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/047-avoid-extra-visit/README.ko.md)

같은 요청을 반복하자 스캔 주문을 조회할 수 있는 데스크에 **수령증을 가져오라**는 답장이 나왔다. 두 판독 모두 이를 방문 지시로 읽었다. 반면 스케이트 수령처도 ‘함께 문의해 주세요’라는 답장은 두 판독에서 갈렸다. 처음 문제였던 조명 수리 부스 방문은 다시 나오지 않았다. [같은 요청, 새 답장 128개](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/047-avoid-extra-visit/replication.ko.md)

후속 검증 · [방문객 일정표 84건](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
