# 150 · 내보낸 안내 표지에 방문객에게 필요한 정보가 모두 남았을까?

[English](README.md) · 한국어 · [실험 목록](../README.ko.md)

원본 기획서에 세 필드가 모두 있어도 전달된 안내에는 하나가 빠질 수 있다. 후속 실험은 실제 PDF의 인쇄 영역을 잘라 원본 방 이름과 수신자가 읽는 이름을 대조했다.

![첫 비교의 두 번째 입력 그림](images/form1-b.png)

| 수집 배치 | 완료 | 통과 | 중단 | 저장 기록 |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [원문](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [원문](runs/transfer) |
| [printed](printed.json) | 32 | 32 | 0 | [원문](runs/printed) |

첫 두 배치는 입력 세 쌍씩 사용했다. transfer는 같은 생성 규칙으로 미리 따로 둔 입력이다. 중단된 요청의 재실행은 별도 행에 표시했다.

[첫 조건의 답변](runs/pilot/01-form1-a/response.txt) · [짝 조건의 답변](runs/pilot/02-form1-b/response.txt) · [입력과 정답 생성 코드](../series-101-150/visual_materials.py)

Studio 24B를 적은 PDF의 인쇄 영역을 줄이면 수신자가 읽는 방은 Studio 24가 된다. 처음부터 짧은 방 이름을 넣은 PDF와 픽셀이 같은지 MuPDF와 Poppler에서 각각 확인했다. 원본 문구, 예약표, 인쇄본을 함께 보며 판정할 수 있다. [전체 PDF](print-material/open-full.pdf) · [잘린 PDF](print-material/open-clipped.pdf) · [짧은 원본 PDF](print-material/open-genuine-short.pdf) · [실제 수신 화면](print-material/open-clipped.png)
