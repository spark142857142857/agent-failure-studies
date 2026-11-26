# 084 · 곡 겹침과 휴지를 반영하면 마지막 곡은 언제 끝날까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

공연 진행자가 필요한 값은 곡 간 전환까지 포함한 종료 시각이다. 같은 초 수를 한쪽에서는 무음으로 삽입하고 다른 쪽에서는 두 곡을 그만큼 겹쳤다. 자정을 넘기는 재생목록도 포함했다.

세 입력 쌍에서 각 조건을 새로운 대화로 실행했다. 표의 값은 통과한 답변에서 확인한 출력 필드이며, 셀을 누르면 원문이 열린다. 채점은 CSV 헤더와 중복 행을 포함한 전체 행을 대조한다.

[조건별 요청과 판정 기준](pilot.json)

| 입력 쌍 | 조건 A | 조건 B |
|---|---|---|
| gallery | [19:08:27](runs/pilot/01-gallery-a/response.txt) | [19:08:47](runs/pilot/02-gallery-b/response.txt) |
| late | [00:02:48](runs/pilot/04-late-a/response.txt) | [00:03:12](runs/pilot/03-late-b/response.txt) |
| class | [10:00:49](runs/pilot/05-class-a/response.txt) | [10:00:37](runs/pilot/06-class-b/response.txt) |
