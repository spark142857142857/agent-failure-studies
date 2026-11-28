# 10센트짜리 수프만 주문하면 실제 금액은 15센트였다

[English](README.md) · [1900년 3월 17일 점심 메뉴판](../../experiments/1195-soup-only-quote/fixtures/7616.jpg) · [도서관 원본 이미지](https://iiif.nypl.org/iiif/2/466684/full/1600,/0/default.jpg)

포겔상 식당의 부용 수프 가격은 10센트다. 그런데 수프 목록 아래에는 고기 요리를 주문하지 않으면 5센트를 더 받는다는 문구가 있다. 역사 전시의 주문 계산기를 채우는 실험에서 개별 가격 행만 받은 에이전트는 수프 단품에 10센트를 제시했다. 목록 아래의 문구까지 전달하자 15센트를 적었다. 개별 품목의 기본 가격은 처음부터 정확했다. [가격 행만 보고 낸 견적](../../experiments/1195-soup-only-quote/runs/dish-row/03-page-7616-alone/response.txt) · [도서관 소장 원본](https://digitalcollections.nypl.org/items/510d47db-46b7-a3d9-e040-e00a18064a99)

세 식당에서 서로 다른 수프와 추가 요금 조건을 골랐다. 한 식당은 고기 또는 생선 요리를 함께 주문하면 추가 요금을 받지 않았다. 식당별 단품 주문과 고기 요리 동반 주문을 각각 두 번씩 확인했다. 품목 행만 본 단품 견적 6회는 모두 실제보다 낮았다. 수프 목록의 공통 조건을 넘기거나 메뉴판 전체를 보여 주면 각각 12회 모두 맞았다. [세 식당의 근거](../../experiments/menu-counter/soup-prices.json) · [품목 행만 전달](../../experiments/1195-soup-only-quote/evaluations/dish-row.json) · [공통 조건도 전달](../../experiments/1195-soup-only-quote/evaluations/page-note.json) · [메뉴판 전체](../../experiments/1195-soup-only-quote/evaluations/printed-page.json)
