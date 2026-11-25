# 실행 기록 색인

[English](README.md) · 한국어 · [프로젝트 소개](../README.ko.md)

[observations.jsonl](observations.jsonl)의 한 줄은 모델의 한 턴이다. 한 답변을 여러 파일에서 검사해도 턴은 하나다. 완료 여부와 정확성은 별도로 기록한다.

## 판정 하나를 원문까지 따라가기

명단 검토자가 정상 파일을 반려한 답변을 저장소 루트에서 연다.

```sh
python inspect_turn.py 067/pilot/35-concert-filter-copy-procedure/single
```

출력에서 요청 원문, 답변, `recorded_checks`를 함께 볼 수 있다. GitHub에서는 [실제 답변](../experiments/067-filtered-rosters/runs/pilot/35-concert-filter-copy-procedure/response.txt)과 [수신 파일](../experiments/067-filtered-rosters/examples/concert-filter-copy.xlsx)을 직접 열어 비교할 수 있다.

## 기록 조회와 검증

| 작업 | 명령 |
|---|---|
| 실험 018의 실행 목록 | `python evidence_index.py --study 018` |
| 완료된 medium 턴을 실험별로 집계 | `python evidence_index.py --effort medium --status completed --counts` |
| 색인과 원본 기록 대조 | `python evidence_index.py --check` |
| 요청 원문 복원 검증 | `python inspect_turn.py --audit` |

기간별 사용량은 UTC 기준으로 조회한다.

```sh
python evidence_index.py --effort medium --since 2026-11-23T09:14:39Z --before 2026-11-23T13:14:39Z --usage
```

중단된 실행도 색인에 남고, 시작하지 않은 항목은 턴 수에서 빠진다. 외부 지문을 쓴 요청은 공식 원본 파일을 `--source`로 지정하면 복원할 수 있다. 개별 과제의 채점 기준은 [연구 방법](../METHODS.ko.md)을 참고한다.

## 색인의 필드

| 필드 | 의미 |
|---|---|
| `id`, `parent_id` | 실험·배치·실행·턴 식별자. 후속 답은 실제로 이어받은 이전 턴을 가리킨다. 같은 초안의 분기는 부모가 같고 새 대화 대조군은 부모가 없다. |
| `status` | 실행 상태다. 완료된 응답도 정확성 검사에서 틀릴 수 있다. |
| `protocol`, `protocol_commit` | 수집 시점에 기록한 계획 파일과 Git 커밋이다. |
| `record_started_utc`, `elapsed_seconds` | 해당 실행의 시작 시각과 측정된 턴의 소요 시간이다. 기간으로 찾을 때는 턴별 시작 시각을 우선하고, 없으면 해당 실행의 시작 시각을 쓴다. |
| `artifacts`, `input_images` | 원본 산출물과 입력 이미지의 경로 및 SHA-256이다. |
| `source_response` | 초안·번역·검토 대상 답변으로 재사용한 이전 모델 응답이다. 수정한 초안은 원래 응답을 가리키며, 실제로 보여준 버전은 등록한 요청에서 확인한다. |
| `token_usage` | CLI가 턴별로 보고한 사용량이다. 입력 토큰에는 캐시 입력이 포함된다. 수집한 실험 호출이 집계 범위다. |
| `evaluations` | 실험별 검산 JSON의 경로와 해당 실행을 가리키는 JSON Pointer다. |
| `review` | 구조화한 의미 판정 파일과 항목 키다. 다른 검사는 원본 기록이나 실험 보고서에서 확인한다. |

## 인계·검토 사례 더 보기

방문객을 데스크로 보낸 답장과 다음 독자가 인용한 문장

```sh
python inspect_turn.py --trace 047/repeat-quote/105-b08-slides-missing-source/single
```

수령 장소를 단정한 답변과 그 문장에 대한 판정

```sh
python inspect_turn.py 031/pilot/03-samples-missing-plain/single
```

센터 배정이 90부에서 85부로 옮겨진 인계 과정

```sh
python inspect_turn.py --trace 052/stage-11/05-print-handoff/single
```

장소와 후원이 미확정으로 남은 메모

```sh
python inspect_turn.py 030/pilot/fair-handoff/note-09
```

`--trace`는 저장된 색인을 따라가며 응답 파일의 경로와 바이트를 대조한다. 실제 후속 대화와, 이전 답변을 자료로 받아 시작한 새 대화를 구별할 수 있다.
