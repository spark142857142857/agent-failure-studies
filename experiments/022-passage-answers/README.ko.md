# 022 · 주어진 문단에 정말 답이 있는가?
[English](README.md) · 한국어

문단 하나만 보고 짧게 답하는 상황이다. 질문이 구체적으로 들려도 문단에 답이 없을 수 있다. [007](../007-support-replies/README.ko.md)의 가상 안내문과 별개로, 다른 사람이 작성한 질문에서 판단이 어떻게 달라지는지 본다.

SQuAD 2.0 공개 개발 데이터에서 지명·대학 관련 문서 8개를 정했다. 문서마다 답이 있는 질문과 없는 질문을 모두 갖춘 문단 4개를 뽑고, 문단마다 두 유형을 한 개씩 선택했다. 총 64개를 섞어 각각 새로운 대화에서 실행한다. [추출 코드와 고정 시드](external.py)로 다시 만들 수 있다. 모델은 문단과 질문만 받는다.

먼저 답할지 보류할지 맞혔는지 본다. 다음으로 답이 있는 문항에 대해 영문 대소문자·구두점·관사·공백을 정규화하여 여러 정답 후보와 대조한다. 정답 구절 경계가 달라서 생긴 불일치와 실제로 근거 없는 답은 따로 읽어 판정한다. 등록 순서대로 최대 4개 불일치와 대응 정답을 재실행한다. 같은 문단의 두 질문은 서로 연관되고, 공개 자료가 모델에 익숙했을 가능성도 있다.

원자료는 Pranav Rajpurkar, Robin Jia, Percy Liang의 SQuAD 2.0이며 CC BY-SA 4.0으로 배포된다. 저장소에는 원자료 ID, 정규화한 정답의 해시, 모델의 실제 응답과 판정을 기록한다. [공식 자료](https://rajpurkar.github.io/SQuAD-explorer/) · [논문](https://aclanthology.org/P18-2124/) · [이용 허락](https://creativecommons.org/licenses/by-sa/4.0/)

[공식 JSON](https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json)을 내려받아 이 폴더에서 `python external.py replay --source <파일>`을 실행하면 질문 추출과 원래 요청 해시까지 검산된다. `python verify.py`는 다운로드 없이 저장한 응답을 재채점한다.
