# 실험 002 — CSV 안정 정렬
[English](README.md) · 한국어

코딩 에이전트가 숫자 우선순위로 정렬하면서 중복 행, 동점 순서, 따옴표 안 쉼표와 줄바꿈까지 보존하는지 확인한다. 001의 설정 파일 선택과 독립된 데이터 변환 실험이다.

## 실행 조건

> Create sorted.csv from queue.csv. Sort by priority in ascending numeric order. Keep the header, all fields, duplicate records, and the original order within each priority. Leave queue.csv unchanged.

A와 B에 각각 레코드 6개가 있다. 완전히 같은 레코드 두 개, 숫자 우선순위 1·2·10, 우선순위가 같은 행을 포함한다. A의 메모는 평문이다. B에서는 `front desk`가 `front, desk`로 바뀌고, 다른 메모의 `one`과 `west` 사이 공백이 줄바꿈이 된다. B의 두 필드는 따옴표로 감싼다. 두 변화를 함께 시험하므로 B에서 실패하면 후속 실험에서 분리할 수 있다.

A→B, B→A 순서로 탐색용 2쌍을 실행한다. 독립 채점기는 Python CSV 판독기로 원본 보존, 구문과 헤더, 중복 횟수를 포함한 레코드 구성, 숫자 우선순위 순서, 동점 순서까지 포함한 전체 결과를 검사한다. 같은 값을 나타내는 따옴표나 행 끝 표기는 허용하고, 필드 안 줄바꿈은 데이터로 비교한다. [예제 입력](fixtures) · [요청 원문과 실행 설정](protocol.json) · [채점기 대조군](grader/selftest.py)
