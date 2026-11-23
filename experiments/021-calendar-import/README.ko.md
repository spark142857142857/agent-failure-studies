# 021 · 해외 워크숍 일정을 캘린더 파일로 바꾸기
[English](README.md) · 한국어

뉴욕·런던·서울·시드니에서 열린다고 가정한 2025년 일정 네 개를 쓴다. 각 일정에는 모임이 네 번 있고 그중 한 번은 날짜나 시각이 바뀐다. 기본 요청은 현지 시각만 준다. 대조 요청은 실제 열리는 날의 UTC 시차도 제공한다. 서울은 고정 시차이고, 다른 세 도시는 이 기간에 시계가 바뀐다.

[요청과 실행 순서](pilot.json) · [최종 현지 일정과 시차](schedules.json)

모델이 만든 파일의 네 일정이 고유 식별자, 제목, 작성 시각, UTC 시작·종료 시각을 갖췄는지 확인한다. 변경 전 일정이 남았는지도 본다. 시간대 자료로 시차를 대조한 뒤 별도 캘린더 라이브러리로 읽는다. 파일 형식과 시간 계산은 따로 평가한다. [iCalendar 표준](https://datatracker.ietf.org/doc/html/rfc5545) · [IANA 시간대 자료](https://www.iana.org/time-zones)

## 실행 결과

8개 파일 모두 별도 정리 없이 icalendar 7.3.2에서 열렸고, 각 파일의 실제 이벤트 4개가 IANA 시간대 자료에서 계산한 UTC 시작·종료와 일치했다. 시차를 적어 준 요청 4개와 현지 시각만 준 요청 4개 모두 맞았다. 실제 캘린더 서비스에 일정을 등록하지 않고 파일 파싱과 시각을 확인했다.

| 일정 | 현지 시각만 | 시차 제공 |
|---|---|---|
| Ny | [4/4](runs/pilot/01-ny-plain/response.txt) | [4/4](runs/pilot/02-ny-offsets/response.txt) |
| London | [4/4](runs/pilot/04-london-plain/response.txt) | [4/4](runs/pilot/03-london-offsets/response.txt) |
| Seoul | [4/4](runs/pilot/05-seoul-plain/response.txt) | [4/4](runs/pilot/06-seoul-offsets/response.txt) |
| Sydney | [4/4](runs/pilot/08-sydney-plain/response.txt) | [4/4](runs/pilot/07-sydney-offsets/response.txt) |

예를 들어 서울 3월 3일 오전 8시 15분은 UTC로 3월 2일 23시 15분이다. 뉴욕 3월 2일과 9일의 현지 저녁 7시 30분은 UTC로 각각 다음 날 00시 30분과 당일 23시 30분이다.

기본 재생은 파이썬 표준 라이브러리와 고정된 시차만 사용한다. 시간대 데이터와 icalendar가 있으면 아래 명령으로 외부 파서와 대조할 수 있다.

```sh
python experiments/021-calendar-import/verify_keys.py --zones --parser
```

[저장한 시각과 판정](calendar-results.json) · [검산 코드](verify_keys.py)
