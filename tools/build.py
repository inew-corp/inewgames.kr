# inewgames.kr 페이지 만들기 — tools/games.json 을 읽어 첫 화면(index.html)과 게임별 소개 페이지(<slug>/index.html)를 쓴다.
# 실행: python -X utf8 tools/build.py   (저장소 맨 위 폴더에서)
# 손으로 고치지 말 것: index.html · <slug>/index.html · 404.html · sitemap.xml 은 이 스크립트가 덮어쓴다.
# 개인정보처리방침(<slug>/privacy/) · assets/site.css · assets/site.js 는 손으로 고치는 파일이다.
import json, os, datetime
from html import escape as e

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, "tools", "games.json"), encoding="utf-8"))
SITE = DATA["site"]
GAMES = DATA["games"]
BY = {g["slug"]: g for g in GAMES}
TODAY = datetime.date.today().isoformat()
V = TODAY.replace("-", "")  # css·js 캐시 무효화

# 플랫폼 — 이름, 버튼 위 작은 글자, 아이콘(단순 도형, currentColor)
PLAT = {
    "play":     ("Google Play", "안드로이드", '<path d="M7 4.5v15l12-7.5z" fill="currentColor"/>'),
    "appstore": ("App Store", "아이폰", '<path d="M12 4.5 6 19.5M12 4.5l6 15M7.8 15h8.4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>'),
    "toss":     ("토스", "토스 앱에서", '<circle cx="12" cy="12" r="7.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M9 10h6M12 10v6" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>'),
    "web":      ("웹에서 바로", "설치 없이", '<circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4 12h16M12 4c2.5 2.6 2.5 13.4 0 16M12 4c-2.5 2.6-2.5 13.4 0 16" fill="none" stroke="currentColor" stroke-width="1.6"/>'),
    "roblox":   ("Roblox", "폰 · PC", '<rect x="5.5" y="5.5" width="13" height="13" rx="1.5" transform="rotate(14 12 12)" fill="none" stroke="currentColor" stroke-width="2.2"/><rect x="10.2" y="10.2" width="3.6" height="3.6" transform="rotate(14 12 12)" fill="currentColor"/>'),
}
FILTERS = [("all", "전체"), ("app", "폰 앱"), ("toss", "토스"), ("web", "웹에서 바로"), ("roblox", "로블록스")]


def glyph(t, size=22):
    return f'<svg class="glyph" viewBox="0 0 24 24" width="{size}" height="{size}" aria-hidden="true">{PLAT[t][2]}</svg>'


def tags(g):
    ts = set()
    for p in g["platforms"]:
        if p["type"] in ("play", "appstore"):
            ts.add("app")
        ts.add(p["type"])
    if g["status"] == "soon":
        ts = {"soon"}
    return " ".join(sorted(ts))


def theme_css(g):
    """게임마다 강조색·바탕색. 어두운 화면에서는 밝은 강조색으로 바꾼다."""
    t = g["theme"]
    dark = f'--accent:{t["accent_d"]};--accent-ink:#111;--tint:{t["tint_d"]}'
    return (f':root{{--accent:{t["accent"]};--accent-ink:{t["accent_ink"]};--tint:{t["tint"]}}}'
            f'@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{{dark}}}}}'
            f':root[data-theme="dark"]{{{dark}}}')


def store_button(g, p, big=True):
    """big: 소개 페이지의 두 줄 버튼 / small: 첫 화면 카드의 한 줄 알약"""
    t = p["type"]
    name, sub, _ = PLAT[t]
    if p.get("soon"):
        if not big:
            return f'<span class="pill pill-soon">{glyph(t, 16)}{e(name)} 준비 중</span>'
        return f'<span class="store store-soon">{glyph(t)}<span><small>준비 중</small>{e(name)}</span></span>'
    if t == "toss" and not p.get("url"):
        q = p["search"]
        if not big:
            return f'<span class="pill pill-hint" title="토스 앱에서 「{e(q)}」 검색">{glyph(t, 16)}토스</span>'
        return f'<span class="store store-hint">{glyph(t)}<span><small>토스 앱에서 검색</small>「{e(q)}」</span></span>'
    label = f'{g["short"]} — {name}'
    if not big:
        return f'<a class="pill" href="{e(p["url"])}" aria-label="{e(label)}">{glyph(t, 16)}{e(name)}</a>'
    return f'<a class="store" href="{e(p["url"])}">{glyph(t)}<span><small>{e(sub)}</small>{e(name)}</span></a>'


def h1_html(name):
    """「거기서 만나 · 제주 협재」 처럼 가운뎃점이 있으면 뒤쪽을 작은 둘째 줄로 내린다."""
    if " · " in name:
        a, b = name.split(" · ", 1)
        return f'{e(a)}<span class="h1-sub">{e(b)}</span>'
    return e(name)


def head(title, desc, url, og_image, extra_css=""):
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="iNEW Games">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(og_image)}">
<meta property="og:url" content="{e(url)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f7f1e5" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1813" media="(prefers-color-scheme: dark)">
<meta name="feedback-endpoint" content="{e(SITE["feedback_endpoint"])}">
<link rel="icon" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jua&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<link rel="stylesheet" href="/assets/site.css?v={V}">
{f"<style>{extra_css}</style>" if extra_css else ""}
<script src="/assets/site.js?v={V}" defer></script>
</head>'''


def topbar(game_page=False):
    nav = ('<a href="/#games">모든 게임</a><a href="#feedback">의견 보내기</a>' if game_page
           else '<a href="#games">게임</a><a href="#about">회사</a><a href="mailto:' + SITE["email"] + '">문의</a>')
    return f'''<header class="top">
  <div class="wrap">
    <a class="mark" href="/">i<b>NEW</b> Games</a>
    <nav aria-label="사이트">{nav}</nav>
  </div>
</header>'''


def footer():
    pols = "".join(f'<li><a href="{e(g["privacy"])}">{e(g["short"])}</a></li>' for g in GAMES if g.get("privacy"))
    pols += '<li><a href="/glucosenote/privacy/">오늘혈당</a></li>'
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-co">
      <a class="mark" href="/">i<b>NEW</b> Games</a>
      <p>주식회사 아이뉴 · 사업자등록번호 290-86-00553 · 게임제작업 제2026-000028호<br>경기도 김포시 김포한강10로133번길 127, 7층 734호 · <a href="mailto:{SITE["email"]}">{SITE["email"]}</a></p>
    </div>
    <div class="foot-pol">
      <p>개인정보처리방침</p>
      <ul>{pols}</ul>
    </div>
    <p class="foot-copy">© 2026 INEW CO., LTD.</p>
  </div>
</footer>'''


# ───────────────────────── 첫 화면

def card(g):
    soon = g["status"] == "soon"
    badge = ('<span class="badge badge-soon">곧 출시</span>' if soon
             else f'<span class="badge">{e(g["badge"])}</span>' if g.get("badge") else "")
    pills = "".join(store_button(g, p, big=False) for p in g["platforms"])
    sub = f'<p class="card-en">{e(g["name_en"])}</p>' if g.get("name_en") else ""
    return f'''<li class="card{" is-soon" if soon else ""}" data-tags="{tags(g)}" style="--accent:{g["theme"]["accent"]}">
  <div class="card-art"><img src="/{g["slug"]}/img/card.webp" alt="" width="800" height="400" loading="lazy">{badge}</div>
  <div class="card-body">
    <div class="card-title">
      <img class="card-icon" src="/{g["slug"]}/img/icon.webp" alt="" width="64" height="64" loading="lazy">
      <div><h3><a class="card-link" href="/{g["slug"]}/">{e(g["name"])}</a></h3>{sub}</div>
    </div>
    <p class="card-tag">{e(g["tagline"])}</p>
    <p class="card-genre">{e(g["genre"])}</p>
    <div class="card-go">{pills}</div>
  </div>
</li>'''


def build_index():
    live = [g for g in GAMES if g["status"] == "live"]
    soon = [g for g in GAMES if g["status"] == "soon"]
    plats = {p["type"] for g in live for p in g["platforms"]}
    spot = BY[SITE["spotlight"]]
    spot_url = spot["platforms"][0].get("url", f'/{spot["slug"]}/')
    spot_btn = "웹에서 바로 들어가기" if spot["platforms"][0]["type"] == "web" else "바로 하기"
    wall = "".join(f'<a class="tile t{i}" href="/{g["slug"]}/" tabindex="-1"><img src="/{g["slug"]}/img/icon.webp" alt="" width="128" height="128"></a>'
                   for i, g in enumerate(GAMES))
    soon_html = "".join(f'''<a class="soon-card" href="/{g["slug"]}/" style="--accent:{g["theme"]["accent"]}">
      <img src="/{g["slug"]}/img/card.webp" alt="" width="800" height="400" loading="lazy">
      <span class="soon-body"><span class="badge badge-soon">곧 출시</span><b>{e(g["name"])}</b><span>{e(g["tagline"])}</span><em>{e(g.get("status_note", ""))}</em></span>
    </a>''' for g in soon)
    filters = "".join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>' for k, v in FILTERS)
    desc = "주식회사 아이뉴의 게임 브랜드 iNEW Games. " + ", ".join(g["short"] for g in live) + " — 폰 앱, 토스, 웹, 로블록스에서 바로 시작하세요."
    html = f'''{head("iNEW Games — 잠깐 들러도, 오래 머물러도 좋은 게임", desc, SITE["url"] + "/", SITE["url"] + "/og.jpg")}
<body class="home">
{topbar()}
<main>
  <section class="intro wrap">
    <div class="intro-text">
      <p class="eyebrow">iNEW Games · 주식회사 아이뉴</p>
      <h1>잠깐 들러도,<br><em>오래 머물러도</em> 좋은 게임</h1>
      <p class="lede">iNEW Games가 만든 게임을 한곳에 모았어요. 폰 앱으로, 토스 안에서, 브라우저에서 바로, 로블록스에서 — 편한 곳에서 시작하세요.</p>
      <div class="intro-actions">
        <a class="btn btn-solid" href="#games">게임 둘러보기</a>
        <a class="btn" href="/{spot["slug"]}/">새로 나온 {e(spot["short"])} →</a>
      </div>
      <ul class="stats">
        <li><b>{len(live)}</b>지금 할 수 있는 게임</li>
        <li><b>{len(soon)}</b>곧 나오는 게임</li>
        <li><b>{len(plats)}</b>곳에서 플레이</li>
      </ul>
    </div>
    <div class="wall" aria-hidden="true">{wall}</div>
  </section>

  <section class="spot wrap" aria-label="새로 나온 게임">
    <article class="spot-main{" spot-dark" if spot.get("hero_dark") else ""}">
      <img class="spot-bg" src="/{spot["slug"]}/img/hero.webp" alt="" width="1200" height="630">
      <div class="spot-body">
        <span class="badge">새로 나왔어요</span>
        <h2><a href="/{spot["slug"]}/">{e(spot["name"])}</a></h2>
        <p>{e(spot["tagline"])}</p>
        <div class="spot-go">
          <a class="btn btn-light" href="{e(spot_url)}">{spot_btn}</a>
          <a class="btn btn-line-light" href="/{spot["slug"]}/">자세히 보기</a>
        </div>
      </div>
    </article>
    {soon_html}
  </section>

  <section id="games" class="catalog wrap" aria-labelledby="games-h">
    <div class="catalog-head">
      <div>
        <p class="eyebrow">Games</p>
        <h2 id="games-h">모든 게임</h2>
      </div>
      <div class="filters" role="group" aria-label="플랫폼으로 거르기">{filters}</div>
    </div>
    <ul class="grid">
{chr(10).join(card(g) for g in live)}
    </ul>
    <p class="empty" hidden>이 조건에 맞는 게임이 아직 없어요.</p>
  </section>

  <section class="ask wrap">
    <div>
      <h2>게임을 해 보셨나요?</h2>
      <p>좋았던 점, 불편했던 점, 이런 게 있으면 좋겠다는 생각까지 — 게임마다 소개 페이지 아래 「의견 보내기」에서 들려주세요. 하나하나 읽고 다음 업데이트에 반영합니다.</p>
    </div>
    <div class="ask-go">{"".join(f'<a href="/{g["slug"]}/#feedback"><img src="/{g["slug"]}/img/icon.webp" alt="" width="40" height="40" loading="lazy">{e(g["short"])}</a>' for g in GAMES)}</div>
  </section>

  <section id="about" class="about wrap">
    <div>
      <h2>회사</h2>
      <p>주식회사 아이뉴는 경기도 김포에 있는 회사입니다. 게임은 iNEW Games라는 이름으로 만듭니다. 크게 한 편보다, 작고 단단한 게임을 꾸준히 내놓는 것을 좋아합니다.</p>
    </div>
    <dl>
      <dt>상호</dt><dd>주식회사 아이뉴 (INEW CO., LTD.)</dd>
      <dt>대표</dt><dd>이재용</dd>
      <dt>사업자등록번호</dt><dd>290-86-00553</dd>
      <dt>게임제작업</dt><dd>등록 제2026-000028호</dd>
      <dt>주소</dt><dd>경기도 김포시 김포한강10로133번길 127, 7층 734호</dd>
      <dt>문의</dt><dd><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></dd>
    </dl>
  </section>
</main>
{footer()}
</body>
</html>
'''
    write("index.html", html)


# ───────────────────────── 게임 소개 페이지

def build_game(g):
    slug = g["slug"]
    soon = g["status"] == "soon"
    url = f'{SITE["url"]}/{slug}/'
    title = f'{g["name"]} — {g["tagline"]}'
    desc = " ".join(g["summary"])[:150]
    stores = "".join(store_button(g, p) for p in g["platforms"])
    status = (f'<p class="g-status is-soon"><span class="dot"></span>{e(g.get("status_note", "준비 중"))}</p>' if soon
              else f'<p class="g-status"><span class="dot"></span>지금 할 수 있어요 · {" · ".join(PLAT[p["type"]][0] for p in g["platforms"])}</p>')
    en = f'<p class="g-en">{e(g["name_en"])}</p>' if g.get("name_en") else ""
    shots = g.get("shots", [])

    if g["hero"] == "fan" and len(shots) >= 3:
        visual = '<div class="fan">' + "".join(
            f'<img src="/{slug}/img/{s["src"]}" alt="{e(s["alt"])}" width="414" height="900"{"" if i == 1 else " loading=\"lazy\""}>'
            for i, s in enumerate(shots[:3])) + '</div>'
        hero = f'''<section class="g-hero g-fan">
  <div class="wrap g-hero-in">
    <div class="g-hero-text">
      <p class="crumb"><a href="/#games">게임</a><span>/</span>{e(g["genre"])}</p>
      <div class="g-title"><img src="/{slug}/img/icon.webp" alt="" width="96" height="96"><div><h1>{h1_html(g["name"])}</h1>{en}</div></div>
      <p class="g-tagline">{e(g["tagline"])}</p>
      {status}
      <div class="stores">{stores}</div>
    </div>
    {visual}
  </div>
</section>'''
    else:
        hero = f'''<section class="g-hero g-bleed{" is-dark" if g.get("hero_dark") else " is-light"}">
  <img class="g-hero-bg" src="/{slug}/img/hero.webp" alt="" width="1600" height="900">
  <div class="wrap g-hero-in">
    <div class="g-hero-text">
      <p class="crumb"><a href="/#games">게임</a><span>/</span>{e(g["genre"])}</p>
      <div class="g-title"><img src="/{slug}/img/icon.webp" alt="" width="96" height="96"><div><h1>{h1_html(g["name"])}</h1>{en}</div></div>
      <p class="g-tagline">{e(g["tagline"])}</p>
      {status}
      <div class="stores">{stores}</div>
    </div>
  </div>
</section>'''

    feats = "".join(f'<li><b>{e(f["t"])}</b><span>{e(f["d"])}</span></li>' for f in g["features"])
    facts = "".join(f"<li>{e(x)}</li>" for x in g.get("facts", []))
    summary = "".join(f"<p>{e(p)}</p>" for p in g["summary"])

    shots_html = ""
    if shots:
        wide = " is-wide" if g.get("shots_wide") or g["hero"] == "bleed" else ""
        shots_html = f'''<section class="g-shots" aria-labelledby="shots-h">
  <div class="wrap"><h2 id="shots-h">게임 화면</h2></div>
  <div class="strip{wide}" tabindex="0" aria-label="게임 화면 넘겨 보기">{"".join(f'<img src="/{slug}/img/{s["src"]}" alt="{e(s["alt"])}" loading="lazy">' for s in shots)}</div>
</section>'''

    where = []
    for p in g["platforms"]:
        t = p["type"]
        name, sub, _ = PLAT[t]
        if p.get("soon"):
            note, act = "출시되면 이곳에 바로 가기 버튼이 생겨요.", '<span class="where-act is-off">준비 중</span>'
        elif t == "toss" and not p.get("url"):
            note, act = p.get("note", ""), f'<span class="where-act is-off">「{e(p["search"])}」 검색</span>'
        else:
            note = p.get("note") or {"play": "안드로이드 폰에서 설치해요.", "appstore": "아이폰에서 설치해요.",
                                     "toss": "토스 앱 안에서 설치 없이 바로 열려요.", "web": "브라우저에서 바로 열려요.",
                                     "roblox": "로블록스 앱이나 PC에서 열려요."}[t]
            act = f'<a class="where-act" href="{e(p["url"])}">{"열기" if t in ("web", "roblox", "toss") else "받기"} →</a>'
        where.append(f'<li><span class="where-ic">{glyph(t, 26)}</span><span class="where-tx"><b>{e(name)}</b><span>{e(note)}</span></span>{act}</li>')

    kinds = ["좋았어요", "불편해요", "오류가 있어요", "이런 게 있으면 좋겠어요"] if not soon else ["기대돼요", "궁금한 점", "이런 게 있으면 좋겠어요"]
    kind_html = "".join(f'<label><input type="radio" name="kind" value="{k}"{" checked" if i == 0 else ""}><span>{k}</span></label>' for i, k in enumerate(kinds))
    where_opts = "".join(f'<option>{e(PLAT[p["type"]][0] if p["type"] != "web" else "브라우저")}</option>' for p in g["platforms"] if not p.get("soon"))
    where_field = f'''<label class="field"><span>어디서 하셨나요?</span><select name="where"><option value="">고르기 (선택)</option>{where_opts}<option>그 밖에</option></select></label>''' if where_opts else ""

    others = "".join(f'<a href="/{o["slug"]}/"><img src="/{o["slug"]}/img/icon.webp" alt="" width="72" height="72" loading="lazy"><b>{e(o["short"])}</b><span>{e(o["genre"])}</span></a>'
                     for o in GAMES if o["slug"] != slug)
    privacy = f'<p class="g-privacy"><a href="{e(g["privacy"])}">{e(g["short"])} 개인정보처리방침</a></p>' if g.get("privacy") else ""

    html = f'''{head(title, desc, url, f'{SITE["url"]}/{slug}/img/og.jpg', theme_css(g))}
<body class="game">
{topbar(game_page=True)}
<main>
{hero}

<section class="g-about wrap" aria-labelledby="about-h">
  <div class="g-about-text">
    <h2 id="about-h">{"이런 게임을 만들고 있어요" if soon else "이런 게임이에요"}</h2>
    {summary}
    <ul class="chips">{facts}</ul>
  </div>
  <ol class="feats">{feats}</ol>
</section>

{shots_html}

<section class="g-where wrap" aria-labelledby="where-h">
  <h2 id="where-h">{"어디서 나오나요" if soon else "어디서 할 수 있나요"}</h2>
  <ul class="where">{"".join(where)}</ul>
</section>

<section id="feedback" class="g-fb wrap" aria-labelledby="fb-h">
  <div class="g-fb-text">
    <h2 id="fb-h">의견 보내기</h2>
    <p>{"기대평, 궁금한 점, 바라는 것을 남겨 주세요. 만드는 동안 하나하나 읽습니다." if soon else "좋았던 점도, 불편했던 점도 좋아요. 직접 읽고 다음 업데이트에 반영합니다."}</p>
    <p class="muted">답장이 필요하면 메일 주소를 남겨 주세요. 남기신 주소는 답장에만 씁니다.</p>
  </div>
  <form class="fb" data-game="{slug}" data-title="{e(g["short"])}" novalidate>
    <fieldset class="kinds"><legend>어떤 이야기인가요?</legend>{kind_html}</fieldset>
    {where_field}
    <label class="field"><span>내용</span><textarea name="message" rows="5" maxlength="1000" required placeholder="자유롭게 적어 주세요"></textarea></label>
    <label class="field"><span>답장 받을 메일 (선택)</span><input type="email" name="email" autocomplete="email" placeholder="name@example.com"></label>
    <div class="fb-go">
      <button type="submit" class="btn btn-solid">보내기</button>
      <p class="fb-status" role="status" aria-live="polite"></p>
    </div>
    <p class="fb-alt">메일 앱이 열리지 않으면 <a href="mailto:{SITE["email"]}?subject={e("[" + g["short"] + "] 의견")}">{SITE["email"]}</a> 로 직접 보내 주세요. <button type="button" class="copy" data-copy="{SITE["email"]}">주소 복사</button></p>
  </form>
</section>

<section class="g-more wrap" aria-labelledby="more-h">
  <h2 id="more-h">다른 게임도 둘러보세요</h2>
  <div class="more">{others}</div>
  {privacy}
</section>
</main>
{footer()}
</body>
</html>
'''
    write(f"{slug}/index.html", html)


def build_404():
    html = f'''{head("페이지를 찾을 수 없어요 — iNEW Games", "iNEW Games", SITE["url"] + "/", SITE["url"] + "/og.jpg")}
<body class="home">
{topbar()}
<main class="wrap lost">
  <h1>여기엔 아무것도 없어요</h1>
  <p>주소가 바뀌었거나 없어진 페이지예요. 게임 목록에서 찾아보세요.</p>
  <a class="btn btn-solid" href="/#games">모든 게임 보기</a>
  <div class="ask-go">{"".join(f'<a href="/{g["slug"]}/"><img src="/{g["slug"]}/img/icon.webp" alt="" width="40" height="40">{e(g["short"])}</a>' for g in GAMES)}</div>
</main>
{footer()}
</body>
</html>
'''
    write("404.html", html)


def build_sitemap():
    urls = [SITE["url"] + "/"] + [f'{SITE["url"]}/{g["slug"]}/' for g in GAMES]
    urls += [SITE["url"] + g["privacy"] for g in GAMES if g.get("privacy")]
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n')


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", rel)


if __name__ == "__main__":
    for g in GAMES:
        for need in ("icon.webp", "card.webp", "hero.webp", "og.jpg"):
            if not os.path.exists(os.path.join(ROOT, g["slug"], "img", need)):
                raise SystemExit(f'그림 없음: {g["slug"]}/img/{need}')
    build_index()
    for g in GAMES:
        build_game(g)
    build_404()
    build_sitemap()
