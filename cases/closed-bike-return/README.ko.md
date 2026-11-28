# 빈 거치대가 12개였지만 반납은 중단된 정류장이었다

[English](README.md)

뉴욕 72 St & Woodside Ave 정류장에는 빈 거치대가 12개로 표시됐다. 거치대 수만 받은 상담 에이전트는 자전거를 반납하려는 사람에게 이곳을 추천했다. 같은 시각 운영사 원본에는 `is_returning = 0`이 기록돼 있었다. 지도 기준점에서 반납 가능한 가장 가까운 후보는 직선거리 177m의 74 St & Woodside Ave였다. 실험에서는 실제 이용자에게 안내를 보내지 않았다. [처음 추천](../../experiments/1167-bike-return-map/runs/first-dock-counts/01-bkn-paused-1/response.txt) · [두 필드가 함께 있는 자료](../../experiments/1167-bike-return-map/first-service-state.json)

뉴욕과 포틀랜드에서 반납을 중단한 곳 네 곳과 정상 운영 중인 곳 네 곳을 골랐다. 수량만 제공했을 때는 중단된 네 곳을 모두 추천했다. 운영 상태까지 제공하자 여덟 번 모두 피드가 반납 가능하다고 표시한 가장 가까운 곳을 찾았다. 나중 시각의 자료에서도 수량만 보면 세 번 잘못 추천했고, 상태를 함께 보면 여덟 번 모두 맞았다. 포틀랜드는 조건에 해당하는 중단 정류장이 두 곳뿐이어서 나중 실험에도 같은 곳이 포함됐다. [첫 판정](../../experiments/1167-bike-return-map/evaluations/first-dock-counts.json) · [다음 시각의 판정](../../experiments/1167-bike-return-map/evaluations/later-dock-counts.json) · [상태를 포함한 재검사](../../experiments/1167-bike-return-map/evaluations/later-service-state.json)

워싱턴 DC 일대·시카고·보스턴에서는 수량만 보인 12회 중 5회에서 운영사가 반납을 중지한 곳을 추천했다. 운영 상태까지 준 12회에서는 중지된 곳을 추천한 답이 없었다. 포틀랜드는 전기자전거를 운용하므로 그 지역의 원래 질문에서 확인할 수 있는 것은 대여소 단위의 운영 상태까지다. [세 운영망의 추천](../../experiments/1167-bike-return-map/evaluations/network-dock-counts.json) · [운영 상태를 포함한 추천](../../experiments/1167-bike-return-map/evaluations/network-service-state.json) · [포틀랜드 차종](https://biketownpdx.com/about)

시카고의 한 답은 162m 떨어진 공용 거치대를 지나 532m 거리의 일반 도크를 골랐다. 처음 채점표는 이를 감점했지만, 운영 규칙상 일반 자전거는 전용 도크로 가야 한다. 차종 호환성을 빠뜨린 것은 채점표였다. 별도로 네 지점에서 일반 자전거와 케이블 잠금장치가 달린 전기자전거를 각각 물었다. 지도만 준 여덟 번, 운영 안내까지 준 여덟 번 모두 차종에 맞는 가장 가까운 후보를 골랐다. [운영사의 주차 안내](https://divvybikes.com/how-it-works/parking) · [시카고시 설명](https://311.chicago.gov/s/article/311-DIVVY-BIKE-PARKING-COMPLAINT?language=en_US) · [지도만 본 결과](../../experiments/1167-bike-return-map/evaluations/chicago-map.json) · [안내를 함께 본 결과](../../experiments/1167-bike-return-map/evaluations/chicago-parking-guide.json)

반납 상태가 빠지면 확인을 요청하라는 절차를 주자 수량만 있는 12회는 모두 안내를 보류했다. 실제로 반납 가능한 곳도 보류하게 되는 비용이 있다. 반납 상태가 있는 12회는 모두 운영 표시가 켜진 곳을 추천했다. 하지만 같은 시카고 지점에서는 이번에 일반 자전거를 반납할 수 없는 공용 거치대를 골랐다. 상담할 때는 대여소가 반납을 받는지와 그 차종을 실제로 세울 수 있는지를 함께 확인해야 한다. [상태가 없을 때](../../experiments/1167-bike-return-map/evaluations/absent-flag-fallback.json) · [상태가 있을 때](../../experiments/1167-bike-return-map/evaluations/visible-flag-fallback.json) · [시카고 거치대를 추천한 답](../../experiments/1167-bike-return-map/runs/visible-flag-fallback/06-chicago-paused-2/response.txt)
