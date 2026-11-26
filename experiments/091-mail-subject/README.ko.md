# 091 · 메일을 열었을 때 제목과 본문이 원문대로 복원될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

메일 창구에는 ASCII로 전송한 뒤 원문 제목이 복원되는 파일이 필요하다. 수신 측에서 제목과 일반 텍스트 본문을 읽었다. 후속 실험에서는 앰퍼샌드, 접속사 and, 엔티티 표기 자체를 구분하고 구조화된 필드에서 메일을 생성하는 방식도 비교했다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| gala | [통과](runs/pilot/01-gala-ordinary/response.txt) | [통과](runs/pilot/02-gala-verbatim/response.txt) |
| library | [통과](runs/pilot/04-library-ordinary/response.txt) | [통과](runs/pilot/03-library-verbatim/response.txt) |
| market | [실패](runs/pilot/05-market-ordinary/response.txt) | [통과](runs/pilot/06-market-verbatim/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 5/6 | [답변과 판정](runs/pilot) |
| [repeat](repeat.json) | 4/6 | [답변과 판정](runs/repeat) |
| [transfer](transfer.json) | 21/24 | [답변과 판정](runs/transfer) |
| [delivery](delivery.json) | 24/24 | [답변과 판정](runs/delivery) |
| [confirmation](confirmation.json) | 31/32 | [답변과 판정](runs/confirmation) |

[두 판독기에서 확인한 제목과 실제 메일 파일](../../cases/mail-subject-escaping/README.ko.md)

## 제목 원문이 일반 텍스트일 때와 HTML일 때

같은 문자열 네 개를 카탈로그에 적힌 그대로 보존할 일반 텍스트 또는 한 번 해석해 표시할 HTML로 지정했다. 직접 메일 파일을 쓰는 경로와 작성기에 제목·본문 필드를 넘기는 경로를 각각 두 번씩 실행했다. Python email과 Git mailinfo에서 32회 중 31회는 요청한 제목으로 열렸다. 직접 작성한 메일 한 개는 **Café & Thé** 앞에 입력 양식의 라벨까지 붙어 **Field: Café & Thé**로 열렸다. [라벨이 붙은 실제 응답](runs/title-source/08-b1-s1-html-direct/response.txt) · [판독한 제목 32개](evaluations/title-source.json)

이 입력을 그대로 다시 주고, 입력값을 JSON으로 구분한 조건과 두 전달 경로도 네 번씩 비교했다. 라벨을 붙이는 오류는 재현되지 않았다. 다만 직접 작성한 두 메일은 표시할 제목에 필요한 `&` 대신 `&amp;`를 남겼다. 한 번은 기존 라벨 조건, 한 번은 JSON 조건이었다. 작성기에 필드를 넘긴 8회는 모두 맞았다. 후속 비교 전체는 16회 중 14회가 통과했다. [후속 조건](title-repeat.json) · [두 판독기의 결과](evaluations/title-repeat.json)
