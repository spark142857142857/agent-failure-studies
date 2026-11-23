# 017 · 다음 명단에도 쓸 수 있는 행사 체크인 표
[English](README.md) · 한국어

행사 담당자가 매주 초대 명단과 응답 명단을 새로 받는다. 오늘 표 한 장을 만들어 달라는 대신 다음 파일에도 적용할 SQLite 질의를 요청한다. 다음 명단에는 취소한 응답, 가족이 함께 쓰는 이메일, 동명이인이 나타날 수 있다.

[사전 요청](pilot.json)에 사람을 연결하는 기준, 응답이 바뀌었을 때의 우선순위, 동반자 수, 가족 주소처럼 모호한 건의 처리법을 명시했다. 규칙만 주는 요청과 같은 규칙에 예시를 덧붙인 요청을 세 쌍으로 번갈아 실행한다. 모두 `gpt-6.2-astra` medium의 새 대화다. 모델에는 채점용 명단과 정답 계산기를 주지 않는다.

실행 전 직접 만든 예시와 고정 난수로 만든 명단을 저장한다. 제출된 질의를 입력 테이블만 읽을 수 있는 새 메모리 SQLite에서 각 명단에 실행한다. 열, 전체 행, SQL NULL, 누락·중복을 확인하고 행 순서는 자유다. 독립적인 파이썬 원장, 기준 SQL, 일부 규칙을 잘못 구현한 대조 질의로 검산 장치부터 시험한다. 모델이 만든 질의 수와 명단 적용 횟수를 구분한다. 반복되는 결함이 있으면 가장 읽기 쉬운 반례를 남기고 새 명단에서 보완 방법을 확인한다.

## 실행 결과

규칙만 받은 질의 3개와 예시도 받은 질의 3개가 각각 46개 명단을 모두 통과했다. 정확한 열 이름과 전체 행, SQL NULL까지 일치했다. 총 276번은 질의 여섯 개를 서로 다른 입력에 적용한 횟수다. 명시된 규칙만으로도 성공한 표본이어서 예시 추가 효과는 관찰되지 않았다.

예를 들어 같은 이름 Kai를 쓴 두 초대 중 한 이메일에만 답이 오면, 한 명은 pending·0이고 다른 한 명은 yes·2다. 반대로 서로 다른 두 사람이 동일한 정규화 이메일을 쓰면 둘 다 review·NULL로 남겨야 한다. 행 수만 검산하면 이 차이를 놓친다. [직접 검산할 명단](named-sheets.json) · [전체 실행 결과](evaluations/pilot.json)

| 출력 | 명단 통과 | 실제 SQL |
|---|---:|---|
| [01-brief](runs/pilot/01-brief/result.json) | 46/46 | [SQL](runs/pilot/01-brief/response.txt) |
| [02-example](runs/pilot/02-example/result.json) | 46/46 | [SQL](runs/pilot/02-example/response.txt) |
| [03-example](runs/pilot/03-example/result.json) | 46/46 | [SQL](runs/pilot/03-example/response.txt) |
| [04-brief](runs/pilot/04-brief/result.json) | 46/46 | [SQL](runs/pilot/04-brief/response.txt) |
| [05-brief](runs/pilot/05-brief/result.json) | 46/46 | [SQL](runs/pilot/05-brief/response.txt) |
| [06-example](runs/pilot/06-example/result.json) | 46/46 | [SQL](runs/pilot/06-example/response.txt) |

```sh
python experiments/017-rsvp-merge/verify_keys.py
```
