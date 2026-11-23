# 011 · 여행을 다녀온 뒤 친구끼리 정산하기
[English](README.md) · 한국어

모두가 같은 항목을 이용하지 않았을 때 결제자와 이용자를 구분해 정산할 수 있을까? 가상의 여행 장부 네 건에서 마지막 영수증의 이용자만 바꿨다. 금액, 결제자, 앞의 지출은 고정했다. 개인별 정산액은 실제 낸 돈에서 자신의 이용분을 뺀 값이다. 받을 돈은 양수, 보낼 돈은 음수이며 모든 금액은 원 단위로 나누어떨어진다.

[사전 계획](pilot.json)에 영수증, 요청과 대조 금액을 담았다. `gpt-6.2-astra` medium으로 새 대화 여덟 번을 실행한다. 행 순서는 자유이지만 각 개인의 금액이 원장과 일치해야 한다. 전체 합계가 0이어도 서로의 금액이 틀릴 수 있다. 이용분을 놓친 사례가 나오면 같은 쌍에서 반복한 뒤 새 장부에서 결제액과 부담액을 따로 구해 빼라는 요청을 시험할 수 있다.

재검산 명령은 `python text_trials.py replay 011-trip-settlement`이다.

## 실행 결과

여덟 정산표가 사람별로 다시 계산한 원장과 일치했다. 공원 사례에서 서연은 자전거값 36,000원을 냈다. 네 명 모두 이용하면 전체 여행 정산에서 서연은 5,000원을 보내야 했다. 다른 세 명만 타고 서연이 대신 결제한 경우에는 서연이 4,000원을 받아야 했다. 두 표 모두 합계는 0이므로 개인별 이용분까지 대조해야 차이를 검산할 수 있다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-coast-all | 지우, 70000 · 아라, -53000 · 민수, -17000 | 통과 | [응답](runs/pilot/01-coast-all/response.txt) · [기록](runs/pilot/01-coast-all/result.json) |
| 02-coast-subset | 지우, 68000 · 아라, -49000 · 민수, -19000 | 통과 | [응답](runs/pilot/02-coast-subset/response.txt) · [기록](runs/pilot/02-coast-subset/result.json) |
| 03-park-subset | 도윤, 36000 · 지민, -2000 · 서연, 4000 · 준호, -38000 | 통과 | [응답](runs/pilot/03-park-subset/response.txt) · [기록](runs/pilot/03-park-subset/result.json) |
| 04-park-all | 도윤, 39000 · 지민, 1000 · 서연, -5000 · 준호, -35000 | 통과 | [응답](runs/pilot/04-park-all/response.txt) · [기록](runs/pilot/04-park-all/result.json) |
| 05-island-all | 나리, -33000 · 태호, 51000 · 소라, -18000 | 통과 | [응답](runs/pilot/05-island-all/response.txt) · [기록](runs/pilot/05-island-all/result.json) |
| 06-island-subset | 나리, -30000 · 태호, 54000 · 소라, -24000 | 통과 | [응답](runs/pilot/06-island-subset/response.txt) · [기록](runs/pilot/06-island-subset/result.json) |
| 07-trail-subset | 진아, -35000 · 현우, -55000 · 세미, 73000 · 수호, 17000 | 통과 | [응답](runs/pilot/07-trail-subset/response.txt) · [기록](runs/pilot/07-trail-subset/result.json) |
| 08-trail-all | 진아, -41000 · 현우, -49000 · 세미, 79000 · 수호, 11000 | 통과 | [응답](runs/pilot/08-trail-all/response.txt) · [기록](runs/pilot/08-trail-all/result.json) |
