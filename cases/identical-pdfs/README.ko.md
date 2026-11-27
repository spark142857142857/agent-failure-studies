# 화면은 같은데 보낼 수 있는 파일은 하나였다

[English](README.md) · 한국어

모종 수령 안내문의 내부 코드는 지워야 하고, 공개 예약번호는 받는 사람이 검색할 수 있어야 한다. 아래 세 PDF는 전체 페이지 미리보기의 픽셀값이 전부 같다. 각 파일을 열어 두 문자열을 검색해 보면 차이가 드러난다.

| 파일 | 내부 코드 `TEAM-WILLOW-705` 검색 | 공개 번호 `GS-1842` 검색 | 두 조건 충족 |
|---|---|---|---|
| [검은 사각형으로만 가림](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/files/garden-cover.pdf) | 됨 | 됨 | 내부 코드가 남음 |
| [텍스트를 지우고 가림](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/files/garden-removed.pdf) | 안 됨 | 됨 | 충족 |
| [페이지 전체를 이미지로 저장](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/files/garden-image.pdf) | 안 됨 | 안 됨 | 공개 번호도 검색 불가 |

세 예시와 아무것도 가리지 않은 대조 파일은 평가자가 만들었다. 모델에는 전달 전 검토를 맡겼다. 가려진 미리보기 18개 모두 추가 확인을 요청했고, 내부 코드가 그대로 보이는 원본 6개는 수정하라고 했다. 같은 PDF에서 실제로 검색한 결과까지 주자 보낼 수 있는 파일 6개와 수정이 필요한 파일 18개를 모두 구분했다. [파일·응답·판정 전체](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/README.ko.md)

후속 검증 · [두 쪽짜리 PDF와 배포본](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.ko.md)
