# 078 · 반납 도서 바로 다음에 놓일 권은 무엇인가?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

서가에서 반납 도서 다음에 놓일 책을 찾았다. 분류번호 끝의 0은 값에 영향을 주지 않지만 권수 10은 9 뒤에 온다. 지도책 예시에서는 뒤에 놓일 책이 없는 경우까지 확인했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| art | [L10](runs/pilot/01-art-a/response.txt) | [L2](runs/pilot/02-art-b/response.txt) |
| music | [M1](runs/pilot/04-music-a/response.txt) | [M4](runs/pilot/03-music-b/response.txt) |
| map | [R1](runs/pilot/05-map-a/response.txt) | [END](runs/pilot/06-map-b/response.txt) |
