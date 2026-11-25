# 061 · 연락처를 가져온 뒤 두 주소가 그대로 남을까?

[English](README.md) · 한국어

미라의 직장 도로명에는 쉼표가, 집 주소의 상세 항목에는 세미콜론이 들어간다. 메모는 두 줄이다. 모델 답변의 코드 블록 안에 든 vCard를 읽자 직장·집 구분, 각 주소의 일곱 항목, 이름, 메모가 모두 보존됐다. 답변 전체는 마크다운 표시로 시작해서 파서가 읽지 못했다. [원래 응답](runs/pilot/02-form01-punctuation-import/response.txt) · [판독 기록](evaluations/pilot.json)

가상 연락처 여섯 개에 단순한 입력과 구두점·줄바꿈이 있는 입력을 만들었다. 가져오기 결과를 확인하라는 문구의 유무도 비교했다. 안쪽 파일 24개 모두 우편번호의 앞자리 0까지 보존했다. 답변 전체로는 24개 모두 필요한 연락처를 만들 수 없었다. 정답 파일과 구분 기호 하나를 일부러 망가뜨린 대조 파일로 vobject 0.9.9의 검산도 확인했다. [최초 계획](pilot.json) · [vCard 3.0 주소 구조](https://www.rfc-editor.org/rfc/rfc2426#section-3.2.1)

기존 입력 4개를 세 번씩 반복한 결과, 기본 요청은 5/12, 답변 전체를 그대로 저장한다는 지시는 12/12가 바로 열렸다. 새 입력 4개에서는 각각 1/12와 12/12였다. 코드 블록 안쪽은 48개 모두 정확했다. 실제 휴대전화 동기화까지 시험한 수치는 아니다. [후속 계획](file-delivery.json) · [후속 판독](evaluations/file-delivery.json) · [두 파일 형식을 비교한 사례](../../cases/verbatim-file-import/README.ko.md)

저장 기록은 `python experiments/061-contact-cards/verify_keys.py`로 검산한다. 실제 파서로 재실행하려면 별도 폴더에 vobject 0.9.9를 설치하고 `--runtime DIR`를 붙인다.
