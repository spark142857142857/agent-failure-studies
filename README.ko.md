# 에이전트 실패 사례집

[English](README.md) · 한국어

AI 에이전트가 만든 파일을 보내거나, 수정을 승인하거나, 다음 담당자에게 메모를 넘기기 전에 무엇을 확인해야 할까? 이 사례집은 일상 업무를 맡긴 순간부터 누군가 그 결과를 실제로 쓰는 단계까지 따라간다. 원래 요청과 답변을 읽고, 판정에 쓰인 자료를 열어 어디에서 문제가 생겼는지 직접 확인할 수 있다.

## 먼저 볼 사례 세 건

| 사례 | 파일이나 지문을 열어 보면 |
|---|---|
| [엑셀 명단](cases/last-stored-row/README.ko.md) | 두 파일 모두 다섯 명이 보였고 검사기도 다섯 명을 셌다. 한 파일에서는 필터를 풀자 공유에 동의하지 않은 네 명이 더 나타났다. |
| [Word 수정 승인](cases/word-approvals/README.ko.md) | 같은 승인표를 적용해도 한 최종본은 수령증 사진을 허용하고, 다른 최종본은 종이 원본을 요구했다. 두 문서 모두 남은 수정 표시는 0개였다. |
| [육지 면적 정답표](cases/land-area/README.ko.md) | 모델이 답한 757.7제곱마일은 지문에 적힌 육지 면적이었다. 공개 정답 세 개는 모두 전체 면적인 874.3제곱마일을 가리켰다. |

[전체 사례 50건](cases/README.ko.md)

## 실험 기록

실험 기록은 1,198번까지 이어진다. 최근 조사에서는 대여소가 실제로 반납을 받는지, 엑셀이 어느 날을 마감일로 계산하는지, 전사된 숫자가 원문과 일치하는지 확인했다.

[원문 대조와 업무 전달 조사](https://github.com/spark142857142857/agent-failure-studies/blob/studies-201-1000/reports/counter-investigation.ko.md) · [티켓·공고·달력 조사](https://github.com/spark142857142857/agent-failure-studies/blob/studies-201-1000/reports/desk-investigation.ko.md) · [이전 실제 업무 조사](https://github.com/spark142857142857/agent-failure-studies/blob/studies-201-1000/reports/fieldwork.ko.md) · [1,000개 작업의 결과](https://github.com/spark142857142857/agent-failure-studies/blob/studies-201-1000/reports/1000-tasks.ko.md) · [후속 업무 실험 36개](https://github.com/spark142857142857/agent-failure-studies/blob/studies-201-1000/reports/everyday-work.ko.md) · [전체 실험 브랜치](https://github.com/spark142857142857/agent-failure-studies/tree/studies-201-1000)

로컬 사본에서는 `studies-201-1000` 브랜치의 `cases/README.ko.md`를 열고 사례 제목을 선택하면 근거 자료를 찾을 수 있다. [전체 기록의 사례 목록](https://github.com/spark142857142857/agent-failure-studies/blob/studies-201-1000/cases/README.ko.md)
