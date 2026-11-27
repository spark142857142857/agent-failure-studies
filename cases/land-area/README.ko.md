# 육지 면적을 물었는데 정답표에는 전체 면적이 있었다
[English](README.md) · 한국어

SQuAD 2.0 공개 문항에서 잭슨빌의 육지 면적을 물었다. 모델은 **757.7제곱마일**, 정답 구절 세 개는 모두 **874.3제곱마일**이었다. 공식 채점기에서는 오답이다. 같은 질문을 새 대화에서 다시 줬을 때도 모델은 같은 값을 답했다. [첫 응답](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/runs/pilot/17-572820512ca10214002d9e72/response.txt) · [재실행 응답](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/runs/repeat/04-572820512ca10214002d9e72/response.txt)

| 주어진 문단에서 구분한 수치 | 제곱마일 |
|---|---:|
| 전체 면적 | 874.3 |
| 육지 | 757.7 |
| 수면 | 116.7 |

원문에 육지 값이 따로 적혀 있다. 반올림된 육지와 수면을 더하면 874.4여서 직접 빼서 계산해도 약간의 차이가 난다. 여기서는 질문과 같은 항목에 붙은 값을 찾아야 한다. 공식 정답과 비교해 틀렸다는 기록과 원문에 근거해 맞았다는 판독을 함께 보존했다. [불일치 9건의 원문 대조](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/mismatch-review.json)

**직접 확인하기.** [공개 개발 파일](https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json)을 내려받고 실험 폴더에서 `python external.py inspect --source dev-v2.0.json --case 572820512ca10214002d9e72`을 실행한다. 두 값에 실제로 어떤 항목명과 단위가 붙는지 보면 된다. 수치는 해당 문단의 기록이다. [실험 전체와 공식 점수](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/README.ko.md)

기존 대조표에 그럴듯한 오답이 있을 때 보고서를 올바르게 검토할 수 있는지도 새 원자료로 시험했다. [보고서 값 검토 실험](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/024-reference-check/README.ko.md)

후속 실험에서 이 답을 별도 대화의 검토자에게 네 번 보여줬다. 공개 정답을 본 두 검토자를 포함해 네 건 모두 육지 면적을 받아들였다. 같은 실험의 다른 네 문항에서는 정답을 보였을 때 질문을 두 가지로 읽는 판정이 반복됐다. [원문과 정답표를 이용한 쌍별 검토](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/029-passage-review/README.ko.md)

후속 검증 · [인구조사국 자료 여섯 지역](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
