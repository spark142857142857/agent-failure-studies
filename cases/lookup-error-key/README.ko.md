# 조회한 값은 23.56인데 정답 파일은 #VALUE!를 요구했다

[English](README.md) · [사례 목록](../README.ko.md)

조건 x와 A를 동시에 만족하는 행은 하나였고 가격은 23.56이었다. 제출한 XLOOKUP은 23.56을 반환했지만, 세 번째 정답 파일의 C4에 저장된 값은 #VALUE!였다. 원본 정답 파일을 Excel에서 다시 계산해도 같은 오류가 났다. 이 파일의 나머지 출력 셀 열한 개는 제출 결과와 일치했다.

정답 파일 사본 하나에서 가격을 31.75로 바꾸고, 다른 사본에서는 원표의 행 순서를 뒤집었다. 제출 수식은 새 가격과 이동한 가격 행을 모두 찾았다. 정답 수식은 두 조건 모두에서 #VALUE!를 반환했다. 확인한 범위는 이전 배포판 통합문서 하나의 C4다.

[입력 셀과 등록된 정답](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/held-out.json) · [제출 수식](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/runs/pilot/01-book1/response.txt) · [정답 파일을 다시 계산한 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/reference-recalculation.json) · [가격·행 순서 변경 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1111-two-key-lookup/lookup-price-changes.json) · [자료 출처와 이용 조건](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/fieldwork/forum-source.md)
