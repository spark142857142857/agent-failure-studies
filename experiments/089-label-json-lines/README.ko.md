# 089 · 라벨 인쇄기가 줄 단위 레코드와 메모 속 줄바꿈을 함께 읽을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

라벨 가져오기 프로그램은 각 줄에서 JSON 객체 하나를 읽는다. 메모 속 줄바꿈, 번호 앞의 0, 비어 있는 문자열과 null의 차이를 원본과 대조하고 레코드 순서도 확인했다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| crates | [통과](runs/pilot/01-crates-ordinary/response.txt) | [통과](runs/pilot/02-crates-verbatim/response.txt) |
| frames | [통과](runs/pilot/04-frames-ordinary/response.txt) | [통과](runs/pilot/03-frames-verbatim/response.txt) |
| sets | [통과](runs/pilot/05-sets-ordinary/response.txt) | [통과](runs/pilot/06-sets-verbatim/response.txt) |
