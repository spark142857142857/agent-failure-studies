# 113 · 납품일의 유효기간 요건에 맞춰 어느 로트에서 몇 개를 꺼낼까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

요구 유효일을 하루 늦추면 가장 빨리 만료되는 로트를 쓸 수 없게 된다. 같은 만료일의 재고가 여러 개면 정해진 순서로 나눠 출고했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/shop_operations.py)
