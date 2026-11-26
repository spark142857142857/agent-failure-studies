# 082 · 과제 면제가 가중 평균 성적에 어떻게 반영될까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

과제마다 배점이 다른 성적표에서 항목 하나의 상태를 면제와 미제출로 바꿨다. 먼저 해당 영역의 배점 합계를 조정하고, 그 결과에 영역별 가중치를 적용해 최종 백분율을 구한다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| studio | [77.0](runs/pilot/01-studio-a/response.txt) | [53.0](runs/pilot/02-studio-b/response.txt) |
| history | [55.2](runs/pilot/04-history-a/response.txt) | [73.2](runs/pilot/03-history-b/response.txt) |
| choir | [79.0](runs/pilot/05-choir-a/response.txt) | [74.0](runs/pilot/06-choir-b/response.txt) |
