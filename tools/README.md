# inewgames.kr 만들기

GitHub Pages(`inew-corp/inewgames.kr`, main 브랜치 맨 위 폴더)로 바로 나가는 정적 사이트다. 빌드 서버는 없고, 아래 스크립트로 만든 HTML 을 그대로 커밋한다.

## 파일

| 파일 | 손으로 고치나 | 내용 |
|---|---|---|
| `tools/games.json` | 고친다 | 게임 목록 — 이름·소개·특징·스토어 주소·색. **사이트 내용은 전부 여기서** |
| `tools/build.py` | 고친다 | games.json → 아래 파일들을 만든다 |
| `assets/site.css` · `assets/site.js` | 고친다 | 모든 페이지가 같이 쓰는 모양·동작 (거르기, 의견 보내기) |
| `index.html` · `<게임>/index.html` · `404.html` · `sitemap.xml` | **고치지 않는다** | build.py 가 덮어쓴다 |
| `<게임>/img/` | 그림만 바꾼다 | `icon.webp` 256² · `card.webp` 800×400 · `hero.webp` 가로 1600 이하 · `og.jpg` 1200×630 · `shot-N.webp` |
| `<게임>/privacy/` | 고친다 | 개인정보처리방침 (스토어 등록 주소라 경로를 바꾸지 않는다) |
| `app-ads.txt` · `CNAME` · `.nojekyll` | 건드리지 않는다 | AdMob 확인 · 도메인 · Pages 설정 |

## 게임 하나 더하기

1. `<slug>/img/` 에 그림 넣기 (위 크기, webp). 없으면 build.py 가 멈춘다.
2. `tools/games.json` 의 `games` 에 항목 하나 추가. 순서가 곧 목록 순서다.
   - `status`: `live`(목록에 나옴) / `soon`(「곧 출시」 칸에만 나옴)
   - `hero`: `fan`(세로 화면 세 장, 폰 게임) / `bleed`(그림을 꽉 채움). `bleed` 는 `hero_dark` 로 글자색을 고른다
   - `platforms[].type`: `play` · `appstore` · `toss` · `web` · `roblox`. 토스 공유 링크가 없으면 `"search": "검색어"` 로 둔다. 아직이면 `"soon": true`
3. `python -X utf8 tools/build.py` → 브라우저로 확인 → 커밋·푸시. Pages 반영에 1~2분.

## 의견 보내기

`games.json` 의 `site.feedback_endpoint` 가 비어 있으면 「보내기」가 메일 앱(cs@inew.kr)을 연다. 주소를 넣으면 그 주소로 JSON 을 POST 한다:
`{game, title, kind, where, message, email, page, ua}`. 실패하면 메일 앱으로 넘어간다.
