# Lucky New Year Party — 대기 신청 홈페이지

1~2월 중 열릴 신년회 파티의 **대기 신청**을 받는 페이지입니다.
크리스마스 파티 신청 페이지(wjddls0828/Friends)와 문항·짜임이 같고,
찢어진 엽서 속 사진을 스위스 겨울 일출 사진으로, 밤하늘을 새해 일출 하늘로 바꿨습니다.

- 페이지: https://zzinchinso.github.io/newyear-party/
- 응답 시트: https://docs.google.com/spreadsheets/d/13TiXey9JwTDr_09FEzO9ox3K-vjhAXg7KMTJ6IAv-Ns/edit
- Apps Script: 「신년회 파티 대기 신청서 받는 곳」 (zzinchinso.official 계정, 웹 앱으로 배포됨)
- 미리 대기 신청하면 선착순 3명은 참가비 20%, 그다음 5명은 10% 할인, 파티가 확정되면 적어준 번호로 신청 안내를 보냅니다.

## 구성

```
index.html                 신청 페이지 한 장
assets/css/style.css       디자인 (맨 위 :root 가 새벽 하늘 색)
assets/js/app.js           입력 검사 · 사진 축소 · 전송
assets/js/snow.js          내리는 눈
assets/img/postcard.*      찢어진 겨울 엽서 (tools/photo_postcard.py 로 사진을 끼움)
assets/img/title.png       제목 그림, Cormorant Garamond Italic (tools/make_title.py)
assets/img/og.jpg          공유 미리보기, touch-icon.png (tools/make_share_images.py)
assets/font/               Julius Sans One, 나눔명조 (페이지 글자만 담은 서브셋)
apps-script/Code.gs        신청서를 시트에 넣는 코드
tools/                     위 그림·글꼴을 다시 만드는 스크립트
```

## 백엔드 연결하기 (이미 연결됨 — 새로 만들 때만)

1. https://script.google.com 에서 새 프로젝트를 만들고 `apps-script/Code.gs` 를 붙여넣기
2. 함수 목록에서 `setup` 을 골라 실행하고 권한 허용
   → 내 드라이브에 '신년회 파티 대기 신청(응답)' 스프레드시트가 생기고, 실행 로그에 주소가 찍힙니다
3. 배포 → 새 배포 → 유형 '웹 앱' (실행 계정: 나, 액세스 권한: 모든 사용자)
4. 만들어진 `.../exec` 주소를 `index.html` 의 `window.PARTY.endpoint` 에 넣고 커밋

연결 전에는 '보내기'를 눌러도 "주소가 아직 연결되지 않았습니다"라는 안내만 나옵니다.
코드를 고친 뒤에는 **배포 관리 → 수정 → 새 버전**으로 올려야 반영됩니다.

## 문구를 바꿀 때 (글씨 깨짐 주의)

나눔명조는 이 페이지에 쓰인 글자만 담은 파일이라, 새 글자가 생기면 그 글자만
다른 글꼴로 보입니다. 문구를 바꾼 뒤에는 꼭:

```
python3 -m pip install fonttools brotli
python3 tools/build-fonts.py
```

그리고 `index.html` 의 `?v=` 값을 올려 폰 캐시를 피합니다.

## 그림을 다시 만들 때

```
python3 -m pip install pillow numpy fonttools brotli
python3 tools/photo_postcard.py tools/photo-source.jpg assets/img/postcard.png
python3 tools/make_title.py <CormorantGaramond-Italic[wght].ttf>   # Google Fonts 에서 받기
python3 tools/make_share_images.py
```

`tools/postcard-source.png` 는 크리스마스 엽서 원본입니다. 액자와 찢어진 가장자리는
여기서 그대로 가져오고, 사진 자리에만 새 그림을 채웁니다.

## 사진

엽서 속 사진: Philipp Düsel, Unterwasser (스위스) — [Unsplash](https://unsplash.com/photos/zMxhdWSnSiY), Unsplash 라이선스.
`tools/paint_postcard.py` 는 사진 전에 쓰던 그림 버전을 그리는 스크립트입니다.

## 폰트

제목 Cormorant Garamond (c) Christian Thalmann · Julius Sans One (c) Julieta Ulanovsky · 나눔명조 (c) NAVER Corporation — SIL Open Font License 1.1
