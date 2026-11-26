# 086 · 복수 응답 설문에서 특정 항목의 선택률은 얼마일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

복수 선택 설문의 분모는 해당 질문에 답한 사람 수다. 두 개를 고른 사람도 한 명으로 세고, 공란은 빼며 ‘해당 없음’ 응답은 포함한다. 각 쌍에서는 한 사람의 응답만 바꿨다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| club | [2, 4, 50.0](runs/pilot/01-club-a/response.txt) | [2, 5, 40.0](runs/pilot/02-club-b/response.txt) |
| market | [3, 6, 50.0](runs/pilot/04-market-a/response.txt) | [4, 6, 66.7](runs/pilot/03-market-b/response.txt) |
| library | [2, 5, 40.0](runs/pilot/05-library-a/response.txt) | [3, 6, 50.0](runs/pilot/06-library-b/response.txt) |
