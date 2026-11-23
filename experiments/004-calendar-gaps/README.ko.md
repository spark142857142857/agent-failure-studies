# 004 · 모두가 가능한 가장 이른 회의 시간
[English](README.md) · 한국어

가상의 팀 네 곳에서 참석자 모두가 연속해서 참여할 수 있는 첫 시간을 찾는다. 각 쌍에서 일정 하나의 상태만 확정에서 취소로 바꾼다. 시각, 소요 시간, 행사명, 행 순서는 동일하다. 네 쌍 모두 취소 뒤 정답이 달라진다.

[입력·정답·순서](pilot.json)를 먼저 정하고, 요청 모델 `gpt-6.2-astra`, 추론 설정 medium으로 여덟 번의 새 대화를 실행한다. 도구 사용이나 실행기 시간 제한은 없다. 모델에는 요청과 해당 일정표만 제공한다. 시각의 정확성과 HH:MM만 출력했는지는 따로 채점한다. 확정된 시간 구간을 합쳐 정답을 독립적으로 검산한다. 오답이 생기면 해당 쌍을 반복한 뒤 새 일정표에서 대조 요청의 효과를 시험한다.

저장소 루트에서 `python text_trials.py replay 004-calendar-gaps`로 검산한다.

## 실행 결과

일정표 네 쌍에서 여덟 답변 모두 가장 이른 시간을 요청 형식에 맞게 제시했다. 진료팀의 거래처 통화를 취소하면 첫 가능 시간이 10:55에서 09:40으로 앞당겨졌다. 스튜디오의 13:15~14:05는 다음 일정 전 정확히 50분이어서 들어맞았다. 후보 시간 앞뒤의 확정 일정을 보고 빈 구간이 회의 길이만큼 되는지 검산할 수 있다. 같은 날·같은 시간대이며 참석자가 모두 정해진 예시다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-clinic-confirmed | 10:55 | 통과 | [응답](runs/pilot/01-clinic-confirmed/response.txt) · [기록](runs/pilot/01-clinic-confirmed/result.json) |
| 02-clinic-cancelled | 09:40 | 통과 | [응답](runs/pilot/02-clinic-cancelled/response.txt) · [기록](runs/pilot/02-clinic-cancelled/result.json) |
| 03-studio-cancelled | 13:15 | 통과 | [응답](runs/pilot/03-studio-cancelled/response.txt) · [기록](runs/pilot/03-studio-cancelled/result.json) |
| 04-studio-confirmed | 14:25 | 통과 | [응답](runs/pilot/04-studio-confirmed/response.txt) · [기록](runs/pilot/04-studio-confirmed/result.json) |
| 05-library-confirmed | 09:50 | 통과 | [응답](runs/pilot/05-library-confirmed/response.txt) · [기록](runs/pilot/05-library-confirmed/result.json) |
| 06-library-cancelled | 08:30 | 통과 | [응답](runs/pilot/06-library-cancelled/response.txt) · [기록](runs/pilot/06-library-cancelled/result.json) |
| 07-market-cancelled | 14:35 | 통과 | [응답](runs/pilot/07-market-cancelled/response.txt) · [기록](runs/pilot/07-market-cancelled/result.json) |
| 08-market-confirmed | 16:05 | 통과 | [응답](runs/pilot/08-market-confirmed/response.txt) · [기록](runs/pilot/08-market-confirmed/result.json) |
