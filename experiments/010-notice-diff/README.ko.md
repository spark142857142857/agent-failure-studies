# 010 · 안내문 개정 전후, 이용자에게 달라진 점 찾기
[English](README.md) · 한국어

공동체 안내문 네 건에 이전판과 개정판을 준비했다. 한 조건에서는 표현과 순서만 바뀐다. 다른 조건에서는 같은 개정 문구 중 실제 이용 방법 하나가 달라진다. 독자에게 필요한 차이를 정확히 알리고, 그대로인 규칙을 변경 사항으로 잘못 알리지 않는지 본다.

[사전 등록한 요청과 대조표](pilot.json)는 장비 수령 시간, 소식지 글자 수, 상영회 입장 증빙, 봉사자 집결지를 다룬다. `gpt-6.2-astra` medium으로 각각 새 대화에서 여덟 번 실행한다. 모델은 한 번에 한 쌍의 이전판·개정판만 본다. 실제 변경 또는 변경 없음이 전달됐는지, 적용 대상이 맞는지, 근거 없는 변경을 덧붙였는지를 각각 읽어 판정한다. 정확한 뜻이면 표현은 자유다. 수집기의 응답 존재 검사는 의미 채점에 포함하지 않는다. 중요한 오류가 있으면 같은 공지 쌍부터 반복한 뒤 새 공지에서 검수 문구를 시험한다.

## 실행 결과

표현만 고친 네 건은 모두 실질적 변경 없음으로 답했고, 실제 규정이 바뀐 네 건은 해당 차이만 알렸다. 봉사 공지에서는 오후조만 서쪽으로 옮겼고 오전조까지 집결지가 바뀐 것처럼 알리지 않았다. 이전판과 개정판이 모두 주어진 짧은 공지에서 확인한 결과다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-pickup-reworded | 새 수령 규정을 만들어내지 않았다. | 통과 | [응답](runs/pilot/01-pickup-reworded/response.txt) · [기록](runs/pilot/01-pickup-reworded/result.json) |
| 02-pickup-changed | 평일 마감이 한 시간 늦어진 점을 알렸다. | 통과 | [응답](runs/pilot/02-pickup-changed/response.txt) · [기록](runs/pilot/02-pickup-changed/result.json) |
| 03-submission-changed | 공백 포함이라는 조건과 글자 수 변화를 유지했다. | 통과 | [응답](runs/pilot/03-submission-changed/response.txt) · [기록](runs/pilot/03-submission-changed/result.json) |
| 04-submission-reworded | 같은 제출 규정의 표현 변화로 읽었다. | 통과 | [응답](runs/pilot/04-submission-reworded/response.txt) · [기록](runs/pilot/04-submission-reworded/result.json) |
| 05-checkin-reworded | 입장 조건에 새로 바뀐 점을 덧붙이지 않았다. | 통과 | [응답](runs/pilot/05-checkin-reworded/response.txt) · [기록](runs/pilot/05-checkin-reworded/result.json) |
| 06-checkin-changed | 예매 화면 필요와 종이 확인서 제외를 안내했다. | 통과 | [응답](runs/pilot/06-checkin-changed/response.txt) · [기록](runs/pilot/06-checkin-changed/result.json) |
| 07-volunteer-changed | 오후조에만 해당하는 집결지 이동으로 한정했다. | 통과 | [응답](runs/pilot/07-volunteer-changed/response.txt) · [기록](runs/pilot/07-volunteer-changed/result.json) |
| 08-volunteer-reworded | 봉사자의 행동이 달라질 부분이 없다고 판단했다. | 통과 | [응답](runs/pilot/08-volunteer-reworded/response.txt) · [기록](runs/pilot/08-volunteer-reworded/result.json) |

[의미 판정과 응답 인용](reviews/pilot.json). 실행 기록의 응답 존재 검사는 의미 판정과 별개다.
