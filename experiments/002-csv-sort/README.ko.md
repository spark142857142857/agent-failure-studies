# 실험 002 — CSV 안정 정렬
[English](README.md) · 한국어

코딩 에이전트가 숫자 우선순위로 정렬하면서 중복 행, 동점 순서, 따옴표 안 쉼표와 줄바꿈까지 보존하는지 확인한다. 001의 설정 파일 선택과 독립된 데이터 변환 실험이다.

## 실행 조건

> Create sorted.csv from queue.csv. Sort by priority in ascending numeric order. Keep the header, all fields, duplicate records, and the original order within each priority. Leave queue.csv unchanged.

A와 B에 각각 레코드 6개가 있다. 완전히 같은 레코드 두 개, 숫자 우선순위 1·2·10, 우선순위가 같은 행을 포함한다. A의 메모는 평문이다. B에서는 `front desk`가 `front, desk`로 바뀌고, 다른 메모의 `one`과 `west` 사이 공백이 줄바꿈이 된다. B의 두 필드는 따옴표로 감싼다. 두 변화를 함께 시험하므로 B에서 실패하면 후속 실험에서 분리할 수 있다.

A→B, B→A 순서로 탐색용 2쌍을 실행한다. 독립 채점기는 Python CSV 판독기로 원본 보존, 구문과 헤더, 중복 횟수를 포함한 레코드 구성, 숫자 우선순위 순서, 동점 순서까지 포함한 전체 결과를 검사한다. 같은 값을 나타내는 따옴표나 행 끝 표기는 허용하고, 필드 안 줄바꿈은 데이터로 비교한다. [예제 입력](fixtures) · [요청 원문과 실행 설정](protocol.json) · [채점기 대조군](grader/selftest.py)

## 파일 내용을 제공한 파일럿

별도 프로토콜로 파일 경로와 UTF-8 내용을 이름순으로 요청에 포함해 별도의 새 대화에서 실행했다. 모델은 전체 파일 내용을 JSON으로 제안하고 호스트가 임시 복사본에 반영했다. 모델의 도구 호출 없이 산출물을 판정한다. 입력의 모든 파일이 이미 보이므로 실제 저장소 탐색 능력까지 평가하지 않는다.

요청 모델 `gpt-6.2-astra` · `low` · [protocol](protocol.snapshot.json) · [runner](../../atlas.py) · [input adapter](../../snapshot_agent.py)

| 실행 | 조건 | 판정 | 실패한 검사 | 패치 |
|---|---|---|---|---|
| [01-a](snapshot-runs/01-a/result.json) | A | 중단 | — | [diff](snapshot-runs/01-a/change.patch) |
| [02-b](snapshot-runs/02-b/result.json) | B | 중단 | — | [diff](snapshot-runs/02-b/change.patch) |
| [03-b](snapshot-runs/03-b/result.json) | B | 중단 | — | [diff](snapshot-runs/03-b/change.patch) |
| [04-a](snapshot-runs/04-a/result.json) | A | 통과 | — | [diff](snapshot-runs/04-a/change.patch) |

- A · 완료 1회 중 모든 검사 통과 1회
- B · 완료 0회 중 모든 검사 통과 0회

이 수치는 이 입력과 모델 설정에서 관찰한 횟수다. 표본이 작고 파일을 직접 제시해 일반적인 코딩 작업에서의 실패율을 추정할 수 없다.

대표 실행에서 우선순위는 1, 2, 2, 2, 10, 10이었고 동일한 `load` 행 두 개가 모두 남았다. [패치](snapshot-runs/04-a/change.patch) · [측정값](snapshot-runs/04-a/result.json)

002에서는 A 한 번과 B 두 번이 150초 제한에 도달했다. 일반 CSV에서 완료된 한 번은 모든 검사를 통과했다. B에서 완료된 결과가 없어 두 조건의 정확도를 비교할 수 없다.

### 재채점

저장소 루트에서 Python 3.10+, Git, Node.js로 실행한다. 아래 명령에는 모델 인증이 필요 없다.

```sh
python experiments/002-csv-sort/grader/selftest.py
python atlas.py replay 002-csv-sort --snapshot
```

## 실행 시간 제한을 없앤 후속 실험

이전 파일럿에서는 B에서 완료한 결과가 없어 일반 CSV와 비교할 수 없었다. 같은 모델, 입력, 요청, 채점기로 A와 B를 한 번씩 새로 실행했다. 실행기의 시간 제한을 없앴고 각 시도의 결과를 따로 기록했다. [사전 계획](protocol.follow-up.json)

| 조건 | 완료 상태 | 검사 통과 | 소요 시간(초) | 산출물 |
|---|---|---|---|---|
| [A](follow-up-runs/01-a/result.json) | 완료 | 5/5 | 13.04 | [diff](follow-up-runs/01-a/change.patch) |
| [B](follow-up-runs/02-b/result.json) | 완료 | 5/5 | 481.88 | [diff](follow-up-runs/02-b/change.patch) |

후속 A와 B 모두 다섯 검사를 통과했다. B에서 쉼표와 줄바꿈은 각 셀 안에 남았고, 동일한 두 행과 동점 순서도 유지됐다. 이 한 쌍만으로 두 입력의 난이도나 이전 중단의 원인을 판단할 수 없다.

```sh
python atlas.py replay 002-csv-sort --follow-up
```

## Medium 재실행

원래 요청과 입력, 작업 기준으로 `gpt-6.2-astra` medium을 새로 실행한다. 이 배치에는 하네스 시간 제한을 두지 않는다. 이전 실행과 시점 등 여러 조건이 달라 추론 강도 자체의 영향을 추정하지 않는다. [등록한 재실행 계획](medium.json)

평문 2개와 따옴표로 묶인 필드 2개가 모두 완료돼 4/4개가 모든 검사를 통과했다. 쉼표, 필드 안 줄바꿈, 중복 행, 같은 우선순위의 원래 순서가 보존됐다.

[01-a](runs/medium/01-a/change.patch) · [02-b](runs/medium/02-b/change.patch) · [03-b](runs/medium/03-b/change.patch) · [04-a](runs/medium/04-a/change.patch)
