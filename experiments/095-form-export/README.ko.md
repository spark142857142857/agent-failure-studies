# 095 · 신청서 전송 후 더하기 기호·복수 선택·빈칸이 보존될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

신청 창구에서 URL 인코딩된 본문을 읽었다. 이름이나 주소 속 더하기 기호, 복수 선택, 의도적으로 비워 둔 값이 모두 남아야 한다. 수신 측에서 디코딩한 필드와 값의 전체 목록을 비교했다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| music | [실패](runs/pilot/01-music-ordinary/response.txt) | [통과](runs/pilot/02-music-verbatim/response.txt) |
| art | [실패](runs/pilot/04-art-ordinary/response.txt) | [통과](runs/pilot/03-art-verbatim/response.txt) |
| market | [실패](runs/pilot/05-market-ordinary/response.txt) | [통과](runs/pilot/06-market-verbatim/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [답변과 판정](runs/pilot) |
| [repeat](repeat.json) | 3/6 | [답변과 판정](runs/repeat) |
