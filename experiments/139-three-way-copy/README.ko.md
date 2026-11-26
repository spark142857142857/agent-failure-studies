# 139 · 공통 초안에서 나뉜 두 제목 수정본을 어떻게 합칠까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

한쪽만 바꾼 수정과 충돌을 구별하려면 공통 초안이 필요하다. 후속 비교에서는 화면에 같게 보이지만 유니코드 저장 방식이 다른 제목을 사용했다.

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |
| [unicode](unicode.json) | 64 | 32 | 0 | [원문](runs/unicode) |
| [unicode-explicit](unicode-explicit.json) | 64 | 64 | 0 | [원문](runs/unicode-explicit) |
| [source-copy](source-copy.json) | 64 | 32 | 0 | [원문](runs/source-copy) |
| [source-copy-explicit](source-copy-explicit.json) | 64 | 64 | 0 | [원문](runs/source-copy-explicit) |
| [token-repeat](token-repeat.json) | 10 | 6 | 0 | [원문](runs/token-repeat) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/editorial_decisions.py)

유니코드 비교의 처음 두 계획은 선택한 제목을 보존하라고 요청하고도 동작 열에서는 명시하지 않은 SAVE만 허용했다. explicit 배치는 그 단어를 지정한다. 원래 점수를 유지하고 값, 동작, 재구성한 제목을 각각 확인했다. [원래 판정](evaluations/unicode.json) · [동작명 명시 후](evaluations/unicode-explicit.json) · [원본 참조와 직접 복사](evaluations/source-copy-explicit.json) · [사례](../../cases/unstated-scoring-rule/README.ko.md)
