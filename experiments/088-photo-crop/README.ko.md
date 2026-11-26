# 088 · 인화 비율과 자르기 기준을 적용하면 원본의 어느 영역이 남을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

원본을 늘이지 않고 인화할 때 남길 픽셀 영역을 구했다. 원본 크기와 인화 비율은 유지하고 가장자리 또는 가운데 정렬만 바꿨다. 남는 사각형의 위치와 크기를 함께 검사했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| banner | [0, 0, 3600, 2025](runs/pilot/01-banner-a/response.txt) | [0, 375, 3600, 2025](runs/pilot/02-banner-b/response.txt) |
| card | [0, 0, 1600, 2000](runs/pilot/04-card-a/response.txt) | [700, 0, 1600, 2000](runs/pilot/03-card-b/response.txt) |
| cover | [0, 300, 2400, 2400](runs/pilot/05-cover-a/response.txt) | [0, 600, 2400, 2400](runs/pilot/06-cover-b/response.txt) |
