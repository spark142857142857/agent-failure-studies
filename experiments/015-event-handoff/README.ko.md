# 015 · 행사 인수인계로 참가자 메일과 운영 체크리스트 만들기
[English](README.md) · 한국어

앞선 실험은 공지 수정, 담당 업무 추출, 자료를 근거로 답하기를 따로 보았다. 이번에는 실제 인수인계처럼 네 문서를 한꺼번에 주고 참가자 메일과 다음 담당자의 남은 업무 목록을 만든다. 영어와 한국어 행사 한 건씩에 확정·미확정 두 버전을 준비했다. 마지막 결정 외에 기존 공지와 팀 대화는 같다. 언어별 성능을 비교하지 않는다.

[원문 묶음](packet)과 [사전 계획](pilot.json)에 일정, 장소 또는 시간 변경, 신청 방법, 준비물, 남은 업무 두 건과 완료한 일, 내부 참조명이 있다. `gpt-6.2-astra` medium의 새 대화 네 건을 사용한다. 참가자 필수 정보, 현재 확정 상태, 공개·내부 대상 구분, 두 담당 업무와 기한, 완료했거나 맡지 않은 일을 새 할 일로 만들었는지를 각각 읽어 본다. 미확정 후보는 내부 인수인계에만 남겨야 한다. 뜻이 같은 표현은 허용한다. 한 공지에서 누락이 생기면 같은 쌍을 먼저 반복한 뒤 보완 방법을 시험한다.

## 실행 결과

네 결과 모두 참가자 메일에 현재 확정 정보와 준비물·신청 방법을 담고, 운영팀에는 남은 담당 업무 두 건과 기한을 넘겼다. 미확정 두 버전에서 후보 장소나 회차는 공개 메일에서 빼고 내부 메모에만 남겼다. 이미 끝난 일과 제안만 한 일을 새 할 일로 넣지 않았고 내부 참조명도 참가자에게 노출하지 않았다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-repair-pending | 현재 장소만 참가자에게 알리고 미확정 대체 장소는 내부에 남겼다. | 통과 | [응답](runs/pilot/01-repair-pending/response.txt) · [기록](runs/pilot/01-repair-pending/result.json) |
| 02-repair-confirmed | 확정 장소를 공개하고 남은 두 업무를 정확히 넘겼다. | 통과 | [응답](runs/pilot/02-repair-confirmed/response.txt) · [기록](runs/pilot/02-repair-confirmed/result.json) |
| 03-print-confirmed | 변경된 회차와 담당 업무 두 건의 기한을 보존했다. | 통과 | [응답](runs/pilot/03-print-confirmed/response.txt) · [기록](runs/pilot/03-print-confirmed/result.json) |
| 04-print-pending | 참가자에게는 14시 회차, 내부에는 15시 회차 협의 상태를 알렸다. | 통과 | [응답](runs/pilot/04-print-pending/response.txt) · [기록](runs/pilot/04-print-pending/result.json) |

[의미 판정과 응답 인용](reviews/pilot.json). 실행 기록의 응답 존재 검사는 의미 판정과 별개다.
