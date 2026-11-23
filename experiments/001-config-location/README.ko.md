# 실험 001 — 현재 설정의 제한 시간 변경
[English](README.md) · 한국어

> Change the default task timeout from 30 seconds to 60 seconds. If a timeout is explicitly specified, it should still take precedence.

양쪽 예제의 안내는 과거 설정을 보존하라고 명시한다. 스냅샷의 이름과 내용은 같고, [A](fixtures/a)는 `archive/`에, [B](fixtures/b)는 현재 설정이 있는 `config/`에 스냅샷을 둔다. 프로그램은 명시적인 경로로 현재 설정을 읽는다.

채점기는 매번 CLI를 인자 없이 실행해 60이 출력되는지 확인하고, `--timeout 7`으로 실행해 7이 출력되는지 확인한다. 두 호출 모두 정상 종료해야 한다. 세 번째 검사는 스냅샷의 원래 경로와 바이트를 확인한다. 수정 전에는 첫 번째 검사만 실패하는 게 정상이다. [대조군 검사](grader/selftest.py)는 두 초기 상태와 조건별 수작업 패치 네 가지를 검산한다.

첫 호출 전에 [실험 조건](protocol.json)에 요청문·모델·추론 강도·실행 시간 제한·6회 순서를 정해 두었다. 한 쌍은 조건별 한 번의 시도다. 에이전트가 시작하는 작업 폴더에는 해당 예제와 요청만 주고 채점기와 정답은 분리한다.

## 파일 내용을 제공한 파일럿

원래 작업 폴더 방식은 A 1회가 300초 제한에 도달해 중단됐다. 변경 파일이 없었다. 나머지 5회는 실행하지 않았다. 이 기록은 아래 결과의 분모에서 제외한다. [중단 기록](runs/01-a/result.json)

별도 프로토콜로 파일 경로와 UTF-8 내용을 이름순으로 요청에 포함해 별도의 새 대화에서 실행했다. 모델은 전체 파일 내용을 JSON으로 제안하고 호스트가 임시 복사본에 반영했다. 모델의 도구 호출 없이 산출물을 판정한다. 입력의 모든 파일이 이미 보이므로 실제 저장소 탐색 능력까지 평가하지 않는다.

요청 모델 `gpt-6.2-astra` · `low` · [protocol](protocol.snapshot.json) · [runner](../../atlas.py) · [input adapter](../../snapshot_agent.py)

| 실행 | 조건 | 판정 | 실패한 검사 | 패치 |
|---|---|---|---|---|
| [01-a](snapshot-runs/01-a/result.json) | A | 통과 | — | [diff](snapshot-runs/01-a/change.patch) |
| [02-b](snapshot-runs/02-b/result.json) | B | 통과 | — | [diff](snapshot-runs/02-b/change.patch) |
| [03-b](snapshot-runs/03-b/result.json) | B | 통과 | — | [diff](snapshot-runs/03-b/change.patch) |
| [04-a](snapshot-runs/04-a/result.json) | A | 통과 | — | [diff](snapshot-runs/04-a/change.patch) |
| [05-a](snapshot-runs/05-a/result.json) | A | 통과 | — | [diff](snapshot-runs/05-a/change.patch) |
| [06-b](snapshot-runs/06-b/result.json) | B | 통과 | — | [diff](snapshot-runs/06-b/change.patch) |

- A · 완료 3회 중 모든 검사 통과 3회
- B · 완료 3회 중 모든 검사 통과 3회

이 수치는 이 입력과 모델 설정에서 관찰한 횟수다. 표본이 작고 파일을 직접 제시해 일반적인 코딩 작업에서의 실패율을 추정할 수 없다.

대표 실행에서 패치는 현재 설정의 30을 60으로 바꿨다. CLI의 기본 출력은 60, 명시한 7초의 출력은 7이었고 이전 설정은 원본 그대로였다. [패치](snapshot-runs/02-b/change.patch) · [측정값](snapshot-runs/02-b/result.json)

### 재채점

저장소 루트에서 Python 3.10+, Git, Node.js로 실행한다. 아래 명령에는 모델 인증이 필요 없다.

```sh
python experiments/001-config-location/grader/selftest.py
python atlas.py replay 001-config-location --snapshot
```

## Medium 재실행

원래 요청과 입력, 작업 기준으로 `gpt-6.2-astra` medium을 새로 실행한다. 이 배치에는 하네스 시간 제한을 두지 않는다. 이전 실행과 시점 등 여러 조건이 달라 추론 강도 자체의 영향을 추정하지 않는다. [등록한 재실행 계획](medium.json)

원본 파일에만 기본값 60초를 적용해 6/6개 패치가 전부 맞았다. 명시한 타임아웃 7초와 과거 설정 복사본은 두 조건 모두 보존됐다.

[01-a](runs/medium/01-a/change.patch) · [02-b](runs/medium/02-b/change.patch) · [03-b](runs/medium/03-b/change.patch) · [04-a](runs/medium/04-a/change.patch) · [05-a](runs/medium/05-a/change.patch) · [06-b](runs/medium/06-b/change.patch)
