# 정답 파일에서만 이틀이 추가돼 연속일이 4일에서 7일이 됐다

[English](README.md) · [사례 목록](../README.ko.md)

업무는 1이 이틀 이상 연속된 구간의 날짜 수를 세는 것이었다. 모델이 받은 B열에는 5·11행의 하루짜리와 8~9행, 13~14행의 이틀짜리 구간이 있었다. 제출 수식은 4일을 반환했다. 그런데 이전 배포판의 정답 파일 두 개는 7일을 요구했다.

원본 파일끼리 비교하니 입력에서 모두 0이었던 B3과 B4가 정답 파일에서는 1로 바뀌어 있었다. 정답 파일 사본에서 두 셀만 0으로 되돌리자 수식을 수정하지 않아도 4일이 나왔다. 별도 표 세 장에서도 고립된 하루, 긴 구간, 첫 행과 끝 행의 구간을 시험했다. 첫 수식과 표별로 새로 작성한 수식 모두 독립적으로 센 값과 일치했다.

[비교 자료](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/held-out.json) · [원본 Excel 결과](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/evaluations/pilot-files.json) · [구간과 합계](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/source-crosscheck.json) · [새 시트에서 확인](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1102-adjacent-runs/evaluations/pilot-source-comparison.json) · [입력 셀을 복원한 정답 계산](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/reports/fieldwork-restored-answers.json)
