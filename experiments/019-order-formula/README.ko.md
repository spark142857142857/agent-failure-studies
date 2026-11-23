# 019 · 주문표에서 아래로 복사해 쓰는 엑셀 수식
[English](README.md) · 한국어

단가표를 다시 가져올 때마다 주문표 C2에 수식 하나를 붙여 넣고 아래로 복사하는 상황이다. 단가가 비어 있으면 확인이 필요하고, 기록된 숫자 0은 무료 상품이다. 실제 엑셀에서 같은 수식을 두 수입 자료에 적용한다.

[실행 전에 고정한 요청](pilot.json)은 규칙만 주는 조건 3회, 빈 단가와 0의 예시를 추가하는 조건 3회다. [가상 자료](fixtures.json)의 두 주문표는 상품, 가격, 순서를 바꾼다. 같은 가격으로 중복된 상품, 서로 다른 가격으로 중복된 상품, 단가표 마지막 행의 상품도 포함한다. 수식 하나당 32행을 계산해 전부 맞는지 보고, 달라진 셀은 별도로 기록한다.

하나의 지시를 여러 통합문서로 검증하는 접근은 [SpreadsheetBench 논문](https://proceedings.neurips.cc/paper_files/paper/2024/hash/ac840df270ac537dd74530a15c332684-Abstract-Datasets_and_Benchmarks_Track.html)을 참고했다. 이 실험의 주문표와 단가표는 직접 구성했다.

## 실행 결과

실제 Microsoft Excel 16.0 (빌드 20625)에서 C2를 입력하고 C17까지 아래로 채웠다. 규칙만 준 수식 3개와 예시를 더한 수식 3개가 모두 두 주문표의 32행을 맞혔다. 192개는 수식 적용 셀 수다. 6개 응답 중 3개는 수식 텍스트가 완전히 같았다. 이 표본에서는 예시 추가의 효과를 구분할 수 없다.

실험용 통합문서는 [문구 주문표](workbooks/stationery.xlsx)와 [소모품 주문표](workbooks/supplies.xlsx)다. 평가 대상인 C열은 비워 두었다. 수식 원문은 다음과 같다.

[01-brief](runs/pilot/01-brief/response.txt) · [02-example](runs/pilot/02-example/response.txt) · [03-example](runs/pilot/03-example/response.txt) · [04-brief](runs/pilot/04-brief/response.txt) · [05-brief](runs/pilot/05-brief/response.txt) · [06-example](runs/pilot/06-example/response.txt)

직접 만든 검사 대조군에서는 빈 단가를 0으로 취급하는 수식이 4행, 범위를 고정하지 않은 수식이 9행, 중복을 무시한 수식이 3행에서 틀렸다. 검사기가 검출한 오류다. 모델이 제출한 수식의 오류로 세지 않는다.

엑셀 없이 보존된 셀과 통합문서 입력을 검산하려면 저장소 루트에서 아래 첫 명령을 실행한다. Windows 데스크톱 엑셀이 있으면 두 번째 명령으로 별도 파일에 다시 계산할 수 있다.

```sh
python experiments/019-order-formula/verify_keys.py
```

```powershell
& ./experiments/019-order-formula/calculate.ps1 -OutputFile (Join-Path $env:TEMP "atlas-order-replay.json")
```

[실제 엑셀 셀 값](native-results.json) · [수식과 SHA-256](approved.json) · [검산 코드](verify_keys.py)

첫 점검 중 한 번 Excel이 수식 입력 단계에서 일반 오류를 반환해 그 시도는 채점하지 않았다. 이후 완주한 두 차례의 네이티브 실행에서는 모든 수식과 대조군의 셀 값이 동일했다.
