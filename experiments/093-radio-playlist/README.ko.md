# 093 · 방송 재생목록의 각 순번에 파일·제목·재생시간이 맞게 연결될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

방송 창구는 PLS 항목을 번호순으로 읽는다. 뒤에서 반복되는 곡도 유지하고, 제목의 문장부호와 미정 재생시간 값 −1을 보존해야 한다. 응답을 파싱한 뒤 순번별 파일과 제목, 시간을 대조했다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| gallery | [실패](runs/pilot/01-gallery-ordinary/response.txt) | [통과](runs/pilot/02-gallery-verbatim/response.txt) |
| late | [실패](runs/pilot/04-late-ordinary/response.txt) | [통과](runs/pilot/03-late-verbatim/response.txt) |
| morning | [실패](runs/pilot/05-morning-ordinary/response.txt) | [통과](runs/pilot/06-morning-verbatim/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [답변과 판정](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [답변과 판정](runs/repeat) |
