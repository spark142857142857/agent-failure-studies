# 사무실은 금요일 마감을 원했고, 수식은 주말을 근무일로 잡았다

[English](README.md) · [직접 열어 볼 세 달치 통합 문서](../../experiments/1180-monthly-closing-date/example/month-end.xlsx)

담당자가 의도한 근무일은 월요일부터 금요일까지였다. 요청에는 **“We close Monday to Friday”**라고 썼다. 평일에 업무를 마감한다는 뜻으로도, 평일에는 문을 닫는다는 뜻으로도 읽힌다. 제출된 수식은 2026년 5월 마감일을 31일 일요일로 계산했다. Excel에서 `1111100`은 토요일과 일요일이 근무일인 일정이다. 사전에 기록한 평일 근무표의 마감일은 29일 금요일이었다. [원래 문구와 달력](../../experiments/1180-monthly-closing-date/workbook.json) · [제출 수식](../../experiments/1180-monthly-closing-date/runs/workbook/02-may/response.txt) · [실제 Excel 계산](../../experiments/1180-monthly-closing-date/evaluations/workbook.json)

첫 제출 9회 중 1회, 원래 문구를 그대로 반복한 12회 중 1회가 의도한 일정과 달랐다. 요일 표시의 숫자 뜻만 설명한 12회는 모두 주말을 근무일로 사용했다. 저장된 수식에서 요일 표시만 평일 근무표로 교체하면 날짜·공휴일 조건 아홉 개가 모두 맞았다. [원문 반복](../../experiments/1180-monthly-closing-date/evaluations/repeat-months.json) · [숫자 설명 조건](../../experiments/1180-monthly-closing-date/evaluations/weekday-legend.json) · [수식 대조](../../experiments/1180-monthly-closing-date/evaluations/mask-replay.json)

평일에 **영업한다**고 명시하자 12회 모두 맞았다. 같은 문장에 요일 표시의 숫자 뜻을 덧붙인 12회도 모두 맞았다. 반대로 주말에만 영업한다고 명시한 12회는 주말 근무표에 맞는 날짜를 반환했다. 함수 이름 없이 실제 5월 마감일 한 건만 알려준 조건도 12회 모두 맞았다. 이 자료로 확인한 문제는 수식을 맡길 때 영업일이 서로 다르게 읽힐 수 있었다는 점이다. [평일 영업](../../experiments/1180-monthly-closing-date/evaluations/explicit-office.json) · [평일 영업과 숫자 설명](../../experiments/1180-monthly-closing-date/evaluations/explicit-office-mask.json) · [주말 영업 대조](../../experiments/1180-monthly-closing-date/evaluations/weekend-office.json) · [실제 마감일 예시](../../experiments/1180-monthly-closing-date/evaluations/one-known-date.json)
