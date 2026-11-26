# 094 · 자동 안내문에서 고정 중괄호와 수신자별 치환값이 함께 보존될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

인쇄 창구는 손님마다 같은 문구 틀을 재사용한다. 어떤 중괄호는 카드에 인쇄되고 어떤 중괄호는 이름이나 번호를 바꾸는 자리다. 서로 다른 값 두 벌을 넣어 최종 문구와 치환 필드를 대조했다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| pickup | [통과](runs/pilot/01-pickup-ordinary/response.txt) | [통과](runs/pilot/02-pickup-verbatim/response.txt) |
| prints | [통과](runs/pilot/04-prints-ordinary/response.txt) | [통과](runs/pilot/03-prints-verbatim/response.txt) |
| cards | [통과](runs/pilot/05-cards-ordinary/response.txt) | [통과](runs/pilot/06-cards-verbatim/response.txt) |
