# 30피트 옆 각주가 붙어 303피트로 입력됐다

[English](README.md)

옐로스톤의 2027년 안내표에는 슬라우 크리크의 차량 길이 제한이 30으로 적혀 있고 그 오른쪽에 위첨자 3이 붙는다. 일반 텍스트로 복사하자 두 숫자가 붙었다. 길이와 각주 번호를 별도 열에 입력해 달라는 요청에 한 응답은 길이를 303피트로 쓰고 각주를 비웠다. [공원 원문](https://www.nps.gov/yell/planyourvisit/campgrounds.htm) · [원본 두 필드](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/park-counter/vehicle-limit-cells.json) · [303이 들어간 응답](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1186-campground-footnote-import/runs/plain-export/10-slough-creek/response.txt)

슬라우 크리크를 다시 읽혔을 때는 30과 각주 3을 복원했다. 반면 페블 크리크에서는 숫자 제한 없이 각주 2만 붙은 칸을 두 번 모두 2피트라고 적었다. 11개 행을 두 번씩 처리한 결과, 일반 텍스트에서는 길이 오류가 세 번 나왔고 위첨자를 보존한 입력에서는 22회 모두 길이와 각주를 바르게 나눴다. [일반 텍스트 결과](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1186-campground-footnote-import/evaluations/plain-export.json) · [위첨자를 보존한 결과](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1186-campground-footnote-import/evaluations/tagged-export.json)

별도 요청에서는 숫자가 붙어 버린 셀과 공원 원문 링크를 함께 주고 직접 확인하도록 했다. 원문 조회가 가능한 12회에서 모두 인쇄된 길이와 각주 번호를 올바른 칸에 넣었다. [원문 조회 결과](https://github.com/spark142857142857/agent-failure-studies/blob/2363f727965103c029c8f48a3b3f835deceef577/experiments/1186-campground-footnote-import/evaluations/publisher-link.json)
