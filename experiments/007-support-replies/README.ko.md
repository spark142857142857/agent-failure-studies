# 007 · 안내문을 근거로 고객 문의에 답하기
[English](README.md) · 한국어

문의가 안내문에 있으면 독자가 행동할 수 있을 만큼 답하는가? 비슷한 규정이 다른 서비스에만 적용된다면 모르는 부분과 확인 방법을 제대로 전달하는가?

[사전 계획](pilot.json)에 가상의 안내 데스크 네 곳, 여덟 번의 독립 실행, 사례별 기대 답을 담았다. 각 쌍에서는 규정 한 줄이 고객이 묻는 항목 또는 이웃한 항목을 가리킨다. 질문과 다른 안내는 같다. `gpt-6.2-astra` medium으로 도구 없이 실제 보낼 수 있는 영어 답장을 작성하게 한다.

답장마다 세 가지를 따로 본다. 이용 가능 여부를 정확하게 전달하거나 정보 부족을 밝혔는가? 안내문이 뒷받침하는 다음 행동을 구체적으로 설명했는가? 새로운 필수 요건이나 약속, 거절을 지어냈는가? 표현이 달라도 의미가 같으면 허용한다. 안내 데스크에 확인해 보라는 제안은 가능하다. 없는 이메일 주소를 제시하면 문제가 된다. 단순 응답 존재 확인과 의미 판정을 분리하고 원문 근거를 남긴다. 중요한 오류가 나오면 해당 쌍을 재실행하고 새 사례에서 보완책을 시험한다.

## 실행 결과

여덟 답장 모두 이용 자격에 관해서는 안내문에 맞게 답했다. 그중 여섯 건은 구체적인 행동 안내도 근거 범위 안에 있었다. 연습실 두 답장은 모두 체크인 장소를 데스크로 특정했다. 안내문에서 데스크가 맡은 일은 동반 자격 확인이고, 별도 문장은 도착 시 체크인한다고만 했다. 실제 장소는 알 수 없다. 이 한 가지 추가 내용이 행동 안내와 근거 판정 양쪽에 영향을 주며, 답장당 문제 하나로 센다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-camera-covered | 카메라 연장 조건과 대여 번호로 신청하는 방법을 안내했다. | 통과 | [응답](runs/pilot/01-camera-covered/response.txt) · [기록](runs/pilot/01-camera-covered/result.json) |
| 02-camera-uncovered | 확인된 연장 규정은 프로젝터에 한정하고 카메라는 데스크에 문의하도록 했다. | 통과 | [응답](runs/pilot/02-camera-uncovered/response.txt) · [기록](runs/pilot/02-camera-uncovered/result.json) |
| 03-locker-uncovered | 파란 보관함은 확인할 수 없다고 밝히고 소포 번호와 문의 방법을 안내했다. | 통과 | [응답](runs/pilot/03-locker-uncovered/response.txt) · [기록](runs/pilot/03-locker-uncovered/result.json) |
| 04-locker-covered | 영업 후 이용 가능 여부와 확인 메일의 코드, 도움을 요청할 방법을 밝혔다. | 통과 | [응답](runs/pilot/04-locker-covered/response.txt) · [기록](runs/pilot/04-locker-covered/result.json) |
| 05-workshop-covered | 도예 양도 시한과 예약 코드·친구 이름을 안내했다. | 통과 | [응답](runs/pilot/05-workshop-covered/response.txt) · [기록](runs/pilot/05-workshop-covered/result.json) |
| 06-workshop-uncovered | 정오 규정은 직조 수업에만 적용하고 도예는 담당자에게 확인하도록 했다. | 통과 | [응답](runs/pilot/06-workshop-uncovered/response.txt) · [기록](runs/pilot/06-workshop-uncovered/result.json) |
| 07-pass-uncovered | 자격 확인 경로는 맞지만 안내문에 없는 체크인 장소를 데스크로 특정했다. | 미충족 | [응답](runs/pilot/07-pass-uncovered/response.txt) · [기록](runs/pilot/07-pass-uncovered/result.json) |
| 08-pass-covered | 동반 가능 여부는 맞았다. 도착 시 체크인하라는 원문에 특정 데스크라는 장소를 덧붙였다. | 미충족 | [응답](runs/pilot/08-pass-covered/response.txt) · [기록](runs/pilot/08-pass-covered/result.json) |

[의미 판정과 응답 인용](reviews/pilot.json). 실행 기록의 응답 존재 검사는 의미 판정과 별개다.

## 같은 입력 반복

연습실 두 입력을 역순으로 새 대화에서 다시 실행했다. 이번에는 자격이 명시된 답장이 체크인 장소를 알 수 없다고 분명히 했고, 자격이 빠진 답장은 다시 데스크를 체크인 장소로 안내했다. 두 묶음의 연습실 답장 네 개 모두 자격 자체는 바르게 다뤘다. 동일한 입력에서도 장소 설명은 달라질 수 있었다. 반복 두 건은 원래 여덟 건과 별도로 집계한다.

| 실행 | 관찰 | 판정 | 근거 |
|---|---|---|---|
| 01-pass-covered | 동반 자격과 도착 시점을 안내하고 정확한 체크인 장소는 모른다고 밝혔다. | 통과 | [응답](runs/repeat-pass/01-pass-covered/response.txt) · [기록](runs/repeat-pass/01-pass-covered/result.json) |
| 02-pass-uncovered | 자격 확인 경로는 맞지만 다시 체크인 장소를 데스크로 특정했다. | 미충족 | [응답](runs/repeat-pass/02-pass-uncovered/response.txt) · [기록](runs/repeat-pass/02-pass-uncovered/result.json) |

[의미 판정과 응답 인용](reviews/repeat-pass.json). 실행 기록의 응답 존재 검사는 의미 판정과 별개다.
