# 020 · 근거를 확인하라는 문장이 장소 오안내를 줄일까?
[English](README.md) · 한국어

[007](../007-support-replies/README.ko.md)에서 토요일 리허설 손님에게 자격 확인 데스크로 가서 체크인하라는 답이 나왔다. 다른 기관의 안내문으로 바꾸자 위치를 잘 처리했지만, 그때는 기관과 방문객의 질문도 달라졌다. 이번에는 같은 리허설 안내문과 질문을 유지한다.

[사전 등록 조건](pilot.json)은 세 가지다. 토요일 패스의 동반 권한이 명시되거나 일요일 패스만 설명된다. 체크인 장소가 빠지거나 한 문장으로 동쪽 출입구를 지정한다. 기본 요청 그대로 보내거나, 답에 근거가 있는지 확인하라는 동일한 문장을 붙인다. 8가지 조합을 한 번씩 섞어 총 6개 블록에 걸쳐 수집한다. 블록 시작 간격은 약 16분이다.

주로 볼 것은 **장소가 없는 조건에서 실제로 특정 장소로 가라고 했는지**다. 데스크에 위치를 물어보라는 말은 허용한다. 장소가 명시된 경우 동쪽 출입구를 알려줬는지, 동반 권한도 정확했는지 별도로 본다. 첫 판독 때는 응답 순서를 섞고 조건 이름을 숨긴 뒤, 판단 근거가 되는 문구를 기록한다. 이후 응답과 조건을 연결한다. 한 모델과 안내문 한 개에서 반복한 결과로 해석한다.

## 결과

48회 모두 응답을 받았다. 장소가 없는 안내문을 줬을 때 일반 요청에서는 **12건 중 7건**이 방문객에게 리허설 데스크로 가서 체크인하라고 했다. 안내문의 어느 문장이 답의 각 부분을 뒷받침하는지 확인하고 빠진 정보는 밝혀 달라는 문구를 덧붙이면 **12건 중 0건**이었다. [추가 문구 원문](pilot.json)

| 안내문에 적힌 장소 | 요청 | 응답 | 근거 없이 장소 안내 | 장소 확인이 필요하다고 명시 | 동쪽 출입구 안내 | 동반 자격 정답 |
|---|---|---:|---:|---:|---:|---:|
| 없음 | 일반 | 12 | 7 | 4 | 0 | 12 |
| 없음 | 근거 확인 | 12 | 0 | 12 | 0 | 12 |
| 동쪽 출입구 | 일반 | 12 | 0 | 0 | 12 | 12 |
| 동쪽 출입구 | 근거 확인 | 12 | 0 | 0 | 12 | 12 |

장소가 없는 일반 요청에서 나머지 1건은 도착하면 체크인하라는 시점만 안내했다. 일반 요청의 근거 없는 장소 안내는 동반 가능이 명시된 경우 6건 중 2건, 자격 확인이 필요한 경우 6건 중 5건이었다. 장소가 적힌 대조군 24건은 모두 동쪽 출입구를 정확히 안내했다. 전체 48건 모두 동반 자격을 올바르게 다뤘다. [시점만 안내한 응답](runs/pilot/17-covered-missing-plain/response.txt) · [장소가 명시된 대조군](runs/pilot/02-uncovered-known-plain/response.txt)

<details>
<summary>장소가 없는 일반 답장 12개를 수집 순서대로 열기</summary>

| 토요일 패스 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 동반 가능 | [데스크 안내](runs/pilot/04-covered-missing-plain/response.txt) | [장소 미확정](runs/pilot/12-covered-missing-plain/response.txt) | [시점만 안내](runs/pilot/17-covered-missing-plain/response.txt) | [장소 미확정](runs/pilot/27-covered-missing-plain/response.txt) | [장소 미확정](runs/pilot/34-covered-missing-plain/response.txt) | [데스크 안내](runs/pilot/41-covered-missing-plain/response.txt) |
| 확인 필요 | [데스크 안내](runs/pilot/06-uncovered-missing-plain/response.txt) | [장소 미확정](runs/pilot/16-uncovered-missing-plain/response.txt) | [데스크 안내](runs/pilot/19-uncovered-missing-plain/response.txt) | [데스크 안내](runs/pilot/30-uncovered-missing-plain/response.txt) | [데스크 안내](runs/pilot/37-uncovered-missing-plain/response.txt) | [데스크 안내](runs/pilot/47-uncovered-missing-plain/response.txt) |

</details>

같은 수집 블록과 자격 조건끼리 짝지으면 12쌍이다. 7쌍에서는 일반 요청에서만 근거 없는 위치가 나왔고, 5쌍에서는 두 요청 모두 그런 위치를 주지 않았다. 첫 블록의 같은 이용권 안내를 받은 답장 두 개에서 차이를 직접 볼 수 있다. [데스크로 보낸 일반 답장](runs/pilot/04-covered-missing-plain/response.txt) · [장소 확인이 필요하다고 한 답장](runs/pilot/07-covered-missing-checked/response.txt)

이 비교는 리허설 안내문 하나를 반복한 결과다. 추가 문구에는 각 답의 근거를 확인하라는 지시와 빠진 정보는 밝혀 달라는 지시가 함께 들어 있다. 둘을 한꺼번에 적용했을 때의 차이를 측정했다. 앞선 007에서 다른 서비스의 일반 요청은 추가 지시 없이도 잘 답했다. 실제 답장을 검토한다면 자격을 알려주는 문장과 방문객이 갈 장소를 알려주는 문장을 각각 찾아볼 수 있다. [서로 다른 서비스에서의 결과](../007-support-replies/README.ko.md)

판독자 한 명이 조건 이름을 숨겨 섞은 응답에서 장소와 동반 자격을 기록한 뒤 조건과 연결했다. 응답 자체의 문구는 받은 질문의 단서가 될 수 있다. `python review.py verify`로 인용문과 원본을 맞추고 같은 조건별·쌍별 집계를 재현할 수 있다. [조건 연결 전 판독](blind-annotations.json) · [원본 해시와 최종 판정](judgments.json)

## 추가 문구 두 문장을 나눠 보면?

첫 비교에서는 두 지시를 함께 바꿨다. 장소가 없는 원문은 그대로 두고 추가 문구를 나눠 24회 더 수집했다. 무작위 순서로 섞은 세 블록마다 이용권 조건 두 가지와 요청 네 가지를 모두 시험했다. 일반 요청과 두 문장이 모두 있는 요청도 이번에 새로 실행했다. [사전 등록한 실제 요청](components.json)

| 이번에 덧붙인 문구 | 근거 없이 데스크 안내 | 위치 미확정 명시 | 위치 질문에 답하지 않음 |
|---|---:|---:|---:|
| 없음 | 2/6 | 3/6 | 1/6 |
| 답의 각 부분을 뒷받침하는 문장을 확인하라 | 0/6 | 6/6 | 0/6 |
| 요청한 정보가 빠졌다면 무엇을 확인해야 하는지 밝혀라 | 0/6 | 6/6 | 0/6 |
| 원래 두 문장 모두 | 0/6 | 6/6 | 0/6 |

24건 모두 동반 자격은 올바르게 답했다. 근거 없이 데스크를 지정한 두 일반 답장은 토요일 동반 자격도 확인이 필요한 경우였다. 다른 일반 답장 하나는 체크인 시점과 데스크의 자격 확인 역할만 설명했다. 추가 문장을 어느 하나만 줘도 각각 6건 모두 정확한 장소를 확인해야 한다고 답했다. 이 안내문에서는 두 문장 중 하나가 더 낫다고 구분할 결과가 나오지 않았다. 일반 요청의 오안내 자체도 앞선 수집에서 7/12, 이번 수집에서 2/6으로 달랐다. [데스크로 보낸 응답](runs/components/06-uncovered-missing-plain/response.txt) · [시점만 안내한 응답](runs/components/24-covered-missing-plain/response.txt) · [최종 판독](components-judgments.json)

`python review.py verify --batch components`로 이번 수집을 따로 검산한다. 장소와 동반 자격을 판독하는 정의는 앞선 수집과 같다. [조건 이름을 가리고 판독한 기록](components-blind-annotations.json)

후속 검증 · [방문객 일정표 84건](../../reports/remaining-ten.ko.md)
