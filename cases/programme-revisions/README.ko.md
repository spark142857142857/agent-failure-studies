# 주최자는 301호로 옮겼는데 내 일정표에는 왜 246호가 남았을까?

[English](README.md) · 한국어

FOSS4G Europe 2024는 6월 26일에 0.9와 0.10 두 버전의 일정을 공개했다. 새 버전에서 FDLWYB 세션은 **7월 4일 14:30, GEOCAT (301)**로 바뀌었다. 이전 약속은 **15:25, QFieldCloud (246)**였다. 같은 개정에서 A3NPA8 세션은 목록에서 빠졌다. 두 변경 모두 주최자의 실제 공개 기록에 있다. [주최자의 변경 공지](https://talks.osgeo.org/foss4g-europe-2024/schedule/changelog/) · [0.9의 네 세션](../../experiments/053-conference-updates/example/0.9.csv) · [0.10의 같은 네 세션](../../experiments/053-conference-updates/example/0.10.csv)

두 파일을 받은 안내 데스크에서 버전 표기를 소수로 변환해 비교하자 0.9가 0.10보다 큰 값이 됐다. 그렇게 저장한 참가자 일정표에는 이전 방과 시각이 남고, 목록에서 빠진 세션도 그대로 실렸다. 버전의 각 부분을 정수로 비교한 파일에서는 두 행이 모두 최신 상태였다. 두 CSV를 열고 FDLWYB를 찾아보면 된다. 변동이 없던 다른 두 행은 두 파일에서 똑같다. [잘못 저장한 일정표](../../experiments/053-conference-updates/example/decimal-itinerary.csv) · [최신 일정표](../../experiments/053-conference-updates/example/components-itinerary.csv)

실제 행사의 일정 변경으로 안내 데스크를 재현하고 프로그램이 저장한 결과를 관찰했다. 주최 측이 실제로 잘못 안내했거나 참가자가 잘못 찾아갔는지는 이 자료에서 확인할 수 없다. 저장소 루트에서 `python experiments/053-conference-updates/version_order.py`를 실행하면 인터넷 연결 없이 비교를 재현할 수 있다. [공식 발행본 13개와 전체 실험](../../experiments/053-conference-updates/README.ko.md)

안내를 맡긴 모델은 답변 153개 모두 최신 일정으로 작성했다. 모델이 제안한 SQL 8개도 실제 실행에서 모든 행을 맞혔다. 한편 새 일정에 없는 세션을 이전 배포본에서 찾아 채우는 대조 쿼리는 철회된 세션 코드 8개를 되살렸다. 전체 일정을 교체 배포하는 상황에서는 어느 배포본을 따를지 먼저 정한 다음 그 안에서 약속을 찾아야 한다. [안내 데스크 답변](../../experiments/053-conference-updates/evaluations/pilot.json) · [되살아난 세션과 쿼리 실행 결과](../../experiments/053-conference-updates/queries.ko.md)

전체 배포본과 변경 공지를 구분하면 첫 일정표 16개가 모두 맞았다. 후속 분기 비교에서 부모 버전을 따라가면 24/24개를 올바르게 작성하거나 보류했고, 시간순 적용은 8/24개만 맞았다. [새 비교 조건](../../experiments/053-conference-updates/release-chain.json) · [저장 결과](../../experiments/053-conference-updates/release-branches.json) · [다섯 사례 보고서](../../reports/five-recipient-transfers.ko.md)
