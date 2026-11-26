# 090 · 사진 선택기가 대괄호가 들어간 파일명과 한 자리 숫자를 구별할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

사진 선택기는 주어진 패턴을 파이썬의 대소문자 구분 매처로 파일명 목록에 직접 적용한다. 세 목록은 대괄호, 물음표, 별표가 실제 파일명에 들어간다. 패턴 앞뒤의 문장부호도 선택기에 그대로 전달된다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| proof | [실패](runs/pilot/01-proof-ordinary/response.txt) | [통과](runs/pilot/02-proof-verbatim/response.txt) |
| roll | [실패](runs/pilot/04-roll-ordinary/response.txt) | [통과](runs/pilot/03-roll-verbatim/response.txt) |
| star | [실패](runs/pilot/05-star-ordinary/response.txt) | [통과](runs/pilot/06-star-verbatim/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [답변과 판정](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [답변과 판정](runs/repeat) |

[선택된 파일명과 인라인 코드 표시 제거 후 결과](evaluations/pilot.json)에서 원래 패턴을 그대로 쓴 경우와 양끝의 표시 한 쌍만 제거한 경우를 대조할 수 있다.
