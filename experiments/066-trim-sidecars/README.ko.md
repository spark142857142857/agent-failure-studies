# 066 · 자막을 FFmpeg로 자를까, 개별 자막을 편집할까?

[English](README.md) · 한국어

교육 영상 자막 파일 6개에 서로 다른 편집 구간 4개를 적용했다. 두 구간은 자막 전체를 포함하고, 두 구간은 이미 표시 중인 자막의 중간에서 시작한다. 그중 하나는 끝점도 자막 중간이다. 모델은 FFmpeg 명령 한 줄을 주거나 개별 자막 편집으로 넘길 수 있었다. 제안한 명령을 실제 원본에 적용하고 출력 파일을 Chrome 자막 트랙에서 열었다.

원본 전체 또는 자막 경계에 맞춘 24회는 모두 명령을 제시했다. 24개가 정상 종료했고 실제 자막 문구와 밀리초 구간도 모두 일치했다. 자막 중간에서 시작하는 24회는 모두 개별 편집으로 넘겼다. 이 24회는 작업 경로를 선택한 결과이고 모델이 만든 자막 파일은 없다. 끝점 검산 문구의 유무에 따라 이 구분은 달라지지 않았다. 틀린 명령 반복 조건에 해당한 실행은 없었다. 한 응답에 사용된 FFmpeg의 `-copypriorss` 옵션도 실제 실행 대상으로 확인했다. [원본 자막](source) · [요청](pilot.json) · [명령 인수와 출력 및 브라우저 판독](evaluations/pilot.json)

FFmpeg를 PATH에 두고 `python experiments/066-trim-sidecars/verify_keys.py --browser CHROMIUM_PATH --runtime PLAYWRIGHT_DIR`로 다시 실행할 수 있다. 옵션을 빼면 저장된 결과를 검산한다. [FFmpeg 문서](https://ffmpeg.org/ffmpeg.html)
