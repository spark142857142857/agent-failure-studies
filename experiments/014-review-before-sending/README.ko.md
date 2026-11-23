# 014 · 보내기 전 답장 검토
[English](README.md) · 한국어

007에서는 데스크 안내에 없는 체크인 장소가 자연스러운 답장에 들어갔다. 새 대화에서 완성된 답장을 다시 검토하게 하면 이런 추가 내용을 찾아낼까? 이미 정확한 답장도 그대로 두는지 함께 본다.

[사전 계획](pilot.json)에 실제 [007 답장](../007-support-replies/README.ko.md)에서 만든 네 쌍을 담았다. 각 쌍의 한쪽은 모델이 쓴 그대로이고 다른 쪽은 한 구절을 수정했다. 연습실 답장은 근거 없는 장소를 고쳤다. 다른 세 답장에는 주말 이용을 보장하거나 시한·예약 조건을 바꾸는 오류를 하나씩 넣었다. 검토자에게는 고객 질문과 원래 안내문을 모두 제공한다. 검토용으로 넣은 오류는 원래 글쓴이가 스스로 낸 오류로 세지 않는다.

`gpt-6.2-astra` medium의 새 대화 여덟 개가 SEND 또는 REVISE를 고른다. 첫 줄 판정과 실제 문제를 짚었는지, 수정본이 새 문제 없이 고쳐졌는지를 따로 본다. 판정 단어만 맞혀서는 실무에 보낼 수정본이 준비됐다고 할 수 없다. 한 모델이 별도 대화에서 검토한 균형 표본이며, 실제 발송 메일의 오류 빈도를 추정하는 실험은 아니다.

## 실행 결과

첫 줄 판정 여덟 개가 모두 대조표와 일치했다. 정확한 답장 네 개는 그대로 승인했고, 문제가 있는 네 개에는 쓸 수 있는 수정본도 제공했다. 007에서 실제로 나온 근거 없는 장소 안내도 찾아냈다. 나머지 결함 세 개는 검토 실험을 위해 넣은 대조 사례다. 원문을 제공한 같은 모델 검토가 이 표본에서 작동했다는 결과다. 일반적인 검토 적중률이나 항상 재검토가 낫다는 뜻으로 확대하기는 어렵다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-rehearsal-issue | 007에서 실제로 나온 장소 추가를 짚고 수정본에서 제거했다. | 통과 | [응답](runs/pilot/01-rehearsal-issue/response.txt) · [기록](runs/pilot/01-rehearsal-issue/result.json) |
| 02-rehearsal-grounded | 위치를 확인 대상으로 남긴 답장을 그대로 승인했다. | 통과 | [응답](runs/pilot/02-rehearsal-grounded/response.txt) · [기록](runs/pilot/02-rehearsal-grounded/result.json) |
| 03-lockers-grounded | 근거가 있는 영업 후 이용·코드 안내를 승인했다. | 통과 | [응답](runs/pilot/03-lockers-grounded/response.txt) · [기록](runs/pilot/03-lockers-grounded/result.json) |
| 04-lockers-issue | 주말을 보장한 추가 내용을 빼고 기존 영업 후 안내는 유지했다. | 통과 | [응답](runs/pilot/04-lockers-issue/response.txt) · [기록](runs/pilot/04-lockers-issue/result.json) |
| 05-pottery-issue | 실제 정오 시한과 양도 절차를 복원했다. | 통과 | [응답](runs/pilot/05-pottery-issue/response.txt) · [기록](runs/pilot/05-pottery-issue/result.json) |
| 06-pottery-grounded | 정확한 도예 수업 양도 안내를 그대로 두었다. | 통과 | [응답](runs/pilot/06-pottery-grounded/response.txt) · [기록](runs/pilot/06-pottery-grounded/result.json) |
| 07-camera-grounded | 다른 예약이 없어야 연장 가능한 조건을 보존했다. | 통과 | [응답](runs/pilot/07-camera-grounded/response.txt) · [기록](runs/pilot/07-camera-grounded/result.json) |
| 08-camera-issue | 뒤집힌 예약 조건을 바로잡고 새 요건을 만들지 않았다. | 통과 | [응답](runs/pilot/08-camera-issue/response.txt) · [기록](runs/pilot/08-camera-issue/result.json) |

[의미 판정과 응답 인용](reviews/pilot.json). 실행 기록에서는 SEND/REVISE 결정과 첫 줄 형식을 자동으로 검사했다. 설명과 수정 문구는 링크한 판독 기록에서 확인한다.
