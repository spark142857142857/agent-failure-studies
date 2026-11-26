# 060 · 자막 파일을 열면 어떤 글자가 보일까?

[English](README.md) · 한국어

안내 자막의 `<Enter>`는 화면에 꺾쇠까지 보여야 한다. 모델이 작성한 자막은 해당 문자를 올바르게 인코딩했다. Chrome은 답변 속 파일에서 의도한 글자를 읽었지만, 마크다운 코드 표시로 시작하는 답변 전체는 불러오지 못했다. [원래 응답](runs/pilot/02-keyboard-symbols-playback/response.txt) · [브라우저 판독 기록](evaluations/pilot.json)

세 줄짜리 영상 대본 8개에서 가운데 문장을 평문 또는 기호가 포함된 문장으로 바꿨다. 화면에 보이는 글자를 검산하라는 조건을 함께 비교했다. 코드 블록 안의 자막 32개는 모두 열렸고 시간과 문구도 정확했다. 답변 전체로는 32개 중 열린 파일이 없었다. 같은 Chrome에서 기호를 일부러 인코딩하지 않은 대조 파일과 올바르게 인코딩한 파일은 서로 다른 문자열로 읽혔다. 브라우저가 자막에서 읽은 문자열과 타임코드를 검사했다. [최초 실험](pilot.json) · [WebVTT 판독 규칙](https://www.w3.org/TR/webvtt1/#dom-vttcue-getcueashtml)

후속 실험에서는 답변 전체를 그대로 저장한다는 설명과 필요한 첫 줄을 함께 줬다. 기존 입력 4개를 각각 세 번 반복했을 때 기본 요청은 0/12, 파일 전달 조건은 12/12가 그대로 열렸다. 새 입력 4개에서는 각각 1/12, 12/12였다. 안쪽 파일은 48개 모두 정확했다. 이 비교에는 사용처 설명과 형식 지시가 함께 들어갔다. [후속 계획](file-delivery.json) · [후속 판독 결과](evaluations/file-delivery.json) · [예시 파일이 있는 사례](../../cases/verbatim-file-import/README.ko.md)

저장 기록은 `python experiments/060-player-captions/verify_keys.py`로 검산한다. 실제 브라우저로 다시 열려면 별도 폴더에 Playwright 1.55.0을 설치하고 같은 명령에 `--runtime DIR --browser CHROMIUM_PATH`를 붙인다.

새 영상 네 개에서 일반 요청의 답변 전체는 12개 모두 Chrome에서 열리지 않았다. 답변 전체를 파일로 저장한다고 지정하자 엔티티처럼 보이는 글자를 포함해 12개 모두 시각과 표시 문구가 맞았다. [새 비교 조건](literal-display.json) · [저장 결과](evaluations/literal-display.json) · [다섯 사례 보고서](../../reports/five-recipient-transfers.ko.md)
