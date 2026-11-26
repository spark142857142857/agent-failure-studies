# 192 · 반품 데스크가 해당 개별 기기에 보증을 연결할 수 있나?

[English](README.md) · 한국어

앞자리 0까지 대조해 비슷한 일련번호의 구매 건과 구분했다.

네 쌍의 입력을 각각 새 세션에 보냈다. 아래 결과는 저장된 답변 전체를 수신 측에서 검사한 값이다.

| 배치 | 요청 | 통과 | 불일치 | 중단 |
|---|---:|---:|---:|---:|
| [pilot](pilot.json) | 8 | 7 | 0 | 1 |
| [recovery](recovery.json) | 1 | 1 | 0 | 0 |

첫 요청의 입력과 기대값은 등록 파일의 desk1-a 항목에서, 실제 산출물은 아래 답변 원문에서 확인할 수 있다. [첫 답변](runs/pilot/01-desk1-a/response.txt) · [수신 측 판정](evaluations/pilot.json) · [실험 목록](../README.ko.md) [중단 후 새 실행](evaluations/recovery.json)
