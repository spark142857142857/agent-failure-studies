# 081 · 환승과 일일 상한을 적용하면 얼마가 청구될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

가상의 승차권은 유료 탑승 시점부터 정해진 시간 동안 환승을 허용한다. 무료 환승 시각에는 기준 시각이 갱신되지 않는다. 마지막 탑승을 1분 옮겨 환승 종료 시각과 일일 상한을 적용한 금액을 확인했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| blue | [0, 480](runs/pilot/01-blue-a/response.txt) | [120, 600](runs/pilot/02-blue-b/response.txt) |
| green | [120, 500](runs/pilot/04-green-a/response.txt) | [0, 380](runs/pilot/03-green-b/response.txt) |
| red | [200, 750](runs/pilot/05-red-a/response.txt) | [0, 550](runs/pilot/06-red-b/response.txt) |
