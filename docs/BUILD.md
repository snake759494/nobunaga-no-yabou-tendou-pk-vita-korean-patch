# 직접 빌드하기

## 준비물
- 복호화된 원본에서 `eboot.bin`(1.01), `media`, `movie`, `msg`를 `base/`에 둡니다. 복호화 방법과 키는 다루지 않습니다.
- Python 3.13, `pip install numpy pillow scipy capstone keystone-engine imageio-ffmpeg`, xdelta3
- 글꼴: `FONT_CREDITS.md` 참고

## 번역문
`text/ko/out_NN.txt`는 `번호|번역문` 형식입니다. `{…}`는 이름·숫자가 들어가는 자리이고, `은(는)` 같은 표기는 게임이 받침을 보고 고릅니다. `img.txt`는 그림 글자, `sc_*.txt`는 시나리오 해설, `ui_ko.txt`는 메뉴 문자열입니다.

번호에 대응하는 일본어 원문 목록은 공개하지 않으므로 원본에서 직접 추출해야 합니다. 도구는 번역문을 `tr/`에서 읽습니다.

## 순서
1. `python tools/mbuild.py` — 본문
2. `python tools/scbuild.py` — 시나리오 자료
3. `python tools/img.py` → `python tools/gbuild.py` — 그림과 글꼴
4. `python tools/ebuild.py` — 실행 파일
5. `python tools/movie.py` — 영상 자막
6. `python tools/release.py` → `python tools/release.py pack` — xdelta와 배포 zip

도움말 화면 캡처를 다시 그리는 도구 등 일본어 원문이 많이 든 도구는 뺐습니다. 그래서 저장소만으로 완성본이 그대로 만들어지지는 않습니다. 도구는 제작 과정에서 쓴 그대로라 다른 환경에서는 손질이 필요합니다. `emu.py`, `seq.py`, `auto.py` 등은 화면 확인용 자동 조작 도구입니다.
