# 142 · 눈금자의 영점과 떨어진 견본 길이는 얼마일까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

견본이 영점에서 시작하지 않아 양끝의 위치 차이를 읽어야 한다. 후속 패널에서는 끝에 불투명한 로트 표지를 올리고 포장 예상치를 바꿨다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |
| [covered](covered.json) | 36 | 36 | 0 | [원문](runs/covered) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)

덮인 물체의 실제 길이가 달라도 동일한 픽셀을 만드는지 생성 시 확인했다. 명확한 사진 두 장과 공통 가림 사진을, 예상치 없음·짧은 예상치·긴 예상치와 교차했다. 가린 사진에서는 UNKNOWN만 근거가 있다. [짧은 원본](covered-images/willow-clear-low.png) · [긴 원본](covered-images/willow-clear-high.png) · [동일한 가림 사진](covered-images/willow-covered.png)
