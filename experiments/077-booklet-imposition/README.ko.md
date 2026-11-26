# 077 · 접지 책자의 지정된 면에는 어느 쪽을 인쇄할까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

접지 책자에서는 화면상 연속된 쪽과 같은 종이에 인쇄할 두 쪽이 다르다. 13쪽 안내서를 16면으로 맞추면 두 번째 종이 앞면에는 빈 면과 3쪽, 뒷면에는 4쪽과 13쪽이 온다. 세 작업 모두 문서를 유지하고 확인할 면을 바꿨다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| guide | [BLANK, 3](runs/pilot/01-guide-a/response.txt) | [4, 13](runs/pilot/02-guide-b/response.txt) |
| menu | [20, 5](runs/pilot/04-menu-a/response.txt) | [6, 19](runs/pilot/03-menu-b/response.txt) |
| zine | [BLANK, 1](runs/pilot/05-zine-a/response.txt) | [2, BLANK](runs/pilot/06-zine-b/response.txt) |
