"""QA gates for the English version (/en/). Needs qa/serve.py running (DJ_BASE= python qa/serve.py <port>).

    DJ_QA_PORT=<port> C:/Python314/python.exe qa/qa_en.py

Gates: en-pages-200, en-links, en-switcher, en-hreflang, en-no-polish, en-parity, en-console-and-overflow,
en-search, en-map-labels, en-chronicle-filter, en-invite-form, pl-switcher-present.
Exit 0 and last line ALL PASS when every gate passes.
"""
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
PORT = os.environ.get("DJ_QA_PORT", "8721")
BASE = f"http://127.0.0.1:{PORT}"
results = []
OFFLINE = "window.fetch=(f=>(u,o)=>String(u).startsWith('https://mempool.space')?Promise.reject(new Error('offline')):f(u,o))(window.fetch.bind(window))"


def gate(name, ok, evidence):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + ": " + evidence)


def status(path):
    try:
        return urllib.request.urlopen(BASE + path, timeout=10).status
    except urllib.error.HTTPError as ex:
        return ex.code


sys.path.insert(0, str(HERE.parent))
import en_site  # noqa: E402  (parity check only: pure file reads, no build)

en_files = sorted((DOCS / "en").rglob("index.html"))
en_paths = ["/" + f.parent.relative_to(DOCS).as_posix() + "/" for f in en_files]

# 1. every English page answers 200
bad = [p for p in en_paths if status(p) != 200]
gate("en-pages-200", not bad, f"{len(en_paths)} English pages; failing: {bad or 'none'}")

# 2. internal links and assets of English pages resolve
missing = set()
for f in en_files:
    h = f.read_text(encoding="utf-8")
    for ref in re.findall(r'(?:href|src)="(/[^"#?]*)', h):
        if ref.startswith("//"):
            continue
        p = DOCS / ref.lstrip("/")
        if ref.endswith("/"):
            p = p / "index.html"
        if not p.exists():
            missing.add(ref)
gate("en-links", not missing, f"{len(en_files)} pages scanned; missing targets: {sorted(missing)[:10] or 0}")

# 3. language switcher: both links on every English page, EN current, PL target exists
sw_bad = []
for f, p in zip(en_files, en_paths):
    h = f.read_text(encoding="utf-8")
    m = re.search(r'<span class="lang".*?</span>', h, re.S)
    if not m or 'lang="pl"' not in m.group(0) or 'aria-current="true"' not in m.group(0):
        sw_bad.append(p)
        continue
    pl = re.search(r'<a href="([^"]*)" lang="pl"', m.group(0)).group(1)
    if status(pl) != 200:
        sw_bad.append(f"{p}->{pl}")
gate("en-switcher", not sw_bad, f"switcher on {len(en_paths)} English pages; problems: {sw_bad[:6] or 'none'}")

# 4. hreflang pairs: each side of a pair points to a page that points back
hl_bad, pairs = [], 0
for f, p in zip(en_files, en_paths):
    h = f.read_text(encoding="utf-8")
    m = re.search(r'hreflang="pl" href="https://dwadziesciajeden\.pl([^"]*)"', h)
    if not m:
        continue
    pairs += 1
    pl_file = DOCS / m.group(1).lstrip("/") / "index.html"
    back = pl_file.read_text(encoding="utf-8") if pl_file.exists() else ""
    if f'hreflang="en" href="https://dwadziesciajeden.pl{p}"' not in back:
        hl_bad.append(f"{p} <-> {m.group(1)}")
gate("en-hreflang", pairs >= 40 and not hl_bad, f"{pairs} EN pages with a PL counterpart; one-way pairs: {hl_bad[:6] or 'none'}")

# 5. no Polish sentences left in the English main text (common Polish function words; Polish book titles and quotes excluded)
STOP = set("oraz który która które jest nie się dla przez jako tego tylko także został można są jeśli lub albo więc jednak między będzie czy".split())
SKIP = re.compile(r'<(span|a|strong|h3)[^>]*class="(?:book__title|res__title|ini__title|post-card__title|book__desc)"[^>]*>.*?</\1>', re.S)
left = {}
for f, p in zip(en_files, en_paths):
    h = f.read_text(encoding="utf-8")
    m = re.search(r'<main id="tresc">(.*)</main>', h, re.S)
    t = SKIP.sub(" ", m.group(1))
    t = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).lower()
    t = re.sub(r"“[^”]*”", " ", t)  # quoted titles of Polish articles are kept on purpose
    hit = sorted({w for w in re.findall(r"[a-ząćęłńóśźż]+", t) if w in STOP})
    if hit:
        left[p] = hit
gate("en-no-polish", not left, f"Polish function words in main text: {json.dumps(left, ensure_ascii=False)[:400] if left else 'none'}")

# 5b. the English content files still match the Polish sources (same entries, same ids)
par = en_site.parity()
gate("en-parity", not par, f"{len(par)} differences: {par[:3] or 'none'}")

with sync_playwright() as pw:
    br = pw.firefox.launch()
    errs, overflow = {}, {}
    for vp_name, vp in (("desk", {"width": 1366, "height": 900}), ("mob", {"width": 390, "height": 844})):
        ctx = br.new_context(viewport=vp)
        page = ctx.new_page()
        page.add_init_script(OFFLINE)
        msgs = []
        page.on("console", lambda m: msgs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda ex: msgs.append(str(ex)))
        for p in en_paths:
            del msgs[:]
            page.goto(BASE + p, wait_until="networkidle", timeout=45000)
            page.wait_for_timeout(150)
            w = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            if w > 1:
                overflow[f"{vp_name}{p}"] = w
            own = [m for m in msgs if not re.search(r"btcmap|youtube|ytimg|openstreetmap|tile", m, re.I)]
            if own:
                errs[f"{vp_name}{p}"] = own[:2]
        ctx.close()
    gate("en-console-and-overflow", not errs and not overflow,
         f"{len(en_paths) * 2} page loads; errors: {str(errs)[:300] or 'none'}; overflow: {overflow or 'none'}")

    ctx = br.new_context(viewport={"width": 1366, "height": 900})
    page = ctx.new_page()
    page.add_init_script(OFFLINE)

    # 6. search runs on the English index and links stay inside /en/
    page.goto(BASE + "/en/", wait_until="networkidle")
    page.click("[data-search-open]")
    sr = {}
    for q, expect in {"proof of keys": "Proof of Keys", "bitcoinwalk": "BitcoinWalk", "recovery phrase": "recovery", "hodl": "HODL"}.items():
        page.fill("#search-q", q)
        page.wait_for_timeout(350)
        txt = page.inner_text("#search-res")
        link_ok = all(a.get_attribute("href").startswith("/en/") for a in page.locator("#search-res a").all())
        sr[q] = expect.lower() in txt.lower() and link_ok
    gate("en-search", all(sr.values()), json.dumps(sr))

    # 7. map labels are English on the English map page
    page.goto(BASE + "/en/bitcoin-in-poland/", wait_until="networkidle")
    page.wait_for_selector(".bmap__chips button", timeout=20000)
    chips = page.locator(".bmap__chips").first.inner_text()
    ph = page.locator(".bmap__q").first.get_attribute("placeholder")
    gate("en-map-labels", "Food and drink" in chips and ph.startswith("Search"), f"chips={chips[:60]!r} placeholder={ph!r}")

    # 8. chronicle filter
    page.goto(BASE + "/en/chronicle/", wait_until="networkidle")
    total = page.locator(".tl-wrap .tl__item").count()
    page.click('.filters button[data-filter="t-bitcoin-standard"]')
    vis = page.locator(".tl-wrap .tl__item:not(.is-hidden)").count()
    gate("en-chronicle-filter", 0 < vis < total, f"{vis} of {total} entries visible after 'Bitcoin Standard' filter")

    # 9. the Join button leads to the invitation form in English: popup when it is switched on (build.INVITE_POPUP),
    #    otherwise the inline form on /en/join/
    page.goto(BASE + "/en/education/", wait_until="networkidle")
    popup = page.evaluate("!!document.getElementById('invite-dialog')")
    page.click("header a[data-invite-open]")
    page.wait_for_timeout(500)
    if popup:
        opened = page.evaluate("document.getElementById('invite-dialog').open")
        title = page.inner_text("#invite-dlg-title")
        page.fill("#invite-dlg-contact", "someone@example.org")
        hint = page.inner_text("#invite-dialog [data-invite-hint]")
    else:
        opened = page.url.split("#")[0].rstrip("/").endswith("/en/join")
        title = "Join on Telegram"
        page.fill("#invite-contact", "someone@example.org")
        hint = page.inner_text("#invite [data-invite-hint]")
    gate("en-invite-form", opened and title == "Join on Telegram" and hint.startswith("Email detected"),
         f"popup={popup} open={opened} title={title!r} hint={hint!r}")

    # 10. switcher round trip from a Polish page and back
    page.goto(BASE + "/projekty/psb/", wait_until="networkidle")
    page.click('.lang a[lang="en"]')
    page.wait_for_load_state("networkidle")
    to_en = page.url.endswith("/en/projects/psb/")
    page.click('.lang a[lang="pl"]')
    page.wait_for_load_state("networkidle")
    back = page.url.endswith("/projekty/psb/")
    gate("pl-switcher-present", to_en and back, f"PL -> EN -> PL on a partner page: {to_en} / {back}")
    br.close()

ok = all(results)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
