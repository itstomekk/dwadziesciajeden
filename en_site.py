"""English version of the site, written under /en/ (called from build.py as en_site.build_en(core)).

Content: content/en/*.json (translations that mirror the Polish files key for key) and mission_page_en.py.
The English pages are rendered here (own layout and page functions) so the Polish build stays untouched;
helpers that are language-free (icons, cards, YouTube frames, writer) come from `core`, the build module.

Page map (Polish path -> English path) is built once in prepare() and used for the PL/EN switcher,
hreflang links and the rewrite of internal links inside translated content.
"""
import html
import json
import re
from pathlib import Path

core = None  # the build module, set by prepare()
EN = Path(__file__).resolve().parent / "content" / "en"

STATIC = {
    "/": "/en/",
    "/kim-jestesmy/": "/en/why-bitcoin/",
    "/edukacja/": "/en/education/",
    "/bitcoinowa-mapa-polski/": "/en/bitcoin-in-poland/",
    "/projekty/": "/en/projects/",
    "/kronika/": "/en/chronicle/",
    "/zasady/": "/en/rules/",
    "/slowniczek/": "/en/glossary/",
    "/dolacz-do-nas/": "/en/join/",
    "/artykuly/": "/en/articles/",
    "/bujac/": "/en/bujac/",
    "/bitcoin-whitepaper/": "/bitcoin-whitepaper/en/",
    "/miasta/": "/en/bitcoin-in-poland/#miasta",
}
# standalone pages made from translated page records whose English path differs from their slug_en
PAGE_PATH = {"dolacz-do-nas": "/en/join/"}
PL2EN, EN2PL = {}, {}
UNMAPPED = set()
INDEX = []      # search records of the English pages
MD_PAGES = []   # (path, title, description) of the English Markdown twins
DATA = {}

INVITE_PAGE = "/en/join/#invite"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]

HERO_PHRASES = ["Dwadzieścia|Jeden", "Honest|money", "Technology|of freedom", "Don't trust,|verify", "A quiet|revolution",
                "Freedom|from inflation", "Be your|own bank", "A free|future", "Censorship|resistant",
                "Money|of the future", "Privacy|is freedom", "A peaceful|revolution", "Signal,|not noise",
                "Freedom|in code", "No|permission needed", "A freedom|revolution", "Open|to everyone",
                "Freedom|that works"]

NAV = [("Why Bitcoin?", "/en/why-bitcoin/"), ("Education", "/en/education/"),
       ("Bitcoin in Poland", "/en/bitcoin-in-poland/"), ("Projects", "/en/projects/")]

STAGES = [
    ("2021", "yellowpilled", "A Telegram group, the first translations (mempool.space, bitcoin-intro) and the first beer in Warsaw."),
    ("2022", "Dwadzieścia Jeden", "We join the TwentyOne network, the website and the first meetup in Warsaw start, then Wrocław and Silesia."),
    ("2023", "We grow", "Bitcoin FilmFest grows out of our community. Poznań, the Tricity, a Nostr relay and the Bitcoin Map of Poland."),
    ("2024", "Education", "A Bitcoin course at PJATK, Bitcoin on Polish Radio, BitcoinWalks in Poznań."),
    ("2025", "The Bitcoin Standard", "Weekly BitcoinWalks in Warsaw and the start of the book fundraiser for Parliament."),
    ("2026", "Books in the Sejm", "560 copies of “The Bitcoin Standard” reach members of parliament, senators and the President."),
]


# ------------------------------------------------------------------ small helpers

def e(s):
    return html.escape(s)


def b(path):
    return core.BASE + path


def load(name, default=None):
    p = EN / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def en_date(d):
    p = d.split("-")
    if len(p) == 3:
        return f"{int(p[2])} {MONTHS[int(p[1]) - 1]} {p[0]}"
    if len(p) == 2:
        return f"{MONTHS[int(p[1]) - 1]} {p[0]}"
    return d


def href_en(p):
    """Polish internal path (maybe with #anchor) -> English path, prefixed with BASE."""
    path, _, anchor = p.partition("#")
    tail = ("#" + anchor) if anchor else ""
    if path.startswith("/assets/") or path in ("/rss.xml", "/search.json", "/llms.txt", "/llms-full.txt"):
        return b(path) + tail
    if path.startswith("/en/") or path.startswith("/bitcoin-whitepaper/en/"):
        return b(path) + tail
    en = PL2EN.get(path)
    if en is None:
        UNMAPPED.add(p)
        en = path
    if "#" in en and tail:
        en = en.split("#")[0]
    return b(en) + (tail if "#" not in en else "")


def loc(s):
    """Rewrite {B}/polish-path links inside a translated string to English paths; fill the rest of {B}."""
    if not isinstance(s, str) or "{B}" not in s:
        return s
    s = re.sub(r'(href=")\{B\}(/[^"]*)"', lambda m: m.group(1) + href_en(m.group(2)) + '"', s)
    return core.fill(s)


def loc_obj(o):
    """Walk translated JSON: localise `internal` values and every string that carries {B}."""
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k == "internal" and isinstance(v, str):
                out[k] = href_en(v)[len(core.BASE):]
            elif k == "url" and isinstance(v, str) and v.startswith("{B}/"):
                out[k] = "{B}" + href_en(v[3:])[len(core.BASE):]
            else:
                out[k] = loc_obj(v)
        return out
    if isinstance(o, list):
        return [loc_obj(x) for x in o]
    if isinstance(o, str) and "{B}" in o and not o.startswith("{B}/assets/"):
        return re.sub(r'(href=")\{B\}(/[^"]*)"', lambda m: m.group(1) + "{B}" + href_en(m.group(2))[len(core.BASE):] + '"', o)
    return o


def link(l):
    if l.get("internal"):
        return f'<a href="{href_en(l["internal"])}">{e(l["label"])}</a>'
    return f'<a href="{e(l["url"])}" rel="noopener">{e(l["label"])}</a>'


def index(path, title, kind, text, tags=()):
    INDEX.append({"u": path, "t": title, "k": kind, "x": core.strip_telegram_urls(text)[:1200], "g": list(tags)})


def md_alt(path):
    u = path + "index.md" if path.endswith("/") else None
    return f'<link rel="alternate" type="text/markdown" href="{b(u)}">\n' if u else ""


# ------------------------------------------------------------------ page map (also used by the Polish layout)

def prepare(c):
    """Load the translated content that names pages and build the PL<->EN path map."""
    global core
    core = c
    PL2EN.clear(); EN2PL.clear(); DATA.clear(); UNMAPPED.clear(); INDEX.clear(); MD_PAGES.clear()
    PL2EN.update(STATIC)
    arts = load("articles.json", [])
    for r in arts:
        if r["kind"] == "post":
            PL2EN[f"/{r['slug']}/"] = f"/en/{r['slug_en']}/"
    for m in load("miasta.json", {"cities": []})["cities"]:
        PL2EN.setdefault(f"/{m['slug']}/", f"/en/{m['slug_en']}/")
    for pr in load("projekty.json", {"projects": []})["projects"]:
        if pr["kind"] != "ours" and not pr.get("page"):  # entries with `page` (Bujać!) use an existing page from STATIC
            PL2EN[f"/projekty/{pr['id']}/"] = f"/en/projects/{pr['id']}/"
    for k, v in PL2EN.items():
        EN2PL.setdefault(v.split("#")[0], k)
    EN2PL["/bitcoin-whitepaper/en/"] = "/bitcoin-whitepaper/"
    DATA["articles"] = arts


def counterpart(path):
    """(pl_path, en_path, exact) for a BASE-less path of either language."""
    if path.startswith("/en/") or path.startswith("/bitcoin-whitepaper/en/"):
        pl = EN2PL.get(path)
        return (pl or "/", path, bool(pl))
    en = PL2EN.get(path)
    return (path, (en or "/en/"), bool(en))


def switcher(path):
    pl, en, exact = counterpart(path)
    cur = "en" if (path.startswith("/en/") or path.startswith("/bitcoin-whitepaper/en/")) else "pl"
    mark = lambda lang: ' aria-current="true"' if lang == cur else ""
    return (f'<span class="lang" role="group" aria-label="Język / Language">'
            f'<a href="{b(pl)}" lang="pl" hreflang="pl"{mark("pl")} title="Polski">PL</a>'
            f'<a href="{b(en.split("#")[0])}" lang="en" hreflang="en"{mark("en")} title="English">EN</a></span>')


def hreflang(path):
    pl, en, exact = counterpart(path)
    if not exact:
        return ""
    u = core.SITE_URL
    return (f'<link rel="alternate" hreflang="pl" href="{u}{pl}">\n<link rel="alternate" hreflang="en" href="{u}{en.split("#")[0]}">\n')


# ------------------------------------------------------------------ chrome

def invite_form(cid, button):
    return f"""<form method="POST" action="{core.INVITE_ENDPOINT}" data-invite-form>
  <label for="{cid}">Email address or npub</label>
  <input id="{cid}" type="text" name="contact" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="254" placeholder="you@example.com or npub1…" data-invite-contact required>
  <p class="invite__hint" data-invite-hint aria-live="polite"></p>
  <label class="invite__consent"><input type="checkbox" name="consent" value="yes" required><span>I agree that this contact is used only to reply about the invitation.</span></label>
  <input type="hidden" name="lang" value="en">
  <label class="invite__honeypot" aria-hidden="true">Leave this field empty<input type="text" name="_honey" tabindex="-1" autocomplete="off"></label>
  <button class="btn btn--primary" type="submit">{button}</button>
  <p class="invite__status" data-invite-status aria-live="polite"></p>
</form>"""


def invite_dialog():
    if not core.INVITE_POPUP:
        return ""
    return f"""<dialog class="invite invite-dlg" id="invite-dialog" aria-labelledby="invite-dlg-title">
  <button class="invite-dlg__x" type="button" data-invite-close aria-label="Close">×</button>
  <h2 id="invite-dlg-title">Join on Telegram</h2>
  <p>The group is private. Give us an email or an npub and we will write back with the Telegram link. We do not publish it on the site. Most of the chat is in Polish; newcomers are welcome to ask in English.</p>
  {invite_form("invite-dlg-contact", "Ask for an invitation")}
  <p class="note">We use your contact only to reply about the invitation.</p>
</dialog>"""


def layout(path, title, body, desc="", kind="page", og_image=None, crumbs=None, ld=None):
    full_title = (f"{title} · Dwadzieścia Jeden" if title != "Dwadzieścia Jeden"
                  else "Dwadzieścia Jeden: the Polish Bitcoin Only community")
    desc = desc or "Dwadzieścia Jeden: a Polish community of Bitcoin maximalists, part of the TwentyOne network."
    og = og_image or b("/assets/og.jpg")
    nav = "".join(f'<a href="{b(u)}"{" aria-current=page" if path.startswith(u) else ""}>{e(t)}</a>' for t, u in NAV)
    robots = '<meta name="robots" content="noindex,nofollow">' if core.NOINDEX else ""
    crumb = ""
    if crumbs:
        crumb = '<nav class="crumbs" aria-label="Breadcrumbs">' + " / ".join(f'<a href="{b(u)}">{e(t)}</a>' for t, u in crumbs) + "</nav>"
    ogimg = og.replace(core.BASE, "", 1) if og.startswith(core.BASE) and core.BASE else og
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{core.SITE_URL}{path}">
{hreflang(path)}{md_alt(path)}<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="pl_PL">
<meta property="og:site_name" content="Dwadzieścia Jeden">
{ld or ""}<meta property="og:type" content="{'article' if kind == 'post' else 'website'}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{core.SITE_URL}{ogimg}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@21BitcoinPolska">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{b('/assets/favicon.png')}" type="image/png">
<link rel="apple-touch-icon" href="{b('/assets/apple-touch-icon.png')}">
<link rel="preload" href="{b('/assets/fonts/montserrat-latin.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{b('/assets/fonts/fonts.css')}">
<link rel="stylesheet" href="{b('/assets/site.css')}?v={core.asset_v('site.css')}">
<link rel="alternate" type="application/rss+xml" title="Dwadzieścia Jeden: chronicle and articles (English)" href="{core.SITE_URL}/en/rss.xml">
</head>
<body class="k-{kind}" data-base="{core.BASE}">
<div class="btc-bg" aria-hidden="true">{core.BTC_MARK}</div>
<a class="skip" href="#tresc">Skip to content</a>
<header class="top">
  <div class="top__in">
    <a class="brand" href="{b('/en/')}">{core.LOGO}{core.BRAND_NAME}</a>
    <nav class="nav" id="nav" aria-label="Main menu">{nav}</nav>
    <div class="top__act">
      {switcher(path)}
      <button class="icon-btn" type="button" data-search-open aria-label="Search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg></button>
      <a class="btn btn--primary btn--sm" href="{b(INVITE_PAGE)}" data-invite-open data-goatcounter-click="join-invitation-header-en" data-goatcounter-title="Join (header, EN)">Join</a>
      <button class="icon-btn menu-btn" type="button" aria-controls="nav" aria-expanded="false" aria-label="Menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    </div>
  </div>
</header>
<main id="tresc">
{crumb}
{body}
</main>
<footer class="foot">
  <div class="foot__in">
    <div class="foot__brand">
      <a class="brand" href="{b('/en/')}">{core.LOGO}{core.BRAND_NAME}</a>
      <p>The Polish Bitcoin Only community. Part of the <a href="https://twentyone.world/" rel="noopener">TwentyOne</a> network.</p>
    </div>
    <div class="foot__col">
      <h2>Community</h2>
      <a class="ico-link" href="{core.X_URL}" rel="noopener">{core.icon("x")}@21BitcoinPolska on X</a>
      <a class="ico-link" href="{core.NOSTR_ARMADA}" rel="noopener">{core.icon("nostr")}Community on Nostr (Armada)</a>
      <a class="ico-link" href="{core.NOSTR_URL}" rel="noopener">{core.icon("nostr")}Profile on Nostr</a>
      <a href="{b(INVITE_PAGE)}" data-invite-open>Join on Telegram</a>
    </div>
    <div class="foot__col">
      <h2>Site</h2>
      <a href="{b('/en/education/')}">Education: how to start</a>
      <a href="{b('/en/articles/')}">Articles</a>
      <a href="{b('/en/glossary/')}">Glossary</a>
      <a href="{b('/bitcoin-whitepaper/en/')}">The white paper</a>
      <a href="https://github.com/itstomekk/dwadziesciajeden" rel="noopener">Site code on GitHub</a>
    </div>
    <div class="foot__col">
      <h2>RSS</h2>
      <a class="ico-link" href="{b('/en/rss.xml')}">{core.icon("rss")}RSS feed</a>
      <p class="muted">The chronicle and articles in your reader. No sign-ups, no emails.</p>
    </div>
  </div>
  <p class="foot__fine">We do not give investment advice. Not your keys, not your coins.</p>
</footer>
<div class="search" id="search" hidden>
  <div class="search__box" role="dialog" aria-modal="true" aria-label="Search">
    <input type="search" id="search-q" placeholder="Search: articles, cities, books, projects…" autocomplete="off">
    <ol class="search__res" id="search-res"></ol>
    <button class="search__close" type="button" data-search-close>Close <kbd>Esc</kbd></button>
  </div>
</div>
{invite_dialog()}
<script src="{b('/assets/site.js')}?v={core.asset_v('site.js')}" defer></script>
<script data-goatcounter="{core.GOATCOUNTER}" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def write(path, doc):
    core.write(path, doc)


def jsonld_home():
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{core.SITE_URL}/#org", "name": "Dwadzieścia Jeden",
         "alternateName": ["21 Bitcoin Polska", "Twenty-One (Poland)"], "url": f"{core.SITE_URL}/en/",
         "logo": f"{core.SITE_URL}/assets/logo.jpg", "email": core.EMAIL,
         "description": "The Polish Bitcoin Only community, part of the TwentyOne network.",
         "sameAs": [core.X_URL, "https://github.com/itstomekk/dwadziesciajeden", "https://twentyone.world/"]},
        {"@type": "WebSite", "@id": f"{core.SITE_URL}/en/#site", "url": f"{core.SITE_URL}/en/", "name": "Dwadzieścia Jeden",
         "inLanguage": "en", "publisher": {"@id": f"{core.SITE_URL}/#org"}}]}
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>\n'


# ------------------------------------------------------------------ components

def post_card(p):
    tag = p["tags"][0] if p["tags"] else ""
    return (f'<a class="post-card" href="{b("/en/" + p["slug_en"] + "/")}">'
            f'<span class="post-card__meta">{e(tag)}{" · " if tag else ""}{en_date(p["published"])}</span>'
            f'<span class="post-card__title">{e(p["title"])}</span></a>')


def chron_id(en):
    tags = en.get("tags", [])
    if "Bitcoin Standard" in tags and en["date"] == "2025-10-31":
        return "standard-bitcoina"      # same anchor as the Polish page (links from project cards)
    if "meetups" in tags and en["date"] == "2022-11-04":
        return "meetupy"
    return "k-" + en["date"] + "-" + core.slugify(en["title"])[:48].strip("-")


def chronicle_item(en, show_images=True):
    imgs = ""
    if show_images and en.get("images"):
        imgs = '<div class="tl__imgs">' + "".join(
            f'<a href="{b("/assets/kronika/" + i["file"])}" class="tl__img"><img src="{b("/assets/kronika/" + i["file"])}" alt="{e(i["alt"])}" loading="lazy"></a>'
            for i in en["images"]) + "</div>"
    cls = " ".join("t-" + re.sub(r"[^a-z0-9]+", "-", t.lower()) for t in en.get("tags", []))
    return (f'<li class="tl__item {cls}" id="{chron_id(en)}"><time datetime="{en["date"]}">{en_date(en["date"])}</time>'
            f'<div class="tl__body"><h3>{e(en["title"])}</h3><p>{e(en["text"])}</p>{imgs}'
            f'<p class="tl__links">{" · ".join(link(l) for l in en.get("links", []))}</p></div></li>')


def stages_html():
    items = "".join(f'<li><a href="{b("/en/chronicle/#year-" + y)}"><strong>{y}</strong><span class="stages__name">{e(n)}</span>'
                    f'<span class="stages__text">{e(t)}</span></a></li>' for y, n, t in STAGES)
    return (f'<section class="stages" aria-label="Stages"><p class="kicker">From block #{core.FOUNDING_BLOCK_TXT}, without a break</p>'
            f'<ol class="stages__list">{items}</ol></section>')


def yt_frame(vid, url, title):
    return (f'<div class="video__frame" data-yt="{vid}"><a class="video__poster" href="{e(url)}" rel="noopener" aria-label="Play: {e(title)}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy"><span class="video__play" aria-hidden="true"></span></a></div>')


def btcmap_app(city_en=None, city_pl=None):
    """Own BTC Map view; data-city must hold the Polish name used in the data snapshot."""
    scope = f"--city {e(city_en.lower())}" if city_en else "--country pl"
    legend = ('<div class="bmap__legend"><span><i style="background:var(--orange)"></i>confirmed in the last year</span>'
              '<span><i style="background:#E9D9A6"></i>1 to 2 years ago</span><span><i style="background:#fff"></i>earlier</span>'
              '<span><i style="background:var(--ink)"></i>exchange or ATM</span></div>')
    return (f'<link rel="stylesheet" href="{b("/assets/vendor/leaflet/leaflet.css")}">'
            f'<link rel="stylesheet" href="{b("/assets/vendor/markercluster/MarkerCluster.css")}">'
            f'<section class="bmap" data-bmap data-src="{b("/assets/btcmap-pl.json")}?v={core.BUILT}"'
            + (f' data-city="{e(city_pl)}"' if city_pl else "") + ' aria-label="Map of places where you can pay with bitcoin">'
            f'<div class="bmap__bar"><b>btcmap {scope}</b><span><strong data-count>…</strong> places · BTC Map data from <span data-fetched>…</span></span></div>'
            '<div class="bmap__tools"></div><div class="bmap__body"><div class="bmap__map"></div><div class="bmap__list" aria-live="polite">'
            '<noscript><p class="bmap__empty">The map needs JavaScript. See it on <a href="https://btcmap.org/country/pl">btcmap.org</a>.</p></noscript>'
            f'</div></div>{legend}</section>'
            f'<script src="{b("/assets/vendor/leaflet/leaflet.js")}" defer></script>'
            f'<script src="{b("/assets/vendor/markercluster/leaflet.markercluster.js")}" defer></script>'
            f'<script src="{b("/assets/mapa.js")}?v={core.asset_v("mapa.js")}" defer></script>')


def book_card(i):
    img = (f'<img src="{e(i["image_local"])}" alt="Cover: {e(i["title"])}" loading="lazy">' if i.get("image_local")
           else f'<span class="book__ph" aria-hidden="true">{e(i["title"])}</span>')
    img = img.replace("{B}", core.BASE)
    return (f'<a class="book" href="{e(i["url"])}" rel="noopener"><span class="book__cover">{img}</span>'
            f'<span class="book__author">{e(i.get("author", ""))}</span><span class="book__title">{e(i["title"])}</span>'
            f'<span class="book__desc">{e(i.get("description_pl", ""))}</span>'
            f'<span class="book__pub">{e(i.get("publisher", ""))}</span></a>')


def catalog_html(path, label, data):
    body = (f'<section class="wp-strip"><div><p class="kicker">Start here</p><h2>Bitcoin: A Peer-to-Peer Electronic Cash System</h2>'
            f'<p>The white paper by Satoshi Nakamoto, nine pages where everything started. Read it here as text with figures and equations, '
            f'or download the PDF. The Polish translation by Damian Mee is next to it.</p></div>'
            f'<p class="cta-row"><a class="btn btn--primary" href="{b("/bitcoin-whitepaper/en/")}">Read the white paper</a>'
            f'<a class="btn btn--ghost" href="{b("/assets/media/files/2023/02/bitcoin.pdf")}" download>Download the PDF</a>'
            f'<a class="btn btn--ghost" href="{b("/bitcoin-whitepaper/")}" hreflang="pl">Polish translation</a></p></section>')
    cats = data["categories"]
    body += '<nav class="toc" aria-label="Library contents">' + "".join(f'<a href="#{c["id"]}">{e(c["title"])}</a>' for c in cats) + "</nav>"
    for c in cats:
        body += f'<section class="cat" id="{c["id"]}"><h3 class="sec-title">{e(c["title"])}</h3>'
        if c.get("intro"):
            body += f'<p class="cat__intro">{e(c["intro"])}</p>'
        if c.get("layout") == "books":
            body += '<div class="books">' + "".join(book_card(i) for i in c["items"]) + "</div>"
        else:
            body += '<div class="res-list">' + "".join(core.res_row(i) for i in c["items"]) + "</div>"
        body += "</section>"
        for i in c["items"]:
            index(f"{path}#{c['id']}", i["title"], label, (i.get("author", "") + " " + i.get("description_pl", "")).strip())
    if data.get("checked"):
        body += f'<p class="note proj-note">Links checked {en_date(data["checked"])}. Something missing? <a href="{b(INVITE_PAGE)}">Write to us</a>.</p>'
    return body


def ini_card(i):
    return core.ini_card(i).replace('aria-label="Odtwórz: ', 'aria-label="Play: ')


# ------------------------------------------------------------------ pages

def build_home(posts, kronika):
    latest_k = sorted(kronika, key=lambda x: x["date"], reverse=True)[:4]
    sections = [
        ("Education", "/en/education/", "What Bitcoin is, how to start, how not to get scammed. Plus a library of books, sites and recordings."),
        ("Bitcoin in Poland", "/en/bitcoin-in-poland/", "The map, the cities, the projects and the chronicle of the community."),
        ("Projects", "/en/projects/", "Our projects, friends, associations, events and chats: who builds Bitcoin in Poland."),
        ("Chronicle", "/en/chronicle/", "From yellowpilled in 2021 to books in the Sejm."),
    ]
    home = f"""
<div class="dateline"><span>Warsaw · Kraków · Poznań · Wrocław · Katowice</span><span title="5 April 2021: we start the yellowpilled group on Telegram">Bitcoin Only since block <b>#{core.FOUNDING_BLOCK_TXT}</b></span></div>
<section class="hero">
  <div class="hero__text">
    <p class="kicker">The Polish Bitcoin Only community · the&nbsp;TwentyOne network</p>
    <h1 id="hero-title" data-phrases="{html.escape(json.dumps(HERO_PHRASES, ensure_ascii=False))}">Dwadzieścia<br>Jeden</h1>
    <script>(function(){{var h=document.getElementById("hero-title");try{{var l=JSON.parse(h.dataset.phrases),d=new Date(),n=Math.floor((d-d.getTimezoneOffset()*6e4)/864e5),p=l[n%l.length].split("|");h.textContent=p[0];if(p[1]){{h.appendChild(document.createElement("br"));h.appendChild(document.createTextNode(p[1]));}}}}catch(e){{}}}})();</script>
    <p class="lede">Bitcoin maximalists in Poland. We translate, meet in person, build a map of places that take bitcoin and bring Bitcoin to where decisions are made. No altcoins, nothing for sale. Dwadzieścia Jeden means “twenty-one”.</p>
    <p class="cta-row"><a class="btn btn--primary" href="{b(INVITE_PAGE)}" data-invite-open>Join on Telegram</a><a class="btn btn--ghost" href="{b('/en/why-bitcoin/')}">Why Bitcoin?</a></p>
  </div>
  <div class="shell">
    <div class="shell__bar"><span>~/dwadziesciajeden</span><span>bash</span></div>
    <pre class="shell__body"><span class="l"><i>$</i> whoami</span><span class="l o">dwadziescia_jeden: polish bitcoin only community</span><span class="l"><i>$</i> cat rules.txt</span><span class="l o">bitcoin only · zero altcoins · we sell nothing</span><span class="l"><i>$</i> bitcoin-cli getblockcount</span><span class="l o"><b class="tip" data-tip>…</b></span><span class="l"><i>$</i> ./join.sh</span><span class="l o">→ ask for an invitation on the site</span><span class="l"><i>$</i> <span class="cur" aria-hidden="true"></span></span></pre>
  </div>
</section>

<section class="facts" aria-label="In numbers">
  <div><strong>2021</strong><span>start: the yellowpilled group on Telegram</span></div>
  <div><strong>560</strong><span>books for members of parliament and senators</span></div>
  <div><strong>5</strong><span>cities on our map</span></div>
  <div><strong>0</strong><span>altcoins</span></div>
</section>

{stages_html()}

<section class="feature">
  <div class="feature__img"><img src="{b('/assets/media/images/2025/10/IMG_1260.png')}" alt="Campaign graphic: The Bitcoin Standard in the Polish Parliament" loading="lazy"></div>
  <div class="feature__text">
    <p class="kicker">A finished project</p>
    <h2>The Bitcoin Standard in the Polish Parliament</h2>
    <p>We raised bitcoin for 560 copies of Saifedean Ammous’s book. On 8 January 2026 they were delivered, with an open letter, to every member of parliament and senator, and four days later to the President of Poland. 80 people supported the fundraiser.</p>
    <p class="cta-row"><a class="btn btn--dark" href="{b('/en/bitcoin-in-parliament/')}">Read the whole story</a><a class="link-arrow" href="{b('/en/chronicle/')}">The timeline in the chronicle</a></p>
  </div>
</section>

<section class="index-list" aria-label="Sections">
  {''.join(f'<a class="index-list__row" href="{b(u)}"><span class="index-list__name">{e(t)}</span><span class="index-list__line">{e(d)}</span><span class="index-list__arrow" aria-hidden="true">→</span></a>' for t, u, d in sections)}
</section>

<section class="join">
  <div class="join__in">
    <h2>Where to find us</h2>
    <p>We talk about current events, check memes before posting, open Lightning channels, organise meetups and warn about scams. Most of the chat is in Polish, and newcomers are welcome to ask in English.</p>
    <div class="join__grid">
      <a class="join__card join__card--main" href="{b(INVITE_PAGE)}" data-invite-open><span>Join the community</span><strong>Join on Telegram</strong></a>
      <a class="join__card" href="{core.NOSTR_ARMADA}" rel="noopener"><span>{core.icon("nostr")}Nostr · community on Armada</span><strong>Dwadzieścia Jeden on Armada</strong></a>
      <a class="join__card" href="{core.X_URL}" rel="noopener"><span>{core.icon("x")}X</span><strong>@21BitcoinPolska</strong></a>
      <div class="join__card join__card--nostr"><span class="npub">{core.icon("nostr")}Nostr <a href="{core.NOSTR_URL}" rel="noopener">profile</a><button class="copy-btn" type="button" data-copy="{core.NOSTR_NPUB}">Copy</button></span><strong>{core.NOSTR_NPUB}</strong></div>
    </div>
    <p class="join__rules">Before you join, read the <a href="{b('/en/rules/')}">community rules</a>.</p>
  </div>
</section>

<section class="two-col">
  <div>
    <h2 class="sec-title">Articles</h2>
    <div class="post-list">{''.join(post_card(p) for p in posts[:5])}</div>
    <a class="link-arrow" href="{b('/en/articles/')}">All articles</a>
  </div>
  <div>
    <h2 class="sec-title">From the chronicle</h2>
    <ol class="tl tl--mini">{''.join(chronicle_item(x, False) for x in latest_k)}</ol>
    <a class="link-arrow" href="{b('/en/chronicle/')}">The whole chronicle</a>
  </div>
</section>

<section class="network">
  <p class="kicker">The TwentyOne network</p>
  <p class="network__text">Dwadzieścia Jeden is the Polish branch of <a href="https://twentyone.world/" rel="noopener">TwentyOne</a>: independent, local Bitcoin Only communities that each call themselves “twenty-one” in their own language. Einundzwanzig, Veintiuno, Huszonegy, Jednadvacet, Yirmibir and us.</p>
  <a class="link-arrow" href="{b('/en/rules/')}">How the network works and our rules</a>
</section>
"""
    write("/en/", layout("/en/", "Dwadzieścia Jeden", home, kind="home", ld=jsonld_home()))
    index("/en/", "Dwadzieścia Jeden: home", "page", core.text_of(home))


def build_posts(arts, kronika, posts):
    """Articles, meetup posts, city posts and the standalone pages made from translated records."""
    by_slug = {r["slug"]: r for r in arts}
    for p in arts:
        if p["kind"] == "page" and p["slug"] in ("kim-jestesmy", "bitcoinowa-mapa-polski", "miasta"):
            continue  # custom pages below
        if p["slug"] in ("poznan", "krakow", "warszawa"):
            continue  # city pages below
        slug = p["slug_en"]
        body_html = loc(p["html"])
        is_post = p["kind"] == "post"
        meta = ""
        if is_post:
            meta = (f'<p class="post-meta">{" ".join(f"<span class=tag>{e(t)}</span>" for t in p["tags"])}'
                    f'<time datetime="{p["published"]}">{en_date(p["published"])}</time></p>')
        feat = ""
        if p.get("feature_image"):
            feat = f'<figure class="post-feature"><img src="{core.fill(p["feature_image"])}" alt="" loading="lazy"></figure>'
        archived = ""
        if p["origin"].startswith("wayback"):
            archived = (f'<p class="note">This post was restored from the site archive. <a href="{e(p["source"])}" rel="noopener">Copy on the Wayback Machine</a>. '
                        f'The original is in Polish.</p>')
        extra = ""
        if p["slug"] == "dolacz-do-nas":
            body_html = re.sub(r'<p class="cta-row"><a class="btn btn--primary" href="https://t[.]me/[^"]*">[^<]*</a></p>', "", body_html)
            extra = join_extra()
        if p["slug"] == "standard-bitcoina-w-polskim-parlamencie":
            ks = [x for x in kronika if "Bitcoin Standard" in x.get("tags", [])]
            extra = ('<section class="prose-wide"><h2>How the campaign went</h2><ol class="tl">'
                     + "".join(chronicle_item(x) for x in ks) + "</ol></section>")
        crumbs = [("Articles", "/en/articles/")] if is_post else None
        kicker = f'<p class="kicker">{e(p["tags"][0])}</p>' if is_post and p["tags"] else ""
        body = (f'<article class="article">{kicker}<h1>{e(p["title"])}</h1>{meta}{feat}'
                f'<div class="prose">{body_html}</div>{archived}</article>{extra}')
        path = PAGE_PATH.get(p["slug"], f"/en/{slug}/")
        desc = p["excerpt"][:160] if p["excerpt"] else core.text_of(body_html)[:160]
        write(path, layout(path, p["title"], body, desc=desc, kind="post" if is_post else "page",
                           og_image=core.fill(p["feature_image"]) if p.get("feature_image") else None, crumbs=crumbs))
        index(path, p["title"], "article" if is_post else "page", core.text_of(body_html), p["tags"])
    return by_slug


def join_extra():
    return f"""<section class="prose-wide invite" id="invite">
<h2>Ask for an invitation</h2>
<p>Give us an email address or an npub. We will send you a private invitation to the community.</p>
{invite_form("invite-contact", "Ask for an invitation")}
<p class="note">We use your contact only to reply about the invitation. Contact: <a href="mailto:{core.EMAIL}">{core.EMAIL}</a>.</p>
</section>
<section class="prose-wide">
<h2>Before you write your first message</h2>
<p>We are a Bitcoin Only community. We do not promote altcoins, tokens or “investment opportunities”, we do not send referral links without context and we never ask anyone for a seed. The full rules: <a href="{b('/en/rules/')}">Community rules</a>.</p>
</section>"""


def build_articles_index(posts):
    write("/en/articles/", layout("/en/articles/", "Articles",
                                  core.page_head("Archive", "Articles", "All posts from dwadziesciajeden.pl, including those restored from the archive. Most are translated from Polish.")
                                  + '<div class="post-list post-list--wide">' + "".join(post_card(p) for p in posts) + "</div>"))
    index("/en/articles/", "Articles", "page", " ".join(p["title"] for p in posts))


def build_education(biblioteka):
    steps = [
        ("Understand before you buy", f'Start with the <a href="{b("/bitcoin-whitepaper/en/")}">white paper</a> (nine pages) and “The Bitcoin Standard”. More in the <a href="#biblioteka">library</a> below.'),
        ("Start with a small amount", "Buy only what you can calmly hold for years and what you can afford to lose. This is not investment advice, just common sense."),
        ("Take the keys home", "Withdraw your bitcoin from the exchange to a wallet where you hold the recovery phrase (seed). Not your keys, not your coins."),
        ("Secure the recovery phrase", "Write it down offline: on paper or on steel. Never as a photo, in the cloud or in a password manager. Never give it to anyone."),
        ("Use it", f'Pay with bitcoin over Lightning, find places on the <a href="{b("/en/bitcoin-in-poland/")}">map</a>, accept sats for your work.'),
        ("Verify yourself", "Run your own node, for example Bitcoin Core. Then you do not have to take anyone’s word for it: don’t trust, verify."),
    ]
    scams = [
        "None of us will message you first in a private chat with an offer or “help”.",
        "Nobody needs your recovery phrase: not support, not an admin, not an adviser.",
        "A promise of steady profit, doubled funds or a guaranteed result is a scam.",
        "A new coin “better than Bitcoin” is usually a way for someone to make money on you.",
        f'In doubt? <a href="{b(INVITE_PAGE)}">Write to us</a> before you click or send anything.',
    ]
    body = core.page_head("Mission and education", "Education",
                          "Our mission is simple: every person in Poland should be able to understand Bitcoin in their own language and use it on their own. "
                          "We do not sell courses, signals or tokens. We explain, answer questions and meet in person. "
                          "The library below is mostly in Polish; the first stop for English readers is the white paper and the links just under it.")
    body += ('<nav class="toc" aria-label="On this page"><a href="#podstawy">What Bitcoin is</a><a href="#jak-zaczac">How to start</a>'
             '<a href="#oszustwa">Beware of scammers</a><a href="#english">In English</a><a href="#biblioteka">Library</a></nav>')
    body += ('<section class="mission"><div><strong>We translate</strong><span>The white paper, Bitcoin Core, SeedSigner and texts worth knowing, into Polish.</span></div>'
             f'<div><strong>We meet</strong><span>Meetups and BitcoinWalks in five cities. <a href="{b("/en/bitcoin-in-poland/#miasta")}">See the cities</a>.</span></div>'
             f'<div><strong>We bring Bitcoin to where decisions are made</strong><span>560 copies of “The Bitcoin Standard” in the Sejm and the Senate. <a href="{b("/en/bitcoin-in-parliament/")}">The story of the campaign</a>.</span></div></section>')
    body += ('<section class="prose-wide" id="podstawy"><h2>What Bitcoin is</h2>'
             '<p>Bitcoin is money and a payment network with no central bank, no CEO and no way to print more. The rules are written in open code and enforced by thousands of independent nodes around the world.</p>'
             '<p>There will never be more than 21 million bitcoin. New blocks of transactions appear about every ten minutes, and each one is secured by the work of miners (proof of work). Rewriting confirmed history is practically impossible.</p>'
             '<p>Bitcoin has no account that someone can freeze. If you hold the keys, you hold the bitcoin. That is why the most important lesson is self-custody.</p>'
             '<h2>Why only Bitcoin</h2>'
             '<p>Behind most other “cryptocurrencies” stands a company, a foundation or founders with a large stash of coins. Bitcoin has no issuer and no owner, and that is exactly what makes it unusual. We focus on it entirely: on our meetups and chats we do not promote altcoins or tokens.</p></section>')
    body += ('<section class="rules" id="jak-zaczac"><h2>How to start: six steps</h2><ol>' + "".join(
        f'<li><strong>{e(t)}</strong><span>{x}</span></li>' for t, x in steps) + "</ol></section>")
    body += ('<section class="prose-wide"><div class="warn" id="oszustwa"><h2>Beware of scammers</h2><ul>' + "".join(f"<li>{x}</li>" for x in scams) + "</ul></div></section>")
    body += ('<section class="prose-wide" id="english"><h2>In English</h2><p>Good places to start that are not in Polish:</p><ul>'
             f'<li><a href="{b("/bitcoin-whitepaper/en/")}">The Bitcoin white paper</a>: Satoshi Nakamoto’s nine pages, as text with figures, on this site.</li>'
             '<li><a href="https://bitcoin.org/en/how-it-works" rel="noopener">bitcoin.org: How Bitcoin works</a>, a short plain explanation.</li>'
             '<li><a href="https://bitcoincore.org/" rel="noopener">Bitcoin Core</a>: the reference software, to run your own node.</li>'
             '<li><a href="https://mempool.space/" rel="noopener">mempool.space</a>: watch blocks and transactions live.</li>'
             f'<li><a href="{b("/en/glossary/")}">Glossary</a>: the words you will hear at a meetup.</li></ul></section>')
    body += ('<section class="lib-head" id="biblioteka"><p class="kicker">In Polish</p><h2>Library</h2>'
             '<p class="lede">Books, sites, recordings and documents about Bitcoin in Polish. Descriptions are in English, the titles of the Polish editions are kept, with the original title in brackets where there is one.</p></section>'
             + catalog_html("/en/education/", "library", biblioteka))
    body += ('<section class="prose-wide"><h2>Next</h2><ul>'
             f'<li><a href="{b("/en/glossary/")}">Glossary</a>: seed, sats, HODL and other words you will hear at a meetup.</li>'
             f'<li><a href="{b("/en/bitcoin-in-poland/#miasta")}">Cities</a>: come to a meetup and ask in person.</li>'
             f'<li><a href="{b(INVITE_PAGE)}" data-invite-open>Join on Telegram</a>: no question is a stupid question.</li></ul>'
             '<p class="note">We do not give investment advice. Everything on this site is education, not a recommendation.</p></section>')
    write("/en/education/", layout("/en/education/", "Education", body,
                                   desc="What Bitcoin is, why only Bitcoin and how to start safely. Plain language, nothing for sale."))
    index("/en/education/", "Education: how to start with Bitcoin", "page", core.text_of(body))


def build_rules(z):
    body = core.page_head("Community", "Rules and the TwentyOne network",
                          "Dwadzieścia Jeden is part of TwentyOne: a network of local Bitcoin Only communities that follow shared, simple rules.")
    body += f'<section class="prose-wide"><h2>What the TwentyOne network is</h2>{loc(z["concept_html"])}</section>'
    body += '<section class="rules"><h2>Community rules</h2><ol>' + "".join(
        f'<li><strong>{e(r["title"])}</strong><span>{e(r["text"])}</span></li>' for r in z["rules"]) + "</ol></section>"
    body += (f'<section class="prose-wide">{loc(z.get("more_html", ""))}<p class="note">Source: <a href="https://twentyone.world/" rel="noopener">twentyone.world</a> (Gigi). '
             f'Summary and translation ours, as of {en_date(z["checked"])}.</p></section>')
    write("/en/rules/", layout("/en/rules/", "Rules and the TwentyOne network", body,
                               desc="The rules of the Dwadzieścia Jeden community and the idea of the TwentyOne network."))
    index("/en/rules/", "Rules and the TwentyOne network", "page", core.text_of(body))


def build_glossary(terms):
    dl = "".join(f'<div class="term" id="{core.slugify(t["term"])}"><dt>{e(t["term"])}</dt><dd>{e(t["def"])}</dd></div>' for t in terms)
    write("/en/glossary/", layout("/en/glossary/", "Glossary",
                                  core.page_head("Terms", "Glossary", "The words we use most, explained in plain language.")
                                  + f'<dl class="glossary">{dl}</dl>', desc="The words used in the Bitcoin community, explained in plain language."))
    for t in terms:
        index(f"/en/glossary/#{core.slugify(t['term'])}", t["term"], "term", t["def"])


def build_bujac(data):
    intro, eps = data["intro"], data["episodes"]
    order = [("sezon-1", "Season 1", "June to July 2025. Recordings from BTC Prague and the first conversations."),
             ("sezon-2", "Season 2", "Autumn 2025. Proof of Work, business on Bitcoin, P2P, privacy."),
             ("docinki", "Short takes", "Short formats from January 2026, recorded in blocks 931401 to 932391."),
             ("sezon-3", "Season 3", "July 2026. Conversations published on Spotify.")]

    def lnk(l):
        cls = {"spotify": "btn btn--primary btn--sm", "youtube": "btn btn--ghost btn--sm"}.get(l["kind"], "btn btn--ghost btn--sm")
        return f'<a class="{cls}" href="{e(l["url"])}" rel="noopener">{e(l["label"])}</a>'

    def card(x):
        meta = " · ".join(t for t in [x["number"], en_date(x["date"]) if x.get("date") else "date unknown", x.get("guest", "")] if t)
        links = list(x["links"]) + [{"kind": "archive", "label": "Archive", "url": intro["archive"]}]
        topics = "".join(f"<li>{e(t)}</li>" for t in x["topics"])
        return (f'<article class="ep" id="{x["id"]}"><div class="ep__img"><img src="{b("/assets/" + x["image"])}" alt="" loading="lazy" width="320" height="320"></div>'
                f'<div class="ep__body"><p class="ep__meta">{e(meta)}</p><h3>{e(x["title"])}</h3><p>{e(x["summary"])}</p>'
                f'<ul class="ep__topics" aria-label="Topics">{topics}</ul><p class="ep__links">{"".join(lnk(l) for l in links)}</p></div></article>')

    body = core.page_head("Podcast", "Bujać!", f'{e(intro["tagline"])} Conversations in Polish about money, freedom and building outside the system: Bitcoin, NOSTR, privacy and your own ways to communicate.')
    body += ('<section class="bujac-hero"><img src="' + b("/assets/bujac/okladka.jpg") + '" alt="Cover of the Bujać! podcast" width="240" height="240" loading="lazy">'
             f'<div><p>By <strong>{e(intro["author"])}</strong>. A friend of the community and a good place to hear Poles who live on a Bitcoin standard. '
             f'The episodes are in Polish. Here we have gathered all {len(eps)} of them in one place.</p>'
             f'<p class="cta-row"><a class="btn btn--primary" href="{e(intro["spotify"])}" rel="noopener">Spotify</a>'
             f'<a class="btn btn--ghost" href="{e(intro["site"])}" rel="noopener">bujac.pl</a>'
             f'<a class="btn btn--ghost" href="{e(intro["archive"])}" rel="noopener">Full archive</a></p></div></section>')
    body += '<nav class="toc" aria-label="Seasons">' + "".join(f'<a href="#{sid}">{e(t)}</a>' for sid, t, _ in order) + "</nav>"
    for sid, t, lede in order:
        items = [x for x in eps if x["series_id"] == sid]
        if not items:
            continue
        body += (f'<section class="cat" id="{sid}"><h2 class="sec-title">{e(t)}</h2><p class="cat__intro">{e(lede)}</p>'
                 '<div class="ep-list">' + "".join(card(x) for x in items) + "</div></section>")
        for x in items:
            index(f"/en/bujac/#{x['id']}", f'Bujać! {x["number"]}: {x["title"]}', "podcast", f'{x.get("guest", "")} {x["summary"]}', x["topics"])
    body += ('<p class="note proj-note">Episode images are illustrations from the Bujać! archive, not official covers. '
             f'The dates of E03 to E11 are first-publication dates from the preserved RSS feed, and the date of E10 did not survive. As of {en_date(intro["checked"])}. '
             'The YouTube trailers are excerpts, the full conversations are on Spotify.</p>')
    write("/en/bujac/", layout("/en/bujac/", "Bujać!", body, crumbs=[("Education", "/en/education/")],
                               desc="The Bujać! podcast: 18 Polish conversations about Bitcoin, NOSTR, privacy and freedom, with descriptions, images and links to every episode."))
    index("/en/bujac/", "Bujać! podcast", "page", "podcast Bujać Mateusz Gadaj conversations about Bitcoin NOSTR privacy freedom Polish")


def build_chronicle(kronika):
    ks = sorted(kronika, key=lambda x: x["date"], reverse=True)
    years = sorted({k["date"][:4] for k in ks}, reverse=True)
    filters = ["everything", "meetups", "community", "education", "technology", "Bitcoin Standard", "fundraisers", "Bitcoin FilmFest"]
    fbar = "".join(f'<button type="button" data-filter="{"" if f == "everything" else "t-" + re.sub(r"[^a-z0-9]+", "-", f.lower())}"'
                   f'{" aria-pressed=true" if f == "everything" else " aria-pressed=false"}>{e(f)}</button>' for f in filters)
    blocks = ""
    for y in years:
        blocks += f'<h2 class="tl-year" id="year-{y}">{y}</h2><ol class="tl">' + "".join(chronicle_item(x) for x in ks if x["date"][:4] == y) + "</ol>"
    gallery = [(x, i) for x in ks for i in x.get("images", [])]
    body = (core.page_head("Since 2021", "Chronicle",
                           f'The key moments of the community: from the old website, from our X account and from the Telegram chat (no names, no quotes). Photos: <a href="{core.X_URL}" rel="noopener">@21BitcoinPolska</a>, each one linked to its post. The sources are in Polish.')
            + f'<div class="filters" role="group" aria-label="Filter">{fbar}</div><div class="tl-wrap">{blocks}</div>'
            + '<section class="gallery"><h2 class="sec-title">Photos</h2><div class="gallery__grid">'
            + "".join(f'<figure><a href="{b("/assets/kronika/" + i["file"])}"><img src="{b("/assets/kronika/" + i["file"])}" alt="{e(i["alt"])}" loading="lazy"></a>'
                      f'<figcaption>{en_date(x["date"])} · <a href="{e(x["links"][0].get("url", href_en(x["links"][0].get("internal", "/"))))}" rel="noopener">source</a></figcaption></figure>'
                      for x, i in gallery)
            + "</div></section>")
    write("/en/chronicle/", layout("/en/chronicle/", "Chronicle", body, desc="The chronicle of the Dwadzieścia Jeden community: meetups, fundraisers, campaigns."))
    for x in ks:
        index("/en/chronicle/", f'{x["title"]} ({en_date(x["date"])})', "chronicle", x["text"], x.get("tags", []))
    return ks, fbar, blocks


def city_grid(miasta):
    return '<div class="cities">' + "".join(
        f'<a class="city" data-slug="{e(c["slug"])}" href="{b("/en/" + c["slug_en"] + "/")}"><span class="city__name">{e(c["name"])}</span><span class="city__line">{e(c["line"])}</span></a>'
        for c in miasta) + "</div>"


def subst(h, pattern, repl, label, flags=re.S):
    new, n = re.subn(pattern, repl, h, flags=flags)
    if not n:
        print(f"  en_site WARN: city page rewrite not applied: {label}")
    return new


def build_cities(miasta, by_slug):
    """City pages from the translated city posts (Warsaw, Kraków, Poznań) and miasta.json (Wrocław, Katowice)."""
    PL_NAME = {c["slug"]: ORIGINAL_CITY_NAMES.get(c["slug"], c["name"]) for c in miasta}
    for c in miasta:
        slug = c["slug"]
        if slug in by_slug:
            h = loc(by_slug[slug]["html"])
            if slug == "poznan":
                h = h.replace("dwadzieścia-jeden-poznań", "dwadzie%C5%9Bcia-jeden-pozna%C5%84")
            h = subst(h, r'<h3 id="bitcoinwalk">[^<]*</h3><a class="link-card" href="https://bitcoinwalk\.org/poznan/".*?</a>',
                      '<h3 id="bitcoinwalk">BitcoinWalk</h3><p>The format of the walks comes from <a href="https://bitcoinwalk.org/" rel="noopener">bitcoinwalk.org</a>. We publish dates on Meetup and on X.</p>', "bitcoinwalk") if slug == "poznan" else h
            if slug == "krakow":
                h = subst(h, r'<a class="link-card" href="https://www\.meetup\.com/pl-PL/krakow-bitcoin-meetup/".*?</a>',
                          f'<p class="note">The Kraków Bitcoin Meetup group on meetup.com is no longer available. We announce Kraków meetups on X. <a href="{b(INVITE_PAGE)}" data-invite-open>Join on Telegram</a>.</p>', "krakow meetup card")
                h += ('<h3>From the archive</h3><ul><li><a href="https://x.com/21BitcoinPolska/status/1794694392374342098" rel="noopener">“Who is Bitcoin for, when and how to buy it?”, Techies, May 2024</a></li>'
                      '<li><a href="https://x.com/21BitcoinPolska/status/1919430740485304721" rel="noopener">Meetup in Kraków, 9 May 2025</a></li></ul>')
            if slug == "poznan":
                h = subst(h, r'<h3 id="telegram">Telegram</h3><a class="link-card" href="https://t[.]me/[^"]*"[^>]*>.*?</a>', "", "poznan telegram card")
                h = h.replace('<h3 id="meetup">', '<h3 id="stale">Regular meetings</h3><div class="regulars">'
                              '<a class="regular" href="https://www.meetup.com/poz21m/" rel="noopener"><span class="regular__when">Walks, dates on Meetup</span><strong>Poznań BitcoinWalk · Walks towards freedom</strong><span>A walk and a talk about Bitcoin. We usually gather at Skwer Jana Suwarta, ul. Ewangelicka. In summer there is also a barbecue and walks by Rusałka lake.</span></a>'
                              '</div><p class="note">Dates and places can change. Always check the event before you set off.</p><h3 id="meetup">', 1)
                h = h.replace("https://www.meetup.com/pl-PL/pozna%C5%84-bitcoinwalk/", "https://www.meetup.com/poz21m/")
            if slug == "warszawa":
                h = h.replace('<h3 id="meetup">', '<h3 id="stale">Regular meetings</h3><div class="regulars">'
                              '<a class="regular" href="https://bitcoinwalk.org/warszawa" rel="noopener"><span class="regular__when">Saturdays, 11:30</span><strong>BitcoinWalk Warsaw</strong><span>A walk and a talk about Bitcoin. We gather at the Saxon Garden, by the Great Fountain. English speakers welcome.</span></a>'
                              '<a class="regular" href="https://www.meetup.com/bitcoin-warsaw/" rel="noopener"><span class="regular__when">Mondays, 18:00</span><strong>Bitcoin Café · Bitcoin Warsaw</strong><span>A meeting in small groups with no presentations: you come with questions. The place is in the Meetup event.</span></a>'
                              '</div><p class="note">Dates and places can change. Always check the event before you set off.</p><h3 id="meetup">', 1)
                h = h.replace('<h3 id="btcmap">', '<h3>From the archive</h3><ul>'
                              f'<li><a href="{b("/en/warsaw-meetup-4-nov-2022/")}">Meetup, 4 Nov 2022</a></li>'
                              f'<li><a href="{b("/en/warsaw-meetup-2-dec-2022/")}">Meetup, 2 Dec 2022</a></li>'
                              f'<li><a href="{b("/en/warsaw-meetup-17-feb-2023/")}">Meetup at BarBazaar, 17 Feb 2023</a></li>'
                              f'<li><a href="{b("/en/chronicle/")}">Other meetings in the chronicle</a></li></ul><h3 id="btcmap">', 1)
        else:
            h = loc(c["html"])
        h = re.sub(r'<h3 id="btcmap">[^<]*</h3>\s*<div class="map-embed">.*?</div>', "", h, flags=re.S)
        h += f'<h3 id="btcmap">Where to pay with bitcoin: {e(c["name"])}</h3>' + btcmap_app(c["name"], PL_NAME[slug])
        if c.get("btcmap"):
            h += (f'<p class="note">The {e(c["name"])} community on BTC Map: '
                  f'<a href="https://btcmap.org/community/{e(c["btcmap"])}" rel="noopener">btcmap.org/community/{e(c["btcmap"])}</a>.</p>')
        body = (f'<article class="article"><p class="kicker">City</p><h1>{e(c["name"])}</h1><div class="prose">{h}</div></article>')
        path = f"/en/{c['slug_en']}/"
        write(path, layout(path, c["name"], body, desc=c["line"], crumbs=[("Map and cities", "/en/bitcoin-in-poland/#miasta")]))
        index(path, c["name"], "city", core.text_of(h), ["Cities"])


# Polish city names as they appear in the BTC Map snapshot (data-city filter).
ORIGINAL_CITY_NAMES = {"warszawa": "Warszawa", "krakow": "Kraków", "poznan": "Poznań", "wroclaw": "Wrocław", "katowice": "Katowice"}


def build_poland(by_slug, miasta, projects_n, ks, fbar, blocks, intro_cities):
    m = loc(by_slug["bitcoinowa-mapa-polski"]["html"])
    m = re.sub(r'<div class="map-embed">.*?</div>', lambda _: btcmap_app(None), m, flags=re.S)
    m = m.replace('href="https://btcmap.org/community/dwadzie%C5%9Bcia-jeden"', 'href="https://btcmap.org/country/pl"')
    city_maps = "".join(f'<li><a href="https://btcmap.org/community/{e(c["btcmap"])}" rel="noopener">{e(c["name"])}</a></li>' for c in miasta if c.get("btcmap"))
    m += (f'<h2>City communities on BTC Map</h2><ul class="city-maps">{city_maps}</ul>'
          f'<h2>How to help</h2><ol><li>Open a place on <a href="https://btcmap.org/country/pl" rel="noopener">btcmap.org/country/pl</a>.</li>'
          f'<li>Were you there recently and paid with bitcoin? Confirm it with one click.</li>'
          f'<li>You can add a new place through the BTC Map form or directly in OpenStreetMap.</li>'
          f'<li><a href="{b(INVITE_PAGE)}">Write to us</a>, so we can show off the new place.</li></ol>')
    cities = (f'<section class="cat" id="miasta"><h2 class="sec-title">Cities</h2><div class="cat__intro prose">{intro_cities}</div></section>'
              + city_grid(miasta))
    body = (f'<article class="article"><p class="kicker">Map and community</p><h1>Bitcoin in Poland</h1>'
            f'<p class="lede">Where you can pay with bitcoin, where we meet and what we build together.</p>'
            f'<nav class="toc" aria-label="On this page"><a href="#mapa">Map</a><a href="#miasta">Cities</a><a href="#polskie-projekty">Projects</a><a href="#kronika">Chronicle</a></nav>'
            f'<div class="prose" id="mapa">{m}</div></article>' + cities
            + f'<section class="cat" id="polskie-projekty"><h2 class="sec-title">Projects</h2>'
              f'<p>Our catalogue lists <strong>{projects_n} projects</strong>, ours and those of friends.</p>'
              f'<a class="link-arrow" href="{b("/en/projects/")}">See all projects</a></section>')
    index("/en/bitcoin-in-poland/", "Bitcoin in Poland", "page", core.text_of(m))
    body += (f'<details id="kronika" class="cat polska-kronika"><summary><span class="sec-title">Community chronicle</span> '
             f'<span>Expand · {len(ks)} entries</span></summary>'
             f'<p>The history of the community since 2021.</p><div class="filters" role="group" aria-label="Filter the chronicle">{fbar}</div>'
             f'<div class="tl-wrap">{blocks}</div><p><a class="link-arrow" href="{b("/en/chronicle/")}">The chronicle and photos on a separate page</a></p></details>')
    write("/en/bitcoin-in-poland/", layout("/en/bitcoin-in-poland/", "Bitcoin in Poland", body,
                                           desc="A map of places, cities, projects and the chronicle of the Bitcoin community in Poland."))


def build_projects(projekty, inicjatywy):
    projs = projekty["projects"]

    def partner_path(pr):
        return pr.get("page") and PL2EN.get(pr["page"], pr["page"]) or f"/en/projects/{pr['id']}/"

    def proj_card(pr):
        img = (f'<img src="{b("/assets/" + pr["image"])}" alt="{e(pr.get("image_alt", ""))}" loading="lazy">' if pr.get("image")
               else f'<span class="proj__mono" aria-hidden="true">{e(pr["name"][:1])}</span>')
        vids = "".join(f'<figure class="video">{yt_frame(v, l["url"], l.get("label", pr["name"]))}</figure>'
                       for v, l in ((core.yt_id(l.get("url", "")), l) for l in pr["links"]) if v)
        page = pr["kind"] != "ours"
        head = (f'<a class="proj__anchor proj__anchor--page" href="{b(partner_path(pr))}">{e(pr["name"])}</a>' if page
                else f'<a class="proj__anchor" href="#{pr["id"]}">{e(pr["name"])}</a>')
        more = [f'<a class="proj__more" href="{b(partner_path(pr))}">More about the project</a>'] if page else []
        return (f'<article class="proj proj--{pr["kind"]}" id="{pr["id"]}"><div class="proj__img">{img}</div>'
                f'<div class="proj__body"><p class="proj__status">{e(pr["status"])}{" · our project" if pr["kind"] == "ours" else " · friend"}</p>'
                f'<h2>{head}</h2><p>{e(pr["text"])}</p>{vids}<p class="proj__links">{" · ".join(more + [link(l) for l in pr["links"]])}</p>{core.social_row(pr)}</div></article>')

    groups = [("nasze", "Our projects", [p for p in projs if p["kind"] == "ours"]),
              ("zaprzyjaznieni", "Friends", [p for p in projs if p["kind"] != "ours"])]
    cats = (inicjatywy or {}).get("categories", [])
    intro = e(projekty["intro"]).replace("Write to us.", f'<a href="{b("/en/join/")}">Write to us.</a>')
    body = (core.page_head("What we do", "Projects and initiatives", intro)
            + '<nav class="toc" aria-label="Contents">' + "".join(f'<a href="#{gid}">{e(t)}</a>' for gid, t, _ in groups)
            + "".join(f'<a href="#{c["id"]}">{e(c["title"])}</a>' for c in cats) + "</nav>")
    for gid, t, items in groups:
        body += f'<section class="cat" id="{gid}"><h2 class="sec-title">{e(t)}</h2><div class="proj-list">' + "".join(proj_card(p) for p in items) + "</div></section>"
    for c in cats:
        body += f'<section class="cat" id="{c["id"]}"><h2 class="sec-title">{e(c["title"])}</h2>'
        if c.get("intro"):
            body += f'<p class="cat__intro">{e(c["intro"])}</p>'
        body += '<div class="ini-grid">' + "".join(ini_card(i) for i in c["items"]) + "</div></section>"
        for i in c["items"]:
            index(f"/en/projects/#{c['id']}", i["title"], "initiative", i.get("description_pl", ""))
    if inicjatywy and inicjatywy.get("checked"):
        body += f'<p class="note proj-note">Links checked {en_date(inicjatywy["checked"])}. Images come from the project sites. Something missing? <a href="{b(INVITE_PAGE)}">Write to us</a>.</p>'
    write("/en/projects/", layout("/en/projects/", "Projects and initiatives", body,
                                  desc="Projects of the Dwadzieścia Jeden community, friends of the community and Polish Bitcoin initiatives."))
    index("/en/projects/", "Projects and initiatives", "page", "projects initiatives associations events chats")
    for pr in projs:
        if pr["kind"] == "ours":
            index(f"/en/projects/#{pr['id']}", pr["name"], "project", pr["text"])
    return partner_path


def partner_mentions(pr, kronika):
    rx = re.compile(r"(?<![\w.])(?:" + "|".join(re.escape(t) for t in core.partner_terms(pr)) + r")(?![\w])", re.I)
    ks = sorted((k for k in kronika if rx.search(" ".join([k["title"], k["text"]] + [l.get("url", "") for l in k.get("links", [])]))),
                key=lambda k: k["date"], reverse=True)
    pages = []
    for f in sorted((core.OUT / "en").rglob("index.html")):
        rel = "/" + f.parent.relative_to(core.OUT).as_posix().strip(".") + "/"
        rel = rel.replace("//", "/")
        if rel.startswith(("/en/projects/", "/en/chronicle/", "/en/articles/")) or rel == "/en/":
            continue
        doc = f.read_text(encoding="utf-8")
        m = re.search(r'<main id="tresc">(.*)</main>', doc, re.S)
        if not m or 'http-equiv="refresh"' in doc:
            continue
        main = m.group(1)
        if rx.search(core.text_of(main)) or rx.search(" ".join(re.findall(r'href="([^"]+)"', main))):
            title = html.unescape(re.search(r"<title>(.*?)</title>", doc, re.S).group(1)).replace(" · Dwadzieścia Jeden", "")
            pages.append((rel, title))
    return ks, pages


def build_partner_pages(projects, kronika, partner_path):
    friends = [p for p in projects if p["kind"] != "ours"]
    for pr in friends:
        if pr.get("page"):
            continue
        path = partner_path(pr)
        links = pr["links"] + pr.get("more_links", [])
        ext = [l["url"] for l in links if l.get("url")] + [s["url"] for s in pr.get("social", [])]
        host = lambda u: re.sub(r"^https?://(?:www\.)?", "", u).split("/")[0]
        img = (f'<figure class="partner__img"><img src="{b("/assets/" + pr["image"])}" alt="{e(pr.get("image_alt", ""))}"></figure>' if pr.get("image") else "")
        story = "".join(f"<p>{e(s)}</p>" for s in pr.get("story", []))
        vids = "".join(f'<figure class="video">{yt_frame(v, l["url"], l.get("label", pr["name"]))}</figure>'
                       for v, l in ((core.yt_id(l.get("url", "")), l) for l in links) if v)
        link_items = "".join(f'<li>{link(l)}<small>{e(host(l["url"]) if l.get("url") else "dwadziesciajeden.pl")}</small></li>' for l in links)
        soc = ""
        if pr.get("social"):
            soc = ('<h2>Social media</h2><ul class="partner__links partner__social">' + "".join(
                f'<li><a class="ico-link" href="{e(s["url"])}" rel="noopener">{core.icon(s["kind"])}{e(core.SOCIAL_NAMES[s["kind"]])}</a>'
                f'<small>{e(core.social_handle(s))}</small></li>' for s in pr["social"]) + "</ul>")
        ks, pages = partner_mentions(pr, kronika)
        ment = ""
        if ks or pages:
            ment = ('<h2>On our site</h2><ul class="partner__mentions">'
                    + "".join(f'<li><a href="{b("/en/chronicle/#" + chron_id(k))}">{e(k["title"])}</a><small>chronicle · {en_date(k["date"])}</small></li>' for k in ks)
                    + "".join(f'<li><a href="{b(u)}">{e(t)}</a><small>page</small></li>' for u, t in pages) + "</ul>")
        others = "".join(f'<a href="{b(partner_path(o))}">{e(o["name"])}</a>' for o in friends if o is not pr)
        body = (f'<article class="article partner"><p class="kicker">{e(pr["status"])} · friend</p>'
                f'<h1>{e(pr["name"])}</h1><p class="lede">{e(pr["text"])}</p>{img}'
                f'<div class="prose">{story}{vids}<h2>Links</h2><ul class="partner__links">{link_items}</ul>{soc}{ment}</div>'
                f'<p class="note">Something out of date, or want to add your own story with {e(pr.get("name_with", pr["name"]))}? '
                f'<a href="{b(INVITE_PAGE)}">Write to us</a>.</p>'
                f'<nav class="partner__others" aria-label="Other friends"><h2 class="kicker">Other friends</h2>{others}</nav></article>')
        about = {"@type": pr.get("schema", "Organization"), "name": pr["name"]}
        if ext:
            about["url"] = ext[0]
            if len(ext) > 1:
                about["sameAs"] = ext[1:]
        ld = {"@context": "https://schema.org", "@type": "WebPage", "url": f"{core.SITE_URL}{path}", "name": pr["name"],
              "inLanguage": "en", "isPartOf": {"@type": "WebSite", "@id": f"{core.SITE_URL}/en/#site", "url": f"{core.SITE_URL}/en/"},
              "about": about,
              "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Projects", "item": f"{core.SITE_URL}/en/projects/"},
                  {"@type": "ListItem", "position": 2, "name": pr["name"], "item": f"{core.SITE_URL}{path}"}]}}
        if pr.get("image"):
            ld["primaryImageOfPage"] = f"{core.SITE_URL}/assets/{pr['image']}"
        desc = pr["text"] if len(pr["text"]) <= 160 else pr["text"][:157].rsplit(" ", 1)[0].rstrip(",.:;") + "…"
        write(path, layout(path, pr["name"], body, desc=desc, og_image=b("/assets/" + pr["image"]) if pr.get("image") else None,
                           crumbs=[("Projects", "/en/projects/"), ("Friends", "/en/projects/#zaprzyjaznieni")],
                           ld=f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'))
        index(path, pr["name"], "project", " ".join([pr["text"]] + pr.get("story", [])), [pr["status"]])


def write_rss(posts, kronika):
    from email.utils import format_datetime
    from datetime import datetime, timezone

    def when(d):
        y, m_, dd = (int(x) for x in d[:10].split("-"))
        return format_datetime(datetime(y, m_, dd, 12, 0, tzinfo=timezone.utc))
    u = core.SITE_URL
    items = [(p["published"], p["title"], f'{u}/en/{p["slug_en"]}/', p.get("excerpt", ""), "Articles") for p in posts]
    items += [(k["date"], k["title"], f'{u}/en/chronicle/#{chron_id(k)}', k["text"], "Chronicle") for k in kronika]
    items.sort(key=lambda x: x[0], reverse=True)
    x = html.escape
    body = "".join(f"<item><title>{x(t)}</title><link>{x(l)}</link><guid isPermaLink=\"true\">{x(l)}</guid>"
                   f"<pubDate>{when(d)}</pubDate><category>{c}</category><description>{x(s)}</description></item>\n"
                   for d, t, l, s, c in items[:60])
    (core.OUT / "en" / "rss.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
        f"<title>Dwadzieścia Jeden: chronicle and articles (English)</title><link>{u}/en/</link>"
        f'<atom:link href="{u}/en/rss.xml" rel="self" type="application/rss+xml"/>'
        "<description>The Polish Bitcoin Only community: new chronicle entries and articles.</description><language>en</language>"
        f"<lastBuildDate>{when(items[0][0])}</lastBuildDate>\n{body}</channel></rss>\n", encoding="utf-8")


def write_llms():
    """/en/llms.txt: index of the English Markdown twins."""
    lines = ["# Dwadzieścia Jeden (English)", "",
             "> The Polish Bitcoin Only community (21 Bitcoin Polska), part of the international TwentyOne network. "
             "Meetups in Polish cities, education about Bitcoin, translations, community projects and a chronicle since 2021. "
             "Education, not investment advice. English version of dwadziesciajeden.pl.", "",
             f"Every page has a Markdown version at `<page>/index.md`. Polish site: {core.SITE_URL}/llms.txt", "", "## Pages", ""]
    for p, t, d in MD_PAGES:
        lines.append(f"- [{t}]({core.SITE_URL}{p}index.md)" + (f": {d}" if d else ""))
    lines += ["", "## Contact", "", f"- Invitation: {core.SITE_URL}{INVITE_PAGE}", f"- X: {core.X_URL}", f"- Email: {core.EMAIL}", ""]
    (core.OUT / "en" / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


# ------------------------------------------------------------------ parity with the Polish content

def parity(content=None):
    """Messages for every place where the English content is behind (or ahead of) the Polish source files."""
    content = Path(content) if content else EN.parent
    pl = lambda n: json.loads((content / n).read_text(encoding="utf-8"))
    en = lambda n: json.loads((EN / n).read_text(encoding="utf-8"))
    out = []

    def same(label, a, b):
        if a != b:
            out.append(f"{label}: Polish has {len(a)}, English has {len(b)}; missing in English {sorted(set(a) - set(b))[:5]}, extra {sorted(set(b) - set(a))[:5]}")
    same("kronika entries (by date+index)", [f"{k['date']}#{i}" for i, k in enumerate(pl("kronika.json")["entries"])],
         [f"{k['date']}#{i}" for i, k in enumerate(en("kronika.json")["entries"])])
    same("projekty ids", [x["id"] for x in pl("projekty.json")["projects"]], [x["id"] for x in en("projekty.json")["projects"]])
    same("bujac episodes", [x["id"] for x in pl("bujac.json")["episodes"]], [x["id"] for x in en("bujac.json")["episodes"]])
    same("slowniczek terms", list(range(len(pl("slowniczek.json")["terms"]))), list(range(len(en("slowniczek.json")["terms"]))))
    same("zasady rules", list(range(len(pl("zasady.json")["rules"]))), list(range(len(en("zasady.json")["rules"]))))
    same("miasta slugs", [x["slug"] for x in pl("miasta.json")["cities"]], [x["slug"] for x in en("miasta.json")["cities"]])
    for name, key in (("biblioteka.json", "categories"), ("inicjatywy.json", "categories")):
        a, b_ = pl(name)[key], en(name)[key]
        same(f"{name} category ids", [c["id"] for c in a], [c["id"] for c in b_])
        same(f"{name} items", [f"{c['id']}:{i['url']}" for c in a for i in c["items"]], [f"{c['id']}:{i['url']}" for c in b_ for i in c["items"]])
    src = pl("imported.json") + pl("artykuly.json")
    have = {r["slug"] for r in en("articles.json")}
    want = {r["slug"] for r in src if r["kind"] != "redirect" and r["slug"] not in ("projekty", "bitcoin-whitepaper", "mapa", "meetupy")}
    same("article slugs", sorted(want), sorted(have))
    return out


# ------------------------------------------------------------------ main entry

def build_en(c):
    """Build every English page into docs/en/. Returns the English paths for the sitemap."""
    global core
    core = c
    arts = DATA["articles"]
    kronika = loc_obj(load("kronika.json", {"entries": []}))["entries"]
    projekty = loc_obj(load("projekty.json", {"projects": [], "intro": ""}))
    inicjatywy = loc_obj(load("inicjatywy.json", None))
    biblioteka = loc_obj(load("biblioteka.json", None))
    zasady = loc_obj(load("zasady.json", None))
    slownik = load("slowniczek.json", {"terms": []})["terms"]
    miasta = loc_obj(load("miasta.json", {"cities": []}))["cities"]
    bujac = load("bujac.json")
    (core.OUT / "en").mkdir(exist_ok=True)
    for msg in parity():
        print("  en_site WARN: English content is out of step with Polish: " + msg)

    posts = sorted([r for r in arts if r["kind"] == "post" and r["tags"] != ["Cities"]], key=lambda r: r["published"], reverse=True)
    build_home(posts, kronika)
    by_slug = build_posts(arts, kronika, posts)

    # "Why Bitcoin?" (translated mission page around the 2022 text)
    import mission_page_en
    orig = by_slug["kim-jestesmy"]["html"].replace('<p><a href="{B}/autor/jesterhodl/">@JesterHodl</a></p>',
                                                   '<p class="byline">Text: <a href="https://jesterhodl.com/" rel="noopener">@JesterHodl</a></p>')
    orig = loc(orig)
    mbody = mission_page_en.render(core.BASE, orig)
    write("/en/why-bitcoin/", layout("/en/why-bitcoin/", "Why Bitcoin?", mbody,
                                     desc="Why Bitcoin? Our arguments, the hard questions and the mission of the Dwadzieścia Jeden community."))
    index("/en/why-bitcoin/", "Why Bitcoin? About us", "page", core.text_of(mbody))

    build_articles_index(posts)
    build_cities(miasta, by_slug)
    ks, fbar, blocks = build_chronicle(kronika)
    intro_cities = re.sub(r"<p>[^<]*:</p><ul>.*?</ul>", "", loc(by_slug["miasta"]["html"]), flags=re.S)
    build_poland(by_slug, miasta, len(projekty["projects"]), ks, fbar, blocks, intro_cities)
    partner_path = build_projects(projekty, inicjatywy)
    build_education(biblioteka)
    build_rules(zasady)
    build_bujac(bujac)
    build_glossary(slownik)
    build_partner_pages(projekty["projects"], kronika, partner_path)

    write_rss(posts, kronika)
    write_llms()
    (core.OUT / "search-en.json").write_text(json.dumps(INDEX, ensure_ascii=False), encoding="utf-8")
    if UNMAPPED:
        print("  en_site: internal links without an English page (left pointing at the Polish page):", sorted(UNMAPPED))
    urls = sorted({p["u"].split("#")[0] for p in INDEX})
    print(f"english: {len(urls)} pages, {len(INDEX)} search records")
    return urls
