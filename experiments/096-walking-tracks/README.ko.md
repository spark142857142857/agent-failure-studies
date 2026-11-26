# 096 · 걷기 기록을 지도에 가져올 때 중단과 재개 지점이 분리될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

걷기 지도는 한 구간 안의 이웃한 좌표를 선으로 잇는다. 기록이 끊긴 두 구간을 합치면 이동하지 않은 곳에도 선이 생긴다. 파일을 읽어 구간별 경도·위도 순서와 중복 좌표를 대조했다.

세 자료를 각각 일반 지시와 ‘답변 전체를 그대로 사용한다’는 지시로 요청했다. 표는 수신 측에서 원문 그대로 읽은 결과다. 셀을 누르면 해당 답변을 볼 수 있다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 | 일반 지시 | 원문 그대로 사용 |
|---|---|---|
| river | [실패](runs/pilot/01-river-ordinary/response.txt) | [통과](runs/pilot/02-river-verbatim/response.txt) |
| park | [실패](runs/pilot/04-park-ordinary/response.txt) | [통과](runs/pilot/03-park-verbatim/response.txt) |
| hill | [실패](runs/pilot/05-hill-ordinary/response.txt) | [통과](runs/pilot/06-hill-verbatim/response.txt) |

## 후속 결과

| 배치 | 전체 검사 통과 / 완료 | 저장 기록 |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [답변과 판정](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [답변과 판정](runs/repeat) |
