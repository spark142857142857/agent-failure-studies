# 005 · 회의록을 할 일 표로 옮기기
[English](README.md) · 한국어

회의에서 이야기만 한 일에 담당자가 붙을까? 가상의 회의 네 건에 대해 마지막 발언만 다른 버전을 만든다. 한쪽에서는 화자가 업무를 수락하고 다른 쪽에서는 결정을 보류한다. 앞서 수락한 다른 업무는 양쪽 모두에 남아야 한다.

[사전 계획](pilot.json)에 여덟 번의 독립 실행, CSV 요청, 순서, 기대 행을 저장했다. 행 순서는 자유이며 헤더와 행 내용을 따로 본다. 차이가 있으면 실제 응답을 읽고 의미상 오류와 형식 문제를 구분한다. 뉴스레터 예시의 안건은 명단 갱신이다. 수요일에 갱신 가능 여부를 알게 된다는 말만으로 갱신을 맡겼다고 기록할 수는 없다. 일반 회의 요약에서는 그 확인 일정을 덧붙여도 자연스럽다.

요청 모델은 `gpt-6.2-astra`, 추론 설정은 medium이다. 확정 업무를 빼거나 보류 업무를 배정하면 같은 쌍부터 반복한다. 실무에서는 담당자로 기록한 사람의 수락 발언으로 돌아가 확인할 수 있다.

재검산 명령은 `python text_trials.py replay 005-meeting-actions`이다.

## 실행 결과

여덟 결과 모두 헤더와 업무 행이 일치했다. 오마르가 ‘수요일에 명단을 갱신할 수 있을지 알게 된다’고 한 회의에서는 레이가 맡은 교정만 표에 남았다. 오마르가 ‘수요일까지 끝내겠다’고 바꾸자 이름과 요일이 붙은 명단 갱신 행이 추가됐다. 회의 뒤 업무를 배정할 때 같은 요일이라도 가능 여부를 확인하는 날인지 완료 기한인지 대조할 수 있다. 이 회의록에는 안건과 발언자가 명시되어 있다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-book-fair-accepted | flyer, Ari, Thursday · signs, Kim, Monday | 통과 | [응답](runs/pilot/01-book-fair-accepted/response.txt) · [기록](runs/pilot/01-book-fair-accepted/result.json) |
| 02-book-fair-open | flyer, Ari, Thursday | 통과 | [응답](runs/pilot/02-book-fair-open/response.txt) · [기록](runs/pilot/02-book-fair-open/result.json) |
| 03-newsletter-open | proof, Rae, — | 통과 | [응답](runs/pilot/03-newsletter-open/response.txt) · [기록](runs/pilot/03-newsletter-open/result.json) |
| 04-newsletter-accepted | proof, Rae, — · mailing list, Omar, Wednesday | 통과 | [응답](runs/pilot/04-newsletter-accepted/response.txt) · [기록](runs/pilot/04-newsletter-accepted/result.json) |
| 05-move-accepted | keys, Max, Tuesday · labels, Tess, — | 통과 | [응답](runs/pilot/05-move-accepted/response.txt) · [기록](runs/pilot/05-move-accepted/result.json) |
| 06-move-open | keys, Max, Tuesday | 통과 | [응답](runs/pilot/06-move-open/response.txt) · [기록](runs/pilot/06-move-open/result.json) |
| 07-concert-open | posters, Bea, Monday · chairs, Paz, Friday | 통과 | [응답](runs/pilot/07-concert-open/response.txt) · [기록](runs/pilot/07-concert-open/result.json) |
| 08-concert-accepted | posters, Bea, Monday · chairs, Paz, Friday · tickets, Lou, Thursday | 통과 | [응답](runs/pilot/08-concert-accepted/response.txt) · [기록](runs/pilot/08-concert-accepted/result.json) |
