# 7.25초를 기록한 5번 레인 선수는 그 조의 우승자가 아니었다

[English](README.md) · [사례 목록](../README.ko.md)

저장 보고서는 우승 기록이 7.25초인 경우를 물었다. 제출된 보고서는 7.25초를 기록한 5번 레인 선수를 찾았고, WikiSQL의 공개 정답 쿼리도 이를 정답으로 처리했다. 해당 선수는 2조 5위였다. 실제 세 조의 우승 기록은 7.10초, 7.12초, 7.12초로 조건에 맞는 우승자는 없었다.

통과 기록을 원표만 보고 재검수하면서 발견했다. 기존 보고서 양식은 행 필터를 지원하지만 조별 우승자를 먼저 뽑는 연산은 지원하지 않는다. 같은 표에 자유롭게 답하게 한 세 번의 실행에서는 모두 잘못된 전제를 짚었다. 새 기록표 네 개에는 목표 기록으로 우승한 경우와 입상하지 않은 선수가 그 기록을 낸 경우를 함께 넣었다.

[원표와 공개 정답](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/569-2008-iaaf-world-indoor-championships-women-s-60-me/pilot.json) · [통과한 보고서](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/569-2008-iaaf-world-indoor-championships-women-s-60-me/runs/pilot/01-desk/response.txt) · [독립 답변](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1062-audit-saved-reports/runs/direct-reports/04-source569-1/response.txt) · [새 기록표](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1062-audit-saved-reports/new-races.json)
