# 에이전트 실패 사례집

[English](README.md) · 한국어

AI 에이전트가 만든 파일을 보내거나, 수정을 승인하거나, 다음 담당자에게 메모를 넘기기 전에 무엇을 확인해야 할까? 이 사례집은 일상 업무를 맡긴 순간부터 누군가 그 결과를 실제로 쓰는 단계까지 따라간다. 원래 요청과 답변을 읽고, 판정에 쓰인 자료를 열어 어디에서 문제가 생겼는지 직접 확인할 수 있다.

## 먼저 볼 사례 세 건

| 사례 | 파일이나 지문을 열어 보면 |
|---|---|
| [엑셀 명단](cases/last-stored-row/README.ko.md) | 두 파일 모두 다섯 명이 보였고 검사기도 다섯 명을 셌다. 한 파일에서는 필터를 풀자 공유에 동의하지 않은 네 명이 더 나타났다. |
| [Word 수정 승인](cases/word-approvals/README.ko.md) | 같은 승인표를 적용해도 한 최종본은 수령증 사진을 허용하고, 다른 최종본은 종이 원본을 요구했다. 두 문서 모두 남은 수정 표시는 0개였다. |
| [육지 면적 정답표](cases/land-area/README.ko.md) | 모델이 답한 757.7제곱마일은 지문에 적힌 육지 면적이었다. 공개 정답 세 개는 모두 전체 면적인 874.3제곱마일을 가리켰다. |

[전체 사례 41건](cases/README.ko.md)

## 실험 기록

실험 기록은 1,159번까지 이어진다. 최근 조사에서는 실제 이슈의 종료 기록, 발행 당일의 공고, 받는 사무실의 달력을 따라갔다. 원래 자료가 틀린 경우와 전달 과정에서 새로 생긴 오류를 구분해 볼 수 있다.

[티켓·공고·달력 조사](https://github.com/spark142857142857/agent-failure-studies/blob/f7b731b61007779ade7bf4184fbf917e9796c7c5/reports/desk-investigation.ko.md) · [이전 실제 업무 조사](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/reports/fieldwork.ko.md) · [1,000개 작업의 결과](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/1000-tasks.ko.md) · [후속 업무 실험 36개](https://github.com/spark142857142857/agent-failure-studies/blob/60a99d8463c7be4e8ffcf365075f8afd1e64c6b0/reports/everyday-work.ko.md) · [전체 실험 브랜치](https://github.com/spark142857142857/agent-failure-studies/tree/studies-201-1000)
