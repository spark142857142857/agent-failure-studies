# 실행 기록 색인
[English](README.md) · 한국어

[observations.jsonl](observations.jsonl)은 모델 응답 한 턴을 한 줄로 정리한다. 저장소 루트 기준으로 원본 기록·사전 등록 계획·응답 파일을 찾아갈 수 있다. 길이 0인 패치도 실제로 기록된 결과다. 한 응답을 여러 셀이나 데이터베이스로 검사해도 턴 수는 그대로다.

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

저장소 루트에서 아래 명령으로 한 실험의 기록을 열거나, 완료된 medium 턴을 실험별로 집계하거나, 색인을 원본과 대조한다.

```sh
python evidence_index.py --study 018
python inspect_turn.py 018/pilot/roster/address
python evidence_index.py --effort medium --status completed --counts
python evidence_index.py --effort medium --since 2026-11-23T09:14:39Z --before 2026-11-23T13:14:39Z --usage
python evidence_index.py --check
python inspect_turn.py --audit
```

중단된 실행도 포함한다. 계획만 있고 실행하지 않은 위치에는 모델 턴이 없다. 서로 다른 작업의 판정을 한데 모아 모델 전체 정확도로 읽기에는 적합하지 않다.

`inspect_turn.py`는 한 턴의 실제 사용자 요청과 응답이나 패치를 JSON으로 펼친다. 외부 공개 문단은 공식 파일을 `--source`로 제공하면 해시를 대조해 복원한다.

`python inspect_turn.py --trace 047/repeat-quote/105-b08-slides-missing-source/single`을 실행하면 수신자 판정에서 그 판정에 쓰인 답장까지 한 번에 따라갈 수 있다. 첫 항목은 서비스 원자료와 스캔 데스크에 가라는 답장, 두 번째는 수신자 질문과 인용이다. 새 대화에 이전 답장을 자료로 붙인 관계와 실제로 이어진 대화를 구분한다. 저장소에 커밋한 색인을 기준으로 경로와 바이트를 확인하므로 동일한 답변을 낸 두 실행도 구분할 수 있다.

전체 판정 파일을 열지 않고 답변 하나의 근거를 보려면 `python inspect_turn.py 031/pilot/03-samples-missing-plain/single`을 실행한다. `recorded_checks`에서 응답이 도착했는지 확인한 수집 결과와, 원단 수령 장소를 단정한 문장을 인용한 과제 판정을 함께 볼 수 있다. 같은 출력에서 요청 원문과 답변도 확인할 수 있다. 연결된 판정에는 원래 저장 경로와 JSON 안의 항목 위치가 남는다.

인수인계 오류를 다음 담당자 관점에서 보려면 `python inspect_turn.py --trace 052/stage-11/05-print-handoff/single`을 실행한다. 마지막 표는 센터 85부를 적었고 판정에는 최종 90부라고 한 원문 메모가 인용돼 있다. `python inspect_turn.py 030/pilot/fair-handoff/note-09`에서는 야외 공간과 후원이 미확정 상태로 남은 근거 구절을 실제 메모와 함께 확인할 수 있다.
